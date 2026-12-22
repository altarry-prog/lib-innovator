#!/usr/bin/env python3
"""P060 다섯째 바퀴 — 공립 작은도서관 19곳을 한 곳씩 빼 보는 판. 정의: lab/board/P060/정의_1421.md (계산 전에 적음)
쓰는 법: python3 code/P060_한곳씩빼기_1421.py <HangJeongDong_ver20261001.geojson>   (numpy·shapely·pyproj)
자료 읽기와 셈은 code/P060_작은도서관판_1321.py 를 그대로 불러 쓴다(그 재현 검사도 함께 돈다). 작은도서관 이름은 찍지 않는다."""
import collections, contextlib, io, os, runpy, sys, warnings
import numpy as np
warnings.filterwarnings('ignore')
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'P060_작은도서관판_1321.py'))
V, ph, SETS, DM, cur, SL, WD, D, pop, M, HR, n = (g[k] for k in ('V', 'ph', 'SETS', 'DM', 'cur', 'SL', 'WD', 'D', 'pop', 'M', 'HR', 'n'))
for i in range(19): SETS[i] = (np.arange(19) != i, DM)
w8 = lambda a, S, h: int(V(a, S, h, 1500, (1200,))[0, 0].max())
pt = lambda a, S, h: float(ph(a, S, h)[0].max())

def direct(a, use, h, ts):   # 비트 표를 거치지 않고 거리 행렬로 다시 잰 요일별 값
    z = np.zeros((len(ts), 5), np.int64)
    for i, t in enumerate(ts):
        for d in range(5):
            p = [j for j in range(n) if HR[h][j][0] <= t < HR[h][j][1] and a[j] != d]
            m = [j for j in range(19) if use[j] and WD[d] not in M[j]['off'] and M[j]['o'] <= t < M[j]['c']]
            z[i, d] = pop[(np.hstack([D[:, p], DM[:, m]]) > 1500).all(1)].sum()
    return z
KNOWN = {('표준', '20시'): (94208, 91055, 178230, 111226), ('종합', '20시'): (129337, 94208, 372567, 205434),
         ('표준', '저녁'): (311140, 244219, 686170, 469398), ('종합', '저녁'): (591494, 483271, 1384992, 939913)}
bad = 0
for h, e in (('표준', g['E1']), ('종합', g['E2'])):
    for lab, f in (('20시', w8), ('저녁', pt)):
        got = tuple(f(x, S, h) for S in ('+작은19', '공공만') for x in (cur, e)); assert got == KNOWN[h, lab], got
        gain = lambda a, b: 100 * (1 - b / a); full, pub = gain(*got[:2]), gain(*got[2:]); mid = (full + pub) / 2
        R = [(f(cur, i, h), f(e, i, h)) for i in range(19)]; G = [gain(*r) for r in R]
        for i in range(19):
            for x, v in zip((cur, e), R[i]):
                q = direct(x, SETS[i][0], h, (1200,) if lab == '20시' else SL)
                bad += (q[0].max() if lab == '20시' else (q.sum(0) * .5).max()) != v
        print(f'\n[{h} 시간표 · {lab}] 19곳 {full:.1f}% · 공공만 {pub:.1f}% · 가운데 {mid:.1f}%')
        print('  판 19개 이득 분포', dict(sorted(collections.Counter(round(x, 1) for x in G).items())), '· 최소', round(min(G), 1), '최대', round(max(G), 1))
        print('  (지금→예시) 값의 종류', dict(collections.Counter(R)))
        print('  되살아난 판', sum(x > mid for x in G), '· 19곳 판과 값이 똑같은 판', sum(r == got[:2] for r in R), '· 이득이 커진/작아진 판', sum(x > full for x in G), sum(x < full for x in G), '· 밤 8시에 여는 곳을 뺀 판', [round(G[i], 1) for i in range(19) if g['N20'][i]])
print('\n다른 길로 잰 값과 다른 것', int(bad)); assert bad == 0

print('\n[C060-12 고쳐 내기] 최선 배정, 요일을 하나하나 볼 때 (밤 18판 x 5요일 = 90칸)')
for S in ('공공만', '+작은19'):
    out = set()
    for b in g['BS']:
        up = eq = dn = 0; pan = collections.Counter()
        for h, r, t in g['P18']:
            c, x = V(cur, S, h, r, (t,))[0, 0], V(b, S, h, r, (t,))[0, 0]; up += int((x > c).sum()); eq += int((x == c).sum()); dn += int((x < c).sum()); pan[h] += bool((x > c).any())
        out.add((up, eq, dn, tuple(pan.items())))
    print(' ', S, '(는 칸, 같은 칸, 준 칸, 하루라도 는 판 수)', sorted(out))
