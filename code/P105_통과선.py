#!/usr/bin/env python3
"""P105 통과선 ㄱ·ㄴ·ㄷ 채점(시험.md 6절·10절). 해법을 만든 사람이 아닌 이가 한 번만 돌린다.
쓰기: python3 -I code/P105_통과선.py <libsta_small 폴더> 해법=<답.csv> 가1=<답.csv> 가2=… 나=<답.csv>
  답.csv 는 줄번호,점수(클수록 멈출 것 같음). 줄번호는 code/P105_꾸러미.py 가 매긴 시험 몫 번호.
  맨 앞에 --배우는몫 을 두면 배우는 몫으로 돈다(채점기가 도는지 시험할 때만).
쉬운 방법 셋은 알아서 넣는다. 값은 화면에만 찍는다(이용조건 "확인 필요" — 저장소에 싣지 않는다).
"""
import csv, os, random, sys, math
from collections import defaultdict
여기 = os.path.dirname(os.path.abspath(__file__))
g = {"__file__": os.path.join(여기, "P105_꾸러미.py"), "__name__": "빌림"}
exec(open(g["__file__"], encoding="utf-8").read().split("if len(sys.argv) == 4")[0], g)
읽기, 수, h = g["읽기"], g["수"], g["h"]

인자 = sys.argv[1:]
몫 = 1 if 인자 and 인자[0] == "--배우는몫" else 0
인자 = 인자[몫:]
a, b = 읽기(인자[0], 2022, "번호"), 읽기(인자[0], 2024, "도서관일련번호")
ks = [k for k in sorted(a, key=lambda k: h("섞기" + k)) if int(h(a[k]["_곳"])[:8], 16) % 2 == 몫]
빠짐 = {k for k in ks if k not in b}
멈춤 = 빠짐 | {k for k in ks if k in b and 수(b[k]["연간대출도서수"]) == 0 and 수(b[k]["연간평균이용자수"]) == 0}
점수 = {"쉬운:" + c: {k: -수(a[k][c]) for k in ks} for c in ("연간도서대출권수", "이용자수_연간총이용자수", "작년한해도서관예산현황_합계")}
for x in 인자[1:]:
    이름, 길 = x.split("=", 1)
    p = {r["줄번호"].strip(): float(r["점수"]) for r in csv.DictReader(open(길, encoding="utf-8-sig"))}
    if set(p) != {str(i) for i in range(1, len(ks) + 1)}: sys.exit(f"{이름}: 줄번호가 시험 몫과 다르다")
    점수[이름] = {k: p[str(i)] for i, k in enumerate(ks, 1)}
if "해법" not in 점수: sys.exit("해법=<답.csv> 가 있어야 한다")
묶 = defaultdict(list)
for k in ks: 묶[a[k]["지역"]].append(k)
짚 = {이름: {k for v in 묶.values() for k in sorted(v, key=lambda k: (-s[k], h(k)))[:math.ceil(len(v) / 10)]} for 이름, s in 점수.items()}
율 = lambda 이름, 정답: len(짚[이름] & 정답) / len(짚[이름])
for 이름 in 짚: print(이름, "멈춤 %.4f" % 율(이름, 멈춤), "빠짐만 %.4f" % 율(이름, 빠짐))
남 = [x for x in 짚 if x != "해법"]
상대 = max(남, key=lambda x: 율(x, 멈춤)); 상대2 = max(남, key=lambda x: 율(x, 빠짐))
차 = 율("해법", 멈춤) - 율(상대, 멈춤)
칸 = defaultdict(lambda: [0, 0, 0, 0])
for k in ks:
    c = 칸[a[k]["_곳"]]
    c[0] += k in 짚["해법"]; c[1] += k in 짚["해법"] & 멈춤; c[2] += k in 짚[상대]; c[3] += k in 짚[상대] & 멈춤
곳 = sorted(칸); R = random.Random(105); ds = []
for _ in range(1000):
    t = [sum(z) for z in zip(*(칸[R.choice(곳)] for _ in 곳))]
    ds.append(t[1] / t[0] - t[3] / t[2])
ds.sort()
print("상대", 상대, "| 차이 %.4f" % 차, "| 2.5%% %.4f 97.5%% %.4f" % (ds[25], ds[974]), "| 빠짐만 상대", 상대2)
ㄱ, ㄴ, ㄷ = 차 >= 0.10 - 1e-12, ds[25] > 0, 율("해법", 빠짐) > 율(상대2, 빠짐)
print("ㄱ", ㄱ, "ㄴ", ㄴ, "ㄷ", ㄷ, "→", "통과" if ㄱ and ㄴ and ㄷ else "못 넘음")
