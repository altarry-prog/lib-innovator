#!/usr/bin/env python3
"""P014 방법 v2(심화 12-21 21:25): 동 중심점 한 점 대신 동 안을 50m 격자로 채워
 ① 확실한 하한·상한(동 전체가 밖 / 일부라도 밖) ② 면적 균등 가정 추정 ③ 격자 후보지 탐욕 선택 ④ 요일(평일 20시) 시나리오.
쓰는 법: python3 code/P014_면적표본_후보지.py <gov-lib-data> <lbrry.csv.gz> <adm.geojson> [결과 csv]
좌표는 찍지 않는다(후보지는 '어느 동 안'으로만)."""
import sys, csv, json, gzip, math, collections
G, LB, ADM = sys.argv[1:4]; OUT = sys.argv[4] if len(sys.argv) > 4 else None
STEP = 50.0; LAT0 = 37.50; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110950.0
def xy(lon, lat): return ((lon - 126.78) * KX, (lat - LAT0) * KY)
def pip(x, y, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]; x2, y2 = ring[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
TOT = sum(v[1] for v in sg.values())
dong = {}
for f in json.load(open(ADM))['features']:
    k = str(f['properties'].get('adm_cd', ''))
    if k in sg:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        dong[k] = [[[xy(*p[:2]) for p in ring] for ring in poly] for poly in polys]
assert len(dong) == 37
pts = collections.defaultdict(list)   # 동 -> 격자점
for k, polys in dong.items():
    xs = [p[0] for poly in polys for p in poly[0]]; ys = [p[1] for poly in polys for p in poly[0]]
    x = math.floor(min(xs) / STEP) * STEP + STEP / 2
    while x < max(xs):
        y = math.floor(min(ys) / STEP) * STEP + STEP / 2
        while y < max(ys):
            if any(pip(x, y, poly[0]) and not any(pip(x, y, h) for h in poly[1:]) for poly in polys): pts[k].append((x, y))
            y += STEP
        x += STEP
print('격자점', sum(len(v) for v in pts.values()), '(50m) · 면적 km2', round(sum(len(v) for v in pts.values()) * STEP * STEP / 1e6, 2))
rows = [r for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')) if r['LATITUDE'] and r['LONGITUDE']]
def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None
bc, nb = [], []; seen = set()
for r in rows:
    p = xy(float(r['LONGITUDE']), float(r['LATITUDE']))
    if r['LBRRY_SE'] == '공공도서관' and r['RDNMADR'].startswith('경기도 부천시'):
        o, c = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])
        bc.append(dict(p=p, name=r['LBRRY_NM'], eve=(o is not None and c is not None and o <= 1200 < c), close=r['CLOSE_DAY']))
    elif r['LBRRY_SE'] in ('공공도서관', '어린이도서관', '장애인도서관') and '부천시' not in r['RDNMADR'] and math.hypot(*p) < 15000:
        key = (round(p[0], -1), round(p[1], -1))
        if key not in seen: seen.add(key); nb.append(dict(p=p))
print('부천 공공', len(bc), '· 이웃 도시(15km 안, 같은 자리 한 번만)', len(nb))
def near(pt, sites): return min(math.hypot(pt[0] - s[0], pt[1] - s[1]) for s in sites)
def summary(sites, label, thr=(1000, 1500, 2000), dump=None):
    out = []
    for T in thr:
        lo = hi = est = 0.0; nlo = nhi = 0
        for k, P in pts.items():
            far = sum(1 for q in P if D[label][k][P.index(q)] > T) if False else sum(1 for d in D[label][k] if d > T)
            fr = far / len(P); est += fr * sg[k][1]
            if fr == 1: lo += sg[k][1]; nlo += 1
            if fr > 0: hi += sg[k][1]; nhi += 1
        out.append((T, nlo, int(lo), nhi, int(hi), round(est), round(100 * est / TOT, 1)))
    return out
D = {}
def calc(label, sites):
    D[label] = {k: [near(q, sites) for q in P] for k, P in pts.items()}
    for T, nlo, lo, nhi, hi, est, pc in summary(sites, label):
        print(f'[{label}] {T/1000:.1f}km 밖: 동 전체가 밖 {nlo}동 {lo:,}명(확실한 하한) · 일부라도 밖 {nhi}동 {hi:,}명(상한) · 면적 균등 추정 {est:,}명({pc}%)')
    m = sum(sum(v) / len(v) * sg[k][1] for k, v in D[label].items()) / TOT
    print(f'   인구 가중 평균 직선거리(면적 균등) {m/1000:.2f}km')
B = [s['p'] for s in bc]
calc('부천 16곳', B)
calc('부천 16곳+이웃 도시', B + [s['p'] for s in nb])
for day in '월금':
    op = [s['p'] for s in bc if s['eve'] and day not in s['close']]
    print(f'{day}요일 20시 시간표상 여는 곳', len(op)); calc(f'{day} 20시', op)
# 동별 표(좌표 없음)
if OUT:
    w = csv.writer(open(OUT, 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['SGIS코드', '행정동', '인구_SGIS2025', '격자점수', '1.0km밖_면적비율', '1.5km밖_면적비율', '1.5km밖_추정인구_면적균등', '가장먼점_km', '가장가까운점_km'])
    for k in sorted(sg):
        d = D['부천 16곳'][k]; f10 = sum(1 for v in d if v > 1000) / len(d); f15 = sum(1 for v in d if v > 1500) / len(d)
        w.writerow([k, sg[k][0], sg[k][1], len(d), round(f10, 3), round(f15, 3), round(f15 * sg[k][1]), round(max(d) / 1000, 2), round(min(d) / 1000, 2)])
# 후보지: 부천 안 250m 격자, 목표 = 1.5km 밖 추정 인구 최소(탐욕), 동점이면 평균거리
allp = [(k, i, q) for k, P in pts.items() for i, q in enumerate(P)]
wt = {k: sg[k][1] / len(P) for k, P in pts.items()}
cand = [(k, q) for k, i, q in allp if (round(q[0] / STEP - .5) % 5 == 0 and round(q[1] / STEP - .5) % 5 == 0)]
print('후보지(250m 격자)', len(cand))
for obj, T in (('1.5km 밖 인구', 1500), ('1.0km 밖 인구', 1000)):
    cur = {k: list(v) for k, v in D['부천 16곳'].items()}
    base = sum(wt[k] for k, v in cur.items() for d in v if d > T); line = [f'{round(base):,}']
    for step in range(3):
        best = None
        for ck, c in cand:
            gain = 0.0
            for k, P in pts.items():
                cv = cur[k]; w_ = wt[k]
                for i, q in enumerate(P):
                    if cv[i] > T and math.hypot(q[0] - c[0], q[1] - c[1]) <= T: gain += w_
            if best is None or gain > best[0]: best = (gain, ck, c)
        gain, ck, c = best
        for k, P in pts.items(): cur[k] = [min(cur[k][i], math.hypot(q[0] - c[0], q[1] - c[1])) for i, q in enumerate(P)]
        base -= gain; line.append(f'{step+1}곳째 {sg[ck][0]} 안 → {round(base):,}')
    print(f'[후보지·{obj} 최소(탐욕, 면적 균등 추정)]', ' / '.join(line))
