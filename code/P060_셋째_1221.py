#!/usr/bin/env python3
"""P060 셋째 바퀴 — C060-06 고침, 종합자료실 시간표로 한 번 더, 요일을 따로 보기. 정의: lab/board/P060/셋째바퀴_정의_1221.md
쓰는 법: python3 code/P060_셋째_1221.py <HangJeongDong_ver20261001.geojson>   (numpy·shapely·pyproj). 새 배정의 관 이름은 찍지 않는다."""
import collections, csv, gzip, itertools, json, os, sys
import numpy as np
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from P041_중복정리_D import dedup_D
CS = os.environ.get('CULTURE_STANDARD', '/home/claude/culture-standard'); GL = os.environ.get('GOV_LIB_DATA', '/home/claude/gov-lib-data')
WD = '월화수목금'; n = 16
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
hm = lambda s: int(s.split(':')[0]) * 60 + int(s.split(':')[1])
rd = lambda p: list(csv.DictReader(gzip.open(f'{CS}/data/{p}/latest.csv.gz', 'rt', encoding='utf-8-sig')))
pt = lambda r: Point(tr(float(r['LONGITUDE']), float(r['LATITUDE'])))
ALL = dedup_D([r for r in rd('lbrry') if r['LBRRY_SE'] == '공공도서관']); print('규칙 D 뒤', f'{len(ALL):,}')
L = [r for r in ALL if r['RDNMADR'].startswith('경기도 부천시')]; assert len(L) == n
NM = [r['LBRRY_NM'].replace('도서관', '').strip() for r in L]; P = [pt(r) for r in L]
sg = {r['행정구역코드']: int(r['인구']) for r in csv.DictReader(open(f'{GL}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {str(x['properties']['adm_cd']): transform(tr, shape(x['geometry'])) for x in json.load(open(sys.argv[1], encoding='utf-8'))['features'] if str(x['properties']['adm_cd']) in sg}
ks = sorted(geo); pop = np.array([sg[k] for k in ks]); assert len(ks) == 37 and pop.sum() == 785571
D = np.array([[geo[k].distance(p) for p in P] for k in ks])
S = [r for r in rd('school-location') if r['SCHOOL_SE'] == '초등학교' and r['OPER_STTUS'] == '운영' and (r['RDNMADR'] or r['LNMADR']).startswith('경기도 부천시')]; assert len(S) == 64
DS = np.array([[pt(s).distance(p) for p in P] for s in S])
cur = np.array([next((j for j, d in enumerate(WD) if d in r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+')), -1) for r in L])
room = {r['도서관'].replace('도서관', ''): [r[d] for d in WD] for r in csv.DictReader(open(f'{HERE}/../lab/board/P032/P032_관별_시간표.csv', encoding='utf-8-sig')) if r['운영시간판'] == '자료실(누리집)'}
HR = {'표준': [(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])) for r in L],
      '종합': [tuple(map(hm, next(x for x in room[m] if x != '휴관').split('-'))) for m in NM]}
yk = NM.index('역곡'); print('역곡 종합자료실', HR['종합'][yk]); HR['종합_역곡21'] = [(o, 1260) if i == yk else (o, c) for i, (o, c) in enumerate(HR['종합'])]
B = np.arange(1 << n); BIT = 1 << np.arange(n); mask = lambda v: int((np.asarray(v) * BIT).sum())
TB = {}
def gap(r, M=D, w=pop, tag='동'):
    if (tag, r) not in TB:
        t = np.zeros(1 << n, np.int64)
        for row, x in zip(M <= r, w): t += x * ((B & mask(row)) == 0)
        TB[tag, r] = t
    return TB[tag, r]
opn = lambda h, t: mask([o <= t < c for o, c in HR[h]])
pan = lambda h, rs, ts=(1080, 1200, 1260): [(gap(r), opn(h, t), f'{h} {r}m {t//60}:{t%60:02d}') for r in rs for t in ts]
SCH = [(gap(800, DS, np.ones(64, np.int64), '학교'), mask([o <= 900 and c >= 1020 for o, c in HR['표준']]), '하굣길')]
def V(A, ps):   # 배정(k x 16 요일) → k x 판 x 5
    A = np.atleast_2d(A); C = np.stack([((A == d) * BIT).sum(1) for d in range(5)], 1)
    return np.stack([T[o & ~C] for T, o, _ in ps], 1)
wk = np.flatnonzero(cur >= 0); assert len(wk) == 15
def moves(k):
    out = []
    for g in itertools.combinations(wk, k):
        for to in itertools.product(*[[d for d in range(5) if d != cur[i]] for i in g]):
            a = cur.copy(); a[list(g)] = to; out.append(a)
    return np.array(out)
A = np.concatenate([moves(1), moves(2)]); assert len(A) == 1740
def ex(ch):
    a = cur.copy()
    for m, d in ch.items(): a[NM.index(m)] = WD.index(d)
    return a
E1, E2 = ex({'역곡': '금', '상동': '월'}), ex({'오정': '월', '상동': '월'})
def stat(X, ps):
    W = np.concatenate([V(x, ps).max(2) for x in np.array_split(X, max(1, len(X) // 100000))]); W0 = V(cur, ps).max(2)[0]; R = (1 - W / W0).round(12)
    return W, W0, R, R.min(1), R.mean(1).round(12)
desc = lambda a: ' + '.join(sorted(f'{WD[cur[i]]}→{WD[a[i]]}' for i in wk if a[i] != cur[i]))
P9 = pan('종합', (1000, 1500, 2000)); P18 = pan('표준', (1000, 1500, 2000)) + P9

# ---- 재현
W, W0, R, mn, av = stat(A, P18); ok = (W <= W0).all(1) & (W < W0).any(1); al = (W < W0).all(1)
b6 = np.flatnonzero(mn == mn.max()); best = A[b6[0]]; js, jj = 4, 13; assert P18[js][2] == '표준 1500m 20:00' and P18[jj][2] == '종합 1500m 20:00'
rk = [1 + int((mn > stat(e[None], P18)[3][0]).sum()) for e in (E1, E2)]
hrs = lambda a, h: V(a, pan(h, (1500,), range(1080, 1320, 30)))[0].sum(0) * 0.5
rep = (int(W0[js]), int(W0[jj]), int(V(E2, P18)[0, jj].max()), int(W[b6[0], js]), int(W[b6[0], jj]), int(ok.sum()), int(al.sum()), *rk, float(hrs(cur, '종합').max()), float(hrs(E2, '종합').max()))
print('재현', rep, '최선 동률', len(b6)); assert rep == (178230, 372567, 205434, 94208, 178230, 1129, 49, 1468, 1651, 1384992.0, 939913.0) and len(b6) == 6
two = {tuple(np.flatnonzero(A[i] != cur)) for i in b6}; assert len(two) == 1; print('6가지', [desc(A[i]) for i in b6])

# ---- 2절 종합자료실
print('\n[ㄱ] 사람·시간 1,500m 종합'); allp = pan('종합', (1500,), range(1080, 1320, 30))
for lab, a in (('지금', cur), ('종합 예', E2), ('최선', best)): h = hrs(a, '종합'); print(' ', lab, h.tolist(), '최대', h.max(), f'{100*(h.max()/1384992-1):+.1f}% · 다섯 날 합', h.sum())
print('  6가지의 요일 값 묶음이 모두 같나', len({tuple(sorted(hrs(A[i], '종합'))) for i in b6}) == 1)
for lab, h_ in (('표준', '표준'),): print('  참고 표준', [hrs(a, h_).tolist() for a in (cur, best)])
_, _, R9, m9, a9 = stat(A, P9); o = np.lexsort((-a9, -m9)); i0 = b6[0]
print('[ㄴ] 종합 9판 기준: 최선 배정 최솟값 %.1f%% 평균 %.1f%% 최대 %.1f%% 순위 %d · 1위 최솟값 %.1f%% (동률 %d) 평균 %.1f%% %s · 1위가 18판에서 나빠지는 판 %d · 같은 두 관 %s · 종합 예 순위 %d' % (100*m9[i0], 100*a9[i0], 100*R9[i0].max(), 1 + (m9 > m9[i0]).sum(), 100*m9.max(), (m9 == m9.max()).sum(), 100*a9[o[0]], desc(A[o[0]]), (W[o[0]] > W0).sum(), tuple(np.flatnonzero(A[o[0]] != cur)) in two, 1 + (m9 > stat(E2[None], P9)[3][0]).sum()))
print('     9판 값', [(p[2], int(x), int(y), int(z)) for p, x, y, z in zip(P9, W0[9:], V(E2, P9)[0].max(1), W[i0, 9:])], '(지금, 종합 예, 최선)')
def cmp(name, ps):
    w0, e, b = (V(a, ps)[0].max(1) for a in (cur, E2, best)); print(name, '나빠짐/같음/나아짐', (b > w0).sum(), (b == w0).sum(), (b < w0).sum(), '· 종합 예 나빠짐', (e > w0).sum(), '· 최선<종합 예', (b < e).sum()); print('    ', [(p[2], int(x), int(y), int(z)) for p, x, y, z in zip(ps, w0, e, b)]); return b, w0
cmp('[ㄷ] 안 쓴 거리', pan('종합', (1250, 1750, 2500)))
q = pan('종합_역곡21', (1000, 1500, 2000)); b, w0 = cmp('[ㄹ] 역곡 21시', q); r = 1 - b / w0; print('     줄어든 비율 %.1f~%.1f%%' % (100*r.min(), 100*r.max()), '· 20시 1500m 요일별', V(cur, q)[0, 4].tolist(), V(best, q)[0, 4].tolist())
for h in ('종합', '표준'): j = jj if h == '종합' else js; x, y = V(cur, P18)[0, j], V(best, P18)[0, j]; print('[ㅁ]', h, desc(best), x.tolist(), x.sum(), '→', y.tolist(), y.sum(), '· 6가지 합', {int(V(A[i], P18)[0, j].sum()) for i in b6})
print('     다섯 날 합이 늘어난 종합 9판', int((V(best, P9)[0].sum(1) > V(cur, P9)[0].sum(1)).sum()))
x, y = V(cur, P9)[0], V(best, P9)[0]; print('     종합 9판에서 나빠지는 (판,요일)', int((y > x).sum()), '나아지는', int((y < x).sum()))

# ---- 3절 C060-06
mf = np.isin(A[:, wk], (0, 4)).all(1); z = np.flatnonzero(mf & ok); print('\n[C060-06] 월↔금', mf.sum(), '중', len(z), [(desc(A[i]), 100*R[i].min(), 100*R[i].max(), int(W[i, js]), int(W[i, jj]), tuple(np.flatnonzero(A[i] != cur)) in two) for i in z])
bits = (np.arange(1 << 15)[:, None] >> np.arange(15)) & 1; Z = np.tile(cur, (1 << 15, 1)); Z[:, wk] = bits * 4
Wz, _, Rz, mz, az = stat(Z, P18); okz = (Wz <= W0).all(1) & (Wz < W0).any(1); nc = (Z != cur).sum(1); t = np.flatnonzero(mz == mz.max()); s = bits.sum(1) == 5
print('  2^15:', len(Z), int(okz.sum()), f'{100*okz.mean():.2f}%', '최솟값 최대 %.2f%%' % (100*mz.max()), '동률', len(t), '관 수별(가짓수, 평균의 최대)', {int(k): (int((nc[t] == k).sum()), round(100*float(az[t][nc[t] == k].max()), 1)) for k in np.unique(nc[t])}, '모두 나빠지지 않나', bool(okz[t].all()), '· 평균까지 최선의 관 수', sorted(nc[t][az[t] == az[t].max()].tolist()))
for i in t[nc[t] == 3]: print('  3관짜리', desc(Z[i]), '%.1f~%.1f%% 평균 %.1f%%' % (100*Rz[i].min(), 100*Rz[i].max(), 100*az[i]))
print('  2관 이하의 최솟값 최대 %.2f%%' % (100*mz[(nc <= 2) & (nc > 0)].max()), '· 월10금5', int(s.sum()), int((okz & s).sum()))
for k in (3, 4): X = moves(k); print(' ', k, '관', f'{len(X):,}', '%.1f%%' % (100*stat(X, P18)[3].max()))

# ---- 4절 요일을 따로
P19 = P18 + SCH; v, v0 = V(A, P19), V(cur, P19)[0]; nw = (v[:, :18] <= v0[:18]).all((1, 2)); wd = (W < W0).any(1); sb = (v[:, 18] > v0[18]).any(1)
print('\n[요일 따로] 밤 18판', int(nw.sum()), '· 한 칸이라도 나아짐', int((nw & (v[:, :18] < v0[:18]).any((1, 2))).sum()), '· W 도 줄어듦', int((nw & wd).sum()), '· 그중 하굣길에서 어느 요일이 나빠짐', int((nw & sb).sum()), '· 19판', int((v <= v0).all((1, 2)).sum()))
g = np.flatnonzero(nw); print('  147가지의 20시·1,500m W 최솟값 표준/종합', int(W[g, js].min()), int(W[g, jj].min()), '(지금', int(W0[js]), int(W0[jj]), ') · 18판 모두 W 줄어듦', int(al[g].sum()), '· 나아지는 판', collections.Counter(P18[j][2] for i in g for j in np.flatnonzero(W[i] < W0)), '· 가장 많이 준 비율 %.1f%%' % (100*R[g].max()))
k = [sum(1 for i in np.flatnonzero(a != cur) if all(HR[h][i][1] <= 1080 for h in ('표준', '종합'))) for a in A[g]]; print('  바꾼 관 가운데 두 시간표 모두 18시까지 닫는 관 수', collections.Counter(zip((A[g] != cur).sum(1).tolist(), k)))

# ---- 계산 뒤에 더한 것(정의에 없던 곁값): 종합자료실 시간표에서 두 관이 각각 얼마나 일하나
print('\n[뒤에 더함]')
for c, nm in ((0, '월 휴관 1관만'), (4, '금 휴관 1관만')):
    a = np.where(cur == c, best, cur); w = V(a, P18)[0].max(1); print(' ', nm, '옮기면: 종합 9판이 최선 배정과 같은 판', int((w[9:] == W[b6[0], 9:]).sum()), '· 지금과 같은 판', int((w[9:] == W0[9:]).sum()), '· 표준 9판 가운데 지금보다 준 판', int((w[:9] < W0[:9]).sum()), '늘어난 판', int((w[:9] > W0[:9]).sum()), '· 20시 1,500m 표준/종합', int(w[js]), int(w[jj]), '· 18시 넘어 여나(표준, 종합)', [HR[h][next(i for i in np.flatnonzero(a != cur))][1] > 1080 for h in ('표준', '종합')])
u = V(A[g], P18); print('  147가지 가운데 밤 18판 값이 하나도 안 바뀌는 것', int((u == V(cur, P18)).all((1, 2)).sum()), '· 표준 20시·1,500m 요일별 값이 하나라도 준 것', int((u[:, js] < V(cur, P18)[0, js]).any(1).sum()))
