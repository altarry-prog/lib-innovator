#!/usr/bin/env python3
"""P049 — 표준 평일 운영시간 기준, 평일 20시 빈틈(하한)을 도시끼리 견준다. 정의는 lab/board/P049/본추정_정의.md.
쓰는 법: python3 code/P049_전국밤빈틈.py <gov-lib-data> <geojson> <CSV 폴더>
(lbrry 위치는 code/P044_둘째바퀴.py 의 CULTURE_STANDARD 환경변수) 좌표는 찍지 않는다.
"""
import sys, os, csv, json, collections
import numpy as np
from shapely import STRtree, distance
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P044_둘째바퀴 import load, dedup, coord
from P044_휴관일풀기 import closed_on
G, ADM, OUT = sys.argv[1:4]
T = 1500.0; WD = '월화수목금'; M = 20 * 60
C14 = ['창원시', '화성시', '성남시', '청주시', '부천시', '남양주시', '천안시', '전주시', '안산시', '평택시', '안양시', '김해시', '파주시', '시흥시']
BIG = ['수원시', '용인시', '고양시']   # 100만 이상 일반시(창원·화성은 C14 에) — 참고
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform

def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None

# --- 도서관 ---
raw = load(); D = dedup(raw)
key = lambda r: (r['_k'], r['LBRRY_NM'].replace(' ', ''))
alt = {}
for r in raw:
    if coord(r) and (key(r) not in alt or r['REFERENCE_DATE'] > alt[key(r)]['REFERENCE_DATE']): alt[key(r)] = r
LIB = []; nocoord = collections.Counter(); borrowed = collections.Counter()
for r in D:
    c = coord(r)
    if not c and key(r) in alt: c = coord(alt[key(r)]); borrowed[r['_k']] += 1
    if not c: nocoord[r['_k']] += 1; continue
    o, e = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])
    LIB.append(dict(k=r['_k'], p=Point(tr(c[1], c[0])), at20=o is not None and e is not None and o <= M < e, c=r['_p']))
print(f'공공 {len(raw)}줄 → {len(D)}관, 좌표 빌림 {sum(borrowed.values())} · 좌표 없어 뺌 {sum(nocoord.values())} · 20시 여는 관(휴관 안 봄) {sum(L["at20"] for L in LIB)}')
def opened(L, d, w=None):
    if not L['at20']: return False
    return d not in L['c']['매주'] if w is None else closed_on(L['c'], d, w) is not True

# --- 동 잇기(C014-18 규칙) ---
SG = list(csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')))
FEAT = json.load(open(ADM, encoding='utf-8'))['features']
def link(city):
    sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in SG if r['시군구'].split()[0] == city}
    gf = {str(f['properties']['adm_cd']): f for f in FEAT if str(f['properties'].get('sggnm', '')).startswith(city)}
    nm = lambda k: gf[k]['properties']['adm_nm'].split()[-1]
    L = {k: k for k in sg if k in gf and nm(k) == sg[k][0]}; used = set(L.values()); n1 = len(L)
    free = {nm(k): k for k in gf if k not in used}; drop = []
    for k in sg:
        if k in L: continue
        if sg[k][0] in free: L[k] = free.pop(sg[k][0])
        else: drop.append(sg[k][0])
    ks = sorted(L)
    return [sg[k][0] for k in ks], np.array([sg[k][1] for k in ks], float), [transform(tr, shape(gf[L[k]]['geometry'])) for k in ks], n1, drop

def gap(polys, pop, libs):
    if not libs: return pop.sum(), np.ones(len(pop), bool)
    lo = STRtree([L['p'] for L in libs]).query_nearest(polys, return_distance=True, all_matches=False)
    d = np.full(len(polys), np.inf); d[lo[0][0]] = lo[1]
    m = d > T; return pop[m].sum(), m
def worst(polys, pop, libs, weeks=False):
    slots = [(d, w) for d in WD for w in (range(1, 6) if weeks else [None])]
    v = [gap(polys, pop, [L for L in libs if opened(L, *s)]) for s in slots]
    i = max(range(len(v)), key=lambda j: (v[j][0], -j)); return slots, v, i

rows = []
for city in C14 + BIG:
    nm, pop, polys, n1, drop = link(city); tot = pop.sum()
    own = [L for L in LIB if L['k'][1] == city]; ks = {L['k'] for L in own}; assert len(ks) == 1, ks
    k = next(iter(ks))
    s, v, i = worst(polys, pop, own); s1, v1, i1 = worst(polys, pop, own, True); s2, v2, i2 = worst(polys, pop, LIB)
    m = v[i][1]; em = np.array([not n.endswith('동') for n in nm])
    rows.append(dict(시=city, 군='14곳' if city in C14 else '참고(100만 이상)', 동수=len(nm), 이름으로_이은_동=len(nm) - n1, 빠진_동=len(drop), 인구_SGIS2025=int(tot), 공공관=len(own), 좌표없어_뺀_관=nocoord[k],
        평일20시_여는관_휴관안봄=sum(L['at20'] for L in own), 일부주휴관_관=sum(bool(L['c']['일부주']) for L in own),
        **{f'빈틈_{d}': int(v[j][0]) for j, d in enumerate(WD)}, 가장나쁜날=WD[i], 빈틈인구=int(v[i][0]), 빈틈_동수=int(m.sum()), 그중_읍면인구=int(pop[m & em].sum()), _r=v[i][0] / tot,
        민1_날=f'{s1[i1][0]}{s1[i1][1]}주', 민1_인구=int(v1[i1][0]), _r1=v1[i1][0] / tot, 민2_날=s2[i2][0], 민2_인구=int(v2[i2][0]), _r2=v2[i2][0] / tot))
b = next(r for r in rows if r['시'] == '부천시')
print('부천 재현:', [b[f'빈틈_{d}'] for d in WD], '기대 [178230, 0, 0, 0, 115538] · 인구', b['인구_SGIS2025'])
assert [b[f'빈틈_{d}'] for d in WD] == [178230, 0, 0, 0, 115538] and b['인구_SGIS2025'] == 785571
c = [r for r in rows if r['군'] == '14곳']
for a, n in (('_r', '순위'), ('_r1', '민1_순위'), ('_r2', '민2_순위')):
    for r in rows: r[n] = 1 + sum(x[a] < r[a] for x in c) if r['군'] == '14곳' else ''
for r in rows:
    for a, n in (('_r', '비율%'), ('_r1', '민1_비율%'), ('_r2', '민2_비율%')): r[n] = f'{100 * r.pop(a):.2f}'
rows.sort(key=lambda r: (r['군'] != '14곳', float(r['비율%']), r['시']))
os.makedirs(OUT, exist_ok=True)
with open(f'{OUT}/P049_도시별_밤빈틈.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(' | '.join(f'{k}:{v}' for k, v in r.items()))
