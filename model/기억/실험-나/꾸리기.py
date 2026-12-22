#!/usr/bin/env python3
"""실험 나 꾸리기: 여덟 자리 폴더와 열쇠를 만든다. 자리 이름으로는 어느 무리인지 알 수 없다.

  python3 model/기억/실험-나/꾸리기.py <자리 폴더> <열쇠 폴더> [--자료 /home/claude/gov-lib-data] [--무리당 4]

자리 폴더와 열쇠 폴더는 비어 있거나 없어야 하고, 저장소 밖(임시 폴더)에 둔다. 서로의 안에 두지 않는다.
"""
import argparse
import csv
import hashlib
import random
import secrets
import sys
from pathlib import Path

여기 = Path(__file__).resolve().parent
칸 = {"이름": "msmNm", "시군구코드": "sggCd", "주체": "fndnMnbdNm", "등록": "msmGradSprtnNm", "직원수": "empCnt",
     "학예인원수": "arscNope", "연날수": "fyerOpngNmdy", "연관람객": "fyerVwngNope", "프로그램수": "totlPrgmCnt"}
시도 = dict(zip("11 26 27 28 29 30 31 36 41 43 44 46 47 48 50 51 52".split(),
              "서울 부산 대구 인천 광주 대전 울산 세종 경기 충북 충남 전남 경북 경남 제주 강원 전북".split()))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("자리", type=Path)
    a.add_argument("열쇠", type=Path)
    a.add_argument("--자료", type=Path, default=Path("/home/claude/gov-lib-data"))
    a.add_argument("--무리당", type=int, default=4)
    x = a.parse_args()
    자리, 열쇠 = x.자리.resolve(), x.열쇠.resolve()
    if 자리 == 열쇠 or 자리 in 열쇠.parents or 열쇠 in 자리.parents:
        sys.exit("자리 폴더와 열쇠 폴더를 서로의 밖에 둔다")
    for p in (자리, 열쇠):
        if p.exists() and any(p.iterdir()):
            sys.exit(f"비어 있지 않다: {p}")
    원본 = x.자료 / "data/chongram-museum/list.csv"
    with 원본.open(encoding="utf-8-sig", newline="") as f:
        줄들 = [{"이름": r["msmNm"], "시도": 시도[r["sggCd"][:2]], **{k: r[v] for k, v in 칸.items() if k != "이름"}}
              for r in csv.DictReader(f)]
    씨앗 = secrets.randbelow(10**9)
    무리 = ["교훈준", "안준"] * x.무리당
    random.Random(씨앗).shuffle(무리)
    열쇠.mkdir(parents=True, exist_ok=True)
    with (열쇠 / "배정.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["자리", "무리"])
        for i, m in enumerate(무리, 1):
            곳 = 자리 / f"자리{i}"
            곳.mkdir(parents=True)
            (곳 / "과제.md").write_bytes((여기 / "과제.md").read_bytes())
            (곳 / "할일.md").write_text((여기 / f"지시문-{m}.md").read_text(encoding="utf-8").replace("{폴더}", str(곳)), encoding="utf-8")
            with (곳 / "자료.csv").open("w", encoding="utf-8", newline="") as g:
                d = csv.DictWriter(g, 줄들[0].keys())
                d.writeheader()
                d.writerows(줄들)
            w.writerow([f"자리{i}", m])
    지문 = hashlib.sha256(원본.read_bytes()).hexdigest()
    (열쇠 / "꾸린정보.txt").write_text(f"씨앗 {씨앗}\n원본 {원본.relative_to(x.자료)} {len(줄들)}줄 sha256 {지문}\n", encoding="utf-8")
    print(f"자리 {len(무리)}개, 자료 {len(줄들)}줄. 배정은 {열쇠 / '배정.csv'} (답을 다 받기 전에는 열지 않는다)")
    print("에이전트마다 아래 한 줄씩:")
    for i in range(1, len(무리) + 1):
        print(f"{자리}/자리{i}/할일.md 를 읽고 적힌 대로 하세요. 그 폴더 밖의 파일은 열지 마세요.")


if __name__ == "__main__":
    main()
