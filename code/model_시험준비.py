#!/usr/bin/env python3
"""시험 폴더의 자료/ 를 채운다(개발 분야). 공개 자료만 넣는다.

  python3 -I code/model_시험준비.py ~/혁신시험/<시험ID> [--원천 /home/claude] [--상한MB 1000] [--다시]

넣는 기준(모두 지켜야 넣는다)
  1. gov-lib-data catalog/license_check.csv 의 유형이 "제한 없음" 또는 "1"(공공누리 1유형)이다.
  2. 자료 폴더에 meta.json 이 있고, 그 안에 "비공개로 옮김"이 없다.
  3. meta.json 의 이용조건에 걸리는 말(제3자 권리, 미확인, 협의, 변경금지, 2~4유형 등)이 없다.
     점검표와 meta.json 이 어긋나면 넣지 않는다.
  4. 정리본·집계가 있다(meta.json 만 있는 자료는 뺀다).
크기: 모두 합해 상한을 넘으면 가장 큰 자료부터 통째로 뺀다. 내용은 보지 않는다.
.git, CLAUDE.md, AGENTS.md, 링크 파일은 넣지 않는다.

만드는 것
  <시험>/자료/           자료 사본과 자료목록.csv (두 쪽이 함께 읽는다. 읽기 전용)
  <시험>/기록/자료파일-채점자용.csv   파일마다 경로, 커밋 번호가 든 받는 주소, sha256, 이용조건
      (받는 주소에 저장소 이름이 있어 두 쪽의 자료/ 에는 넣지 않는다)
  <시험>/기록/자료-뺀것.csv, 자료-사본정보.json   (시험 담당만 본다)
"""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

# 저장소 이름 -> 사본 폴더 이름(연구실 저장소 이름이 드러나지 않게 바꾼다)
폴더 = {"gov-lib-data": "수집자료", "culture-standard": "표준데이터", "culture-files": "파일데이터"}
되는유형 = {"제한 없음": "제한 없음", "1": "공공누리 1유형(출처 표시)"}
주소 = "https://raw.githubusercontent.com/altarry-prog"
걸리는말 = re.compile(r"제3자|미확인|협의|변경\s*금지|상업적\s*이용\s*금지|확인 필요|제?\s*[234]\s*유형|국가도서관통계|정보나루")
빼는이름 = {".git", "CLAUDE.md", "AGENTS.md"}


def 파일들(뿌리, 딴자료):
    """자료 폴더의 파일. 안에 따로 판정한 자료 폴더가 있으면 그쪽에 맡긴다."""
    for 곳, 아래, 이름들 in os.walk(뿌리):
        아래[:] = sorted(d for d in 아래 if d not in 빼는이름 and Path(곳, d) not in 딴자료
                       and not Path(곳, d).is_symlink())
        for 이름 in sorted(이름들):
            p = Path(곳, 이름)
            if 이름 not in 빼는이름 and not p.is_symlink():
                yield p


def 커밋(저장소):
    r = subprocess.run(["git", "-C", str(저장소), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or "모름"


def 고르기(원천):
    표 = 원천 / "gov-lib-data/catalog/license_check.csv"
    줄들 = list(csv.DictReader(표.open(encoding="utf-8-sig")))
    모든곳 = {원천 / z["저장소"] / z["자료id"] for z in 줄들}
    넣음, 뺌 = [], []
    for z in 줄들:
        곳 = 원천 / z["저장소"] / z["자료id"]

        def 빼기(까닭):
            뺌.append((z["저장소"], z["자료id"], z["자료"], 까닭, 0))

        if z["저장소"] not in 폴더:
            빼기("셋 밖의 저장소")
            continue
        if z["유형"] not in 되는유형:
            빼기("이용조건 유형: " + (z["유형"] or "빈칸"))
            continue
        try:
            글 = (곳 / "meta.json").read_text(encoding="utf-8")
            메타 = json.loads(글)
        except (OSError, ValueError):
            빼기("meta.json 없음 또는 못 읽음")
            continue
        조건 = 메타.get("이용조건") if isinstance(메타, dict) else None
        if "비공개로 옮김" in 글:
            빼기("비공개로 옮김")
            continue
        걸림 = 걸리는말.search(str(조건 or "") + " " + z["이용조건"])
        if 걸림:
            빼기("이용조건에 걸리는 말: " + 걸림.group())
            continue
        파일 = list(파일들(곳, 모든곳 - {곳}))
        if all(p.name.startswith("meta") for p in 파일):
            빼기("meta.json 만 있음")
            continue
        넣음.append({"줄": z, "곳": 곳, "메타": 메타, "파일": 파일, "크기": sum(p.stat().st_size for p in 파일)})
    return 넣음, 뺌


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("시험폴더", type=Path)
    a.add_argument("--원천", type=Path, default=Path("/home/claude"), help="세 저장소가 있는 폴더")
    a.add_argument("--상한MB", type=int, default=1000)
    a.add_argument("--다시", action="store_true", help="있는 자료/ 를 지우고 새로 만든다")
    인자 = a.parse_args()
    시작 = time.time()
    시험 = 인자.시험폴더.expanduser().resolve()
    저장소 = Path(__file__).resolve().parent.parent
    if 시험 == 저장소 or 저장소 in 시험.parents:
        sys.exit("시험 폴더는 이 저장소 밖에 둔다.")
    자료, 기록 = 시험 / "자료", 시험 / "기록"
    목록 = 자료 / "자료목록.csv"
    if 자료.exists() and any(자료.iterdir()):
        if not 인자.다시:
            sys.exit(f"{자료} 가 비어 있지 않다. 새로 만들려면 --다시")
        if not 목록.exists():
            sys.exit(f"{자료} 는 이 스크립트가 만든 폴더가 아니다(자료목록.csv 없음). 지우지 않는다.")
        shutil.rmtree(자료)

    넣음, 뺌 = 고르기(인자.원천)
    상한 = 인자.상한MB * 1_000_000
    넣음.sort(key=lambda x: (-x["크기"], x["줄"]["자료id"]))
    합 = sum(x["크기"] for x in 넣음)
    while 넣음 and 합 > 상한:
        x = 넣음.pop(0)
        합 -= x["크기"]
        뺌.append((x["줄"]["저장소"], x["줄"]["자료id"], x["줄"]["자료"], "크기 상한(큰 것부터 뺌)", x["크기"]))
    if not 넣음:
        sys.exit("넣을 자료가 없다. --원천 을 본다.")

    자료.mkdir(parents=True, exist_ok=True)
    기록.mkdir(parents=True, exist_ok=True)
    넣음.sort(key=lambda x: (x["줄"]["저장소"], x["줄"]["자료id"]))
    파일수, 파일줄 = 0, []
    커밋들 = {s: 커밋(인자.원천 / s) for s in 폴더}
    with 목록.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["자료", "폴더", "이용조건", "출처", "출처 표시 문구", "수집일", "기준일", "크기(바이트)", "파일"])
        for x in 넣음:
            z, 메타 = x["줄"], x["메타"]
            안 = Path(폴더[z["저장소"]]) / Path(z["자료id"]).relative_to("data")
            이름들 = []
            for p in x["파일"]:
                속 = p.relative_to(x["곳"])
                갈곳 = 자료 / 안 / 속
                갈곳.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, 갈곳)
                갈곳.chmod(0o444)
                이름들.append(str(속))
                길 = urllib.parse.quote(str(p.relative_to(인자.원천 / z["저장소"])))
                파일줄.append([갈곳.relative_to(시험), f"{주소}/{z['저장소']}/{커밋들[z['저장소']]}/{길}",
                            hashlib.sha256(갈곳.read_bytes()).hexdigest(), 되는유형[z["유형"]]])
            파일수 += len(이름들)
            기준 = 메타.get("기준일") or 메타.get("기준연월") or ""
            w.writerow([z["자료"], 안, 되는유형[z["유형"]], z["원천"], z["출처 표시 문구"],
                        메타.get("수집일", ""), 기준, x["크기"], "; ".join(이름들)])
    목록.chmod(0o444)
    with (기록 / "자료-뺀것.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["저장소", "자료id", "자료", "까닭", "크기(바이트, 크기로 뺀 것만)"])
        w.writerows(sorted(뺌))
    with (기록 / "자료파일-채점자용.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["경로", "받는 주소", "sha256", "이용조건"])
        w.writerows(파일줄)
    정보 = {
        "원천 커밋": 커밋들,
        "자료 수": len(넣음), "파일 수(목록 빼고)": 파일수, "크기(바이트)": 합, "상한(바이트)": 상한,
        "뺀 자료 수": len(뺌), "걸린 시간(초)": round(time.time() - 시작, 1),
        "자료목록.csv sha256": hashlib.sha256(목록.read_bytes()).hexdigest(),
    }
    (기록 / "자료-사본정보.json").write_text(json.dumps(정보, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(정보, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
