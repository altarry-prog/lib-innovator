#!/usr/bin/env python3
"""P014 (12-22 09시) 공립 작은도서관 좌표 빈칸 점검 + 19곳을 모두 넣은 낮·밤 계산 + C014-29·30 다시 재기.
정의: lab/board/P014/정의_작은도서관_낮_0921.md (계산 전에 적음). 좌표는 찍지 않는다(동 이름만).
code/P014_낮밤_동률.py 를 불러 쓰지 않고 따로 썼다(칸·후보점·점수 식은 C014-29 문장대로).
쓰는 법: python3 code/P014_작은도서관_낮_0921.py <HangJeongDong_ver20261001.geojson> [점검|판|격자]
"""
import sys, csv, json, gzip, re, collections
import numpy as np, shapely
from shapely.geometry import shape, Point
from shapely.ops import transform, unary_union
from pyproj import Transformer
ROOT = '/home/claude'; ADM = sys.argv[1]; MODE = sys.argv[2:] or ['점검', '판', '격자']
T = 1500.; P2 = 1200
tr = Transformer.from_crs(4326, 5179, always_xy=True).transform
rows = [r for r in csv.DictReader(gzip.open(f'{ROOT}/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')) if r['RDNMADR'].startswith('경기도 부천시')]
dio = [x for x in json.load(open(f'{ROOT}/bucheon-diorama/data/libraries.json'))['libraries'] if x['kind'] == 'small' and x.get('founder') == '공립']
nm = lambda s: re.sub(r'\(.*?\)|\s|작은도서관|도서관|부천시', '', s)
D = {nm(x['name']): x for x in dio}; assert len(D) == 19
BCL = {}
for a, b, ns in [(9, 22, '상동 원미 한울빛 송내 오정 별빛마루 수주'), (9, 18, '심곡 책마루 동화 꿈빛 북부 역곡'), (9, 21, '꿈여울'), (10, 19, '도당 역곡밝은')]:
    for n in ns.split(): BCL[n] = (a * 60, b * 60)
hm = lambda s: int(s[:2]) * 60 + int(s[3:5])
pub, small = [], []
for r in rows:
    if r['LBRRY_SE'] not in ('공공도서관', '작은도서관'): continue
    L = dict(n=r['LBRRY_NM'], a=r['RDNMADR'], std=(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])),
             off={t for t in r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+') if len(t) == 1}, src='표준', row=r)
    if r['LONGITUDE'].strip(): L['p'] = Point(tr(float(r['LONGITUDE']), float(r['LATITUDE'])))
    if r['LBRRY_SE'] == '공공도서관': L['bcl'] = BCL[r['LBRRY_NM'].replace('도서관', '')]; pub.append(L)
    else:
        L['bcl'] = L['std']; x = D[nm(r['LBRRY_NM'])]; q = Point(tr(float(x['lng']), float(x['lat'])))
        if 'p' in L: L['gap'] = L['p'].distance(q)
        else: L['p'] = q; L['src'] = '사본'; L['csrc'] = x['coord_source'][:26]
        small.append(L)
assert len(pub) == 16 and len(small) == 19 and len({(L['n'], L['a']) for L in pub + small}) == 35
if '점검' in MODE:
    sys.path.insert(0, f'{ROOT}/gov-lib-data/collectors'); import culture_api as ca
    rule = ca.coord_rule('standard', 'lbrry')
    print('좌표 있음/수집 규칙이 남김:', collections.Counter((L['src'] == '표준', bool(ca.coord_ok(L['row'], rule))) for L in small))
    print('채운 좌표의 출처 표기:', collections.Counter(L.get('csrc') for L in small if L['src'] == '사본'))
    print('둘 다 있는 6곳의 거리 차(m):', sorted(round(L['gap']) for L in small if 'gap' in L))
    for d in '월화금':
        for lab, f in (('20시 전 개관·20시 뒤 폐관', lambda c: c > P2), ('폐관 20:00 포함', lambda c: c >= P2)):
            o = [L for L in small if d not in L['off'] and L['std'][0] <= P2 and f(L['std'][1])]
            print(d, lab, len(o), '곳 · 정리본 좌표 빈 곳', sum(L['src'] == '사본' for L in o))
sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(f'{ROOT}/gov-lib-data/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {f['properties']['adm_cd']: transform(tr, shape(f['geometry'])) for f in json.load(open(ADM))['features'] if f['properties']['adm_cd'] in sg}
K = sorted(geo); assert len(K) == 37
PG = [geo[k] for k in K]; POP = np.array([sg[k][1] for k in K], float); DN = [sg[k][0] for k in K]; AR = np.array([g.area for g in PG]); CITY = unary_union(PG)
print('인구', int(POP.sum()), '· 작은도서관이 든 동(곳 수):', dict(collections.Counter(DN[j] for L in small for j in range(37) if PG[j].contains(L['p']))))
disk = lambda ps: unary_union([p.buffer(T, quad_segs=256) for p in ps])
def left(u): return np.array([PG[j].difference(u).area for j in range(37)])
def names(idx, CD): return ' '.join(f'{DN[j]} {n}' for j, n in sorted(collections.Counter(CD[idx].tolist()).items()))
def run(tag, S, grids):
    DAY = pub + S; U = disk([L['p'] for L in DAY]); lf = left(U); E0 = (POP * lf / AR).sum()
    dm = np.array([min(g.distance(L['p']) for L in DAY) for g in PG])
    print(f'\n### {tag}: {len(DAY)}곳 · 낮 1.5km 밖 하한 {int(POP[dm > T].sum()):,} · 추정 {E0:,.0f} · 상한 {int((lf > 1).sum())}동 {int(POP[lf > 1].sum()):,}')
    print('  추정이 남는 동:', ' '.join(f'{DN[j]} {POP[j]*lf[j]/AR[j]:,.0f}' for j in np.argsort(-POP * lf / AR) if POP[j] * lf[j] / AR[j] >= 1))
    c = []
    for j in range(37):
        r = PG[j].difference(U)
        if r.area <= 1: continue
        x0, y0, x1, y1 = r.bounds; a, b = np.meshgrid(np.arange(x0 // 20 * 20 + 10, x1, 20), np.arange(y0 // 20 * 20 + 10, y1, 20)); a, b = a.ravel(), b.ravel(); m = shapely.contains_xy(r, a, b)
        c.append(np.stack([a[m], b[m], np.full(m.sum(), POP[j] / AR[j] * 400)]))
    cx, cy, cw = np.concatenate(c, 1)
    for g, ox, oy in grids:
        x0, y0, x1, y1 = CITY.bounds
        X, Y = np.meshgrid(np.arange(np.ceil((x0 - ox) / g) * g + ox, x1, g), np.arange(np.ceil((y0 - oy) / g) * g + oy, y1, g)); X, Y = X.ravel(), Y.ravel()
        CD = np.full(len(X), -1)
        for j in range(37): CD[(CD < 0) & shapely.contains_xy(PG[j], X, Y)] = j
        k = CD >= 0; X, Y, CD = X[k], Y[k], CD[k]
        cov = np.stack([shapely.distance(q, shapely.points(X, Y)) <= T for q in PG], 1)
        dd = np.round(np.concatenate([(((X[s:s+500, None] - cx)**2 + (Y[s:s+500, None] - cy)**2 <= T*T) * cw).sum(1) for s in range(0, len(X), 500)]), 6)
        ex = lambda i: E0 - (POP * left(U.union(Point(X[i], Y[i]).buffer(T, quad_segs=256))) / AR).sum()
        print(f' 격자 {g}m({ox},{oy}) 점 {len(X):,}')
        for bs, bn in (('std', '표준데이터 기준'), ('bcl', '종합자료실 기준')):
            now, W = [], []
            for d in '월화수목금':
                op = [L for L in DAY if d not in L['off'] and L[bs][0] <= P2 < L[bs][1]]
                far = np.array([min(q.distance(L['p']) for L in op) > T for q in PG]); now.append(int(POP[far].sum())); W.append(((far & ~cov) * POP).sum(1))
            W = np.max(W, 0); W0 = max(now); N = W0 - W
            s = .5 * dd / dd.max() + .5 * N / N.max(); jb = np.where(s >= s.max() - 1e-12)[0]
            db = np.where(dd == dd.max())[0]; db = db[N[db] == N[db].max()]; nb = np.where(N == N.max())[0]; nb2 = nb[dd[nb] == dd[nb].max()]
            # 무게 문턱: 함께점(첫째)이 1위인 w 구간
            i = jb[0]; A = dd / dd.max(); B = N / N.max(); da, db_ = A - A[i], B - B[i]
            w_lo, w_hi = 0., 1.
            den = da - db_; thr = np.divide(-db_, den, out=np.full(len(A), np.nan), where=np.abs(den) > 1e-15)
            up = (den > 1e-15); dn = (den < -1e-15)
            if up.any(): w_hi = min(1., np.nanmin(thr[up]))
            if dn.any(): w_lo = max(0., np.nanmax(thr[dn]))
            print(f'  [{bn}] 지금 월~금 {now} | 낮최적 {names(db, CD)}점 낮 {dd.max():,.0f}/{ex(db[0]):,.0f} 밤하한 {int(W[db[0]]):,} | 밤최소 {int(W.min()):,} {len(nb)}점({names(nb, CD)}) 그중 낮최대 {names(nb2, CD)} {dd[nb].max():,.0f}'
                  f' | 함께 {len(jb)}점({names(jb, CD)}) 낮 {dd[i]:,.0f}/{ex(i):,.0f}={A[i]*100:.1f}% 밤하한 {int(W[i]):,} 덮임 {int(N[i]):,}={B[i]*100:.1f}% w {w_lo:.6f}~{w_hi:.6f}')
G1 = [(50, 0, 0)]; G6 = [(50, 0, 0), (50, 25, 0), (50, 0, 25), (50, 25, 25), (40, 0, 0), (100, 0, 0)]
if '판' in MODE:
    run('② 공공 16 + 정리본에 좌표가 남은 작은 6', [L for L in small if L['src'] == '표준'], G1)
    run('③ 공공 16 + 공립 작은 19 모두', small, G6)
if '격자' in MODE: run('① 공공 16곳만 (C014-29·30 다시 재기)', [], G6)
if '점검' in MODE:
    c = collections.Counter((bool(r['LONGITUDE'].strip()), bool(ca.coord_ok(r, rule))) for r in csv.DictReader(gzip.open(f'{ROOT}/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')) if r['LBRRY_SE'] == '작은도서관')
    print('전국 작은도서관 (좌표 있음, 규칙이 남김):', dict(c))
