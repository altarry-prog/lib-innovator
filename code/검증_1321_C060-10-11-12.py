"""검증원-1 독립 재계산: C060-10·11·12 (부천 평일 저녁 빈틈, 공립 작은도서관 19곳 포함판).
인자: 표준데이터csv.gz  emd_2025.csv  P032_관별_시간표.csv  행정동geojson  libraries.json(비공개, 자리만 씀)
좌표·주소·새 배정의 관 이름은 출력하지 않는다."""
import csv, gzip, io, json, re, sys
from itertools import combinations, product, permutations
from collections import Counter
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer

std, emd, tt, geo, priv = sys.argv[1:6]
D = '월화수목금'
T8 = [18 + i / 2 for i in range(8)]
tr = Transformer.from_crs(4326, 5179, always_xy=True).transform
hm = lambda s: int(s[:2]) + int(s[3:5]) / 60
norm = lambda s: re.sub(r'\s|\(.*?\)|작은도서관|도서관|부천시', '', s)

rows = [r for r in csv.DictReader(io.TextIOWrapper(gzip.open(std), encoding='utf-8-sig'))
        if r['RDNMADR'].startswith('경기도 부천시')]
pj = [x for x in json.load(open(priv, encoding='utf-8'))['libraries'] if x['kind'] == 'small' and x['founder'] == '공립']
libs = []; filled = 0; matched = 0
for r in rows:
    kind = {'공공도서관': 'P', '작은도서관': 'S'}[r['LBRRY_SE']]
    m = [x for x in pj if norm(x['name']) == norm(r['LBRRY_NM'])] if kind == 'S' else []
    matched += len(m) == 1
    if r['LATITUDE'].strip():
        xy = (float(r['LONGITUDE']), float(r['LATITUDE']))
    else:
        assert len(m) == 1; filled += 1
        xy = (m[0]['lng'], m[0]['lat'])
    toks = {t.strip() for t in r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+')}
    libs.append(dict(k=kind, n=r['LBRRY_NM'], off=frozenset(D.index(t) for t in toks if t in D and len(t) == 1),
                     a=(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])), p=Point(*tr(*xy))))
for r in csv.DictReader(open(tt, encoding='utf-8-sig')):
    if r['운영시간판'] != '자료실(누리집)': continue
    L = [l for l in libs if l['k'] == 'P' and l['n'] == r['도서관']]; assert len(L) == 1
    v = {r[d] for d in D if r[d] != '휴관'}; assert len(v) == 1
    assert frozenset(i for i, d in enumerate(D) if r[d] == '휴관') == L[0]['off']
    o, c = v.pop().split('-'); L[0]['b'] = (hm(o), hm(c))
for l in libs: l.setdefault('b', l['a'])
P = [l for l in libs if l['k'] == 'P']; Sm = [l for l in libs if l['k'] == 'S']; libs = P + Sm
pop = {r['행정구역코드']: int(r['인구']) for r in csv.DictReader(open(emd, encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
poly = {f['properties']['adm_cd']: transform(tr, shape(f['geometry'])) for f in json.load(open(geo))['features']
        if f['properties']['sggnm'].startswith('부천시')}
assert set(pop) == set(poly)
dong = sorted(pop); pp = [pop[d] for d in dong]
print('공공', len(P), '작은', len(Sm), '채운 자리', filled, '이름 맞음', matched, '동', len(dong), '인구', sum(pp))
print('작은 폐관', Counter(l['a'][1] for l in Sm), '월 휴관 작은', sum(0 in l['off'] for l in Sm))
dist = [[poly[d].distance(l['p']) for l in libs] for d in dong]
near = {r: [sum(1 << i for i in range(len(dong)) if dist[i][j] <= r) for j in range(len(libs))] for r in (1000, 1500, 2000)}
FULL = (1 << len(dong)) - 1
memo = {}
def popof(m):
    if m not in memo: memo[m] = sum(p for i, p in enumerate(pp) if m >> i & 1)
    return memo[m]
base = {j: l['off'] for j, l in enumerate(libs)}
SETS = {'공공': [j for j in range(len(P))], '19': list(range(len(libs))),
        '18': [j for j, l in enumerate(libs) if not (l['k'] == 'S' and l['a'][0] <= 20 < l['a'][1])]}
def gap(off, s, v, d, t, r):
    m = 0
    for j in SETS[s]:
        o, c = libs[j][v]
        if d not in off[j] and o <= t < c: m |= near[r][j]
    return popof(FULL & ~m)
week = lambda off, s, v, t, r: [gap(off, s, v, d, t, r) for d in range(5)]
W = lambda *a: max(week(*a))
hours = lambda off, s, v, r=1500: [sum(gap(off, s, v, d, t, r) for t in T8) / 2 for d in range(5)]
def mv(ch):
    o = dict(base)
    for j, d in ch: o[j] = (o[j] - {x for x in o[j]}) | {d}
    return o
ix = {l['n']: j for j, l in enumerate(P)}
A = mv([(ix['역곡도서관'], 4), (ix['상동도서관'], 0)]); B = mv([(ix['오정도서관'], 0), (ix['상동도서관'], 0)])
mov = [j for j in range(len(P)) if base[j]]
cand = []
for k in (1, 2):
    for c in combinations(mov, k):
        for ds in product(*[[d for d in range(5) if d not in base[j]] for j in c]): cand.append(tuple(zip(c, ds)))
print('후보', len(cand), '옮길 수 있는 관', len(mov))
pan = [(v, r, t) for v in 'ab' for r in (1000, 1500, 2000) for t in (18, 20, 21)]
now = {s: {q: W(base, s, q[0], q[2], q[1]) for q in pan} for s in SETS}
sc = []
for ch in cand:
    o = mv(ch); x = [1 - W(o, '공공', v, t, r) / now['공공'][v, r, t] for v, r, t in pan]
    sc.append((round(min(x), 12), round(sum(x) / 18, 12)))
mx = max(sc); best = [c for c, x in zip(cand, sc) if x[0] == mx[0]]
print('최선 최솟값', mx, '같은 배정', len(best), '관 묶음', len({tuple(j for j, _ in c) for c in best}),
      '지금 요일→새 요일', sorted(tuple(D[min(base[j])] + '→' + D[d] for j, d in c) for c in best))
BO = [mv(c) for c in best]
pct = lambda a, b: round(100 * (1 - b / a), 2)
print('\n== C060-11 (20시 1500m)')
for s in SETS:
    for v, ex in (('a', A), ('b', B)):
        w0 = week(base, s, v, 20, 1500); w1 = week(ex, s, v, 20, 1500); wb = [week(o, s, v, 20, 1500) for o in BO]
        print(s, v, '지금', w0, max(w0), sum(w0), '| 예', w1, max(w1), sum(w1), pct(max(w0), max(w1)), '| 최선', wb, {max(x) for x in wb}, {sum(x) for x in wb}, {pct(max(w0), max(x)) for x in wb})
print('20시에 여는 작은', [sum(d not in l['off'] and l['a'][0] <= 20 < l['a'][1] for l in Sm) for d in range(5)], [l['n'] for l in Sm if l['a'][0] <= 20 < l['a'][1]])
print('\n== C060-10 / 12(2) (사람·시간 1500m)')
for s in SETS:
    for v, ex in (('a', A), ('b', B)):
        h0 = hours(base, s, v); h1 = hours(ex, s, v); hb = [hours(o, s, v) for o in BO]
        print(s, v, '지금', h0, '| 예', h1, max(h1), pct(max(h0), max(h1)), '| 최선', {max(x) for x in hb}, {pct(max(h0), max(x)) for x in hb})
    h0 = max(hours(base, s, 'a')); h1 = max(hours(B, s, 'a')); print(s, '종합 예를 가에', h1, -pct(h0, h1))
print('19 가 월 칸별 지금', [gap(base, '19', 'a', 0, t, 1500) for t in T8]); print('19 가 월 칸별 최선', {tuple(gap(o, '19', 'a', 0, t, 1500) for t in T8) for o in BO})
for v in 'ab': print('최선 요일별', v, [hours(o, '19', v) for o in BO])
print('\n== C060-12 (1) 밤 18판, 19곳')
sg = lambda a, b: '잴것없음' if a == 0 and b == 0 else '증가' if b > a else '같음' if b == a else '감소'
cb = []
for q in pan:
    v, r, t = q; n = now['19'][q]; e = W(A if v == 'a' else B, '19', v, t, r); b = {W(o, '19', v, t, r) for o in BO}
    cb.append(({sg(n, x) for x in b})); print(q, '지금', n, '예', e, sg(n, e), '최선', b, cb[-1])
print(Counter(tuple(x) for x in cb))
print('18곳 20시 1500 = 공공', all(week(o, '18', v, 20, 1500) == week(o, '공공', v, 20, 1500) for o in [base, A, B] + BO for v in 'ab'))
print('\n== C060-12 (3)')
for s in ('공공', '19'):
    n = [max(hours(base, s, v)) for v in 'ab']
    z = {c: min(round(1 - max(hours(mv(c), s, v)) / n[i], 12) for i, v in enumerate('ab')) for c in cand}
    print(s, '둘 다 주는 배정', sum(x > 0 for x in z.values()), '최선 순위', {1 + sum(y > z[c] for y in z.values()) for c in best}, '1위 값', max(z.values()), '최선 값', {z[c] for c in best}, '1위 동률', sum(y == max(z.values()) for y in z.values()))
print('\n== 덧붙임')
for c, o in zip(best, BO):
    fd = [d for j, d in c if base[j] == {4}][0]; md = [d for j, d in c if base[j] == {0}][0]
    print('금 휴관 관 →', D[fd], '월 휴관 관 →', D[md], '| 20시 가', week(o, '19', 'a', 20, 1500), '| 사람시간 가', hours(o, '19', 'a'))
# 거리 표를 다른 식(변마다 점-선분 거리, 안쪽이면 0)으로 다시
def seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy
    u = 0 if L2 == 0 else max(0, min(1, ((p.x - a[0]) * dx + (p.y - a[1]) * dy) / L2))
    return ((p.x - a[0] - u * dx) ** 2 + (p.y - a[1] - u * dy) ** 2) ** .5
def pd(g, p):
    best_, ins = 1e18, False
    for q in getattr(g, 'geoms', [g]):
        for ring in [q.exterior, *q.interiors]:
            z = list(ring.coords)
            for a, b in zip(z, z[1:]):
                best_ = min(best_, seg(p, a, b))
                if (a[1] > p.y) != (b[1] > p.y) and p.x < (b[0] - a[0]) * (p.y - a[1]) / (b[1] - a[1]) + a[0]: ins = not ins
    return 0 if ins else best_
print('거리 최대 차이(m)', max(abs(pd(poly[d], l['p']) - dist[i][j]) for i, d in enumerate(dong) for j, l in enumerate(libs)))
allv = [x for row in dist for x in row]
print('문턱에서 10m 안쪽 쌍', {r: sum(abs(x - r) < 10 for x in allv) for r in (1000, 1500, 2000)}, '가장 가까운 여유', {r: round(min(abs(x - r) for x in allv), 1) for r in (1000, 1500, 2000)})
for r in (1480, 1490, 1500, 1510, 1520):
    near[r] = [sum(1 << i for i in range(len(dong)) if dist[i][j] <= r) for j in range(len(libs))]
    print(r, 'm 20시 W', {v: [W(o, '19', v, 20, r) for o in (base, A if v == 'a' else B, BO[0])] for v in 'ab'},
          '사람시간', {v: [max(hours(o, '19', v, r)) for o in (base, A if v == 'a' else B, BO[0])] for v in 'ab'})
