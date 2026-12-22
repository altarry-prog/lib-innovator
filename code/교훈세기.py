#!/usr/bin/env python3
"""교훈 세기: 주장 문장에서 기계로 셀 수 있는 교훈 셋을 어긴 수를 센다.

  python3 code/교훈세기.py                      # 지금 파일의 lab/claims/*.yaml
  python3 code/교훈세기.py --판 6721ff0         # 그 커밋의 파일로(바닥선은 이것)
  python3 code/교훈세기.py --판 6721ff0 --바퀴   # 주장이 처음 실린 커밋의 시각으로도 나눔
  python3 code/교훈세기.py --id C090-01,C090-02  # 고른 주장만(실험 나의 무리마다)
  python3 code/교훈세기.py --보기 2              # 둘째 교훈에 걸린 자리를 늘어놓음(눈으로 볼 때)

주장 하나 = yaml 목록의 한 항목, 보는 글 = 그 항목의 "주장" 칸 전체. 상태는 가리지 않는다(대체됨·철회도 셈).
규칙을 바꾸면 앞에 잰 값과 견줄 수 없다. 바꿀 때는 바닥선도 다시 잰다.
"""
import argparse
import re
import subprocess
import sys
from collections import OrderedDict
from pathlib import Path

import yaml

뿌리 = Path(__file__).resolve().parent.parent
폴더 = "lab/claims"
최근문제 = {66, 69} | set(range(73, 86))      # 12-22 15~21시 바퀴에 나온 문제(팀장이 정한 묶음)
값한도 = 5

# ① 값이 아닌 숫자를 이 차례로 지운 뒤, 남은 숫자를 센다
지움 = [
    r"[CP]\d{3}(?:-\d{2}(?:[·~,]\d{2}(?!\d))*)?",                # 주장·문제 번호
    r"(?:19|20)\d{2}-\d{2}(?:-\d{2})?",                          # 날짜
    r"\d{1,2}:\d{2}",                                            # 시각
    r"(?<![\d,.])(?:19|20)\d{2}(?![\d,.]*\d)",                   # 해
    r"\d+(?:시(?!간)|월)",                                       # 몇 시, 몇 월
    r"제\d+",                                                    # 제4조
    r"\(\d\)",                                                   # 차례 표시 (1)
]
값 = r"(?<![A-Za-z_\d.,])\d+(?:,\d{3})*(?:\.\d+)?(?![\d])(?!(?!k?m(?![A-Za-z]))[A-Za-z_])"
# ② 어림말
어림말 = r"(?<![가-힣])약 ?(?=\d)|쯤|가량|안팎|대략|어림|남짓|(?<=[\d%명건곳배개년]) ?정도|거의|대체로|대개"
# ③ 풀이말로 쓴 "같다"(같은·같으면·이름표로 쓴 같음 은 안 봄) 앞 15글자 안에
#    무엇이 같은지 밝힌 말도, 주장 번호(정의를 빌려 온 자리)도 없음
같다 = r"(?<![가-힣])같(?:다|고|았다|으며|지만|으나)"
밝힘 = r"값|방향|부호|순위|차례|명단|글자|정의|이름|주소|방법|규칙|범위|C\d{3}"


백틱 = r"`[^`]*`"                                              # 세 규칙 모두, 먼저 지우는 것(코드·식·따온 말)


def 값들(글):
    for 식 in 지움:
        글 = re.sub(식, " ", 글)
    return re.findall(값, 글)


def 어림들(글):
    return [글[max(0, m.start() - 12):m.end() + 6] for m in re.finditer(어림말, 글)]


def 갈린같다(글):
    return [글[max(0, m.start() - 30):m.end() + 8] for m in re.finditer(같다, 글)
            if not re.search(밝힘, 글[max(0, m.start() - 15):m.start()])]


def 어김(글):
    글 = re.sub(백틱, " ", 글)
    return len(값들(글)) > 값한도, bool(어림들(글)), bool(갈린같다(글))


def 깃(*명령):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *명령], cwd=뿌리, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"git 실패: {' '.join(명령)}\n{r.stderr}")
    return r.stdout


def 읽기(판):
    if 판:
        글들 = [(p, 깃("show", f"{판}:{p}")) for p in 깃("ls-tree", "--name-only", 판, 폴더 + "/").split("\n") if p.endswith(".yaml")]
    else:
        글들 = [(str(p), p.read_text(encoding="utf-8")) for p in sorted((뿌리 / 폴더).glob("*.yaml"))]
    본, 나옴 = set(), []
    for 길, 글 in 글들:
        for 항목 in yaml.safe_load(글) or []:
            if 항목["id"] in 본:
                print(f"번호 겹침: {항목['id']} ({길})", file=sys.stderr)
            본.add(항목["id"])
            나옴.append((항목["id"], str(항목["주장"])))
    return 나옴


def 처음실린때(판):
    """주장 번호 -> 그 번호가 claims 에 처음 나온 커밋의 '월-일 시'."""
    때 = {}
    for 줄 in 깃("log", "--reverse", "--format=%h %ad", "--date=format:%m-%d %H시", 판 or "HEAD", "--", 폴더).splitlines():
        해시, 시각 = 줄.split(" ", 1)
        for 번호 in re.findall(r"^\+\s*-? *id: *['\"]?(C[\w-]+)", 깃("show", "--format=", "--unified=0", 해시, "--", 폴더), re.M):
            때.setdefault(번호, 시각)
    return 때


def 한줄(이름, 묶음):
    """묶음 하나의 어긴 수와 몫."""
    n = len(묶음)
    셈 = [sum(어김(글)[i] for _, 글 in 묶음) for i in range(3)]
    셈.append(sum(any(어김(글)) for _, 글 in 묶음))
    가운데 = sorted(len(값들(re.sub(백틱, " ", 글))) for _, 글 in 묶음)[n // 2] if n else "-"
    print(f"{이름}\t{n}\t" + "\t".join(f"{s} ({s / n * 100:.1f}%)" if n else "-" for s in 셈) + f"\t{가운데}")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--판")
    a.add_argument("--id")
    a.add_argument("--바퀴", action="store_true")
    a.add_argument("--보기", type=int, choices=[1, 2, 3])
    a = a.parse_args()
    주장 = 읽기(a.판)
    if a.id:
        고름 = a.id.split(",")
        없음 = set(고름) - {i for i, _ in 주장}
        if 없음:
            sys.exit(f"없는 번호: {sorted(없음)}")
        주장 = [(i, t) for i, t in 주장 if i in 고름]
    if a.보기:
        for i, t in 주장:
            for 자리 in (값들, 어림들, 갈린같다)[a.보기 - 1](re.sub(백틱, " ", t)):
                print(i, 자리, sep="\t")
        return
    print("묶음\t주장 수\t①값 5개 넘음\t②어림말\t③뜻이 갈리는 같다\t하나라도\t값 수 가운데")
    한줄("전체", 주장)
    if a.id:
        return
    한줄("12-22 15~21시 문제", [(i, t) for i, t in 주장 if re.match(r"C\d{3}-", i) and int(i[1:4]) in 최근문제])
    if a.바퀴:
        때, 묶음 = 처음실린때(a.판), OrderedDict()
        for i, t in 주장:
            묶음.setdefault(때.get(i, "모름"), []).append((i, t))
        for 시각 in sorted(묶음):
            한줄(시각, 묶음[시각])


if __name__ == "__main__":
    main()
