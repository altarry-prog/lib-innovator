"""P014 (12-21 23:21 연구원) ① 부천 동 대표점 방식별 평일 20시 1.5km 밖 동 명단 ② 비교 도시 14곳 50m 격자 하한·추정·상한
③ 상3동 후보 1곳째가 줄이는 추정 인구를 동별로 나누기.
쓰는 법: python3 code/P014_비교도시_대표점.py <gov-lib-data> <lbrry.csv.gz> <adm.geojson>
필요: shapely 2.x, numpy. 좌표는 찍지 않는다(동 이름·인구·거리만).
"""
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import sys, csv, gzip, json, math, re, collections
import numpy as np
import shapely
from shapely.geometry import shape, Point
from shapely.ops import transform

GLD, LB, ADM = sys.argv[1:4]
CITIES = ['전주', '파주', '천안', '청주', '김해', '안산', '부천', '창원', '남양주', '성남', '평택', '화성', '시흥', '안양']
R = 6371.0088

def hav(a, b):
    (x1, y1), (x2, y2) = a, b
    p1, p2 = math.radians(y1), math.radians(y2)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(x2 - x1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))

SG = list(csv.DictReader(open(f'{GLD}/data/sgis/emd_2025.csv', encoding='utf-8-sig')))
FEAT = json.load(open(ADM, encoding='utf-8'))['features']
STD = list(csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')))

def city_rows(c):
    return {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in SG if r['시군구'].split()[0] == c + '시'}

def city_geo(c):
    return {str(f['properties']['adm_cd']): f for f in FEAT if str(f['properties'].get('sggnm', '')).split()[0:1] == [c + '시']
            or str(f['properties'].get('sggnm', '')).startswith(c + '시')}

def addr_city(r):
    a = (r['RDNMADR'] or r['LNMADR'] or '').split()
    return a[1] if len(a) > 1 else ''

def libs(c):
    rows = [r for r in STD if r['LBRRY_SE'] == '공공도서관' and (addr_city(r) == c + '시' or (r['SIGNGU_NM'] or '').split()[0:1] == [c + '시'])]
    nocoord = [r for r in rows if not (r['LATITUDE'].strip() and r['LONGITUDE'].strip())]
    named = {}
    for r in rows:   # 같은 이름(공백 뺌)은 한 곳으로, 좌표 있는 줄을 남김
        k = re.sub(r'\s', '', r['LBRRY_NM'])
        if k not in named or (not named[k]['LATITUDE'].strip() and r['LATITUDE'].strip()): named[k] = r
    use = [r for r in named.values() if r['LATITUDE'].strip() and r['LONGITUDE'].strip()]
    seen, out = set(), []
    for r in use:   # 같은 자리(경위도 소수 4자리)는 한 번만
        key = (round(float(r['LONGITUDE']), 4), round(float(r['LATITUDE']), 4))
        if key in seen: continue
        seen.add(key); out.append(r)
    rescued = sum(1 for r in nocoord if re.sub(r'\s', '', r['LBRRY_NM']) in {re.sub(r'\s', '', u['LBRRY_NM']) for u in out})
    return out, len(rows), len(nocoord), rescued

def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None

# ---------------- ② 비교 도시 ----------------
print('=== ② 비교 도시 14곳: 50m 격자, 시 안 공공도서관까지 직선거리 ===')
RES = {}
for c in CITIES:
    sg = city_rows(c); geo = city_geo(c)
    miss_g = [sg[k][0] for k in sg if k not in geo]; miss_s = [geo[k]['properties']['adm_nm'].split()[-1] for k in geo if k not in sg]
    # 코드가 안 맞으면 같은 시 안에서 동 이름(마지막 낱말)이 같은 경계로 잇는다(코드 연결 실패 수는 위에서 먼저 셈)
    byname = {geo[k]['properties']['adm_nm'].split()[-1]: geo[k] for k in geo if k not in sg}
    geo = {k: (geo[k] if k in geo else byname[sg[k][0]]) for k in sg if k in geo or sg[k][0] in byname}
    still = [sg[k][0] for k in sg if k not in geo]
    L, nrow, nnoc, resc = libs(c)
    if c == '부천':
        lon0, lat0 = 126.78, 37.50
    else:
        cs = np.vstack([shapely.get_coordinates(shape(geo[k]['geometry'])) for k in geo])
        lon0, lat0 = round(float(cs[:, 0].mean()), 2), round(float(cs[:, 1].mean()), 2)
    KX = 111320 * math.cos(math.radians(lat0)); KY = 110950.0
    f = lambda x, y, z=None: ((np.asarray(x) - lon0) * KX, (np.asarray(y) - lat0) * KY)
    LP = np.array([[(float(r['LONGITUDE']) - lon0) * KX, (float(r['LATITUDE']) - lat0) * KY] for r in L])
    for part in ('전체', '동만'):
        lo = hi = est = 0.0; nlo = nhi = 0; tot = 0; area = 0
        for k in sg:
            if part == '동만' and not sg[k][0].endswith('동'): continue
            if k not in geo: continue
            g = transform(f, shape(geo[k]['geometry']))
            x0, y0, x1, y1 = g.bounds
            xs = np.arange(math.floor(x0 / 50) * 50 + 25, x1, 50); ys = np.arange(math.floor(y0 / 50) * 50 + 25, y1, 50)
            X, Y = np.meshgrid(xs, ys); X, Y = X.ravel(), Y.ravel()
            m = shapely.contains_xy(g, X, Y); X, Y = X[m], Y[m]
            if len(X) == 0: continue
            d = np.sqrt(((X[:, None] - LP[None, :, 0]) ** 2 + (Y[:, None] - LP[None, :, 1]) ** 2)).min(1)
            fr = float((d > 1500).mean()); p = sg[k][1]; tot += p; area += len(X)
            est += fr * p
            if fr == 1: lo += p; nlo += 1
            if fr > 0: hi += p; nhi += 1
        RES[(c, part)] = (tot, nlo, int(lo), nhi, int(hi), round(est), area * 2500 / 1e6)
        head = f'{c}[{part}]: ' + (f'SGIS {len(sg)}·연결 코드 안 맞음 SGIS쪽 {len(miss_g)}{miss_g if miss_g else ""}·경계쪽 {len(miss_s)}, 이름으로도 못 이음 {still} | 공공도서관 줄 {nrow}·좌표빈줄 {nnoc}(같은 이름 다른 줄에 좌표 {resc})·계산에 쓴 곳 {len(L)} | ' if part == '전체' else '')
        print(head + f'인구 {tot:,}·격자면적 {area*2500/1e6:.1f}㎢ | 1.5km 밖 하한 {nlo}동 {int(lo):,}({lo/tot*100:.1f}%)·추정 {round(est):,}({est/tot*100:.1f}%)·상한 {nhi}동 {int(hi):,}({hi/tot*100:.1f}%)')
for part in ('전체', '동만'):
    for j, nm in ((2, '하한%'), (5, '추정%'), (4, '상한%')):
        order = sorted(CITIES, key=lambda c: RES[(c, part)][j] / RES[(c, part)][0])
        print(f'[{part}] {nm} 낮은 순:', ' > '.join(f'{c} {RES[(c, part)][j]/RES[(c, part)][0]*100:.1f}' for c in order), f'→ 부천 {order.index("부천")+1}위/14(같은 값 있으면 동률)')

# ---------------- ① 부천 대표점 방식 ----------------
print('\n=== ① 부천 동 대표점 방식별 평일 20시 1.5km 밖 동 명단 ===')
sg = city_rows('부천'); geo = city_geo('부천')
BL = [r for r in STD if r['LBRRY_SE'] == '공공도서관' and (r['RDNMADR'] or '').startswith('경기도 부천시') and r['LATITUDE'].strip()]
lat0 = 37.50; KX = 111320 * math.cos(math.radians(lat0)); KY = 110950.0
fk = lambda x, y, z=None: ((np.asarray(x) - 126.78) * KX, (np.asarray(y) - lat0) * KY)
fb = lambda x, y, z=None: (np.asarray(x) / KX + 126.78, np.asarray(y) / KY + lat0)
REP = {
    'GEOS PointOnSurface(경위도 그대로)': {k: shapely.point_on_surface(shape(geo[k]['geometry'])).coords[0] for k in sg},
    'GEOS PointOnSurface(국소평면 m)': {k: transform(fb, shapely.point_on_surface(transform(fk, shape(geo[k]['geometry'])))).coords[0] for k in sg},
}
# 우리(21시 검증원) 방식: code/검증_P001_P014_P021_2121.py rep_point 를 그대로 불러 씀
sys.argv = ['x', GLD, _os.path.join(LAB_DATA, 'culture-standard'), ADM]
import importlib.util
spec = importlib.util.spec_from_file_location('v2121', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '검증_P001_P014_P021_2121.py'))
src = open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '검증_P001_P014_P021_2121.py'), encoding='utf-8').read()
ns = {}
exec(src.split('# ---------- 원천 읽기')[0], ns)
REP['연구실 가로선(21시)'] = {k: ns['rep_point']([p for p in (geo[k]['geometry']['coordinates'] if geo[k]['geometry']['type'] == 'MultiPolygon' else [geo[k]['geometry']['coordinates']])]) for k in sg}
REP['면적중심(참고)'] = {k: ns['area_centroid'](geo[k]['geometry']['coordinates'] if geo[k]['geometry']['type'] == 'MultiPolygon' else [geo[k]['geometry']['coordinates']]) for k in sg}
def open_at(x, day):
    closed = [s.strip()[:1] for s in re.split(r'\+', x['CLOSE_DAY'] or '')]
    return day not in closed and x['WEEKDAY_OPER_OPEN_HHMM'] <= '20:00' < x['WEEKDAY_OPER_COLSE_HHMM']
for nm, rp in REP.items():
    print(f'-- {nm}')
    for day, lab_ in (('월', '월'), ('화', '화~목'), ('금', '금')):
        op = [(float(x['LONGITUDE']), float(x['LATITUDE'])) for x in BL if open_at(x, day)]
        far = sorted((sg[k][0], round(min(hav(rp[k], q) for q in op) * 1000)) for k in sg if min(hav(rp[k], q) for q in op) > 1.5)
        print(f'   {lab_}(여는 곳 {len(op)}): {len(far)}동 {sum(sg[n2k][1] for n2k in sg if sg[n2k][0] in dict(far)):,}명 · ' + ', '.join(f'{a}' for a, b in far))
    gk = [k for k in sg if sg[k][0] == '고강1동'][0]
    op = [(float(x['LONGITUDE']), float(x['LATITUDE'])) for x in BL if open_at(x, '월')]
    print(f'   (월 고강1동 {round(min(hav(rp[gk], q) for q in op)*1000)}m)')
