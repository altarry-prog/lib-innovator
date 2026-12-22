#!/usr/bin/env python3
"""P069 공개 거울: 대학도서관(한국교육학술정보원 15071925)의 폐기 칸 세기.
원천 culture-files data/15071925/latest.csv.gz (공개, 제한 없음). 합계만 찍는다.
  python3 -I code/P069_대학거울_1921_연구원_P069바.py [culture-files 경로]
정의: lab/board/P069/정의_1921_연구원_P069바.md
"""
import csv, gzip, json, statistics as S, sys
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

뿌리 = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/culture-files") / "data/15071925"
머리 = "연간 장서 증가 및 폐기 책수-연간장서증가책수-"
칸 = {"책": "도서자료-책수-합계", "구입": 머리 + "구입", "기증": 머리 + "기증",
     "증가": 머리 + "합계", "종수": "연강 장서 증가 종수", "폐기": "연간 장서 폐기 책수"}
meta = json.loads((뿌리 / "meta.json").read_text(encoding="utf-8"))
with gzip.open(뿌리 / "latest.csv.gz", "rt", encoding="utf-8-sig", newline="") as f:
    원 = list(csv.DictReader(f))
print("줄", len(원), "meta 건수", meta["건수"], "이용조건", meta["이용조건"], "칸", len(원[0]))
print("빈칸 줄: 어느 칸이든", sum(any(not (v or "").strip() for v in r.values()) for r in 원),
      "/ 폐기 칸", sum(not r[칸["폐기"]].strip() for r in 원))
줄 = [{"해": int(r["조사년도 키"]), **{k: int(r[v]) for k, v in 칸.items()},
      "모두0": all(int(v) == 0 for k, v in r.items() if k != "조사년도 키")} for r in 원]
print("구입+기증=증가 아닌 줄", sum(r["구입"] + r["기증"] != r["증가"] for r in 줄))


def 몫(a, b): return f"{a}/{b}={100*a/b:.1f}%" if b else "-"


def 한줄(이름, rs):
    n = len(rs); z = [r for r in rs if r["폐기"] == 0]; d = [r for r in rs if r["책"] > 0]
    넘 = lambda f: sum(f(r) for r in d)
    a = 넘(lambda r: F(r["폐기"], r["책"]) > F(7, 100))
    b = 넘(lambda r: F(r["폐기"], r["책"] + r["폐기"]) > F(7, 100))
    c = sum(r["책"] - r["증가"] + r["폐기"] > 0 and F(r["폐기"], r["책"] - r["증가"] + r["폐기"]) > F(7, 100) for r in d)
    버 = [r for r in d if r["폐기"] > 0]
    print(이름, "| 폐기0", 몫(len(z), n), "| 책0", n - len(d), "| 7%넘음", 몫(a, len(d)),
          "| 분모+폐기", b, "| 분모 거꾸로 셈한 앞해", c, "| 버린 줄 중", 몫(a, len(버)),
          "| 합", sum(r["폐기"] for r in rs), "/", sum(r["책"] for r in rs),
          f"={100*sum(r['폐기'] for r in rs)/sum(r['책'] for r in rs):.2f}%")


한줄("모두", 줄)
for y in sorted({r["해"] for r in 줄}): 한줄(y, [r for r in 줄 if r["해"] == y])
z = [r for r in 줄 if r["폐기"] == 0]
print("폐기0 줄 중: 다른 칸 모두 0", 몫(sum(r["모두0"] for r in z), len(z)),
      "| 증가합계도 0", 몫(sum(r["증가"] == 0 for r in z), len(z)),
      "| 책>0·증가>0", 몫(sum(r["증가"] > 0 and r["책"] > 0 for r in z), len(z)))
print("증가 0 인 줄", 몫(sum(r["증가"] == 0 for r in 줄), len(줄)), "| 기증 0", 몫(sum(r["기증"] == 0 for r in 줄), len(줄)))
# 해마다 책 수로 네 묶음: (책, 줄 순서)로 늘어놓고 순위*4//n
묶 = defaultdict(list)
for y in {r["해"] for r in 줄}:
    s = sorted((r for r in 줄 if r["해"] == y and r["책"] > 0), key=lambda r: r["책"])
    for i, r in enumerate(s): 묶[i * 4 // len(s)].append(r)
for q in range(4):
    한줄(f"크기{q+1}", 묶[q])
print("해마다 4묶음 폐기0 몫", [[round(100*S.mean(r["폐기"] == 0 for r in 묶[q] if r["해"] == y)) for q in range(4)] for y in range(2008, 2021)])
print("0 아닌 폐기: 가운데 값", S.median(r["폐기"] for r in 줄 if r["폐기"]), "| 100 의 배수", 몫(sum(r["폐기"] % 100 == 0 for r in 줄 if r["폐기"]), sum(r["폐기"] > 0 for r in 줄)))
상 = sorted((r["폐기"] for r in 줄), reverse=True)
print("폐기 큰 10줄이 전체 폐기에서", 몫(sum(상[:10]), sum(상)), "| 폐기>책", sum(r["폐기"] > r["책"] for r in 줄))
본 = set(); 겹 = 0
for r in 원:
    t = tuple(r.values()); 겹 += t in 본; 본.add(t)
print("똑같은 줄 되풀이", 겹)
print("증가 0 이고 폐기 0", sum(r["증가"]==0 and r["폐기"]==0 for r in 줄), "증가0·폐기>0", sum(r["증가"]==0 and r["폐기"]>0 for r in 줄))

# 장부 맞대기(관을 잇지 않음): 앞 해 줄들의 책 수에 꼭 같은 값이 있나. 우연은 ±1~±50권 어긋나게 찾아 잰다.
해책 = defaultdict(set)
for r in 줄:
    if r["책"] > 0: 해책[r["해"]].add(r["책"])
옆 = [k for k in range(-50, 51) if k]


def 맞댐(이름, rs, f):
    rs = [r for r in rs if r["해"] > 2008 and r["책"] > 0 and f(r) > 0]
    맞 = sum(f(r) in 해책[r["해"] - 1] for r in rs)
    우 = sum((f(r) + k) in 해책[r["해"] - 1] for r in rs for k in 옆) / len(옆)
    print("장부", 이름, 몫(맞, len(rs)), f"| 우연 {우:.2f}줄 = {100*우/len(rs):.2f}%")


A = [r for r in 줄 if r["증가"] > 0]
P = [r for r in A if r["폐기"] > 0]
맞댐("폐기0: 책-증가", [r for r in A if r["폐기"] == 0], lambda r: r["책"] - r["증가"])
맞댐("폐기>0: 책-증가+폐기", P, lambda r: r["책"] - r["증가"] + r["폐기"])
맞댐("폐기>0: 책-증가(폐기 뺀 흔적 없음)", P, lambda r: r["책"] - r["증가"])
for y in range(2009, 2021):
    맞댐(f"{y} 폐기0", [r for r in A if r["폐기"] == 0 and r["해"] == y], lambda r: r["책"] - r["증가"])
