#!/usr/bin/env python3
"""P049 — 방 가림 세 판(A 적힌 그대로 · B 열람실 증거 관 닫음 · C 자료실 증거 관만 엶). 정의: lab/board/P049/방가림_정의.md
쓰는 법: python3 code/P049_방가림.py <자료 폴더(/home/claude)> <행정동 geojson> <출력 폴더>
좌표·관 이름은 찍지 않는다. 판 A 가 P049_도시별_밤빈틈.csv 의 빈틈인구 14줄과 다르면 거기서 멈춘다(표를 쓰지 않음).
"""
import sys, os, csv, json, re, collections
BASE, ADM, OUT = sys.argv[1:4]
os.environ['CULTURE_STANDARD'] = f'{BASE}/culture-standard'
os.environ['GOV_LIB_DATA'] = f'{BASE}/gov-lib-data'
import numpy as np
from shapely import STRtree
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P044_둘째바퀴 import load, dedup, coord
T = 1500.0; WD = '월화수목금'; M = 20 * 60
C14 = ['창원시', '화성시', '성남시', '청주시', '부천시', '남양주시', '천안시', '전주시', '안산시', '평택시', '안양시', '김해시', '파주시', '시흥시']
BOARD = f'{BASE}/lib-innovator/lab/board'
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))

def hm(s):
    m = re.fullmatch(r'(\d{1,2}):(\d{2})(?::\d{2})?', (s or '').strip())
    return int(m[1]) * 60 + int(m[2]) if m else None
def covers20(s):
    """'09:00-18:00' 꼴 범위(여럿이면 하나라도)가 20:00 을 품나."""
    return any(hm(a) <= M < hm(b) for a, b in re.findall(r'(\d{1,2}:\d{2})\s*[-~]\s*(\d{1,2}:\d{2})', s or ''))

# --- 도서관(본추정 정의 그대로) ---
raw = load(); D = dedup(raw)
key = lambda r: (r['_k'], r['LBRRY_NM'].replace(' ', ''))
alt = {}
for r in raw:
    if coord(r) and (key(r) not in alt or r['REFERENCE_DATE'] > alt[key(r)]['REFERENCE_DATE']): alt[key(r)] = r
JO = rd(f'{BOARD}/P041/P041_조례_맞대기_명단_D.csv')
YE = [r for r in rd(f'{BOARD}/P041/P041_맞대기_명단_D.csv') if r['판'] == '느슨' and r['표준_종류'] == '공공도서관']
stat = collections.Counter()

def evidence(city, r):
    wk = f"{r['WEEKDAY_OPER_OPEN_HHMM']}-{r['WEEKDAY_OPER_COLSE_HHMM']}"
    same = lambda x: x['표준_이름'] == r['LBRRY_NM'] and x['표준_평일'] == wk
    j = [x for x in JO if x['시군구'].startswith(city) and same(x)]
    y = [x for x in YE if city in x['시군구'] and same(x)]
    end = lambda s: s.split('-')[1][:4] if '-' in s else ''
    yj = any(x['판정'] in ('열람실과 같음', '폐관만 열람실') for x in j)
    rj = any(x['판정'] in ('자료실과 같음', '폐관만 자료실') for x in j)
    yy = any(end(x['열람실자료_평일']) == r['WEEKDAY_OPER_COLSE_HHMM'].replace(':', '')[:4] for x in y)
    stat[f'조례 {len(j)}줄({"/".join(x["판정"] for x in j)}) · 열람실 {len(y)}줄(폐관 같음 {yy})'] += 1
    # 정의 "한 관에 명단 줄이 둘 이상" = 같은 명단 안에서 둘 이상으로 읽음
    multi = len(j) > 1 or len(y) > 1
    e = '엇갈림' if multi or ((yj or yy) and rj) else 'Y' if yj or yy else 'R' if rj else 'N'
    return e, any(covers20(x['조례_자료실']) for x in j), len(j) + len(y) > 1

def link(city):
    sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in SG if r['시군구'].split()[0] == city}
    gf = {str(f['properties']['adm_cd']): f for f in FEAT if str(f['properties'].get('sggnm', '')).startswith(city)}
    nm = lambda k: gf[k]['properties']['adm_nm'].split()[-1]
    L = {k: k for k in sg if k in gf and nm(k) == sg[k][0]}; used = set(L.values())
    free = {nm(k): k for k in gf if k not in used}
    for k in sg:
        if k not in L and sg[k][0] in free: L[k] = free.pop(sg[k][0])
    ks = sorted(L); assert len(ks) == len(sg), city
    return np.array([sg[k][1] for k in ks], float), [transform(tr, shape(gf[L[k]]['geometry'])) for k in ks]

def gap(polys, pop, pts):
    if not pts: return pop.sum()
    i, d = STRtree(pts).query_nearest(polys, return_distance=True, all_matches=False)
    v = np.full(len(polys), np.inf); v[i[0]] = d
    return pop[v > T].sum()

SG = rd(f'{BASE}/gov-lib-data/data/sgis/emd_2025.csv')
FEAT = json.load(open(ADM, encoding='utf-8'))['features']
rows = []; cross = 0; detail = {}
for city in C14:
    pop, polys = link(city); libs = []; n = collections.Counter()
    for r in D:
        if r['_k'][1] != city: continue
        o, e = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])
        if o is None or e is None or not o <= M < e: continue
        ev, jo20, two = evidence(city, r); n[ev] += 1; cross += two and ev != '엇갈림'
        n['Y_조례자료실20시'] += ev == 'Y' and jo20
        c = coord(r) or (coord(alt[key(r)]) if key(r) in alt else None)
        if not c: n['좌표없음'] += 1; continue
        libs.append((Point(tr(c[1], c[0])), r['_p']['매주'],
                     dict(A=True, B=ev != 'Y' or jo20, C=ev == 'R' or (ev == 'Y' and jo20))))
    row = dict(시=city, **{'20시_연다고_적힌_관': sum(n[x] for x in ('Y', 'R', '엇갈림', 'N'))}, Y=n['Y'], R=n['R'], 엇갈림=n['엇갈림'], N=n['N'])
    detail[city] = dict(Y_조례자료실20시=n['Y_조례자료실20시'], 좌표없음=n['좌표없음'])
    for p in 'ABC':
        v = [gap(polys, pop, [q for q, off, op in libs if op[p] and d not in off]) for d in WD]
        w = max(range(5), key=lambda i: (v[i], -i))
        row[f'판{p}_빈틈인구'] = int(v[w]); row[f'_{p}'] = v[w] / pop.sum()
        detail[city][p] = f'여는 관 {sum(op[p] for *_, op in libs)}, 나쁜 날 {WD[w]}'
    rows.append(row)

old = {r['시']: int(r['빈틈인구']) for r in rd(f'{BOARD}/P049/P049_도시별_밤빈틈.csv') if r['군'] == '14곳'}
bad = [(r['시'], r['판A_빈틈인구'], old[r['시']]) for r in rows if r['판A_빈틈인구'] != old[r['시']]]
print(f'판 A 맞춤: {len(rows) - len(bad)}/{len(old)}')
if bad: sys.exit(f'판 A 가 안 맞아 멈춤: {bad}')
for p in 'ABC':
    for r in rows: r[f'판{p}_비율%'] = f"{100 * r[f'_{p}']:.2f}"; r[f'판{p}_순위'] = 1 + sum(x[f'_{p}'] < r[f'_{p}'] for x in rows)
F = ['시', '20시_연다고_적힌_관', 'Y', 'R', '엇갈림', 'N'] + [f'판{p}_{x}' for p in 'ABC' for x in ('빈틈인구', '비율%', '순위')]
rows.sort(key=lambda r: (r['판A_순위'], r['시']))
os.makedirs(OUT, exist_ok=True)
with open(f'{OUT}/P049_방가림_세판.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=F, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
for r in rows: print(*[r[x] for x in F], detail[r['시']], sep=' | ')
S = lambda x: sum(r[x] for r in rows)
print('합:', {x: S(x) for x in F[1:6]}, '· Y/R 붙은 시', sum(r['Y'] + r['R'] > 0 for r in rows), '· 엇갈림까지 붙은 시', sum(r['Y'] + r['R'] + r['엇갈림'] > 0 for r in rows))
print('A→B 순위 바뀐 시', sum(r['판A_순위'] != r['판B_순위'] for r in rows), '· A→C', sum(r['판A_순위'] != r['판C_순위'] for r in rows))
print('두 명단을 합쳐 두 줄 이상이지만 엇갈림으로 안 친 관', cross)
for k, v in stat.most_common(): print(' ', v, k)
