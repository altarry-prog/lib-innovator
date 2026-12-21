#!/usr/bin/env python3
"""P049 참고 표 — 같은 잣대를 전국 시군구에. 본 비교(14곳)는 code/P049_전국밤빈틈.py.
다른 점: 관의 시군구를 이름이 아니라 '점이 든 동 다각형'으로 정한다(동 밖 점은 가장 가까운 동). 일반구는 시로 묶고 광역시 구·군은 그대로.
동 잇기: SGIS 코드 = adm_cd 이고 이름도 같으면 1차, 아니면 같은 시도·시군구(첫 낱말) 안 이름으로 2차, 그래도 없으면 뺌(수를 적음).
쓰는 법: python3 code/P049_전국표.py <gov-lib-data> <geojson> <CSV 폴더>   좌표는 찍지 않는다."""
import sys, os, csv, json, collections
_a = sys.argv[:]
import numpy as np, warnings; warnings.filterwarnings('ignore')
from shapely import STRtree
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P044_둘째바퀴 import load, dedup, coord
G, ADM, OUT = _a[1:4]; T = 1500.0; WD = '월화수목금'
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None
unit = lambda sd, sg: (sd, (sg.split() or [sd])[0])
SG = list(csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')))
F = {}
for f in json.load(open(ADM, encoding='utf-8'))['features']: F[str(f['properties']['adm_cd'])] = f
last = lambda k: F[k]['properties']['adm_nm'].split()[-1]
L = {r['행정구역코드']: r['행정구역코드'] for r in SG if r['행정구역코드'] in F and last(r['행정구역코드']) == r['행정구역명']}
used = set(L.values()); n1 = len(L); pool = collections.defaultdict(list)
for k, f in F.items():
    if k not in used: pool[(k[:2], last(k))].append(k)      # 시도 안 이름
drop = []
for r in SG:
    c = r['행정구역코드']
    if c in L: continue
    q = pool[(c[:2], r['행정구역명'])]
    q2 = [k for k in q if F[k]['properties']['sggnm'][:2] == r['시군구'][:2]] or (q if len(q) == 1 else [])
    if len(q2) == 1: L[c] = q2[0]; q.remove(q2[0])
    else: drop.append((r['시도'], r['시군구'], r['행정구역명'], int(r['인구'])))
R = [r for r in SG if r['행정구역코드'] in L]
print(f'SGIS {len(SG)}동 → 1차 {n1} · 2차 {len(R)-n1} · 빠짐 {len(drop)}동 {sum(d[3] for d in drop):,}명 / 인구 합 {sum(int(r["인구"]) for r in SG):,}')
print('빠짐:', collections.Counter(d[:2] for d in drop).most_common(12))
P = [transform(tr, shape(F[L[r['행정구역코드']]]['geometry'])) for r in R]
U = [unit(r['시도'], r['시군구']) for r in R]; POP = np.array([int(r['인구']) for r in R], float); TREE = STRtree(P)
libs = []
for r in dedup(load()):
    c = coord(r)
    if not c: continue
    o, e = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM']); p = Point(tr(c[1], c[0]))
    libs.append((p, U[int(TREE.nearest(p))], o is not None and e is not None and o <= 1200 < e, r['_p']['매주'], bool(r['_p']['일부주'])))
def far(idx, ls):
    m = np.ones(len(idx), bool)
    if ls:
        t = STRtree([l[0] for l in ls]); a, dist = t.query_nearest([P[i] for i in idx], return_distance=True, all_matches=False)
        d = np.full(len(idx), np.inf); d[a[0]] = dist; m = d > T
    return m
ALL = {d: far(np.arange(len(P)), [l for l in libs if l[2] and d not in l[3]]) for d in WD}
by = collections.defaultdict(list); lb = collections.defaultdict(list)
for i, u in enumerate(U): by[u].append(i)
for l in libs: lb[l[1]].append(l)
dp = collections.Counter()
for sd, sg, _, n in drop: dp[unit(sd, sg)] += n
out = []
for u, ix in by.items():
    ix = np.array(ix); tot = POP[ix].sum(); own = lb[u]
    g = [far(ix, [l for l in own if l[2] and d not in l[3]]) for d in WD]; v = [POP[ix][m].sum() for m in g]; j = max(range(5), key=lambda a: (v[a], -a))
    v2 = [POP[ix][ALL[d][ix]].sum() for d in WD]; j2 = max(range(5), key=lambda a: (v2[a], -a))
    em = np.array([not R[i]['행정구역명'].endswith(('동', '가')) for i in ix])
    lab = lambda v, j: '다섯 날 같음' if min(v) == max(v) else WD[j]
    out.append({'시도': u[0], '시군구': u[1], '동수': len(ix), '인구_SGIS2025': int(tot), '못이은동_인구': dp[u], '읍면인구_비율%': f'{100*POP[ix][em].sum()/tot:.1f}', '공공관_좌표있음': len(own), '일부주휴관_관': sum(l[4] for l in own),
        **{f'빈틈_{d}': int(v[a]) for a, d in enumerate(WD)}, '가장나쁜날': lab(v, j), '빈틈인구': int(v[j]), '비율%': f'{100*v[j]/tot:.2f}', '이웃넣음_날': lab(v2, j2), '이웃넣음_인구': int(v2[j2]), '이웃넣음_비율%': f'{100*v2[j2]/tot:.2f}'})
out.sort(key=lambda r: (r['시도'], r['시군구']))
with open(f'{OUT}/P049_전국_시군구_참고표.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print('시군구', len(out))
c14 = {r['시']: int(r['빈틈인구']) for r in csv.DictReader(open(f'{OUT}/P049_도시별_밤빈틈.csv', encoding='utf-8-sig'))}
print('본 계산과 다른 도시:', [(r['시군구'], r['빈틈인구'], c14[r['시군구']]) for r in out if r['시군구'] in c14 and r['빈틈인구'] != c14[r['시군구']]])
ur = [r for r in out if float(r['읍면인구_비율%']) == 0]
print('읍면 없는 시군구', len(ur), '· 나쁜 날', collections.Counter(r['가장나쁜날'] for r in ur))
