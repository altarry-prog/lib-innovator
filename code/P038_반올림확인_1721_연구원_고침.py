#!/usr/bin/env python3
"""P038 (12-22 17시 연구원_고침) C038-12·13·14 의 계수·표준오차를 반올림 전 값으로. 앞 스크립트(statsmodels)를 쓰지 않고
칸 평균을 뺀 뒤 식으로 셈: b=Σ t·y/Σ t², HC1 = n/(n−k)·Σ t²e²/(Σt²)², k=칸 수+1. 원천 공개.
쓰는 법: python3 -I code/P038_반올림확인_1721_연구원_고침.py <gov-lib-data>"""
import sys, csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
G = sys.argv[1] + '/data/schoollib'; Y = (2024, 2025, 2026)
def load(y, l, k):
    R = list(csv.DictReader(open(f'{G}/{y}/{l}_{k}.csv', encoding='utf-8-sig'))); n = defaultdict(int)
    for r in R: n[r['SCHUL_CODE']] += 1
    o = {r['SCHUL_CODE']: r for r in R if n[r['SCHUL_CODE']] == 1 or r['시군구코드_조회'] != '41590'}; return o
def num(s):
    try: return float(s)
    except (ValueError, TypeError): return None
S = []; n0 = n1 = 0
for l in ('초등', '중학교', '고등학교'):
    O = {y: load(y, l, '운영현황') for y in Y}; U = {y: load(y, l, '이용현황') for y in Y}
    for c in set.intersection(*[set(O[y]) & set(U[y]) for y in Y]):
        ln = [num(U[y][c]['LBRRY_LN_DTA_FGR']) for y in Y]; st = [num(U[y][c]['LYR_ALL_STDNT_FGR']) for y in Y]
        if None in ln + st: continue
        n0 += 1; e = O[2026][c]['ATPT_OFCDC_ORG_NM']
        if any(z in e for z in ('광주', '전남', '세종')): continue
        n1 += 1
        if min(st) < 30 or min(ln) <= 0 or not 0.7 <= st[2] / st[0] <= 1 / 0.7: continue
        D = tuple(int((num(O[y][c]['LBRRY_CRQFC_RET_STAFF_FGR']) or 0) >= 1) for y in Y); L = np.log(np.array(ln) / np.array(st))
        S.append((l, e, D, L[2] - L[1], L[1] - L[0]))
print('표본', n0, n1, len(S))
r3 = lambda v: f"{Decimal(repr(float(v))).quantize(Decimal('0.001'), ROUND_HALF_UP):+}"
def est(sub, treat, lab):
    cell = np.unique([a[0] + a[1] for a in sub], return_inverse=True)[1]; k = cell.max() + 1; n = len(sub); t0 = np.array([treat(a[2]) for a in sub], float)
    dm = lambda v: v - (np.bincount(cell, v) / np.bincount(cell))[cell]
    for nme, j in (('post', 3), ('pre', 4)):
        t, y = dm(t0), dm(np.array([a[j] for a in sub])); s = (t * t).sum(); b = (t * y).sum() / s; e = y - b * t
        se = (n / (n - k - 1) * (t * t * e * e).sum()) ** .5 / s; lo, hi = b - 1.96 * se, b + 1.96 * se
        print(f'{lab} {int(t0.sum())}/{int(n-t0.sum())} {nme} b {b:+.8f} se {se:.8f} [{lo:+.8f}, {hi:+.8f}] → {r3(b)} [{r3(lo)}, {r3(hi)}]  (넷째 자리에서 한 번 더 반올림하면 [{r3(round(lo,4))}, {r3(round(hi,4))}])')
g = lambda f: [a for a in S if f(a[2])]
A = g(lambda d: d[0] == 0); est(A, lambda d: d[1] == 1, 'C038-12 전체')
for l in ('초등', '중학교', '고등학교'): est([a for a in A if a[0] == l], lambda d: d[1] == 1, 'C038-12 ' + l)
est(g(lambda d: d[:2] == (0, 0)), lambda d: d[2] == 1, 'C038-13')
est(g(lambda d: d[0] == 1), lambda d: d[1] == 0, 'C038-14 앞'); est(g(lambda d: d[:2] == (1, 1)), lambda d: d[2] == 0, 'C038-14 뒤')
