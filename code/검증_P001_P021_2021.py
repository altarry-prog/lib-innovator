#!/usr/bin/env python3
"""검증원 독립 계산: C001-04~07, C021-02.
좌표·주소는 출력하지 않는다. 행정동 경계는 vuski/admdongkor ver20261001 geojson(인자 1).
사용: python3 검증_P001_P021_2021.py <geojson경로>
"""
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import sys, csv, gzip, json, re
GEO = sys.argv[1]
ROOT = LAB_DATA
sg = {r['행정구역명']: r for r in csv.DictReader(open(f'{ROOT}/gov-lib-data/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'] == '부천시' or r['시군구'].startswith('부천')}
sgis = {r['행정구역명']: (r['행정구역코드'], int(r['인구'])) for r in csv.DictReader(open(f'{ROOT}/gov-lib-data/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천')}
print('SGIS 부천 동', len(sgis), '인구합', sum(v[1] for v in sgis.values()))

geo = json.load(open(GEO))
bd = {}
for f in geo['features']:
    p = f['properties']
    if p['sgg'] in ('41192', '41194', '41196') or p['adm_cd'].startswith(('31051', '31052', '31053')):
        bd[p['adm_nm'].split()[-1]] = (p, f['geometry'])
print('경계 부천 동', len(bd))

# ---- C021-02: 코드 연결
names_s, names_b = set(sgis), set(bd)
print('이름 집합 같음', names_s == names_b, '차', names_s ^ names_b)
pairs = {}
ok = True
for n in names_s:
    p = bd[n][0]
    pairs[n] = (sgis[n][0], p['adm_cd'], p['adm_cd2'])
    if sgis[n][0] != p['adm_cd']: ok = False
print('SGIS코드==경계 adm_cd(8자리) 전부', ok)
print('10자리 고유', len({v[2] for v in pairs.values()}), '8자리 고유', len({v[0] for v in pairs.values()}))
from collections import Counter
print('구별 SGIS 접두', Counter(v[0][:5] for v in pairs.values()), '구별 10자리 접두', Counter(v[2][:5] for v in pairs.values()))
print('접두 대응', Counter((v[0][:5], v[2][:5]) for v in pairs.values()))

# ---- 점-다각형
def ring_in(x, y, ring):
    c = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]; xj, yj = ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
        j = i
    return c
def poly_in(x, y, rings):
    if not ring_in(x, y, rings[0]): return False
    return not any(ring_in(x, y, h) for h in rings[1:])
def geom_in(x, y, g):
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    return any(poly_in(x, y, p) for p in polys)
def find(x, y):
    return [n for n, (p, g) in bd.items() if geom_in(x, y, g)]
import math
def dist_edge_m(x, y, g):
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    best = 1e18
    kx = 111320 * math.cos(math.radians(y)); ky = 110574
    for p in polys:
        for ring in p:
            for i in range(len(ring) - 1):
                ax, ay = (ring[i][0] - x) * kx, (ring[i][1] - y) * ky
                bx, by = (ring[i + 1][0] - x) * kx, (ring[i + 1][1] - y) * ky
                dx, dy = bx - ax, by - ay
                t = 0 if dx == dy == 0 else max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy)))
                best = min(best, math.hypot(ax + t * dx, ay + t * dy))
    return best

# 표준데이터 공공도서관
std = [r for r in csv.DictReader(gzip.open(f'{ROOT}/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig'))
       if '부천' in r['SIGNGU_NM'] and r['LBRRY_SE'] == '공공도서관']
print('표준 공공도서관', len(std))
loc = {}
for r in std:
    x, y = float(r['LONGITUDE']), float(r['LATITUDE'])
    h = find(x, y)
    m = re.search(r'\(([^)]+)\)\s*$', r['RDNMADR'])
    loc[r['LBRRY_NM']] = (h, m.group(1) if m else None, min(dist_edge_m(x, y, bd[n][1]) for n in h) if h else None)
print('좌표->동 1곳씩', all(len(v[0]) == 1 for v in loc.values()))
# C001-04
print('C001-04 꿈여울 동:', loc['꿈여울도서관'][0])
# 정보나루 쪽 사본 좌표(비공개) — 결론만
lj = json.load(open(_os.path.join(LAB_DATA, 'bucheon-diorama/data/libraries.json')))['libraries']
def lj_find(k):
    for l in lj:
        if k in l['name'] and l.get('lat') is not None:
            return find(l['lng'], l['lat']), l['kind']
    return None
print('C001-04 사본 꿈여울 동(2번째 좌표 출처):', lj_find('꿈여울'))
# C001-05
dongs_std = {v[0][0] for v in loc.values() if v[0]}
print('표준 16곳이 든 동 수', len(dongs_std))
pubs = [l for l in lj if l['kind'] == '공공' or l.get('kind') == 'public']
print('사본 kind 값', Counter(l['kind'] for l in lj))
extra = {}
for l in lj:
    if l['kind'] in ('public', '공공', '공공도서관') or l['kind'] == 'public':
        if l.get('lat') is None:
            extra[l['name']] = None
        else:
            extra[l['name']] = find(l['lng'], l['lat'])
miss = {k: v for k, v in extra.items() if not any(k.replace(' ', '') in s or s in k for s in loc)}
print('사본 공공 중 표준 16곳에 없는 것', miss)

# C001-05 인구
d16 = dongs_std
pop_in = sum(sgis[n][1] for n in d16); pop_out = sum(v[1] for n, v in sgis.items() if n not in d16)
print('C001-05 표준16만: 있는동', len(d16), pop_in, '없는동', 37 - len(d16), pop_out)
d_h = d16 | {'중2동'}
print('  +해밀(중2동):', len(d_h), sum(sgis[n][1] for n in d_h), 37 - len(d_h), sum(v[1] for n, v in sgis.items() if n not in d_h))
d_hm = d_h | {'상3동'}
print('  +해밀+만화(상3동):', len(d_hm), sum(sgis[n][1] for n in d_hm))
print('  100m 안 경계:', sum(1 for v in loc.values() if v[2] is not None and v[2] < 100), '곳')
# C001-07
ok = 0; bad = []
for k, (h, par, dd) in loc.items():
    # 법정동 이름 후보: 괄호 동 이름이 행정동 이름의 어간으로 시작
    stem = re.sub(r'(본)?동$|\d+동$|\d+$', '', par)
    cands = [n for n in names_s if n.startswith(stem)]
    if h[0] in cands: ok += 1
    else: bad.append((k, par, h[0]))
print('C001-07 일치', ok, '/16 어긋남', bad)
print('  역곡3동 도서관 수', sum(1 for v in loc.values() if v[0] == ['역곡3동']))
print('경계까지 거리(m) 정렬 하위 8:', sorted(round(v[2]) for v in loc.values())[:8])

# ---- C001-06 이름 규칙(어간 접두) 재계산
rows = [x for x in csv.DictReader(open(f'{ROOT}/gov-lib-data/data/chongram-lib/list.csv', encoding='utf-8-sig')) if '부천' in x['instAddr'] and x['crtrYr'] == '2023']
cand = {}
gu_only = set()
for x in rows:
    m = re.search(r'\(([^)]+)\)', x['instAddr']); d = m.group(1)
    stem = d[:-1] if d.endswith('동') else d
    c = {n for n in sgis if n.startswith(stem)}
    if not c and '오정구' in x['instAddr']:
        gu_only |= {n for n in sgis if bd[n][0]['sgg'] == '41196'}
    cand[x['lbrryNm']] = c
cs = set().union(*cand.values())
print('C001-06 확실/모호/실패', sum(len(c) == 1 for c in cand.values()), sum(len(c) > 1 for c in cand.values()), sum(len(c) == 0 for c in cand.values()))
none_gu = [n for n in sgis if n not in cs and n not in gu_only]
none_all = [n for n in sgis if n not in cs]
print('이름만(좌표 무시): 구배정시 후보없음', len(none_gu), sum(sgis[n][1] for n in none_gu), '/ 꿈여울 미연결', len(none_all), sum(sgis[n][1] for n in none_all))
r = [n for n in sgis if n not in d16]
a = sum(1 for n in r if n in cs); b = sum(1 for n in r if n not in cs and n in gu_only); c_ = sum(1 for n in r if n not in cs and n not in gu_only)
print('판정표 좌표있음', len(d16), '이름후보만', a, '구만', b, '후보없음', c_)
