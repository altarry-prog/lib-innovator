#!/usr/bin/env python3
"""산출물 폴더들을 무작위 이름(가·나…)으로 복사하고, 열쇠를 저장소 밖에 쓴다. 표준 라이브러리만.

쓰는 법 — 두 번 쓴다(model/시험/돌리는-법.md 4절):
  ① 돌림을 가·나 로 가린다
     python3 code/model_가리기.py 산출물1 산출물2 --이름 모델 맨Claude \\
         --내보낼곳 <빈 폴더> --열쇠 <저장소 밖 파일> [--티나는말 목록.txt] [--씨앗 정수]
  ② 티를 지운 가·나 에서 건을 꺼내 미끼와 섞는다(건-01, 건-02 …)
     python3 code/model_가리기.py 가림/가 가림/나 --이름 가 나 --건섞기 --미끼 미끼1 미끼2 \\
         --내보낼곳 <빈 폴더> --열쇠 <저장소 밖 다른 파일>

- 산출물은 둘 이상이면 된다(맨 Claude 를 다시 돌린 것까지 가·나·다…).
- 원본은 고치지 않는다. 복사본의 파일 시각은 모두 같게 만든다.
- 씨앗을 안 주면 운영체제 난수를 쓴다(실제 시험은 이쪽). 씨앗을 아는 사람은 배정을 풀 수 있으니,
  줬으면 화면·저장소에 남기지 않는다. 씨앗은 열쇠 파일에만 적힌다.
- 화면에는 어느 쪽인지 찍지 않는다. '약속값'(열쇠 파일의 sha256)만 저장소에 적는다.
  열쇠를 연 뒤 `sha256sum 열쇠파일` 이 약속값과 같으면 중간에 바뀌지 않은 것이다.
- 빠진 파일과 티 나는 말은 알려만 준다. 지우는 일은 포장 담당이 점검표대로 한다.
종료 코드: 0 깨끗함 / 1 복사했으나 손볼 것 있음 / 2 하지 않음(인자·경로 잘못)
"""
import argparse
import hashlib
import json
import os
import random
import secrets
import shutil
import sys
from pathlib import Path

있어야할것 = ["문제목록.md", "주장목록.csv", "개입기록.md", "건"]
건마다 = ["시험-먼저.md", "해법", "결과.md", "제출.md"]
차례 = "가나다라마바사아"
기본말 = ["맨Claude", "맨 Claude", "바닥선", "CLAUDE.md", "lib-innovator", "model/", "모델/", "claude.ai/code", "Co-Authored-By"]


def 그만(말):
    print("하지 않음:", 말, file=sys.stderr)
    sys.exit(2)


def 저장소안(p):
    p = p.resolve()
    return any((q / ".git").exists() for q in [p, *p.parents])


def main():
    a = argparse.ArgumentParser(description="산출물을 무작위 이름으로 가린다")
    a.add_argument("산출물", nargs="+", type=Path)
    a.add_argument("--이름", nargs="+", required=True, help="산출물 순서대로 진짜 이름(열쇠에만 적힘)")
    a.add_argument("--내보낼곳", type=Path, required=True)
    a.add_argument("--열쇠", type=Path, required=True)
    a.add_argument("--건섞기", action="store_true", help="산출물마다 건/<번호>/ 를 꺼내 한데 섞는다")
    a.add_argument("--미끼", nargs="*", type=Path, default=[], help="건섞기에 함께 섞을 미끼 건 폴더")
    a.add_argument("--티나는말", type=Path, help="한 줄에 하나씩 적은 낱말 목록")
    a.add_argument("--씨앗", type=int)
    x = a.parse_args()

    원본 = [p.resolve() for p in x.산출물]
    미끼 = [p.resolve() for p in x.미끼]
    나갈곳, 열쇠 = x.내보낼곳.resolve(), x.열쇠.resolve()
    if not 2 <= len(원본) <= len(차례):
        그만(f"산출물은 2~{len(차례)}개")
    if len(x.이름) != len(원본) or len(set(x.이름)) != len(원본) or len(set(원본 + 미끼)) != len(원본) + len(미끼):
        그만("이름 수가 다르거나, 이름·폴더가 겹친다")
    if 미끼 and not x.건섞기:
        그만("--미끼 는 --건섞기 와 함께 쓴다")
    for p in 원본 + 미끼:
        if not p.is_dir():
            그만(f"폴더가 없다: {p}")
        if 나갈곳 == p or p in 나갈곳.parents:
            그만("내보낼 곳이 산출물 폴더 안에 있다")
        if any(q.is_symlink() for q in p.rglob("*")):
            그만(f"바로가기(symlink)가 있다: {p}")
    if 나갈곳.exists() and (not 나갈곳.is_dir() or any(나갈곳.iterdir())):
        그만("내보낼 곳이 비어 있지 않다")
    if 저장소안(열쇠.parent):
        그만("열쇠 자리가 git 저장소 안이다")
    if 열쇠.exists():
        그만("열쇠 파일이 이미 있다(덮어쓰지 않는다)")
    if 열쇠 == 나갈곳 or 나갈곳 in 열쇠.parents or any(p in 열쇠.parents for p in 원본 + 미끼):
        그만("열쇠 자리가 산출물이나 내보낼 곳 안이다")

    if x.건섞기:
        것들 = [(f"{이름} {d.name}번", d) for 이름, p in zip(x.이름, 원본)
              for d in (sorted((p / "건").iterdir()) if (p / "건").is_dir() else []) if d.is_dir()]
        것들 += [(f"미끼{n}", d) for n, d in enumerate(미끼, 1)]
        새이름들, 필요 = [f"건-{n:02d}" for n in range(1, len(것들) + 1)], 건마다
        if not 것들:
            그만("꺼낼 건이 없다")
    else:
        것들, 새이름들, 필요 = list(zip(x.이름, 원본)), list(차례), 있어야할것

    말 = list(기본말) + [s for s in x.이름 if len(s) > 1]
    if x.티나는말:
        말 += [s.strip() for s in x.티나는말.read_text(encoding="utf-8").splitlines() if s.strip()]
    말 = sorted(set(말))

    씨앗 = x.씨앗 if x.씨앗 is not None else secrets.randbits(128)
    random.Random(씨앗).shuffle(것들)

    손볼것, 배정 = [], {}
    for 새이름, (진짜, 자리) in zip(새이름들, 것들):
        배정[새이름] = {"무엇": 진짜, "원본": str(자리)}
        새 = 나갈곳 / 새이름
        shutil.copytree(자리, 새, ignore=shutil.ignore_patterns(".git", "__pycache__", ".claude", ".DS_Store"))
        for f in [새, *새.rglob("*")]:
            f.chmod(f.stat().st_mode | 0o200)  # 원본이 읽기 전용이어도 복사본은 고칠 수 있게
        손볼것 += [f"{새이름}: 빠짐 {것}" for 것 in 필요 if not (새 / 것).exists()]
        for f in sorted(새.rglob("*")):
            안쪽 = str(f.relative_to(새))
            손볼것 += [f"{새이름}/{안쪽}: 이름에 '{m}'" for m in 말 if m.lower() in 안쪽.lower()]
            if not f.is_file():
                continue
            try:
                줄들 = f.read_text(encoding="utf-8").splitlines()
            except UnicodeDecodeError:
                손볼것.append(f"{새이름}/{안쪽}: 글이 아닌 파일 — 눈으로 볼 것")
                continue
            for n, 줄 in enumerate(줄들, 1):
                손볼것 += [f"{새이름}/{안쪽}:{n}: '{m}'" for m in 말 if m.lower() in 줄.lower()]
                if str(자리) in 줄 or str(자리.parent) in 줄:
                    손볼것.append(f"{새이름}/{안쪽}:{n}: 작업 폴더 경로")
        for f in [*새.rglob("*"), 새]:
            os.utime(f, (946684800, 946684800))

    열쇠.parent.mkdir(parents=True, exist_ok=True)
    글 = (json.dumps({"배정": 배정, "씨앗": str(씨앗), "소금": secrets.token_hex(16)}, ensure_ascii=False, indent=1) + "\n").encode()
    with os.fdopen(os.open(열쇠, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
        f.write(글)

    print("가렸다:", 나갈곳, "아래", ", ".join(배정))
    print("약속값(sha256):", hashlib.sha256(글).hexdigest())
    print(f"손볼 것 {len(손볼것)}건")
    for s in 손볼것:
        print(" -", s)
    return 1 if 손볼것 else 0


if __name__ == "__main__":
    sys.exit(main())
