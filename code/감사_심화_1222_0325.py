"""심화 바퀴 감사(2026-12-22 03:25, 팀장 Fable 5.2) — 연구원·검증원 코드를 보지 않고 다시 계산.
쓰는 법: python3 -I code/감사_심화_1222_0325.py <gov-lib-data> <lbrry latest.csv.gz> <geojson> [gov-ax-lab]
 C014-20: 평일 20시에 여는 분관 1곳을 더했을 때 가장 나쁜 날 하한(열람실판·자료실판)
 C034-01·03: 정보나루 시간대·요일 대출(비공개) — 합산 값만 찍는다(관별 값은 찍지 않음)
자료실판 시각은 C032-01 주장 문장의 명단(22시까지 7관·21시 1관·나머지 18~19시)을 그대로 옮겼다.
"""
import sys, csv, gzip, json, glob, os
import numpy as np, shapely
from shapely.geometry import shape, Point
from pyproj import Transformer
GLD, LB, GJ = sys.argv[1:4]
T = 1500.0
pop = {}
for r in csv.DictReader(open(f'{GLD}/data/sgis/emd_2025.csv', encoding='utf-8-sig')):
    if r['시군구'].startswith('부천시'): pop[r['행정구역코드']] = (r['행정구역명'], int(r['인구']))
assert len(pop) == 37, len(pop)
tr = Transformer.from_crs(4326, 5179, always_xy=True)
polys, names, P = [], [], []
for f in json.load(open(GJ))['features']:
    c = str(f['properties']['adm_cd'])
    if c in pop:
        g = shapely.transform(shape(f['geometry']), lambda a: np.column_stack(tr.transform(a[:, 0], a[:, 1])))
        polys.append(g); names.append(pop[c][0]); P.append(pop[c][1])
assert len(polys) == 37
P = np.array(P); polys = np.array(polys, dtype=object)
READ_LATE = {'상동': 22, '원미': 22, '한울빛': 22, '송내': 22, '오정': 22, '별빛마루': 22, '수주': 22, '꿈여울': 21,
             '심곡': 18, '책마루': 18, '동화': 18, '꿈빛': 18, '북부': 18, '역곡밝은': 19, '도당': 19, '역곡': 18}
libs = []
for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')):
    if r['LBRRY_SE'] == '공공도서관' and r['RDNMADR'].startswith('경기도 부천시'):
        key = max((k for k in READ_LATE if k in r['LBRRY_NM']), key=len)
        close = set(x for x in r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+') if len(x.strip()) == 1)
        close = {x.strip() for x in close}
        x, y = tr.transform(float(r['LONGITUDE']), float(r['LATITUDE']))
        libs.append(dict(k=key, pt=Point(x, y), close=close, o=r['WEEKDAY_OPER_OPEN_HHMM'], c=r['WEEKDAY_OPER_COLSE_HHMM']))
assert len(libs) == 16 and len({L['k'] for L in libs}) == 16
D = np.array([[p.distance(L['pt']) for L in libs] for p in polys])
def opened(L, day, basis):
    if day in L['close']: return False
    if basis == '열람실': return L['o'] <= '20:00' < L['c']
    return READ_LATE[L['k']] > 20
# 후보점: 50m 배수, 37동 안
uni = shapely.union_all(list(polys)); x0, y0, x1, y1 = uni.bounds
xs = np.arange(np.ceil(x0 / 50) * 50, x1 + 1, 50); ys = np.arange(np.ceil(y0 / 50) * 50, y1 + 1, 50)
X, Y = np.meshgrid(xs, ys); pts = shapely.points(X.ravel(), Y.ravel())
shapely.prepare(uni); pts = pts[shapely.contains(uni, pts)]
print('후보점', len(pts))
DN = np.array([shapely.distance(p, pts) for p in polys])       # 37 x N
tree = shapely.STRtree(list(polys))
for basis in ['열람실', '자료실']:
    base = {}; worst_new = np.zeros(len(pts))
    for day in '월화수목금':
        idx = [i for i, L in enumerate(libs) if opened(L, day, basis)]
        dmin = D[:, idx].min(axis=1) if idx else np.full(37, np.inf)
        base[day] = int(P[dmin > T].sum())
        out = (dmin[:, None] > T) & (DN > T)
        worst_new = np.maximum(worst_new, (out * P[:, None]).sum(axis=0))
    m = worst_new.min(); best = pts[worst_new == m]
    where = {}
    for b in best:
        j = [k for k in tree.query(b) if polys[k].contains(b)]
        where[names[j[0]]] = where.get(names[j[0]], 0) + 1
    print(basis, '지금:', base, '가장 나쁜 날', max(base.values()), '→ 한 점 더한 최소', int(m), '점 수', len(best), where)
if len(sys.argv) > 4:
    base = sys.argv[4] + '/data/clean/d4l-local'
    dirs = [base + '/2026-12-08'] + [d for d in sorted(glob.glob(base + '/2026-12-15-h34-*')) if '해밀' not in d and os.path.exists(d + '/trend-H.json')]
    r3, r1, zero = [], [], {}
    for d in dirs:
        rows = json.load(open(d + '/trend-H.json'))['rows']; tot = sum(x['loan'] for x in rows); g = {x['hour']: x['loan'] for x in rows}
        r3.append((g['18'] + g['19'] + g['20']) / tot); r1.append(g['20'] / tot)
        for x in json.load(open(d + '/trend-D.json'))['rows']:
            if x['loan'] == 0: zero[x['dayOfWeek']] = zero.get(x['dayOfWeek'], 0) + 1
    print('C034-01 관 수', len(dirs), '18~20칸 평균 %.2f%%' % (100 * np.mean(r3)), '20칸 %.2f%%' % (100 * np.mean(r1)))
    print('C034-03 대출 0 인 관 수', zero)
