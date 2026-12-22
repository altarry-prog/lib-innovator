#!/usr/bin/env python3
"""P063 가짜 공휴일 시험 — 난수 없이 모든 경우. 정의: lab/board/P051/P063_정의_1221.md
  python3 code/P063_모든경우_1221.py [culture-files 경로]
사람 단위 줄이 든 자료다. 합계만 찍고 하루 건수·아이디·도서명은 찍지 않는다."""
import csv, gzip, math, random, sys
from collections import defaultdict
from datetime import date, datetime, timedelta
import numpy as np
CF = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/culture-files'
H = [date.fromisoformat('2019-' + x) for x in '01-01 02-04 02-05 02-06 03-01 05-06 06-06 08-15 09-12 09-13 10-03 10-09 12-25'.split()]
D = defaultdict(lambda: [0] * 24); 총 = 0
with gzip.open(CF + '/data/15111938/latest.csv.gz', 'rt', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        t = datetime.fromisoformat(r['대출일시']); 총 += 1
        if not (t.hour == 0 and t.minute < 10): D[t.date()][t.hour] += 1
날 = [date(2019, 1, 1) + timedelta(i) for i in range(365)]
보통 = [d for d in 날 if d.weekday() < 5 and d not in H]
S = lambda d, a=0, b=24: sum(D[d][a:b])
print('총', 총, '| C051-01 재현', sum(map(S, 보통)), len(보통))
칸 = [[d for d in 보통 if (d.month, d.weekday()) == (h.month, h.weekday())] for h in H]
assert len({(h.month, h.weekday()) for h in H}) == 13
크기 = [len(c) for c in 칸]; N = math.prod(크기); print('칸 크기', 크기, '경우 수', N)


def 합모음(v):
    """칸마다 하나씩 고른 값의 합, 모든 경우(칸 차례는 늘 같다)."""
    s = np.zeros(1)
    for x in v: s = (s[:, None] + np.array(x, float)[None, :]).ravel()
    return s


def 양(a, b):
    x = [[S(d, a, b) for d in c] for c in 칸]
    return 합모음(x), 합모음([[(sum(c) - y) / (len(c) - 1) for y in c] for c in x]), sum(S(h, a, b) for h in H), sum(sum(c) / len(c) for c in x)


def 보고(이름, v, 참, 자리):
    k = math.ceil(0.025 * N); 이하 = int((v <= 참).sum()); w = np.partition(v, [k - 1, N - k])
    print(f'[{이름}] 진짜 {참:.{자리}f} | 폭 {w[k-1]:.{자리}f}~{w[N-k]:.{자리}f} | 가장 작음 {v.min():.{자리}f} 큼 {v.max():.{자리}f} | 진짜 이하 {이하} ({100*이하/N:.4f}%) | 0에서 진짜만큼 이상 {int((abs(v-(1 if 자리==3 else 0)) >= abs(참-(1 if 자리==3 else 0))).sum())/N:.4%}')


O, E, o, e = 양(0, 24); print('공휴일', o, '기대 %.1f' % e)
보고('건수 비', O / E, o / e, 3)
for a, b in ((18, 22), (6, 9)):
    M, F, m, f_ = 양(a, b); print(f'{a}~{b}시 몫 공휴일 {100*m/o:.2f} 기대 {100*f_/e:.2f}')
    보고(f'{a}~{b}시 몫 차이 %p', 100 * (M / O - F / E), 100 * (m / o - f_ / e), 2)

# 옛 판(C051-05·06)을 씨앗 63 그대로: 이름만 남기는 재현
g = random.Random(63); R = []
def 잣대(ds):
    빼 = set(ds); z = np.zeros(3)
    for d in ds:
        C = [x for x in 보통 if (x.month, x.weekday()) == (d.month, d.weekday()) and x not in 빼]
        if not C: return None
        z += np.mean([[S(x), S(x, 18, 22), S(x, 6, 9)] for x in C], axis=0)
    y = np.sum([[S(x), S(x, 18, 22), S(x, 6, 9)] for x in ds], axis=0)
    return y[0] / z[0], 100 * (y[1] / y[0] - z[1] / z[0]), 100 * (y[2] / y[0] - z[2] / z[0])
R = [x for x in (잣대(g.sample(보통, 13)) for _ in range(1000)) if x]
print('옛 판 씨앗 63:', len(R), [tuple(round(sorted(x[i] for x in R)[j], 3) for j in (24, -25)) for i in range(3)])
