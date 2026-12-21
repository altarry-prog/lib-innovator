#!/usr/bin/env python3
"""P014 v3 — 격자 없이 다시 잰 '도서관에서 먼 곳'(C014-06~09 → C014-14~).

P032 v2(code/P032_경계거리.py)의 정의를 그대로 쓴다. 격자 원점 문제(아스트라 2313, C032-04 철회)를 없애려고 격자를 쓰지 않는다.
  좌표     : 모두 EPSG:5179(미터), pyproj always_xy 로 EPSG:4326 → EPSG:5179
  동       : vuski/admdongkor ver20261001 HangJeongDong_ver20261001.geojson 중 adm_cd 가 SGIS emd_2025.csv 부천 37동 코드와 같은 것
  도서관   : 전국도서관표준데이터(culture-standard data/lbrry/latest.csv.gz) LBRRY_SE='공공도서관' 이고 RDNMADR 이 '경기도 부천시'로 시작하는 16줄
  이웃 도서관(C014-07 대응): LBRRY_SE ∈ {공공,어린이,장애인}도서관, RDNMADR 에 '부천시' 없음, 좌표 있음,
             경위도 (126.78, 37.50) 의 EPSG:5179 점에서 15km 안, EPSG:5179 좌표를 10m 로 반올림해 같은 자리는 한 번만
  하한     : min_관 distance(동 다각형, 관 점) > T  (shapely distance, 관이 동 안이면 0) → 동 전체가 밖
  상한     : 동 다각형 − ∪ T 원(buffer quad_segs=256) 의 넓이 > 1㎡ → 일부라도 밖
  추정     : Σ 동 인구 × 남은 넓이 / 동 넓이 (면적 균등 가정 = 추정)
  평일 20시: P032 table('열람실(표준)') 과 같다 — CLOSE_DAY 를 '국가지정공휴일' 앞에서 자르고 '+' 로 나눈 한 글자 요일이 휴관,
             WEEKDAY_OPER_OPEN_HHMM ≤ 20:00 < WEEKDAY_OPER_COLSE_HHMM
  후보지   : 목표 = 새 원(반경 T) 하나가 덮는 '밖 추정 인구' = Σ_동 넓이(새 원 ∩ 남은 조각_동) × 동 인구/동 넓이 (면적 균등 가정, 추정)
             중심은 부천 37동 합집합 안. 1단계 100m 격자(원점을 0~100m 사이 여러 개로 흔듦) → 상위 점 둘레 10m 격자로 다듬기.
             원점마다 최선 중심이 든 동, 덮는 추정 인구의 범위, 최선의 99% 이상인 중심들이 든 동을 적는다. 탐욕 2곳째까지.
쓰는 법: python3 -I code/P014_경계거리_v3.py <gov-lib-data> <lbrry latest.csv.gz> <geojson> [CSV 폴더]
좌표는 찍지 않는다.
"""
import sys, os, csv, json, gzip
import warnings; warnings.filterwarnings('ignore')
import numpy as np
import shapely
from shapely.geometry import shape, Point
from shapely.ops import transform, unary_union
from pyproj import Transformer

G, LB, ADM = sys.argv[1:4]
OUTDIR = sys.argv[4] if len(sys.argv) > 4 else None
QS = 256
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform

sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {}
for f in json.load(open(ADM))['features']:
    k = str(f['properties'].get('adm_cd', ''))
    if k in sg: geo[k] = transform(tr, shape(f['geometry']))
assert len(geo) == 37 == len(sg)
keys = sorted(geo); POLY = [geo[k] for k in keys]; AREA = np.array([p.area for p in POLY])
POP = np.array([sg[k][1] for k in keys], dtype=float); DN = [sg[k][0] for k in keys]; TOT = POP.sum()
DENS = POP / AREA
CITY = unary_union(POLY)
print(f'[재현] 37동 인구 {int(TOT):,} · 동 넓이 합 {AREA.sum()/1e6:.3f}㎢ · 합집합 {CITY.area/1e6:.3f}㎢ (EPSG:5179) — 부천시 공식 면적 53.4㎢ 와 비교')

DAYS = '월화수목금토일'
def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None
def closed_days(s): return {t for t in s.split('국가지정공휴일')[0].split('+') if t in DAYS and len(t) == 1}
O = Point(tr(126.78, 37.50))
libs, nb, seen = [], [], set()
for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')):
    if r['LBRRY_SE'] == '공공도서관' and r['RDNMADR'].startswith('경기도 부천시'):
        libs.append(dict(name=r['LBRRY_NM'], p=Point(tr(float(r['LONGITUDE']), float(r['LATITUDE']))),
                         wk=(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])), close=closed_days(r['CLOSE_DAY'])))
    elif r['LBRRY_SE'] in ('공공도서관', '어린이도서관', '장애인도서관') and '부천시' not in r['RDNMADR'] and r['LATITUDE'] and r['LONGITUDE']:
        p = Point(tr(float(r['LONGITUDE']), float(r['LATITUDE'])))
        if p.distance(O) < 15000:
            key = (round(p.x, -1), round(p.y, -1))
            if key not in seen: seen.add(key); nb.append(p)
assert len(libs) == 16
print(f'[재현] 표준데이터 부천 공공도서관 {len(libs)}곳 · 이웃 도시(15km 안, 같은 자리 한 번만) {len(nb)}곳')

def metric(pts, T):
    D = np.array([[p.distance(q) for q in pts] for p in POLY]).min(axis=1)
    U = unary_union([q.buffer(T, quad_segs=QS) for q in pts])
    rest = [POLY[j].difference(U) if D[j] <= T else POLY[j] for j in range(37)]
    oa = np.array([g.area for g in rest]); lo = D > T; hi = oa > 1.0
    return dict(lo=lo, hi=hi, nlo=int(lo.sum()), plo=int(POP[lo].sum()), nhi=int(hi.sum()), phi=int(POP[hi].sum()),
                est=float((oa / AREA * POP).sum()), fr=oa / AREA, rest=rest, nhi0=int((oa > 0).sum()), nhi100=int((oa > 100).sum()))

B = [L['p'] for L in libs]
SC = {}
print('\n=== 부천 16곳 · 이웃 포함 (C014-06·07 대응) ===')
for lab, pts in (('부천 16곳', B), ('부천 16곳+이웃', B + nb)):
    for T in (1000, 1500):
        r = metric(pts, T); SC[(lab, T)] = r
        print(f'[{lab} {T/1000:.1f}km] 하한 {r["nlo"]}동 {r["plo"]:,} · 추정 {round(r["est"]):,}({100*r["est"]/TOT:.1f}%) · 상한 {r["nhi"]}동 {r["phi"]:,} (>0㎡ {r["nhi0"]}동, >100㎡ {r["nhi100"]}동)')
        print('   하한 동:', ' '.join(DN[j] for j in range(37) if r['lo'][j]) or '없음')
        print('   상한 동:', ' '.join(DN[j] for j in range(37) if r['hi'][j]))

print('\n=== 평일 20시 (C014-08 대응, 열람실(표준) 시간표) ===')
for d in '월금':
    op = [L['p'] for L in libs if d not in L['close'] and L['wk'][0] is not None and L['wk'][1] is not None and L['wk'][0] <= 1200 < L['wk'][1]]
    r = metric(op, 1500); SC[(f'{d} 20시', 1500)] = r
    print(f'[{d} 20시 여는 {len(op)}곳] 하한 {r["nlo"]}동 {r["plo"]:,} · 추정 {round(r["est"]):,} · 상한 {r["nhi"]}동 {r["phi"]:,}')
    print('   하한 동:', ' '.join(DN[j] for j in range(37) if r['lo'][j]))

# ---------- 후보지 ----------
def covered(centers, T, pieces, dens):
    """centers: (N,2) → 각 중심 원이 덮는 추정 인구(N,), 동별(N,M)"""
    circ = shapely.buffer(shapely.points(centers), T, quad_segs=64)
    inter = shapely.area(shapely.intersection(circ[:, None], pieces[None, :]))
    w = inter * dens[None, :]
    return w.sum(axis=1), w
CITYP = shapely.prepare(CITY) or CITY
xmin, ymin, xmax, ymax = CITY.bounds
def inside(c): return shapely.contains_xy(CITY, c[:, 0], c[:, 1])
def dong_of(c):
    for j, p in enumerate(POLY):
        if p.covers(Point(c)): return DN[j]
    return '?'
OFFS = [(0, 0), (50, 50), (25, 75), (75, 25), (10, 60), (60, 10), (40, 90), (90, 40)]
def best_site(rest, T):
    idx = [j for j in range(37) if rest[j].area > 1.0]
    pieces = np.array([rest[j] for j in idx], dtype=object); dens = DENS[idx]
    res = []
    for ox, oy in OFFS:
        xs = np.arange(xmin - 100 + ox, xmax + 100, 100.0); ys = np.arange(ymin - 100 + oy, ymax + 100, 100.0)
        c = np.array([(x, y) for x in xs for y in ys]); c = c[inside(c)]
        v, _ = covered(c, T, pieces, dens)
        top = c[np.argsort(-v)[:5]]
        fine = np.concatenate([np.array([(x + dx, y + dy) for dx in np.arange(-100, 101, 10.0) for dy in np.arange(-100, 101, 10.0)]) for x, y in top])
        fine = fine[inside(fine)]
        fv, fw = covered(fine, T, pieces, dens)
        i = int(np.argmax(fv))
        near = fine[fv >= 0.99 * fv[i]]
        res.append(dict(c=fine[i], v=float(fv[i]), w=fw[i], dong=dong_of(fine[i]), near={dong_of(q) for q in near[:: max(1, len(near) // 40)]}))
    return res, idx

OUTROWS = []
for T in (1500, 1000):
    rest = list(SC[('부천 16곳', T)]['rest']); base = SC[('부천 16곳', T)]['est']
    line = f'[후보지 {T/1000:.1f}km] 지금 추정 {round(base):,}'
    for step in (1, 2):
        res, idx = best_site(rest, T)
        vs = [r['v'] for r in res]; ds = sorted({r['dong'] for r in res}); nears = sorted(set().union(*[r['near'] for r in res]))
        b = max(res, key=lambda r: r['v'])
        share = sorted(((DN[idx[m]], b['w'][m]) for m in range(len(idx)) if b['w'][m] >= 1), key=lambda t: -t[1])
        print(f'[{T/1000:.1f}km {step}곳째] 원점 {len(OFFS)}개 최선 중심이 든 동: {", ".join(ds)} · 덮는 밖 추정 인구 {round(min(vs)):,}~{round(max(vs)):,} · 99% 안 중심이 든 동: {", ".join(nears)}')
        print('   가장 큰 값의 동별 몫:', ' · '.join(f'{n} {round(w):,}' for n, w in share))
        OUTROWS.append([f'{T/1000:.1f}km', f'{step}곳째', '/'.join(ds), round(min(vs)), round(max(vs)), '/'.join(nears),
                        ' · '.join(f'{n} {round(w)}' for n, w in share), round(base - max(vs))])
        base -= b['v']; line += f' → {step}곳째 {"/".join(ds)} 안 {round(base):,}'
        circ = b['c']; U = Point(circ).buffer(T, quad_segs=QS)
        rest = [g.difference(U) for g in rest]
    print(line)

if OUTDIR:
    os.makedirs(OUTDIR, exist_ok=True)
    old = {}
    try:
        for r in csv.DictReader(open(f'{OUTDIR}/동별_면적표본_v2.csv', encoding='utf-8-sig')): old[r['행정동']] = r
    except FileNotFoundError: pass
    w = csv.writer(open(f'{OUTDIR}/P014_v3_동별_경계거리.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['행정동', '인구_SGIS2025', '1.0km밖_넓이비율_v3', '1.0km_판정_v3', '1.5km밖_넓이비율_v3', '1.5km_판정_v3',
                '1.5km밖_추정인구_v3', '1.0km밖_비율_50m격자(v2)', '1.5km밖_비율_50m격자(v2)'])
    def jud(r, j): return '밖(동 전체)' if r['lo'][j] else ('일부 밖' if r['hi'][j] else '안')
    for j in range(37):
        a, b = SC[('부천 16곳', 1000)], SC[('부천 16곳', 1500)]; o = old.get(DN[j], {})
        w.writerow([DN[j], int(POP[j]), round(float(a['fr'][j]), 4), jud(a, j), round(float(b['fr'][j]), 4), jud(b, j),
                    round(float(b['fr'][j] * POP[j])), o.get('1.0km밖_면적비율', ''), o.get('1.5km밖_면적비율', '')])
    w = csv.writer(open(f'{OUTDIR}/P014_v3_후보지.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['기준', '순서', '최선중심이_든_동(원점8개)', '덮는_밖추정인구_최소', '덮는_밖추정인구_최대', '최선99%안_중심이_든_동', '최선값의_동별몫', '고른뒤_남는_추정인구']); w.writerows(OUTROWS)
    print('CSV 씀:', OUTDIR)
