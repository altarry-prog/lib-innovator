#!/usr/bin/env python3
"""P094 첫 걸음: 도서관 조례·규칙이 가리키는 「도서관법」 조문이 지금 법에 있나.

  python3 code/P094_옛인용_세기.py <gov-lib-data 자리> [--명단]
세는 규칙은 lab/claims/P094.yaml 의 C094-01 문장. 번호가 있어도 내용이 다른 인용은 세지 않으므로 아래쪽 값이다.
"""
import csv, sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model/시험/한과제-견줌"))
from 인용 import 글, 법읽기, 식, 없는것, 열쇠

자료 = Path(sys.argv[1])
법 = 법읽기(자료 / "data/law/도서관법/20261203_286441.md")
모두, 있는조례, 걸림 = 0, set(), []
for r in csv.DictReader(open(자료 / "data/ordinance/index.csv", encoding="utf-8-sig")):
    p = 자료 / "data/ordinance/text" / (r["경로"] + ".md")
    if not p.is_file():
        print("본문 없음:", r["경로"])
        continue
    본문 = p.read_text(encoding="utf-8").split("\n---\n", 1)[-1]
    for m in 식.finditer(본문):
        모두 += 1
        있는조례.add(r["자치법규ID"])
        if 까닭 := 없는것(법, 열쇠(m)):
            걸림.append((r["자치법규ID"], r["광역"], r["공포일자"], 까닭, 글(열쇠(m)), r["자치법규명"]))
print("현행 조문 수:", len(법))
print("인용:", 모두, "/ 인용이 있는 조례·규칙:", len(있는조례))
print("지금 법에 없는 것을 가리키는 인용:", len(걸림), "/ 조례·규칙:", len({x[0] for x in 걸림}))
print("까닭:", Counter(x[3] for x in 걸림), "/ 조문:", Counter(x[4] for x in 걸림).most_common())
뒤 = [x for x in 걸림 if x[2] >= "2022-12-08"]
print("공포일 2022-12-08 뒤:", len(뒤), "인용 /", len({x[0] for x in 뒤}), "건")
합 = [x for x in 걸림 if x[1] not in ("광주광역시", "전라남도", "전남광주통합특별시")]
print("광주·전남·전남광주통합특별시를 빼면:", len(합), "인용 /", len({x[0] for x in 합}), "건")
if "--명단" in sys.argv:
    for x in sorted(걸림):
        print(*x)
