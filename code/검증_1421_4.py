#!/usr/bin/env python3
"""검증원 4 (2026-12-22 14:21): C060-13·14·15 를 주장 문장·정의 글·원천만 보고 다시 계산. 작은도서관 이름×값·좌표는 찍지 않는다."""
import sys, json, re, itertools
from collections import Counter
import numpy as np, pandas as pd
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.ops import transform
GEO = sys.argv[1]
H = '/home/claude/'
D5 = '월화수목금'
T8 = [18, 18.5, 19, 19.5, 20, 20.5, 21, 21.5]
tr = Transformer.from_crs(4326, 5179, always_xy=True).transform
hm = lambda s: int(s[:2]) + int(s[3:5]) / 60

# 인구·동
e = pd.read_csv(H + 'gov-lib-data/data/sgis/emd_2025.csv', dtype=str, encoding='utf-8-sig')
e = e[e['시군구'].str.startswith('부천시')]
pop = {c: int(p) for c, p in zip(e['행정구역코드'], e['인구'])}
poly = {f['properties']['adm_cd']: transform(tr, shape(f['geometry']))
        for f in json.load(open(GEO))['features'] if f['properties']['adm_cd'] in pop}
codes = sorted(pop); P = np.array([pop[c] for c in codes])
print('동', len(codes), len(poly), '인구', P.sum())

# 도서관
d = pd.read_csv(H + 'culture-standard/data/lbrry/latest.csv.gz', dtype=str)
b = d[d.RDNMADR.fillna('').str.startswith('경기도 부천시')]
pub, sm = (b[b.LBRRY_SE == k].reset_index(drop=True) for k in ('공공도서관', '작은도서관'))
key = lambda s: re.sub(r'작은도서관|도서관|부천시', '', re.sub(r'[\s()]', '', s))
dio = {}
for x in json.load(open(H + 'bucheon-diorama/data/libraries.json'))['libraries']:
    if x['kind'] == 'small' and x['founder'] == '공립':
        dio.setdefault(key(x['name']), []).append(x)
print('공공', len(pub), '작은', len(sm), '이름 맞음', sum(len(dio.get(key(n), [])) == 1 for n in sm.LBRRY_NM), '좌표 있음', sm.LATITUDE.notna().sum())
def xy(r):
    if pd.notna(r.LATITUDE): return Point(*tr(float(r.LONGITUDE), float(r.LATITUDE)))
    x = dio[key(r.LBRRY_NM)][0]; return Point(*tr(x['lng'], x['lat']))
def off(s):
    return frozenset(w for w in s.split('국가지정공휴일')[0].split('+') if len(w) == 1 and w in '월화수목금토일')
pts = [xy(r) for r in pub.itertuples()] + [xy(r) for r in sm.itertuples()]
DIST = np.array([[poly[c].distance(p) for p in pts] for c in codes])       # 동 × 35곳
names = list(pub.LBRRY_NM); N = len(names)
clo = [off(s) for s in pub.CLOSE_DAY] + [off(s) for s in sm.CLOSE_DAY]
std = [(hm(o), hm(c)) for t in (pub, sm) for o, c in zip(t.WEEKDAY_OPER_OPEN_HHMM, t.WEEKDAY_OPER_COLSE_HHMM)]
j = pd.read_csv(H + 'lib-innovator/lab/board/P032/P032_관별_시간표.csv', encoding='utf-8-sig')
j = j[j['운영시간판'] == '자료실(누리집)'].set_index('도서관')
def jt(n):
    v = {j.loc[n, w] for w in D5} - {'휴관'}
    # 평일 시각 = 월~목 값(금 단축은 따로 본다)
    v4 = {j.loc[n, w] for w in '화수목'}; assert len(v4) == 1, n
    a, z = v4.pop().split('-'); return hm(a), hm(z), len(v) > 1
J = [jt(n) for n in names]
print('종합 시간표에서 평일 시각이 요일마다 다른 관(금 단축):', sum(x[2] for x in J))
ALL = {'가': std, '나': [x[:2] for x in J] + std[N:]}
FRI = {i: tuple(map(hm, j.loc[n, '금'].split('-'))) for i, n in enumerate(names) if J[i][2] and j.loc[n, '금'] != '휴관'}

memo = {}
def gap(hrs, cl, day, t, r, use, fri=False):
    op = []
    for i in use:
        if day in cl[i]: continue
        o, c = ALL[hrs][i]
        if fri and hrs == '나' and day == '금' and i in FRI: o, c = FRI[i]
        if o <= t < c: op.append(i)
    k = (tuple(op), r)
    if k not in memo:
        memo[k] = int(P[(DIST[:, op] > r).all(axis=1)].sum()) if op else int(P.sum())
    return memo[k]
def week(hrs, cl, t, r, use, **k): return [gap(hrs, cl, w, t, r, use, **k) for w in D5]
def ph(hrs, cl, use, r=1500, **k): return [sum(gap(hrs, cl, w, t, r, use, **k) for t in T8) * .5 for w in D5]
def move(m):
    c = list(clo)
    for i, w in m.items(): c[i] = frozenset((c[i] - set(D5)) | {w})
    return c
ix = names.index
EX = {'가': move({ix('역곡도서관'): '금', ix('상동도서관'): '월'}), '나': move({ix('오정도서관'): '월', ix('상동도서관'): '월'})}
PUB = list(range(N)); FULL = list(range(len(pts)))
imp = lambda a, z: 100 * (1 - z / a)

print('\n[재현] 공공만 20시·1500:', week('가', clo, 20, 1500, PUB), week('나', clo, 20, 1500, PUB), ' 금 단축 넣으면', week('나', clo, 20, 1500, PUB, fri=True))
for h in '가나':
    for nm, u in (('공공', PUB), ('19곳', FULL)):
        print(h, nm, '20시 W', max(week(h, clo, 20, 1500, u)), '→', max(week(h, EX[h], 20, 1500, u)),
              '| 사람시간', max(ph(h, clo, u)), '→', max(ph(h, EX[h], u)))

# 최선 배정: 공공만 18판
PAN = [(h, r, t) for h in '가나' for r in (1000, 1500, 2000) for t in (18, 20, 21)]
cand = []
wk = {i: [w for w in D5 if w in clo[i]] for i in PUB}
mv = [i for i in PUB if wk[i]]; assert all(len(wk[i]) == 1 for i in mv)
opt = {i: [w for w in D5 if w != wk[i][0]] for i in mv}
cand += [{i: w} for i in mv for w in opt[i]]
cand += [{a: x, z: y} for a, z in itertools.combinations(mv, 2) for x in opt[a] for y in opt[z]]
print('\n옮길 관', len(mv), '후보', len(cand))
W0 = [max(week(h, clo, t, r, PUB)) for h, r, t in PAN]
sc = [round(min(1 - max(week(h, move(m), t, r, PUB)) / w for (h, r, t), w in zip(PAN, W0)), 12) for m in cand]
top = max(sc); best = [m for m, s in zip(cand, sc) if s == top]
print('최선 배정 수', len(best), '최솟값', top, '관 묶음', len({tuple(sorted(m)) for m in best}), '원래 요일', [sorted(wk[i][0] for i in m) for m in best][:1], '옮길 요일', [tuple(m[i] for i in sorted(m)) for m in best])
B = [move(m) for m in best]

print('\n[C060-13 (1)]')
Wn = {p: max(week(p[0], clo, p[2], p[1], FULL)) for p in PAN}
print('지금 W=0 판', [p for p in PAN if Wn[p] == 0])
for c in B:
    s = Counter('0' if Wn[p] == 0 else ('는' if (v := max(week(p[0], c, p[2], p[1], FULL))) > Wn[p] else '같' if v == Wn[p] else '준') for p in PAN)
    day = Counter(); up = set(); upall = set()
    for p in PAN:
        for a, z in zip(week(p[0], clo, p[2], p[1], FULL), week(p[0], c, p[2], p[1], FULL)):
            day['는' if z > a else '같' if z == a else '준'] += 1
            if z > a: upall.add(p); up.add(p) if Wn[p] else None
    print(dict(s), '요일별', dict(day), '하루라도 는 판', len(upall), '(지금W>0 중', len(up), ')', Counter(p[0] for p in upall))
print('같은 판', [(p, Wn[p]) for p in PAN if Wn[p] and all(max(week(p[0], c, p[2], p[1], FULL)) == Wn[p] for c in B)])
for h in '가나':
    r_ = [(p[1:], Wn[p], max(week(h, EX[h], p[2], p[1], FULL))) for p in PAN if p[0] == h and Wn[p]]
    print('예시', h, len(r_), Counter('는' if z > a else '같' if z == a else '준' for _, a, z in r_), [x for x in r_ if x[2] > x[1]])
print('가 20시 1500 지금', week('가', clo, 20, 1500, FULL), '최선', [week('가', c, 20, 1500, FULL) for c in B])
print('[(2)]')
night = [i for i in FULL if i >= N and std[i][0] <= 20 < std[i][1]]
print('20시 여는 작은', len(night))
U18 = [i for i in FULL if i not in night]
for h in '가나':
    a = max(ph(h, clo, U18)); print(h, a, [(max(ph(h, c, U18)), round(imp(a, max(ph(h, c, U18))), 1)) for c in B])
    print('  20시 값이 공공만과 같음', all(week(h, c, 20, r, U18) == week(h, c, 20, r, PUB) for c in [clo, EX[h]] + B for r in (1000, 1500, 2000)))
print('[(3)]')
for nm, u in (('공공', PUB), ('19곳', FULL)):
    a = {h: max(ph(h, clo, u)) for h in '가나'}
    q = [round(min(1 - max(ph(h, move(m), u)) / a[h] for h in '가나'), 12) for m in cand]
    qb = {q[cand.index(m)] for m in best}
    print(nm, '둘 다 주는 배정', sum(x > 0 for x in q), '1번째', round(100 * max(q), 1), '최선 배정', [(round(100 * x, 1), 1 + sum(y > x for y in q)) for x in qb])

print('\n[C060-14·15]')
val = {'14 (20시 W)': lambda h, c, u: max(week(h, c, 20, 1500, u)), '15 (사람시간)': lambda h, c, u: max(ph(h, c, u))}
for k, f in val.items():
    for h in '가나':
        g = lambda u: (f(h, clo, u), f(h, EX[h], u))
        a19, ap = g(FULL), g(PUB); i19, ip = imp(*a19), imp(*ap)
        rs = [(g([i for i in FULL if i != x]), x in night) for x in range(N, len(pts))]
        print(k, h, '19곳', a19, round(i19, 1), '공공만', ap, round(ip, 1), '되살아난 판', sum(imp(*v) > (i19 + ip) / 2 for v, _ in rs))
        for (v, n_), c in Counter(rs).most_common(): print('   ', c, '판', v, round(imp(*v), 1), '← 20시에 여는 곳을 뺀 판' if n_ else '')
        print('    이득의 가장 작은 값', round(min(imp(*v) for v, _ in rs), 1))
print('20시에 여는 작은도서관 수(요일별)', [sum(w not in clo[i] for i in night) for w in D5], '나머지 폐관', sorted({std[i][1] for i in U18 if i >= N}))
print('요일별 사람·시간이 느는 날이 있는 판(19판 중)', {h: sum(any(z > a for a, z in zip(ph(h, clo, u), ph(h, EX[h], u))) for u in [[i for i in FULL if i != x] for x in range(N, len(pts))]) for h in '가나'}, {h: (ph(h, clo, FULL), ph(h, EX[h], FULL)) for h in '가나'})
