"""검증원 2번(2026-12-22 09:21) — C014-29~33, C043-02, C043-04 를 주장 문장과 원천만 보고 다시 계산.
연구원 스크립트는 읽지 않음. 좌표는 화면·파일에 찍지 않는다.
쓰는 법: python3 -I 검증_0921_2.py <admdongkor geojson>
정의 읽기(계산 전): 낮=모든 관 1,500m 원 합집합 밖 면적 균등 추정, 밤=월~금 20시 여는 관(+p)까지
동 다각형 최단거리>1,500m 인 동 인구 합의 요일 최댓값, 밤 최적 등 동점은 C014-29 문장대로.
"""
import sys, json, re, importlib.util
import numpy as np, pandas as pd, shapely
from shapely.geometry import shape
from shapely.ops import transform, unary_union
from pyproj import Transformer
from scipy.spatial import cKDTree

H = '/home/claude/'
R = 1500.0
tr = Transformer.from_crs(4326, 5179, always_xy=True).transform
emd = pd.read_csv(H+'gov-lib-data/data/sgis/emd_2025.csv', dtype=str, encoding='utf-8-sig')
emd = emd[emd['시군구'].str.contains('부천')]
pop = dict(zip(emd['행정구역코드'], emd['인구'].astype(int)))
P, nm, w = [], [], []
for f in json.load(open(sys.argv[1]))['features']:
    q = f['properties']
    if q['adm_cd'] in pop:
        P.append(transform(tr, shape(f['geometry']))); nm.append(q['adm_nm'].split()[-1]); w.append(pop[q['adm_cd']])
w = np.array(w); area = np.array([p.area for p in P])
print('동', len(P), '인구', w.sum(), '유효', all(p.is_valid for p in P))

d = pd.read_csv(H+'culture-standard/data/lbrry/latest.csv.gz', dtype=str, keep_default_na=False)
b = d[d.RDNMADR.str.startswith('경기도 부천시')]
pub = b[b.LBRRY_SE == '공공도서관']; sm = b[b.LBRRY_SE == '작은도서관']
hm = lambda s: int(s[:2])*60+int(s[3:5])
BCL = {}
for ks, o, c in [('상동 원미 한울빛 송내 오정 별빛마루 수주', 9, 22), ('심곡 책마루 동화 꿈빛 북부 역곡', 9, 18),
                 ('꿈여울', 9, 21), ('도당 역곡밝은', 10, 19)]:
    for k in ks.split(): BCL[k+'도서관'] = (o*60, c*60)
assert set(BCL) == set(pub.LBRRY_NM)

def closed(s): return {t.strip() for t in s.split('국가지정공휴일')[0].split('+') if len(t.strip()) == 1}
def rec(r, src=None):
    lon, lat = src if src else (float(r.LONGITUDE), float(r.LATITUDE))
    return dict(name=r.LBRRY_NM, pt=shapely.Point(*tr(lon, lat)), cl=closed(r.CLOSE_DAY),
                std=(hm(r.WEEKDAY_OPER_OPEN_HHMM), hm(r.WEEKDAY_OPER_COLSE_HHMM)),
                jar=BCL.get(r.LBRRY_NM, (hm(r.WEEKDAY_OPER_OPEN_HHMM), hm(r.WEEKDAY_OPER_COLSE_HHMM))))
def key(s):
    s = re.sub(r'\(.*?\)|\s', '', s)
    for t in ('작은도서관', '도서관', '부천시'): s = s.replace(t, '')
    return s
A = [rec(r) for r in pub.itertuples()]
S6 = [rec(r) for r in sm.itertuples() if r.LATITUDE and r.LONGITUDE]
DL = [x for x in json.load(open(H+'bucheon-diorama/data/libraries.json'))['libraries'] if x['kind'] == 'small' and x['founder'] == '공립']
kd = {}
for x in DL: kd.setdefault(key(x['name']), []).append(x)
print('작은 19줄: 이름 겹침', sm.LBRRY_NM.duplicated().sum(), '주소 겹침', sm.RDNMADR.duplicated().sum(), '사본 공립', len(DL),
      '맞음', sum(len(kd.get(key(n), [])) == 1 for n in sm.LBRRY_NM), '양방향차', set(kd) ^ {key(n) for n in sm.LBRRY_NM})
S19 = []
src13 = {}
for r in sm.itertuples():
    x = kd[key(r.LBRRY_NM)][0]
    if r.LATITUDE:
        S19.append(rec(r)); q = shapely.Point(*tr(x['lng'], x['lat'])); print('  6줄 좌표차 m', round(q.distance(S19[-1]['pt']), 1))
    else:
        S19.append(rec(r, (x['lng'], x['lat']))); k = (x['coord_source'], x['check']); src13[k] = src13.get(k, 0)+1
print('13줄 출처', src13)
SI = [x for x in S6 if x['name'].startswith('시정담벼락')]
DAYS = '월화수목금'
def isopen(L, day, basis, t=1200): return day not in L['cl'] and L[basis][0] <= t < L[basis][1]
def floor(libs, day, basis):
    pts = [L['pt'] for L in libs if isopen(L, day, basis)]
    far = np.array([min((p.distance(q) for q in pts), default=1e9) > R for p in P])
    return far
def residual(libs, extra=()):
    U = unary_union([shapely.buffer(L['pt'], R, quad_segs=256) for L in libs]+[shapely.buffer(e, R, quad_segs=256) for e in extra])
    return [p.difference(U) for p in P]
def est(res): return float(sum(w[i]*res[i].area/area[i] for i in range(len(P))))

def grid(step, ox, oy):
    pts, dg = [], []
    for i, p in enumerate(P):
        x0, y0, x1, y1 = p.bounds
        X, Y = np.meshgrid(np.arange(np.ceil((x0-ox)/step), (x1-ox)//step+1)*step+ox, np.arange(np.ceil((y0-oy)/step), (y1-oy)//step+1)*step+oy)
        X, Y = X.ravel(), Y.ravel(); m = shapely.contains_xy(p, X, Y)
        pts.append(np.c_[X[m], Y[m]]); dg.append(np.full(m.sum(), i))
    return np.vstack(pts), np.concatenate(dg)
GR = [(50, 0, 0), (50, 25, 0), (50, 0, 25), (50, 25, 25), (40, 0, 0), (100, 0, 0)]
G = [grid(*g) for g in GR]
print('후보점 수', [len(g[0]) for g in G])
DP = [np.column_stack([shapely.distance(p, shapely.points(g[0])) for p in P]) > R for g in G]  # 동마다 p 가 멀리 있나

def cnt(ix, dg):
    u, c = np.unique(dg[ix], return_counts=True); return {nm[i]: int(k) for i, k in zip(u, c)}
def run(libs, title, grids):
    print('\n=====', title, '관 수', len(libs))
    res = residual(libs); base = est(res)
    left = [(nm[i], round(w[i]*res[i].area/area[i])) for i in range(len(P)) if w[i]*res[i].area/area[i] >= .5]
    up = [i for i in range(len(P)) if res[i].area > 1]
    dlow = np.array([min(p.distance(L['pt']) for L in libs) > R for p in P])
    print('낮 추정', round(base), '하한', w[dlow].sum(), '상한', len(up), '동', w[up].sum(), sorted(left, key=lambda x: -x[1]))
    C, V = [], []
    for i, r in enumerate(res):
        if r.area <= 0: continue
        x0, y0, x1, y1 = r.bounds
        X, Y = np.meshgrid(np.arange(np.floor(x0/20), np.ceil(x1/20)+1)*20+10, np.arange(np.floor(y0/20), np.ceil(y1/20)+1)*20+10)
        X, Y = X.ravel(), Y.ravel(); m = shapely.contains_xy(r, X, Y)
        C.append(np.c_[X[m], Y[m]]); V.append(np.full(m.sum(), w[i]/area[i]*400))
    C = np.vstack(C); V = np.concatenate(V); tree = cKDTree(C)
    for gi in grids:
        g, dg = G[gi]
        # 정수 좌표라 거리 제곱이 정확함
        D = np.array([V[np.sort(np.array(ix, dtype=int))].sum() for ix in tree.query_ball_point(g, R)])
        print('-- 격자', GR[gi])
        for bs in ('std', 'jar'):
            far = {y: floor(libs, y, bs) for y in DAYS}
            cur = {y: int(w[far[y]].sum()) for y in DAYS}; W0 = max(cur.values())
            low = np.max([(DP[gi] & far[y]) @ w for y in DAYS], axis=0); N = W0-low
            mD, mN = D.max(), N.max()
            def show(tag, ix):
                k = ix[0]; ex = base-est(residual(libs, [shapely.Point(*g[k])]))
                print('  ', bs, tag, len(ix), '점', cnt(ix, dg), 'D %.0f~%.0f 정확 %.0f (%.1f%%) 밤하한 %s N %d (%.1f%%)' % (D[ix].min(), D[ix].max(), ex, 100*D[k]/mD, sorted(set(low[ix].tolist()))[:4], N[k], 100*N[k]/mN))
            nb = np.flatnonzero(N == mN)
            if gi == grids[0]: print('  ', bs, '지금', cur)
            dix = np.flatnonzero(D >= mD-1e-9); dix = dix[N[dix] == N[dix].max()]; show('낮최적', dix)
            show('밤하한최소 전체', nb); show('밤최적', nb[D[nb] >= D[nb].max()-1e-9])
            sc = .5*D/mD+.5*N/mN; show('함께.5', np.flatnonzero(sc >= sc.max()-1e-12))
            # 위쪽 껍질: S=n+w(d-n)
            d_, n_ = D/mD, N/mN; k = nb[np.argmax(D[nb])]; cw = 0.; out = []
            while True:
                gain = (d_-n_)-(d_[k]-n_[k]); gap = n_[k]-n_
                c = np.flatnonzero(gain > 1e-13)
                if not len(c): break
                x = gap[c]/gain[c]; j = x.min()
                if j > 1: break
                cc = c[x <= j+1e-12]; k = cc[np.argmax(gain[cc])]
                same = np.flatnonzero((np.abs(d_-d_[k]) < 1e-12) & (N == N[k]))
                out.append((round(float(j), 6), cnt(same, dg), round(D[k]), int(low[k])))
            print('  ', bs, '문턱', out)

if __name__ == '__main__':
    print('\n=== C043-02')
    for t, L in (('공공', A), ('공공+작은6', A+S6), ('공공+작은19', A+S19)):
        for bs in ('std', 'jar'):
            for y in DAYS:
                f = floor(L, y, bs); print(t, bs, y, int(w[f].sum()), f.sum(), [n for n, z in zip(nm, f) if z] if t != '공공' else '')
    print('20시 여는 작은', {y: [x['name'] for x in S19 if isopen(x, y, 'std')] for y in DAYS}, '폐관', sorted(x['std'][1]//60 for x in S19))
    print('\n=== C043-04')
    sys.path.insert(0, H+'gov-lib-data/collectors')
    sp = importlib.util.spec_from_file_location('ca', H+'gov-lib-data/collectors/culture_api.py'); ca = importlib.util.module_from_spec(sp); sp.loader.exec_module(ca)
    rule = json.load(open(H+'gov-lib-data/catalog/coord_public.json'))['standard']['lbrry']
    for t, q in (('부천', sm), ('전국', d[d.LBRRY_SE == '작은도서관'])):
        keep = np.array([ca.coord_ok(r, rule) for r in q.to_dict('records')]); has = ((q.LATITUDE != '') & (q.LONGITUDE != '')).values
        print(t, len(q), '남김', keep.sum(), '좌표', has.sum(), '한쪽만', ((q.LATITUDE != '') ^ (q.LONGITUDE != '')).sum(), '빈·뺌', (~has & ~keep).sum(), '빈·남김', (~has & keep).sum(), '있음·뺌', (has & ~keep).sum())
    for y in DAYS:
        q = [(r.LATITUDE != '') for r in sm.itertuples() if y not in closed(r.CLOSE_DAY) and hm(r.WEEKDAY_OPER_OPEN_HHMM) <= 1200 <= hm(r.WEEKDAY_OPER_COLSE_HHMM)]
        print(y, '폐관20 포함', len(q), '좌표 빔', len(q)-sum(q))
    a = list(range(6))
    run(A, 'C014-29·30 공공 16', a); run(A+SI, 'C014-31 +시정담벼락', a)
    run(A+S19, 'C014-32 +19', a); run(A+S6, 'C014-33 +6', a)
