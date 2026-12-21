#!/usr/bin/env python3
"""P014: 부천 행정동 37곳 -> 가장 가까운 공공도서관까지 직선거리, 1.5km 안/밖 표.

사용: python3 -I P014_동별_최근접도서관.py <gov-lib-data> <culture-standard> <geojson 경로> [결과csv 경로]
  geojson 이 없으면 공개 원천에서 받는다(아래 URL, 약 35MB).

공개 원천만 쓴다(재현 가능):
 - 행정동 경계: vuski/admdongkor ver20261001 (데이터 CC BY 4.0, 원자료 SGIS 행정동 경계 공공누리 1유형, 출처표시)
   https://raw.githubusercontent.com/vuski/admdongkor/master/ver20261001/HangJeongDong_ver20261001.geojson
   경계 파일의 adm_cd(8자리)가 SGIS 행정구역코드와 같아 코드로 바로 잇는다.
 - 도서관 좌표: 전국도서관표준데이터 15013109 (culture-standard data/lbrry/latest.csv.gz, 기준 2026-06-26, 공공누리 1유형)
 - 인구: SGIS 2025 (gov-lib-data data/sgis/emd_2025.csv, 출처: 국가데이터처 SGIS)
좌표는 계산에만 쓰고 결과·출력에 싣지 않는다(도서관 이름·동 이름·거리·건수만).
'동 중심' = 동 경계 면적 중심(인구 가중 중심은 동 안 격자 인구 자료가 없어 못 씀).
"""
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import csv, gzip, json, math, os, sys, urllib.request, collections

G = sys.argv[1] if len(sys.argv) > 1 else _os.path.join(LAB_DATA, 'gov-lib-data')
S = sys.argv[2] if len(sys.argv) > 2 else _os.path.join(LAB_DATA, 'culture-standard')
GJ = sys.argv[3] if len(sys.argv) > 3 else _os.environ.get('ADMDONG_GEOJSON', 'HangJeongDong_ver20261001.geojson')
OUT = sys.argv[4] if len(sys.argv) > 4 else None
URL = 'https://raw.githubusercontent.com/vuski/admdongkor/master/ver20261001/HangJeongDong_ver20261001.geojson'
if not os.path.exists(GJ):
    os.makedirs(os.path.dirname(GJ) or '.', exist_ok=True)
    urllib.request.urlretrieve(URL, GJ)

R = 6371.0088
def hav(lon1, lat1, lon2, lat2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))
LAT0 = 37.5
KX, KY = 111.32 * math.cos(math.radians(LAT0)), 110.54   # 도 -> km (부천 근처 국소 평면)

# ---- 경계(부천 37동)
g = json.load(open(GJ, encoding='utf-8'))
feats = [f for f in g['features'] if f['properties']['sido'] == '41' and f['properties']['sggnm'].startswith('부천시')]
polys = {}   # SGIS코드 -> dict
for f in feats:
    p = f['properties']; geo = f['geometry']
    mp = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
    polys[p['adm_cd']] = dict(name=p['adm_nm'].split()[-1], gu=p['sggnm'].replace('부천시', ''), cd10=p['adm_cd2'], mp=mp)
print('경계 부천 동', len(polys), '| 시군구', collections.Counter(v['gu'] for v in polys.values()))

def ring_area_centroid(ring):
    a = cx = cy = 0.0
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i][0] * KX, ring[i][1] * KY; x2, y2 = ring[(i + 1) % n][0] * KX, ring[(i + 1) % n][1] * KY
        c = x1 * y2 - x2 * y1; a += c; cx += (x1 + x2) * c; cy += (y1 + y2) * c
    a /= 2
    return a, (cx / (6 * a) if a else 0), (cy / (6 * a) if a else 0)
def centroid(mp):
    A = X = Y = 0.0
    for poly in mp:
        for k, ring in enumerate(poly):
            a, cx, cy = ring_area_centroid(ring); a = abs(a) * (1 if k == 0 else -1)
            A += a; X += a * cx; Y += a * cy
    return X / A / KX, Y / A / KY, A     # lon, lat, 면적 km2
def inring(x, y, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i][:2]; x2, y2 = ring[(i + 1) % n][:2]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
def inpoly(x, y, mp):
    return any(inring(x, y, poly[0]) and not any(inring(x, y, h) for h in poly[1:]) for poly in mp)
def dist_to_poly_km(x, y, mp):
    """점에서 동 경계(바깥 테두리)까지 최단 거리 km, 점이 안에 있으면 0"""
    if inpoly(x, y, mp): return 0.0
    best = 1e18
    for poly in mp:
        ring = poly[0]
        for i in range(len(ring)):
            ax, ay = ring[i][0] * KX, ring[i][1] * KY; bx, by = ring[(i + 1) % len(ring)][0] * KX, ring[(i + 1) % len(ring)][1] * KY
            px, py = x * KX, y * KY; qx, qy = bx - ax, by - ay; L = qx * qx + qy * qy
            t = 0 if L == 0 else max(0, min(1, ((px - ax) * qx + (py - ay) * qy) / L))
            best = min(best, math.hypot(px - ax - t * qx, py - ay - t * qy))
    return best
for cd, v in polys.items():
    v['lon'], v['lat'], v['area'] = centroid(v['mp'])
    v['cent_in'] = inpoly(v['lon'], v['lat'], v['mp'])
print('면적 중심이 동 경계 밖인 동:', [v['name'] for v in polys.values() if not v['cent_in']], '| 부천 면적 합 km2', round(sum(v['area'] for v in polys.values()), 1))

# ---- 인구 SGIS 2025
pop = {}
for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')):
    if r['시군구'].startswith('부천시'): pop[r['행정구역코드']] = (r['행정구역명'], int(r['인구']))
print('SGIS 부천 동', len(pop), '합', sum(v[1] for v in pop.values()), '| 코드 집합이 경계와 같음', set(pop) == set(polys), '| 이름 같음', all(pop[c][0] == polys[c]['name'] for c in pop if c in polys))

# ---- 도서관 좌표(표준데이터)
rows = list(csv.DictReader(gzip.open(f'{S}/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
PUB = ('공공도서관', '어린이도서관', '장애인도서관')
def ll(r):
    try: return float(r['LONGITUDE']), float(r['LATITUDE'])
    except ValueError: return None
bc = [(r['LBRRY_NM'], ll(r)) for r in rows if r['RDNMADR'].startswith('경기도 부천시') and r['LBRRY_SE'] == '공공도서관']
print('표준데이터 부천 공공도서관', len(bc), '| 좌표 있음', sum(1 for n, c in bc if c), '| 기준일', {r['REFERENCE_DATE'] for r in rows if r['RDNMADR'].startswith('경기도 부천시') and r['LBRRY_SE'] == '공공도서관'})
bc = [(n, c) for n, c in bc if c]
bcn = {n for n, c in bc}
# 부천 밖(주변 도시 등): 공공·어린이·장애인도서관 중 좌표 있는 것(부천 것 제외), 부천 중심 15km 안
allc = [(r['LBRRY_NM'], ll(r), r['RDNMADR']) for r in rows if r['LBRRY_SE'] in PUB and ll(r) and not r['RDNMADR'].startswith('경기도 부천시')]
cx0 = sum(v['lon'] for v in polys.values()) / 37; cy0 = sum(v['lat'] for v in polys.values()) / 37
near_out = [(n, c) for n, c, a in allc if hav(cx0, cy0, *c) < 15]
print('부천 밖 후보(공공·어린이·장애인, 좌표 있음, 부천 중심 15km 안):', len(near_out))

# 총람 18곳 대조(알려진 값 재현)
ch = [r for r in csv.DictReader(open(f'{G}/data/chongram-lib/list.csv', encoding='utf-8-sig')) if r['sggCd'] == '41190']
cn = [r['lbrryNm'] for r in ch]
ours = {n.replace('부천시립', '') for n in bcn}
miss = [n for n in cn if n.replace('부천시립', '') not in ours]
print('총람(기준 2023) 부천 공공도서관', len(cn), '| 표준 좌표로 계산에 든 곳', len(bc), '| 총람에만 있어 못 든 곳:', miss, '| 표준에만 있는 곳:', [n for n in ours if n not in {c.replace('부천시립', '') for c in cn}])

# 위치 미확정 2곳이 들어갈 수 있는 동(총람 주소의 법정동에서 정해지는 후보): 해밀(중동)->중동·중1~4동, 만화(상동)->상동·상1~3동
CAND = {'해밀도서관': ['중동', '중1동', '중2동', '중3동', '중4동'], '만화도서관': ['상동', '상1동', '상2동', '상3동']}
byname = {v['name']: cd for cd, v in polys.items()}

# ---- 동별 계산
def nearest(lon, lat, libs):
    best = (1e9, None)
    for n, (x, y) in libs:
        d = hav(lon, lat, x, y)
        if d < best[0]: best = (d, n)
    return best
STEP = 0.1   # 면적 비율용 격자 100 m
rows_out = []
for cd in sorted(polys):
    v = polys[cd]; lon, lat = v['lon'], v['lat']
    d_bc, n_bc = nearest(lon, lat, bc)
    d_all, n_all = nearest(lon, lat, bc + near_out)
    xs = [p[0] for poly in v['mp'] for p in poly[0]]; ys = [p[1] for poly in v['mp'] for p in poly[0]]
    tot = 0; c15 = 0
    x = min(xs)
    while x <= max(xs):
        y = min(ys)
        while y <= max(ys):
            if inpoly(x, y, v['mp']):
                tot += 1
                d, _ = nearest(x, y, bc)
                c15 += d <= 1.5
            y += STEP / KY
        x += STEP / KX
    d_unk = min(dist_to_poly_km(lon, lat, polys[byname[n]]['mp']) for cand in CAND.values() for n in cand)
    rows_out.append(dict(cd=cd, name=v['name'], gu=v['gu'], cd10=v['cd10'], pop=pop[cd][1], d=d_bc, lib=n_bc, d_all=d_all, lib_all=n_all,
                         a15=c15 / tot, d_unk=d_unk, area=v['area']))
rows_out.sort(key=lambda r: r['cd'])

def thr(t, key='d'):
    out = [r for r in rows_out if r[key] > t]
    return len(out), sum(r['pop'] for r in out)
TOT = sum(r['pop'] for r in rows_out)
print('\n부천 인구 합(SGIS 2025)', TOT)
print('--- 동 중심 -> 부천 공공도서관(표준 좌표) 최근접 직선거리')
for t in (1.0, 1.5, 2.0):
    n, p = thr(t); print(f'  {t}km 밖: {n}동, {p}명 ({p / TOT:.1%})')
print('--- 부천 밖(주변 도시 도서관 포함)까지 보면')
for t in (1.0, 1.5, 2.0):
    n, p = thr(t, 'd_all'); print(f'  {t}km 밖: {n}동, {p}명 ({p / TOT:.1%})')
flip = [r['name'] for r in rows_out if r['d'] > 1.5 and r['d_all'] <= 1.5]
print('  부천 안만 보면 밖인데 주변 도시 도서관 포함하면 안인 동:', flip)
print('--- 위치 미확정 2곳(해밀·만화)이 후보 동 어디에든 있을 때 최선이 1.5km 안이 되는 밖 동:', [r['name'] for r in rows_out if r['d'] > 1.5 and r['d_unk'] <= 1.5])
outs = sorted([r for r in rows_out if r['d'] > 1.5], key=lambda r: -r['pop'])
print('먼 동 3곳:', [(r['name'], round(r['d'], 1), r['pop']) for r in sorted(rows_out, key=lambda r: -r['d'])[:3]])
print('밖 동(인구순):', [(r['name'], round(r['d'], 1), r['pop'], f"면적안{r['a15'] * 100:.0f}%") for r in outs])
print('면적 비율(동 안 100 m 격자 중 부천 도서관 1.5km 안) 100%인 동 수', sum(1 for r in rows_out if r['a15'] > 0.995), '| 0%인 동', [r['name'] for r in rows_out if r['a15'] < 0.005])
print('안 동 중 면적 비율 50% 미만:', [(r['name'], round(r['a15'] * 100)) for r in rows_out if r['d'] <= 1.5 and r['a15'] < 0.5])

# 탐욕 배치(탐색용·추정): 후보 = 37동 중심점, 새 도서관을 하나씩 더해 1.5km 밖 인구를 가장 줄이는 곳 (좌표는 안 찍음)
print('\n--- 탐욕 배치(추정): 새 도서관을 동 중심점에 1~4곳 둘 때 1.5km 밖 인구')
libs = list(bc); picks = []
for k in range(4):
    best = None
    for c in polys:
        L = libs + [('후보', (polys[c]['lon'], polys[c]['lat']))]
        o = {r['cd'] for r in rows_out if nearest(polys[r['cd']]['lon'], polys[r['cd']]['lat'], L)[0] > 1.5}
        s = sum(pop[x][1] for x in o)
        if best is None or s < best[0]: best = (s, c, o)
    libs.append(('후보', (polys[best[1]]['lon'], polys[best[1]]['lat'])))
    picks.append((polys[best[1]]['name'], len(best[2]), best[0]))
    print(f'  {k + 1}곳째: {picks[-1][0]} 중심 -> 1.5km 밖 {picks[-1][1]}동, {picks[-1][2]}명')
    if best[0] == 0: break

# 민감도: '중심'을 다른 방식(경계 꼭짓점 평균)으로 잡으면 1.5km 밖 동이 바뀌나? / 1.3~1.7km 경계선 근처 동
alt = []
for r in rows_out:
    pts = [pt for poly in polys[r['cd']]['mp'] for pt in poly[0]]
    ax, ay = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    alt.append((r['name'], nearest(ax, ay, bc)[0]))
print('\n민감도(꼭짓점 평균 중심) 1.5km 밖:', [(n, round(d, 1)) for n, d in alt if d > 1.5], '| 1.0km 밖 동 수', sum(1 for n, d in alt if d > 1.0), '| 2.0km 밖', sum(1 for n, d in alt if d > 2.0))
print('1.3~1.7km 사이(경계선 근처) 동:', [(r['name'], round(r['d'], 2)) for r in rows_out if 1.3 <= r['d'] <= 1.7])
print('1.0km 밖 동:', [(r['name'], round(r['d'], 2), r['pop']) for r in sorted(rows_out, key=lambda r: -r['d']) if r['d'] > 1.0])
if OUT:
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['행정동', '구', 'SGIS행정동코드', '행정기관코드', '최근접 공공도서관(부천)', '거리km(동중심, 부천 도서관)', '1.5km 안', '1km 안', '2km 안',
                    '인구(SGIS 2025)', '동 면적 중 1.5km 안 비율%', '주변 도시 포함 최근접', '거리km(주변 도시 포함)', '1.5km 안(주변 도시 포함)', '미확정 2곳 때문에 바뀔 수 있음'])
        for r in sorted(rows_out, key=lambda r: -r['d']):
            w.writerow([r['name'], r['gu'], r['cd'], r['cd10'], r['lib'], f"{r['d']:.1f}", '안' if r['d'] <= 1.5 else '밖', '안' if r['d'] <= 1.0 else '밖', '안' if r['d'] <= 2.0 else '밖',
                        r['pop'], f"{r['a15'] * 100:.0f}", r['lib_all'], f"{r['d_all']:.1f}", '안' if r['d_all'] <= 1.5 else '밖',
                        '예' if (r['d'] > 1.5 and r['d_unk'] <= 1.5) else ''])
    print('쓴 파일', OUT)
