#!/usr/bin/env python3
"""P014 (12-22 02시 연구원) 평일 밤 8시에 여는 분관 1곳 — P032 잣대(그 시각 열린 공공도서관이 1.5km 안에 없는 동 인구)로 후보 동 전부 돌리기.

정의는 code/P032_경계거리.py 와 같다(동·도서관·EPSG:5179·여는 관 table()·하한·추정). 여기서 더한 것:
  새 분관  : 월~금 모두 20시에 연다고 가정(평일 정기휴관 없음, 운영 시각 가정 — 실제 계획 아님). 주말은 보지 않는다.
  요일     : 월·화·수·목·금 20:00. 화=수=목(부천 16곳 중 화·수·목 정기휴관 없음 — CLOSE_DAY 규칙).
  가장 나쁜 날 = 다섯 평일 20시 중 하한 인구가 가장 큰 날.
  후보 두 가지(둘 다 동 하나에 한 점):
    (가) 동 대표점 = shapely point_on_surface(동 다각형) (GEOS PointOnSurface, EPSG:5179)
    (나) 동 안 최선점 = EPSG:5179 50m 배수 점 중 그 동 다각형 안(contains)인 점들 가운데
         ① 가장 나쁜 날 하한 인구 최소 ② 같으면 다섯 날 추정 합(50m 칸 근사) 최소 ③ 같으면 점 번호 앞 인 점.
         고른 점의 하한·추정은 다시 정확히(shapely difference) 잰다. 50m 배수 점이 없는 동은 (가)로 대신.
    (다) 동 안 추정최선점 = (나)와 같은 점들 중 ① 다섯 날 추정 합(칸 근사) 최소 ② 같으면 가장 나쁜 날 하한 최소 ③ 점 번호 앞.
  하한(그날): 동 다각형에서 그날 여는 관들 + 새 점까지 최단거리(shapely distance, 안쪽 포함) > 1,500m 인 동의 SGIS 2025 인구 합
  추정(그날): Σ 동 인구 × (동 − ∪ 1.5km 원(quad_segs=256)) 넓이 / 동 넓이 (면적 균등 가정)
  칸 근사(②에만): 그날 남은 조각을 EPSG:5179 50m 칸(중심 = 50m 배수 + 25)으로 나눠 칸 값 = 동 인구/동 넓이 × 2,500㎡
쓰는 법: python3 -I code/P014_평일20시_분관.py <gov-lib-data> <lbrry latest.csv.gz> <geojson> [CSV 폴더] [T(m), 기본 1500]
좌표는 찍지 않는다(동 이름만).
"""
import sys, os, csv, json, gzip
import warnings; warnings.filterwarnings('ignore')
import numpy as np, shapely
from shapely.geometry import shape, Point
from shapely.ops import transform, unary_union
from pyproj import Transformer

G, LB, ADM = sys.argv[1:4]
OUTDIR = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != '-' else None
T = float(sys.argv[5]) if len(sys.argv) > 5 else 1500.0
DAYS = '월화수목금토일'; QS = 256
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform

sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {}
for f in json.load(open(ADM))['features']:
    k = str(f['properties'].get('adm_cd', ''))
    if k in sg: geo[k] = transform(tr, shape(f['geometry']))
assert len(geo) == 37 == len(sg)
keys = sorted(geo); POLY = [geo[k] for k in keys]; AREA = np.array([p.area for p in POLY])
POP = np.array([sg[k][1] for k in keys], dtype=float); DN = [sg[k][0] for k in keys]; DENS = POP / AREA
PA = np.array(POLY, dtype=object)

def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None
def closed_days(s): return {t for t in s.split('국가지정공휴일')[0].split('+') if t in DAYS and len(t) == 1}
libs = []
for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')):
    if r['LBRRY_SE'] == '공공도서관' and r['RDNMADR'].startswith('경기도 부천시'):
        libs.append(dict(name=r['LBRRY_NM'], short=r['LBRRY_NM'].replace('도서관', ''), p=Point(tr(float(r['LONGITUDE']), float(r['LATITUDE']))),
                         wk=(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])), close=closed_days(r['CLOSE_DAY'])))
assert len(libs) == 16
NAMES = [L['name'] for L in libs]
H = lambda a, b: (a * 60, b * 60)
BCL_WK = {**{n: H(9, 22) for n in ['상동', '원미', '한울빛', '송내', '오정', '별빛마루', '수주']},
          **{n: H(9, 18) for n in ['심곡', '책마루', '동화', '꿈빛', '북부', '역곡']},
          '꿈여울': H(9, 21), '도당': H(10, 19), '역곡밝은': H(10, 19)}
def open_at(basis, L, d, m=1200):
    if d in L['close']: return False
    o, c = L['wk'] if basis == '열람실(표준)' else BCL_WK[L['short']]
    return o is not None and c is not None and o != c and o <= m < c

WD = '월화수목금'
D0 = np.array([[p.distance(L['p']) for L in libs] for p in POLY])   # 37 x 16
BUF = [L['p'].buffer(T, quad_segs=QS) for L in libs]

def exact(idx, extra=None):
    """idx: 그날 여는 관 번호, extra: 새 점(Point) 또는 None → (하한 동 bool, 하한 인구, 추정)"""
    pts_d = D0[:, idx].min(axis=1) if idx else np.full(37, np.inf)
    geoms = [BUF[i] for i in idx]
    if extra is not None:
        pts_d = np.minimum(pts_d, np.array([p.distance(extra) for p in POLY])); geoms.append(extra.buffer(T, quad_segs=QS))
    U = unary_union(geoms) if geoms else None
    oa = np.array([POLY[j].difference(U).area if (U is not None and pts_d[j] <= T) else AREA[j] for j in range(37)])
    lo = pts_d > T
    return lo, int(POP[lo].sum()), float((oa / AREA * POP).sum())

# ---- 후보점 (나): 50m 배수 점, 동마다 ----
CITY = unary_union(POLY); xmin, ymin, xmax, ymax = CITY.bounds
X, Y = np.meshgrid(np.arange(np.ceil(xmin / 50) * 50, xmax, 50.0), np.arange(np.ceil(ymin / 50) * 50, ymax, 50.0))
X, Y = X.ravel(), Y.ravel()
CD = np.full(len(X), -1)
for j, p in enumerate(POLY):
    m = shapely.contains_xy(p, X, Y); CD[m & (CD < 0)] = j
keep = CD >= 0; X, Y, CD = X[keep], Y[keep], CD[keep]
PTS = shapely.points(X, Y)
DP = shapely.distance(PA[None, :], PTS[:, None])          # 후보점 x 37 (동 다각형까지 거리)
REP = [p.point_on_surface() for p in POLY]
print(f'[준비] T={T:.0f}m · 후보점(50m 배수, 동 안) {len(X):,} · 점 없는 동 {[DN[j] for j in range(37) if not (CD == j).any()]}')

def cells(idx):
    U = unary_union([BUF[i] for i in idx]) if idx else None
    cx, cy, cw = [], [], []
    for j, p in enumerate(POLY):
        r = p.difference(U) if U is not None else p
        if r.area <= 1: continue
        x0, y0, x1, y1 = r.bounds
        gx, gy = np.meshgrid(np.arange(np.floor(x0 / 50) * 50 + 25, x1, 50.0), np.arange(np.floor(y0 / 50) * 50 + 25, y1, 50.0))
        gx, gy = gx.ravel(), gy.ravel(); m = shapely.contains_xy(r, gx, gy)
        cx.append(gx[m]); cy.append(gy[m]); cw.append(np.full(int(m.sum()), DENS[j] * 2500))
    return np.concatenate(cx), np.concatenate(cy), np.concatenate(cw)

rows = []; summary = []
for basis in ('열람실(표준)', '자료실(누리집)'):
    OPEN = {d: [i for i, L in enumerate(libs) if open_at(basis, L, d)] for d in WD}
    base = {d: exact(OPEN[d]) for d in WD}
    worst0 = max(base[d][1] for d in WD); est0 = sum(base[d][2] for d in WD)
    print(f'\n=== {basis} · 평일 20시 · 새 분관 없음 ===')
    for d in WD: print(f'  {d}: 여는 {len(OPEN[d])}관 · 하한 {base[d][0].sum()}동 {base[d][1]:,} · 추정 {round(base[d][2]):,}')
    print(f'  가장 나쁜 날 하한 {worst0:,} · 다섯 날 추정 합 {round(est0):,}')
    # 후보점마다 날별 하한 (정확), 추정 합 (칸 근사)
    LBd = {}; ESTc = np.zeros(len(X))
    for d in '월화금':
        lo0 = base[d][0]
        newly = (DP <= T) & lo0[None, :]
        LBd[d] = base[d][1] - (newly * POP[None, :]).sum(1)
        cx, cy, cw = cells(OPEN[d])
        cov = np.zeros(len(X))
        for s in range(0, len(X), 400):
            d2 = (X[s:s+400, None] - cx[None]) ** 2 + (Y[s:s+400, None] - cy[None]) ** 2
            cov[s:s+400] = ((d2 <= T * T) * cw[None]).sum(1)
        ESTc += (cw.sum() - cov) * (3 if d == '화' else 1)
    W = np.maximum(np.maximum(LBd['월'], LBd['화']), LBd['금'])
    wm = W.min(); hit = CD[W == wm]
    print(f'  [전체 후보점 {len(X):,}] 가장 나쁜 날 하한 최소 {int(wm):,} — 그 값을 내는 점 {len(hit)}개, 든 동: ' + ', '.join(f'{DN[j]} {int((hit == j).sum())}' for j in sorted(set(hit))))
    res = []
    for j in range(37):
        for kind in ('대표점', '최선점', '추정최선점'):
            if kind == '대표점': P = REP[j]
            elif kind == '추정최선점':
                c = np.where(CD == j)[0]
                if len(c) == 0: P = REP[j]
                else:
                    o = c[np.lexsort((c, W[c], ESTc[c]))[0]]; P = Point(X[o], Y[o])
            else:
                c = np.where(CD == j)[0]
                if len(c) == 0: P = REP[j]
                else:
                    o = c[np.lexsort((c, ESTc[c], W[c]))[0]]; P = Point(X[o], Y[o])
            per = {d: exact(OPEN[d], P) for d in '월화금'}
            lb = {d: per[{'수': '화', '목': '화'}.get(d, d)][1] for d in WD}
            es = {d: per[{'수': '화', '목': '화'}.get(d, d)][2] for d in WD}
            wv = max(lb.values()); worst_days = ''.join(d for d in WD if lb[d] == wv)
            left = {d: ' '.join(DN[t] for t in range(37) if per[d][0][t]) for d in '월화금'}
            res.append(dict(dong=DN[j], kind=kind, worst=wv, wdays=worst_days, est=sum(es.values()), lb=lb, es=es, left=left))
    for kind in ('대표점', '최선점', '추정최선점'):
        R = sorted([r for r in res if r['kind'] == kind], key=lambda r: (r['worst'], r['est']))
        print(f'\n  [{basis} · {kind}] 순위(가장 나쁜 날 하한 ↑, 같으면 다섯 날 추정 합 ↑) 상위 8')
        for rk, r in enumerate(R, 1):
            if rk <= 8:
                print(f'   {rk}. {r["dong"]}: 나쁜 날 하한 {r["worst"]:,}({r["wdays"]}) · 월 {r["lb"]["월"]:,} 화~목 {r["lb"]["화"]:,} 금 {r["lb"]["금"]:,}'
                      f' · 다섯 날 추정 합 {round(r["est"]):,} (줄어든 {round(est0 - r["est"]):,})')
            rows.append([basis, kind, rk, r['dong'], r['worst'], r['wdays'], r['lb']['월'], r['lb']['화'], r['lb']['금'],
                         round(r['es']['월']), round(r['es']['화']), round(r['es']['금']), round(r['est']), worst0 - r['worst'], round(est0 - r['est'])])
        print(f'   1위 {R[0]["dong"]} 에 두면 남는 하한 동 — 월: {R[0]["left"]["월"] or "없음"} / 화~목: {R[0]["left"]["화"] or "없음"} / 금: {R[0]["left"]["금"] or "없음"}')
        Re = sorted([r for r in res if r['kind'] == kind], key=lambda r: (r['est'], r['worst']))
        print(f'   추정 합 기준 1~3위: ' + ' · '.join(f'{r["dong"]} {round(r["est"]):,}(나쁜 날 하한 {r["worst"]:,})' for r in Re[:3]))
        for nm in ('상3동', '오정동'):
            r = next(r for r in R if r['dong'] == nm)
            print(f'   낮 기준 최적 {nm}: 하한 순위 {R.index(r)+1} · 나쁜 날 {r["worst"]:,}({r["wdays"]}) · 추정 합 순위 {Re.index(r)+1} {round(r["est"]):,}')
        print(f'   추정 1위 {Re[0]["dong"]} 에 두면 남는 하한 동 — 월: {Re[0]["left"]["월"] or "없음"} / 화~목: {Re[0]["left"]["화"] or "없음"} / 금: {Re[0]["left"]["금"] or "없음"}')
        summary.append([basis, kind, worst0, round(est0), R[0]['dong'], R[0]['worst'], Re[0]['dong'], round(Re[0]['est'])])

if OUTDIR:
    os.makedirs(OUTDIR, exist_ok=True)
    w = csv.writer(open(f'{OUTDIR}/P014_평일20시_분관_{int(T)}m.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['운영시간판', '후보점', '하한순위(대표점·최선점은 하한 기준, 추정최선점도 하한 기준 정렬)', '분관을_둔_동', '가장나쁜날_하한인구', '가장나쁜날', '월_하한', '화수목_하한', '금_하한',
                '월_추정', '화수목_추정(하루)', '금_추정', '다섯날_추정합', '나쁜날_하한_줄어든', '추정합_줄어든'])
    w.writerows(rows)
    print('CSV 씀:', OUTDIR)
