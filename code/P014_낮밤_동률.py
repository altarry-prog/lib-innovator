#!/usr/bin/env python3
"""P014 (12-22 05시 연구원) 낮·밤 함께 보기(C014-26~28)를 '동률 점 전부'로 다시 셈 + 공립 작은도서관 1곳을 넣은 판.

점 순서로 하나를 뽑지 않는다. 같은 값을 내는 점은 모두 남기고, 그 점들이 든 동을 모두 적는다.
잣대는 C014-26 그대로(동·도서관·좌표·인구·후보점·낮 덮임 D·밤 덮임 N 정의는 code/P014_세수단.py 와 같음).
  밤 최적 집합  = N 이 최대인 후보점 가운데 D(20m 칸 근사)가 최대인 점 전부
  함께 집합     = S = 0.5·D/maxD + 0.5·N/maxN 이 최대인 점 전부(차 1e-12 안은 같음)
  문턱 w        = S_w = w·D/maxD + (1-w)·N/maxN 의 위쪽 껍질(모든 (D,N) 쌍)에서 1위 쌍이 바뀌는 w (훑기 간격 없이 식으로)
이름: '표준데이터 평일 운영시간 기준'(옛 열람실판), '종합자료실 시간 기준'(옛 자료실판).
'작은' 판: 표준데이터의 부천 작은도서관 줄 가운데 평일 개관<=20:00<폐관이고 좌표가 있는 줄을 낮(17곳째)·밤에 모두 넣는다.
쓰는 법: python3 -I code/P014_낮밤_동률.py <gov-lib-data> <lbrry latest.csv.gz> <geojson> [작은]
좌표는 찍지 않는다(동 이름만).
"""
import sys, csv, json, gzip
import numpy as np, shapely
from shapely.geometry import shape, Point
from shapely.ops import transform, unary_union
from pyproj import Transformer
G, LB, ADM = sys.argv[1:4]; SMALL = '작은' in sys.argv[4:]
T = 1500.0; DAYS = '월화수목금토일'
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {}
for f in json.load(open(ADM))['features']:
    k = str(f['properties'].get('adm_cd', ''))
    if k in sg: geo[k] = transform(tr, shape(f['geometry']))
assert len(geo) == 37 == len(sg)
keys = sorted(geo); POLY = [geo[k] for k in keys]; AREA = np.array([p.area for p in POLY])
POP = np.array([sg[k][1] for k in keys], float); DN = [sg[k][0] for k in keys]
def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None
H = lambda a, b: (a * 60, b * 60)
BCL = {**{n: H(9, 22) for n in ['상동', '원미', '한울빛', '송내', '오정', '별빛마루', '수주']},
       **{n: H(9, 18) for n in ['심곡', '책마루', '동화', '꿈빛', '북부', '역곡']},
       '꿈여울': H(9, 21), '도당': H(10, 19), '역곡밝은': H(10, 19)}
libs, small = [], []
for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')):
    if not r['RDNMADR'].startswith('경기도 부천시') or r['LBRRY_SE'] not in ('공공도서관', '작은도서관'): continue
    L = dict(name=r['LBRRY_NM'], std=(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])),
             close={t for t in r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+') if t in DAYS and len(t) == 1},
             p=Point(tr(float(r['LONGITUDE']), float(r['LATITUDE']))) if r['LONGITUDE'].strip() else None)
    if r['LBRRY_SE'] == '공공도서관': L['bcl'] = BCL[L['name'].replace('도서관', '')]; libs.append(L)
    else: L['bcl'] = L['std']; small.append(L)
assert len(libs) == 16
if SMALL:
    late = [s for s in small if s['std'][0] is not None and s['std'][0] <= 1200 < s['std'][1]]
    assert all(s['p'] is not None for s in late)
    print('넣은 작은도서관:', [(s['name'], sorted(s['close'])) for s in late], '/ 표준 부천 작은도서관', len(small)); libs += late
U = unary_union([L['p'].buffer(T, quad_segs=256) for L in libs])
def est(u): return sum(POP[j] * POLY[j].difference(u).area / AREA[j] for j in range(37))
E0 = est(U)
cx, cy, cw = [], [], []
for j, p in enumerate(POLY):
    r = p.difference(U)
    if r.area <= 1: continue
    x0, y0, x1, y1 = r.bounds
    a, b = np.meshgrid(np.arange(np.floor(x0 / 20) * 20 + 10, x1, 20), np.arange(np.floor(y0 / 20) * 20 + 10, y1, 20))
    a, b = a.ravel(), b.ravel(); m = shapely.contains_xy(r, a, b)
    cx.append(a[m]); cy.append(b[m]); cw.append(np.full(int(m.sum()), POP[j] / AREA[j] * 400))
cx, cy, cw = map(np.concatenate, (cx, cy, cw))
print(f'인구 {int(POP.sum()):,} · 낮 {len(libs)}곳 1.5km 밖 추정 {E0:,.0f} · 칸 합 {cw.sum():,.0f}')
def lo(basis, d):
    op = [L for L in libs if d not in L['close'] and L[basis][0] <= 1200 < L[basis][1]]
    return np.array([min(p.distance(L['p']) for L in op) > T for p in POLY])
CITY = unary_union(POLY)
def cnt(idx, CD): return ' '.join(f'{DN[j]} {int((CD[idx] == j).sum())}' for j in sorted(set(CD[idx])))
for g, ox, oy in [(50, 0, 0), (50, 25, 0), (50, 0, 25), (50, 25, 25), (40, 0, 0), (100, 0, 0)]:
    x0, y0, x1, y1 = CITY.bounds
    X, Y = np.meshgrid(np.arange(np.ceil((x0 - ox) / g) * g + ox, x1, g), np.arange(np.ceil((y0 - oy) / g) * g + oy, y1, g)); X, Y = X.ravel(), Y.ravel()
    CD = np.full(len(X), -1)
    for j, p in enumerate(POLY): CD[shapely.contains_xy(p, X, Y) & (CD < 0)] = j
    k = CD >= 0; X, Y, CD = X[k], Y[k], CD[k]
    COV = shapely.distance(np.array(POLY, object)[None, :], shapely.points(X, Y)[:, None]) <= T
    D = np.concatenate([(((X[s:s+500, None] - cx) ** 2 + (Y[s:s+500, None] - cy) ** 2 <= T * T) * cw).sum(1) for s in range(0, len(X), 500)])
    D = np.round(D, 6); Dm = D.max()
    ex = lambda p: E0 - est(U.union(Point(X[p], Y[p]).buffer(T, quad_segs=256)))
    print(f'\n## 격자 {g}m ({ox},{oy}) 점 {len(X):,}')
    for basis, nm in (('std', '표준데이터 평일 운영시간 기준'), ('bcl', '종합자료실 시간 기준')):
        LO = {d: lo(basis, d) for d in '월화수목금'}
        now = {d: int(LO[d] @ POP) for d in LO}; W0 = max(now.values())
        per = {d: (LO[d][None] & ~COV) @ POP for d in LO}; W = np.max(np.stack(list(per.values())), 0); N = W0 - W; Nm = N.max()
        q = np.where(N == Nm)[0]; nb = q[D[q] == D[q].max()]
        S = .5 * D / Dm + .5 * N / Nm; jb = np.where(S >= S.max() - 1e-12)[0]; db = np.where(D == Dm)[0]; db = db[N[db] == N[db].max()]
        print(f'[{nm}] 지금 {now} 최악 {W0:,}')
        print(f'  낮 최적 {len(db)}점({cnt(db, CD)}) 낮 {Dm:,.0f}/{ex(db[0]):,.0f} 밤 하한 {int(W[db[0]]):,}')
        print(f'  밤 하한 최소 {int(W.min()):,}: {len(q)}점({cnt(q, CD)}) · 그중 낮 덮임 최대 {D[q].max():,.0f}(범위 {D[q].min():,.0f}~) {len(nb)}점({cnt(nb, CD)})')
        print(f'  함께 {len(jb)}점({cnt(jb, CD)}) 낮 {D[jb[0]]:,.0f}/{ex(jb[0]):,.0f} = {D[jb[0]]/Dm*100:.1f}% · 밤 하한 {int(W[jb[0]]):,} 덮임 {int(N[jb[0]]):,} = {N[jb[0]]/Nm*100:.1f}%')
        # 위쪽 껍질: w=0 의 1위(N 최대·D 최대)에서 시작해 가장 먼저 따라잡는 쌍으로
        prs = np.unique(np.stack([D, N], 1), axis=0); cur = np.array([D[nb[0]], N[nb[0]]]); w = 0.0; seg = []
        while cur[0] < Dm:
            c = prs[prs[:, 0] > cur[0]]; n_ = (cur[1] - c[:, 1]) / Nm; d_ = (c[:, 0] - cur[0]) / Dm; ws = n_ / (n_ + d_); i = np.lexsort((-c[:, 0], ws))[0]
            here = np.where((D == cur[0]) & (N == cur[1]))[0]
            seg.append(f'{w:.6f}~{ws[i]:.6f} [{cnt(here, CD)}] 낮 {cur[0]:,.0f} 밤하한 {W0-int(cur[1]):,}'); w = ws[i]; cur = c[i]
        here = np.where((D == cur[0]) & (N == cur[1]))[0]; seg.append(f'{w:.6f}~1 [{cnt(here, CD)}] 낮 {cur[0]:,.0f} 밤하한 {W0-int(cur[1]):,}')
        print('  무게 구간: ' + ' | '.join(seg))
