#!/usr/bin/env python3
"""P014 (12-22 01시 연구원) 분관 두 곳을 함께 고르기(쌍 전수, 가지치기) 대 차례로 고르기(탐욕). 추정 — 면적 균등 가정.
정의: C014-14 와 같은 동·도서관·EPSG:5179. 남은 조각 = 동 다각형 − 부천 16곳 반경 T 원(quad_segs=256) 합집합.
  칸: 남은 조각을 20m 칸으로 나눠 칸 중심이 조각 안이면 그 칸 값 = 동 인구/동 넓이 × 400㎡ (칸 원점은 EPSG:5179 의 20m 배수).
  후보점: 50m 간격, 원점 (0,0)(25,0)(0,25)(25,25)m 네 가지(EPSG:5179 의 50m 배수 + 원점), 부천 37동 합집합 안(contains)인 점.
  덮음 v(a) = 후보점 a 에서 T 안(≤T)인 칸 값의 합. 쌍 값 = 두 원 중 하나라도 덮는 칸 값의 합.
  탐욕 = v 최대인 a, 그 칸을 빼고 다시 최대인 b. 함께 = 쌍 값 최대인 (a,b) 를 v(a)+v(b) ≤ 지금 최선이면 건너뛰는 가지치기로 전수.
쓰는 법: python3 -I code/P014_분관쌍.py <gov-lib-data> <lbrry latest.csv.gz> <geojson> [T(m), 없으면 1500·1000]
좌표는 찍지 않는다(동 이름만).
"""
import sys, csv, gzip, json
import warnings; warnings.filterwarnings('ignore')
import numpy as np, shapely
from shapely.geometry import shape, Point
from shapely.ops import transform, unary_union
from pyproj import Transformer
G, LB, ADM = sys.argv[1:4]
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {str(f['properties'].get('adm_cd')): transform(tr, shape(f['geometry'])) for f in json.load(open(ADM))['features'] if str(f['properties'].get('adm_cd')) in sg}
keys = sorted(geo); POLY = [geo[k] for k in keys]; DN = [sg[k][0] for k in keys]
DENS = np.array([sg[k][1] / geo[k].area for k in keys]); CITY = unary_union(POLY)
L = [Point(tr(float(r['LONGITUDE']), float(r['LATITUDE']))) for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig'))
     if r['LBRRY_SE'] == '공공도서관' and r['RDNMADR'].startswith('경기도 부천시')]
assert len(L) == 16 and len(POLY) == 37
def dong_of(x, y):
    for j, p in enumerate(POLY):
        if p.covers(Point(x, y)): return DN[j]
    return '?'
for T in ([int(sys.argv[4])] if len(sys.argv) > 4 else (1500, 1000)):
    U = unary_union([q.buffer(T, quad_segs=256) for q in L])
    cx, cy, cw, cd = [], [], [], []
    for j, p in enumerate(POLY):
        r = p.difference(U)
        if r.area <= 1: continue
        x0, y0, x1, y1 = r.bounds
        X, Y = np.meshgrid(np.arange(np.floor(x0 / 20) * 20 + 10, x1, 20), np.arange(np.floor(y0 / 20) * 20 + 10, y1, 20))
        X, Y = X.ravel(), Y.ravel(); m = shapely.contains_xy(r, X, Y)
        cx += list(X[m]); cy += list(Y[m]); cw += [DENS[j] * 400] * int(m.sum()); cd += [j] * int(m.sum())
    cx, cy, cw, cd = map(np.array, (cx, cy, cw, cd))
    print(f'[{T/1000:.1f}km] 남은 칸 {len(cx):,} · 칸 합 {cw.sum():,.0f}명(추정)')
    xmin, ymin, xmax, ymax = CITY.bounds
    for ox, oy in ((0, 0), (25, 0), (0, 25), (25, 25)):
        X, Y = np.meshgrid(np.arange(np.floor(xmin / 50) * 50 + ox, xmax, 50), np.arange(np.floor(ymin / 50) * 50 + oy, ymax, 50))
        X, Y = X.ravel(), Y.ravel(); m = shapely.contains_xy(CITY, X, Y); X, Y = X[m], Y[m]
        v = np.zeros(len(X))
        for s in range(0, len(X), 500):
            d2 = (X[s:s+500, None] - cx[None]) ** 2 + (Y[s:s+500, None] - cy[None]) ** 2
            v[s:s+500] = ((d2 <= T * T) * cw[None]).sum(1)
        cov = lambda i: (X[i] - cx) ** 2 + (Y[i] - cy) ** 2 <= T * T
        a = int(np.argmax(v)); ca = cov(a); w2 = np.where(ca, 0, cw)
        v2 = np.zeros(len(X))
        for s in range(0, len(X), 500):
            d2 = (X[s:s+500, None] - cx[None]) ** 2 + (Y[s:s+500, None] - cy[None]) ** 2
            v2[s:s+500] = ((d2 <= T * T) * w2[None]).sum(1)
        b = int(np.argmax(v2)); greedy = v[a] + v2[b]; best = (greedy, a, b)
        order = np.argsort(-v); S = order[v[order] + v[order[0]] > greedy]
        Mc = np.array([cov(i) for i in S], dtype=bool)
        for ii in range(len(S)):
            cand = np.arange(ii + 1, len(S)); cand = cand[v[S[ii]] + v[S[cand]] > best[0]]
            if len(cand) == 0: continue
            val = ((Mc[ii][None] | Mc[cand]) * cw[None]).sum(1)
            k = int(np.argmax(val))
            if val[k] > best[0]: best = (val[k], S[ii], S[cand[k]])
        bv, pa, pb = best
        share = lambda i, j: {DN[t]: round(float(cw[(cov(i) | cov(j)) & (cd == t)].sum())) for t in set(cd)}
        sh = {k: v_ for k, v_ in share(pa, pb).items() if v_ > 0}
        print(f'  원점({ox},{oy}) 후보 {len(X):,} · 가지치기 뒤 {len(S)} | 탐욕 {dong_of(X[a],Y[a])}({v[a]:,.0f}) + {dong_of(X[b],Y[b])}({v2[b]:,.0f}) = {greedy:,.0f}'
              f' | 함께 {dong_of(X[pa],Y[pa])} + {dong_of(X[pb],Y[pb])} = {bv:,.0f} (차 {bv-greedy:+,.0f}) | 두 중심 거리 {np.hypot(X[pa]-X[pb],Y[pa]-Y[pb])/1000:.1f}km | 남는 {cw.sum()-bv:,.0f}')
        print('     함께 고른 쌍 동별 몫:', ' · '.join(f'{k} {v_:,}' for k, v_ in sorted(sh.items(), key=lambda t: -t[1])))
