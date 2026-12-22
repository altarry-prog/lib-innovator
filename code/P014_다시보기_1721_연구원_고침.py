#!/usr/bin/env python3
"""P014 (12-22 17시 연구원_고침) gpt 1700 글이 짚은 C014-20·C014-17 을 원천에서 다시 셈. 앞 스크립트를 불러 쓰지 않고 따로 짬. 원천은 모두 공개.
(가) C014-20: 열람실판·자료실판 최적점마다 월/화~목/금 하한의 분포.
(나) C014-17: 격자 원점(부천 경계 외접 사각형 왼쪽 아래 / EPSG:5179 (0,0)) × 1곳째 처리(격자끼리 하나로 고정 / 격자마다 따로)
             × 1곳째를 뺄 때 원의 매끈함(quad_segs 256 / 64) 에 따라 값이 어디까지 달라지나. 소수 둘째 자리까지 찍는다.
(다) C032-04 와 C054-04 견주기: 요일별 휴관 관 수를 그대로 두는지에 따라 같은 최솟값에 드는 관 수. 토·일 휴관 관은 건드리지 않음.
쓰는 법: python3 -I code/P014_다시보기_1721_연구원_고침.py <gov-lib-data> <lbrry latest.csv.gz> <geojson> [다]   ('다' 를 붙이면 (가)·(다)만, 없으면 (나)까지 8분쯤)
좌표는 찍지 않는다."""
import sys, csv, json, gzip
from collections import Counter
import numpy as np, shapely
from shapely.geometry import shape
from pyproj import Transformer
G, LB, ADM = sys.argv[1:4]
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True)
sg = {r['행정구역코드']: r for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
P = {}
for f in json.load(open(ADM))['features']:
    k = str(f['properties'].get('adm_cd'))
    if k in sg: P[k] = shapely.transform(shape(f['geometry']), lambda a: np.column_stack(tr.transform(a[:, 0], a[:, 1])))
ks = sorted(P); assert len(ks) == len(sg) == 37
poly = np.array([P[k] for k in ks], dtype=object); pop = np.array([int(sg[k]['인구']) for k in ks]); nm = np.array([sg[k]['행정구역명'] for k in ks])
dens = pop / shapely.area(poly); print('인구', pop.sum())
lib = [r for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')) if r['LBRRY_SE'] == '공공도서관' and r['RDNMADR'].startswith('경기도 부천시')]
assert len(lib) == 16
xy = np.array([tr.transform(float(r['LONGITUDE']), float(r['LATITUDE'])) for r in lib]); lp = shapely.points(xy)
mi = lambda s: int(s.split(':')[0]) * 60 + int(s.split(':')[1])
std = [mi(r['WEEKDAY_OPER_OPEN_HHMM']) <= 1200 < mi(r['WEEKDAY_OPER_COLSE_HHMM']) for r in lib]
LATE = {'상동', '원미', '한울빛', '송내', '오정', '별빛마루', '수주', '꿈여울'}      # 누리집 종합자료실 20시에 여는 8관(C032-01)
ref = [r['LBRRY_NM'].replace('도서관', '') in LATE for r in lib]; assert sum(ref) == 8
off = [{t for t in r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+') if t in set('월화수목금토일')} for r in lib]
DL = shapely.distance(poly[:, None], lp[None, :])
city = shapely.union_all(poly); x0, y0, x1, y1 = city.bounds
def lattice(ox, oy, s):
    X, Y = np.meshgrid(np.arange(ox, x1 + 200, s), np.arange(oy, y1 + 200, s)); return np.column_stack([X.ravel(), Y.ravel()])
c = lattice(np.floor(x0 / 50) * 50, np.floor(y0 / 50) * 50, 50.)
hit = np.array([shapely.contains_xy(p, c[:, 0], c[:, 1]) for p in poly]); c = c[hit.any(0)]; own = nm[hit[:, hit.any(0)].argmax(0)]
print('(가) 50m 점', len(c)); DC = shapely.distance(poly[:, None], shapely.points(c)[None, :])
for lab, op in (('열람실판', std), ('자료실판', ref)):
    v = {}
    for d in '월화수목금':
        idx = [i for i in range(16) if op[i] and d not in off[i]]
        far = DL[:, idx].min(1) > 1500; v[d] = ((far[:, None] & (DC > 1500)) * pop[:, None]).sum(0)
        print(f' {lab} {d}: 여는 {len(idx)}관, 새 점 없음 {pop[far].sum():,}')
    W = np.max([v[d] for d in v], axis=0); b = W == W.min()
    print(f' {lab} 최소 {W.min():,} 점 {b.sum()}', dict(Counter(own[b])))
    for d in v: print('   ', d, sorted(Counter(v[d][b].tolist()).items()))
    print('    금 분포 × 동', sorted(Counter(zip(own[b], v['금'][b].tolist())).items()))

print('(다)'); from itertools import combinations
wkd = [i for i in range(16) if off[i] & set('월화수목금')]; now = frozenset(i for i in wkd if '금' in off[i]); mon = [i for i in wkd if i not in now]
print(' 평일 휴관', len(wkd), '월', len(mon), '금', len(now)); assert all(off[i] & set('월화수목금') in ({'월'}, {'금'}) for i in wkd)
for lab, op in (('열람실판', std), ('자료실판', ref)):
    fx = [i for i in range(16) if op[i] and i not in wkd]                          # 평일에 안 쉬는 관은 늘 엶
    val = lambda ids: int(pop[(DL[:, ids].min(1) > 1500)].sum()) if ids else int(pop.sum())
    tue = val([i for i in range(16) if op[i]])
    def W(fri): return max(tue, val([i for i in range(16) if op[i] and (i in fx or i in fri)]), val([i for i in range(16) if op[i] and i not in fri]))
    free = [i for i in wkd if op[i]]; keep_ = now - set(free)
    A = [(W(frozenset(c) | keep_), len((frozenset(c) | keep_) ^ now), frozenset(c) | keep_) for k in range(len(free) + 1) for c in combinations(free, k)]
    B = [(W(frozenset(c)), len(frozenset(c) ^ now), frozenset(c)) for c in combinations(wkd, len(now))]
    for t, Z in (('관 수 안 묶음', A), ('관 수 묶음', B)):
        m = min(z[0] for z in Z); q = [z for z in Z if z[0] == m]; n = min(z[1] for z in q)
        ex = sorted(('금' if i in z[2] else '월') + '←' + lib[i]['LBRRY_NM'] for z in q if z[1] == n for i in z[2] ^ now) if n == 2 else ''
        print(f' {lab} {t}: 배정 {len(Z)} 지금 {W(now):,} 최소 {m:,} {len(q)}가지 최소 바꿈 {n}관', ex)
if len(sys.argv) > 4: sys.exit()
print('(나)'); OFF = [(0, 0), (50, 50), (25, 75), (75, 25), (10, 60), (60, 10), (40, 90), (90, 40)]
def cover(c, T, rest, dn): return (shapely.area(shapely.intersection(shapely.buffer(shapely.points(c), T, quad_segs=64)[:, None], rest[None, :])) * dn).sum(1)
def grids(rest, T, base):
    keep = shapely.area(rest) > 1; R, dn = rest[keep], dens[keep]; out = []
    for ox, oy in OFF:
        g = lattice(base[0] + ox, base[1] + oy, 100.); g = g[shapely.contains_xy(city, g[:, 0], g[:, 1])]
        top = g[np.argsort(-cover(g, T, R, dn))[:5]]
        s = np.arange(-100, 101, 10.); f = np.concatenate([np.column_stack([np.repeat(a + s, 21), np.tile(b + s, 21)]) for a, b in top])
        f = f[shapely.contains_xy(city, f[:, 0], f[:, 1])]; w = cover(f, T, R, dn); i = w.argmax()
        out.append((w[i], f[i], nm[[p.covers(shapely.points(f[i])) for p in poly]][0]))
    return out
rng = lambda a: f'{min(a):,.2f}~{max(a):,.2f}'
for T in (1500., 1000.):
    rest = shapely.difference(poly, shapely.union_all(shapely.buffer(lp, T, quad_segs=256))); tot = (shapely.area(rest) * dens).sum()
    for bn, base in (('외접사각형−100m', (x0 - 100, y0 - 100)), ('EPSG:5179 (0,0)', (np.floor(x0 / 100) * 100 - 100, np.floor(y0 / 100) * 100 - 100))):
        one = grids(rest, T, base); m = max(one, key=lambda r: r[0])
        print(f' T={T:.0f} {bn}: 지금 {tot:,.2f} | 1곳째 {rng([r[0] for r in one])} {set(r[2] for r in one)} | 가장 큰 격자 {OFF[[r[0] for r in one].index(m[0])]}')
        for q in (256, 64):
            r2 = shapely.difference(rest, shapely.buffer(shapely.points(m[1]), T, quad_segs=q)); two = grids(r2, T, base)
            print(f'    고정·뺄 때 {q}: 2곳째 {rng([r[0] for r in two])} {set(r[2] for r in two)} | 남음 (빼기) {tot-m[0]-max(r[0] for r in two):,.2f}')
        sep = []
        for r in one:
            r2 = shapely.difference(rest, shapely.buffer(shapely.points(r[1]), T, quad_segs=256)); two = grids(r2, T, base)[[id(z) for z in one].index(id(r))]
            sep.append((two[0], tot - r[0] - two[0], two[2]))
        print(f'    격자마다 따로·256: 2곳째 {rng([s[0] for s in sep])} {set(s[2] for s in sep)} | 남음 {rng([s[1] for s in sep])}')
