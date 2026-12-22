#!/usr/bin/env python3
"""P060 — 평일 18~22시 30분 칸 8 × 거리 3 × 시간표 2 = 48판에서 결과물 1호의 결론이 버티나. 정의: lab/board/P060/본추정_정의.md (계산 전에 적음)
쓰는 법: python3 code/P060_저녁내내_1021.py <admdongkor geojson> [CSV 폴더]
  자료 위치는 환경변수 PUB(기본 /home/claude/pub). 좌표는 찍지 않는다."""
import csv, gzip, itertools, json, os, sys, warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)
import numpy as np
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from P041_중복정리_D import dedup_D
ADM = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else None
PUB = os.environ.get('PUB', '/home/claude/pub'); WD = '월화수목금'
SLOT = [1080 + 30 * i for i in range(8)]; DIST = (1000., 1500., 2000.); f = lambda t: f'{t//60}:{t%60:02d}'
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
hm = lambda s: int(s.split(':')[0]) * 60 + int(s.split(':')[1])

R = list(csv.DictReader(gzip.open(f'{PUB}/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
K = dedup_D([r for r in R if r['LBRRY_SE'] == '공공도서관']); bc = lambda r: r['RDNMADR'].startswith('경기도 부천시')
L = [r for r in K if bc(r)]
print('규칙 D 뒤', len(K), '관 · 부천 공공', len(L), '(지우기 전', sum(bc(r) and r['LBRRY_SE'] == '공공도서관' for r in R), ') · 부천 어린이도서관 줄', sum(bc(r) and r['LBRRY_SE'] == '어린이도서관' for r in R))
assert len(K) == 1318 and len(L) == 16
NM = [r['LBRRY_NM'].replace('도서관', '').strip() for r in L]; P = [Point(tr(float(r['LONGITUDE']), float(r['LATITUDE']))) for r in L]
sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(f'{PUB}/gov-lib-data/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {str(x['properties']['adm_cd']): transform(tr, shape(x['geometry'])) for x in json.load(open(ADM, encoding='utf-8'))['features'] if str(x['properties']['adm_cd']) in sg}
ks = sorted(geo); pop = np.array([sg[k][1] for k in ks]); DN = np.array([sg[k][0] for k in ks]); assert len(ks) == 37 and pop.sum() == 785571
D = np.array([[geo[k].distance(p) for p in P] for k in ks])

CL = np.array([[d in {t for t in r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+') if len(t) == 1} for d in WD] for r in L])   # 관 x 요일
room = {}
for r in csv.DictReader(open(f'{HERE}/../lab/board/P032/P032_관별_시간표.csv', encoding='utf-8-sig')):
    if r['운영시간판'] == '자료실(누리집)': room[r['도서관'].replace('도서관', '')] = [r[d] for d in WD]
HR = {'표준데이터': [(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])) for r in L], '종합자료실': []}
for i, n in enumerate(NM):
    assert [x == '휴관' for x in room[n]] == CL[i].tolist(), n     # 두 시간표의 휴관 요일이 같은가
    v = {x for x in room[n] if x != '휴관'}; assert len(v) == 1; HR['종합자료실'].append(tuple(map(hm, v.pop().split('-'))))
OPN = lambda b, t: np.array([o <= t < c for o, c in HR[b]])
for b in HR: assert all((OPN(b, t) == [o <= t and c >= t + 30 for o, c in HR[b]]).all() for t in SLOT)   # 칸 시작 = 칸 내내

def gapset(b, t, r, cl): return np.stack([~((D <= r) & (OPN(b, t) & ~cl[:, d])).any(1) for d in range(5)])   # 요일 x 동
def swap(chg):   # chg: {관: 새 요일}
    c = CL.copy()
    for n, d in chg.items():
        i = NM.index(n); assert CL[i, 0] != CL[i, 4]; c[i, 0], c[i, 4] = d == '월', d == '금'
    return c
EX = {'표준데이터': swap({'역곡': '금', '상동': '월'}), '종합자료실': swap({'오정': '월', '상동': '월'})}
W = lambda g: int((g @ pop).max())
# 재현
for b, exp, aft in (('표준데이터', [178230, 0, 0, 0, 115538], 111226), ('종합자료실', [178230, 84022, 84022, 84022, 372567], 205434)):
    g = gapset(b, 1200, 1500., CL); a = gapset(b, 1200, 1500., EX[b]); print('재현', b, (g @ pop).tolist(), g.sum(1).tolist(), '→ 바꾼 뒤', (a @ pop).tolist())
    assert (g @ pop).tolist() == exp and W(a) == aft
# 표준에서 20시·1500m 최솟값에 닿는 모든 2관 바꿈
def two(b):
    ev = [i for i in range(16) if OPN(b, 1200)[i] and CL[i, 0] != CL[i, 4]]; res = []
    for i, j in itertools.combinations(ev, 2):
        c = CL.copy()
        for x in (i, j): c[x, 0], c[x, 4] = CL[x, 4], CL[x, 0]
        res.append((W(gapset(b, 1200, 1500., c)), NM[i], NM[j], c))
    m = min(r[0] for r in res); return [r for r in res if r[0] == m]
ALT = {b: two(b) for b in HR}
for b in HR: print('2관 바꿈 최선', b, [(r[0], r[1], r[2]) for r in ALT[b]])

REF = {'표준데이터': 0, '종합자료실': 4}; rows = []; bad0 = 0; mono = 0
for b in HR:
    S0 = gapset(b, 1200, 1500., CL)[REF[b]]
    for r in DIST:
        for t in SLOT:
            g = gapset(b, t, r, CL); v = g @ pop; a = gapset(b, t, r, EX[b]) @ pop; w = int(v.max()); worst = [d for d in range(5) if v[d] == w]
            bad0 += int((v[1:4] != a[1:4]).sum())
            if r > 1000: mono += int((v > gapset(b, t, r - 500, CL) @ pop).sum())
            if t > 1080: mono += int((v < gapset(b, t - 30, r, CL) @ pop).sum())
            A = w > 0 and worst == [REF[b]]
            J = min((g[d] & S0).sum() / (g[d] | S0).sum() for d in worst) if w else 0.
            C = int(a.max()) < w; alt = [W(gapset(b, t, r, x[3])) for x in ALT[b]]
            rows.append(dict(시간표=b, 거리=int(r), 시각=f(t), 여는관=tuple(OPN(b, t)), **{WD[d]: int(v[d]) for d in range(5)}, 나쁜요일=''.join(WD[d] for d in worst) if w else '없음', 동수=int(g[worst[0]].sum()) if w else 0,
                             자카드=round(float(J), 3), W=w, 바꾼뒤W=int(a.max()), 바꾼뒤_월=int(a[0]), 바꾼뒤_금=int(a[4]), 가=A, 나=J >= .5, 다=C, 셋다=A and J >= .5 and C, 다른바꿈_준수=sum(x < w for x in alt), 다른바꿈_전체=len(alt)))
print('0 이어야: 화~목 바꾸기 전후 차이', bad0, '· 거꾸로 움직인 판', mono)
def cnt(x, lab):
    u = {(r['시간표'], r['거리'], r['여는관']): r for r in x}.values()
    print(f'{lab}: ' + ' · '.join(f'{k} {sum(r[k] for r in x)}/{len(x)}(서로 다른 판 {sum(r[k] for r in u)}/{len(u)})' for k in ('가', '나', '다', '셋다')), '· 잴 것 없음', sum(r['W'] == 0 for r in x), '· W 늘어난 판', sum(r['바꾼뒤W'] > r['W'] for r in x))
cnt(rows, '48판')
for b in HR:
    cnt([r for r in rows if r['시간표'] == b], b)
    for d in DIST: cnt([r for r in rows if r['시간표'] == b and r['거리'] == d], f'  {b} {int(d)}m')
seen = set()
for r in rows:
    k = (r['시간표'], r['거리'], r['여는관'])
    if k in seen: continue
    seen.add(k); print({x: r[x] for x in r if x != '여는관'}, '여는관수', sum(r['여는관']), '칸', [q['시각'] for q in rows if (q['시간표'], q['거리'], q['여는관']) == k])
print('\n사람·시간 (18~22시)'); ph = []
for b in HR:
    for r in DIST:
        h = lambda c: sum(gapset(b, t, r, c) @ pop for t in SLOT) * .5
        x, y = h(CL), h(EX[b]); al = [max(h(q[3])) for q in ALT[b]]
        print(b, int(r), '지금', x.tolist(), '합', x.sum(), '· 바꾼 뒤', y.tolist(), '합', y.sum(), f'· 가장 큰 날 {x.max():,.0f} → {y.max():,.0f} ({100*(y.max()/x.max()-1) if x.max() else 0:.1f}%) · 다른 최선 2관 바꿈들 {al}')
        for lab, z in (('지금', x), ('2관 바꾼 뒤', y)): ph.append([b, int(r), lab, *map(int, z), int(z.sum())])
print('\n참고 14시(1,500m)', {b: (gapset(b, 840, 1500., CL) @ pop).tolist() for b in HR}, '1,000m', {b: (gapset(b, 840, 1000., CL) @ pop).tolist() for b in HR})
if OUT:
    os.makedirs(OUT, exist_ok=True); c = [x for x in rows[0] if x not in ('여는관',)]
    with open(f'{OUT}/P060_48판.csv', 'w', encoding='utf-8-sig', newline='') as fo:
        w = csv.writer(fo); w.writerow(c + ['여는관수']); w.writerows([[('예' if r[x] else '아니오') if isinstance(r[x], (bool, np.bool_)) else r[x] for x in c] + [sum(r['여는관'])] for r in rows])
    with open(f'{OUT}/P060_사람시간.csv', 'w', encoding='utf-8-sig', newline='') as fo:
        w = csv.writer(fo); w.writerow(['시간표', '거리_m', '경우', *[d + '_사람시간' for d in WD], '다섯날_합']); w.writerows(ph)
