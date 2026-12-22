"""검증원 2 (2026-12-22 10:17 바퀴): C060-01~03 을 원천에서 따로 다시 계산.
사용: python3 검증_1021_2.py <행정동 경계 geojson>
거리는 numpy 선분 거리 + 홀짝 안쪽 판정으로 직접 재고, shapely 값과 견준다."""
import sys, json, hashlib, itertools
import numpy as np, pandas as pd
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.ops import transform
GEO = sys.argv[1]
print('sha256', hashlib.sha256(open(GEO, 'rb').read()).hexdigest())
T = Transformer.from_crs(4326, 5179, always_xy=True)
s = pd.read_csv('/home/claude/pub/gov-lib-data/data/sgis/emd_2025.csv', dtype=str, encoding='utf-8-sig')
s = s[s['시군구'].str.startswith('부천시')]
pop = dict(zip(s['행정구역코드'], s['인구'].astype(int))); name = dict(zip(s['행정구역코드'], s['행정구역명']))
G = {}
for f in json.load(open(GEO))['features']:
    c = str(f['properties']['adm_cd'])
    if c in pop: G.setdefault(c, []).append(f['geometry'])
assert set(G) == set(pop) and all(len(v) == 1 for v in G.values())
print('동', len(G), '인구', sum(pop.values()))
d = pd.read_csv('/home/claude/pub/culture-standard/data/lbrry/latest.csv.gz', dtype=str, encoding='utf-8-sig')
d = d[(d.LBRRY_SE == '공공도서관') & d.RDNMADR.fillna('').str.startswith('경기도 부천시')]
print('관', len(d), d.REFERENCE_DATE.unique())
mm = lambda x: int(x[:2]) * 60 + int(x[3:5])
off, A, xy = {}, {}, {}
for r in d.itertuples():
    off[r.LBRRY_NM] = {x for x in r.CLOSE_DAY.split('국가지정공휴일')[0].split('+') if len(x) == 1}
    A[r.LBRRY_NM] = (mm(r.WEEKDAY_OPER_OPEN_HHMM), mm(r.WEEKDAY_OPER_COLSE_HHMM))
    xy[r.LBRRY_NM] = T.transform(float(r.LONGITUDE), float(r.LATITUDE))
def dist(geom, p):
    polys = [geom['coordinates']] if geom['type'] == 'Polygon' else geom['coordinates']
    best, inside = 1e18, False
    for poly in polys:
        for ring in poly:
            a = np.array(ring, float)[:, :2]; x, y = T.transform(a[:, 0], a[:, 1])
            x, y = x - p[0], y - p[1]
            x1, y1, x2, y2 = x[:-1], y[:-1], x[1:], y[1:]
            dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
            t = np.clip(-(x1 * dx + y1 * dy) / np.where(L == 0, 1, L), 0, 1)
            best = min(best, np.hypot(x1 + t * dx, y1 + t * dy).min())
            k = (y1 > 0) != (y2 > 0)
            inside ^= bool((np.sum(x1[k] - y1[k] * dx[k] / dy[k] > 0)) % 2)
    return 0.0 if inside else best
D = {(c, l): dist(G[c][0], xy[l]) for c in G for l in xy}
gap = max(abs(D[c, l] - transform(T.transform, shape(G[c][0])).distance(Point(xy[l]))) for c in G for l in xy)
print('shapely 와 최대 차이 m', gap)
for r in (1000, 1500, 2000): print(r, '문턱에 가장 가까운 거리 차', min(abs(v - r) for v in D.values()))
w = pd.read_csv('/home/claude/lib-innovator/lab/board/P032/P032_관별_시간표.csv', dtype=str, encoding='utf-8-sig')
w = w[w['운영시간판'] == '자료실(누리집)']
B = {}; DAYS = '월화수목금'
for _, r in w.iterrows():
    h = {r[k] for k in DAYS if r[k] != '휴관'}; assert len(h) == 1
    B[r['도서관']] = tuple(mm(z) for z in h.pop().split('-'))
    assert {k for k in DAYS if r[k] == '휴관'} == off[r['도서관']] & set(DAYS)
assert set(B) == set(A)
def openset(tab, o, day, t): return frozenset(l for l in tab if day not in o[l] and tab[l][0] <= t < tab[l][1])
def gapset(S, R): return frozenset(c for c in G if all(D[c, l] > R for l in S))
P = lambda S: sum(pop[c] for c in S)
def swap(ch):
    o = {k: set(v) for k, v in off.items()}
    for l, a, b in ch: o[l].remove(a); o[l].add(b)
    return o
tabs = {'㉮': (A, swap([('역곡도서관', '월', '금'), ('상동도서관', '금', '월')]), '월'),
        '㉯': (B, swap([('오정도서관', '금', '월'), ('상동도서관', '금', '월')]), '금')}
SL = [18 * 60 + 30 * i for i in range(8)]; hh = lambda t: f'{t//60}:{t%60:02d}'
print('== 01'); 
for t in [840] + SL: print(hh(t), [P(gapset(openset(A, off, x, t), 1500)) for x in DAYS])
print('== 02'); rows = []
for k, (tab, o2, want) in tabs.items():
    base = gapset(openset(tab, off, want, 1200), 1500); print(k, '기준 묶음', len(base), P(base))
    for R in (1000, 1500, 2000):
        for t in SL:
            g = {x: gapset(openset(tab, off, x, t), R) for x in DAYS}; v = {x: P(g[x]) for x in DAYS}
            W = max(v.values()); top = [x for x in DAYS if v[x] == W]
            W2 = max(P(gapset(openset(tab, o2, x, t), R)) for x in DAYS)
            J = {x: len(g[x] & base) / len(g[x] | base) for x in top}
            ga, da = top == [want], W2 < W; na = [j >= .5 for j in J.values()]
            key = (k, R, tuple(openset(tab, off, x, t) for x in DAYS))
            rows.append((k, R, hh(t), ga, all(na), any(na), da, W, W2, key))
            print(k, R, hh(t), list(v.values()), top, {x: round(j, 3) for x, j in J.items()}, W, '->', W2, 'OX'[not ga] + 'OX'[not all(na)] + 'OX'[not da])
f = pd.DataFrame(rows, columns='tab R t ga na na_any da W W2 key'.split()); f['all3'] = f.ga & f.na & f.da
print(f.groupby('tab')[['ga', 'na', 'na_any', 'da', 'all3']].sum()); print(f[['ga', 'na', 'na_any', 'da', 'all3']].sum())
u = f.drop_duplicates('key'); print('서로 다른 판', len(u), u.groupby('tab').all3.agg(['sum', 'size']).to_dict())
print('묶음마다 all3 한결같나', (f.groupby('key').all3.nunique() == 1).all())
print(f[f.all3 & (f.tab == '㉮')][['R', 't']].values.tolist()); print('늘어남\n', f[f.W2 > f.W][['tab', 'R', 't', 'W', 'W2']].to_string()); print('같음', (f.W2 == f.W).sum())
print('== 03')
for k, R in (('㉮', 1500), ('㉮', 1000), ('㉮', 2000), ('㉯', 1500)):
    tab, o2, _ = tabs[k]
    a, b = [[sum(P(gapset(openset(tab, o, x, t), R)) for t in SL) / 2 for x in DAYS] for o in (off, o2)]
    print(k, R, a, b, f'{100*(max(b)/max(a)-1):.2f}%')
print('== 덧붙임: 문턱 ±5m, 다른 2관 바꿈')
print('1,500m 근처', [(name[c], l, round(v, 1)) for (c, l), v in D.items() if abs(v - 1500) < 6], '2,000m 근처', [(name[c], l, round(v, 1)) for (c, l), v in D.items() if abs(v - 2000) < 6])
for R in (1495, 1499, 1501, 1505): print(R, [[P(gapset(openset(A, off, x, t), R)) for x in '월금'] for t in (1080, 1140, 1260)])
def ph(tab, o, R): return max(sum(P(gapset(openset(tab, o, x, t), R)) for t in SL) / 2 for x in DAYS)
for k, (tab, _, _) in tabs.items():
    libs = [l for l in tab if tab[l][0] <= 1200 < tab[l][1] and off[l] & set('월금')]; best = []
    for pr in itertools.combinations(libs, 2):
        o = swap([(l, *(('월', '금') if '월' in off[l] else ('금', '월'))) for l in pr])
        best.append((max(P(gapset(openset(tab, o, x, 1200), 1500)) for x in DAYS), pr, [round(100 * (ph(tab, o, R) / ph(tab, off, R) - 1), 1) for R in (1000, 1500, 2000)]))
    best.sort(key=lambda z: z[0]); print(k, [b for b in best if b[0] == best[0][0]])
