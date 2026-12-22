#!/usr/bin/env python3
"""P051+P063 — 부천 전자책: 나이 띠 다시 세기, 2019 평일 공휴일 견주기 (합계만).

  python3 -I code/P051_P063_1121.py [culture-files 경로]

정의: lab/board/P051/P063_정의_1121.md (계산 전에 적음).
사람 단위 줄이 든 자료다. 줄·아이디·도서명·하루 건수는 찍지도 저장하지도 않는다.
"""
import csv, gzip, json, random, sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

CF = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/culture-files") / "data/15111938"
휴일 = [date.fromisoformat(x) for x in (
    "2019-01-01 2019-02-04 2019-02-05 2019-02-06 2019-03-01 2019-05-06 2019-06-06 2019-08-15 "
    "2019-09-12 2019-09-13 2019-10-03 2019-10-09 2019-12-25").split()]
휴일20 = {date(2020, 4, 15), date(2020, 4, 30), date(2020, 5, 5)}
명절 = {date(2019, 2, 4), date(2019, 2, 5), date(2019, 2, 6), date(2019, 9, 12), date(2019, 9, 13)}

print("== 1. 공식 값")
meta = json.loads((CF / "meta.json").read_text(encoding="utf-8"))
해, 하루 = Counter(), defaultdict(lambda: [0] * 24)
사람, 띠, 총 = defaultdict(set), defaultdict(list), 0
with gzip.open(CF / "latest.csv.gz", "rt", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        t = datetime.fromisoformat(r["대출일시"]); d = t.date()
        총 += 1; 해[t.year] += 1
        if t.hour == 0 and t.minute < 10: continue
        하루[d][t.hour] += 1
        if d.year == 2019 and d.weekday() < 5 and d not in 휴일:
            a = int(r["대출연령"])
            k = "20살 미만" if a < 20 else "70살 이상" if a >= 70 else f"{a // 10 * 10}대"
            띠[k].append((t.hour, t.month)); 사람[k].add(r["아이디"])
print(" 총", 총, "| meta 건수", meta["건수"], "| 같음", 총 == meta["건수"], "| 해마다", dict(sorted(해.items())))
평일 = [date(2019, 1, 1) + timedelta(i) for i in range(365)]
평일 = [d for d in 평일 if d.weekday() < 5]
보통 = [d for d in 평일 if d not in 휴일]
assert all(d.weekday() < 5 for d in 휴일) and len(휴일) == 13
합 = lambda ds, a=0, b=24: sum(sum(하루[d][a:b]) for d in ds)
print(" 평일", len(평일), "보통", len(보통), "| C051-01 재현:", 합(보통), f"{100*합(보통,18,22)/합(보통):.2f} {100*합(보통,20,22)/합(보통):.2f}",
      "| 아이디", len(set().union(*사람.values())), "| 하루 가장 적은 건수가 50 이상:", min(합([d]) for d in 평일) >= 50)

print("\n== 2. 나이 띠 (20~22시 비중)")
비 = lambda S: f"{100*sum(20 <= h < 22 for h, _ in S)/len(S):.1f}"
print(" 모두", sum(map(len, 띠.values())))
for k in ["20살 미만", "20대", "30대", "40대", "50대", "60대", "70살 이상"]:
    S = 띠[k]
    if len(사람[k]) < 50: print(" ", k, len(S), "건 | 아이디 50 아래라 비중 가림"); continue
    H = [[x for x in S if x[1] <= 6], [x for x in S if x[1] > 6]]
    print(" ", k, len(S), "건 |", 비(S), "| 1~6월", 비(H[0]), "| 7~12월", 비(H[1]))
S = sum((띠[f"{d}대"] for d in range(20, 70, 10)), []); print("  20~60대", len(S), 비(S))


def 같은달(d, 빼): return [x for x in 보통 if x.month == d.month and x.weekday() == d.weekday() and x not in 빼]
def 세주(d, 빼): return [x for x in 보통 if x.weekday() == d.weekday() and abs((x - d).days) <= 21 and x not in 빼]


def 잣대(ds, 견줄=같은달, a=18, b=22):
    """(건수 비, 밤 몫 차이 %p, 밤 몫, 기대 몫). 견줄 날이 없으면 None."""
    빼 = set(ds); E = N = 0
    for d in ds:
        C = 견줄(d, 빼)
        if not C: return None
        E += 합(C) / len(C); N += 합(C, a, b) / len(C)
    O, M = 합(ds), 합(ds, a, b)
    return O / E, 100 * (M / O - N / E), 100 * M / O, 100 * N / E


def 묶음뽑기(g):
    """3일 이음 1 + 2일 이음 1 + 하루 8, 서로 겹치지 않게."""
    s = set(보통); 쓴 = []
    for n in (3, 2):
        후보 = [[d + timedelta(i) for i in range(n)] for d in 보통]
        후보 = [c for c in 후보 if all(x in s and x not in 쓴 for x in c)]
        쓴 += g.choice(후보)
    return 쓴 + g.sample([d for d in 보통 if d not in 쓴], 8)


def 가짜(뽑기, n=1000, **k):
    g = random.Random(63); v = [잣대(뽑기(g), **k) for _ in range(n)]
    return [x for x in v if x], sum(x is None for x in v)


def 보고(이름, ds, 뽑기=None, **k):
    뽑기 = 뽑기 or (lambda g: g.sample(보통, len(ds)))
    V, 버림 = 가짜(뽑기, **k); print(f" [{이름}] 가짜 {len(V)}판(버림 {버림})")
    참 = 잣대(ds, **k)
    for i, 말 in enumerate(("건수 비", "밤 몫 차이")):
        w = sorted(x[i] for x in V); m = len(w)
        print(f"   {말}: 가짜 폭 {w[24]:.3f}~{w[-25]:.3f} 가운데 {(w[(m-1)//2]+w[m//2])/2:.3f} | 진짜 {참[i]:.3f} | 진짜 이하인 가짜 {sum(x <= 참[i] for x in w)}")
    print(f"   진짜 밤 몫 {참[2]:.2f}% 기대 {참[3]:.2f}%")


print("\n== 3. 공휴일 13일 (가짜 먼저)")
보고("본: 같은 달 같은 요일, 18~22시", 휴일)
보고("보조: 붙은 모양 맞춘 가짜", 휴일, 묶음뽑기)
보고("민감도1: 앞뒤 21일", 휴일, 견줄=세주)
보고("민감도2: 설·추석 뺀 8일", [d for d in 휴일 if d not in 명절])
보고("민감도3: 05-06 뺀 12일", [d for d in 휴일 if d != date(2019, 5, 6)])
보고("민감도4: 20~22시", 휴일, a=20, b=22)
날비 = sorted(합([d]) / (합(같은달(d, set(휴일))) / len(같은달(d, set(휴일)))) for d in 휴일)
print(" 날마다 건수 비: 가장 작음 %.2f 가운데 %.2f 가장 큼 %.2f | 1 넘는 날 %d" % (날비[0], 날비[6], 날비[-1], sum(x > 1 for x in 날비)))
주말E = 주말N = 0
for d in 휴일:
    C = [x for x in (date(2019, 1, 1) + timedelta(i) for i in range(365)) if x.month == d.month and x.weekday() >= 5]
    주말E += 합(C) / len(C); 주말N += 합(C, 18, 22) / len(C)
print(f" 견줌5: 공휴일 ÷ 같은 달 토·일 하루 평균 {합(휴일)/주말E:.3f} | 밤 몫 공휴일 {100*합(휴일,18,22)/합(휴일):.2f} 토·일 {100*주말N/주말E:.2f}")
시간대 = ((0, 6), (6, 9), (9, 18), (18, 22), (22, 24))
기대 = [sum(합(같은달(d, set(휴일)), *z) / len(같은달(d, set(휴일))) for d in 휴일) for z in 시간대]
print(" 시간대 몫(공휴일/기대):", [(z, round(100*합(휴일, *z)/합(휴일), 1), round(100*e/sum(기대), 1)) for z, e in zip(시간대, 기대)])

print("\n 계산 뒤에 더한 것(먼저 정한 잣대 아님): 위 시간대 다섯에 같은 가짜 시험")
for a, b in 시간대: 보고(f"나중 {a}~{b}시", 휴일, a=a, b=b)

print("\n== 4. 3~5월 (서술만)")
for y in (2019, 2020):
    D = [date(y, 3, 1) + timedelta(i) for i in range(92)]
    D = [d for d in D if d.weekday() < 5 and d not in 휴일 and d not in 휴일20]
    print(" ", y, len(D), "일 | 합", 합(D), f"| 하루 평균 {합(D)/len(D):.1f} | 9~18시 {100*합(D,9,18)/합(D):.1f} | 18~22시 {100*합(D,18,22)/합(D):.1f} | 20~22시 {100*합(D,20,22)/합(D):.1f}")
