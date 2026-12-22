#!/usr/bin/env python3
"""P049·P044 — 표준데이터 '어린이도서관' 35줄을 넣은 판/뺀 판 견주기 + 부천의 전국 자리. 정의: lab/board/P049/셋째바퀴_정의.md
쓰는 법: python3 code/P049_어린이도서관_0921.py <admdongkor geojson> [자료 저장소 폴더=/home/claude]
좌표는 찍지 않는다. lab/ 아래 파일은 읽기만 한다(결과는 화면으로만)."""
import collections, csv, gzip, json, os, sys, warnings
warnings.filterwarnings('ignore')
import numpy as np
from shapely import STRtree
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ADM = sys.argv[1]; LAB = sys.argv[2] if len(sys.argv) > 2 else '/home/claude'
os.environ['CULTURE_STANDARD'] = f'{LAB}/culture-standard'; os.environ['GOV_LIB_DATA'] = f'{LAB}/gov-lib-data'
from P044_휴관일풀기 import parse, sig_key, closed_on
from P044_둘째바퀴 import coord, pop_table
import P041_중복정리_D as D41
BOARD = os.path.join(HERE, '..', 'lab', 'board'); WD = '월화수목금'; T = 1500.0
ROWS = list(csv.DictReader(gzip.open(f'{LAB}/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
for r in ROWS: r['_k'] = sig_key(r); r['_p'] = parse(r['CLOSE_DAY'])
FORM = {r['꼴'] for r in csv.DictReader(open(f'{BOARD}/P044/휴관일_풀기표_v1.csv', encoding='utf-8-sig'))}

def steps(kinds):
    x = [(i, r) for i, r in enumerate(ROWS) if r['LBRRY_SE'] in kinds]; n = [len(x)]
    for f in (D41.nm, lambda r: ('교', D41.HD.sub('', D41.nm(r))) if D41.HD.match(D41.nm(r)) else ('', D41.nm(r)), lambda r: (D41.core(r), D41.tail(r))):
        x = D41.keep_latest(x, f); n.append(len(x))
    return [r for _, r in x], n
A, na = steps({'공공도서관'}); B, nb = steps({'공공도서관', '어린이도서관'})
print('뺀 판 줄 수', na, '· 넣은 판', nb)
assert na == [1452, 1350, 1325, 1318]
KID = [r for r in ROWS if r['LBRRY_SE'] == '어린이도서관']; ib = {id(r) for r in B}; ia = {id(r) for r in A}
print('어린이도서관', len(KID), '줄 → 남은 줄', sum(id(r) in ib for r in KID), '· 부천', sum(r['_k'][1] == '부천시' for r in KID), '· 넣어서 빠진 공공도서관 줄', [(r['_k'], r['LBRRY_NM']) for r in A if id(r) not in ib])
print('지워진 어린이 줄:', [(r['_k'][1], r['LBRRY_NM'], r['REFERENCE_DATE']) for r in KID if id(r) not in ib], '· 새 꼴:', {r['CLOSE_DAY'] for r in KID} - FORM)

print('\n== P044 ==')
pop = pop_table()
def p44(rows):
    G = collections.defaultdict(list)
    for r in rows: G[r['_k']].append(r['_p'])
    big = {k: v for k, v in G.items() if len(v) >= 3}; res = {}
    tests = {'가 매주': lambda v, d: all(d in p['매주'] for p in v),
             '나 같은주': lambda v, d: any(all(not p['모름'] and closed_on(p, d, w) is not False for p in v) for w in range(1, 6)),
             '다 주무시': lambda v, d: all(d in p['매주'] or d in p['일부주'] for p in v)}
    for lab, f in tests.items():
        res[lab] = {d: {k for k, v in big.items() if f(v, d)} for d in WD}
    return big, res
ga, ra = p44(A); gb, rb = p44(B)
for lab in ra:
    for nme, g, r in (('뺀 판', ga, ra), ('넣은 판', gb, rb)):
        print(lab, nme, {d: len(s) for d, s in r[lab].items()}, '월:', sum(len(g[k]) for k in r[lab]['월']), '관', f"{sum(pop[k] for k in r[lab]['월']):,}명")
    print('   빠짐', sorted(ra[lab]['월'] - rb[lab]['월']), '더해짐', sorted(rb[lab]['월'] - ra[lab]['월']))
assert [len(ra[l]['월']) for l in ra] == [30, 39, 52]
print('3관 이상 시군구', len(ga), sum(map(len, ga.values())), '→', len(gb), sum(map(len, gb.values())), '· 새로 3관 이상', sorted(set(gb) - set(ga)))
print('부천', len(ga[('경기도', '부천시')]), len(gb[('경기도', '부천시')]))

print('\n== P049 전국 ==')
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None
unit = lambda sd, sg: (sd, (sg.split() or [sd])[0])
SG = list(csv.DictReader(open(f'{LAB}/gov-lib-data/data/sgis/emd_2025.csv', encoding='utf-8-sig')))
F = {str(f['properties']['adm_cd']): f for f in json.load(open(ADM, encoding='utf-8'))['features']}
last = lambda k: F[k]['properties']['adm_nm'].split()[-1]
L = {r['행정구역코드']: r['행정구역코드'] for r in SG if r['행정구역코드'] in F and last(r['행정구역코드']) == r['행정구역명']}
used = set(L.values()); pool = collections.defaultdict(list)
for k in F:
    if k not in used: pool[(k[:2], last(k))].append(k)
drop = 0
for r in SG:
    c = r['행정구역코드']
    if c in L: continue
    q = pool[(c[:2], r['행정구역명'])]
    q2 = [k for k in q if F[k]['properties']['sggnm'][:2] == r['시군구'][:2]] or (q if len(q) == 1 else [])
    if len(q2) == 1: L[c] = q2[0]; q.remove(q2[0])
    else: drop += 1
R = [r for r in SG if r['행정구역코드'] in L]
P = [transform(tr, shape(F[L[r['행정구역코드']]]['geometry'])) for r in R]; TREE = STRtree(P)
U = [unit(r['시도'], r['시군구']) for r in R]; POP = np.array([int(r['인구']) for r in R], float)
by = collections.defaultdict(list)
for i, u in enumerate(U): by[u].append(i)
by = {u: np.array(v) for u, v in by.items()}
DONG = {u for u, ix in by.items() if all(R[i]['행정구역명'].endswith(('동', '가')) for i in ix)}
print('동', len(SG), '이음', len(R), '빠짐', drop, '· 시군구', len(by), '· 읍면 없는 곳', len(DONG))
def far(idx, ls):
    if not ls: return np.ones(len(idx), bool)
    a, dist = STRtree([l[0] for l in ls]).query_nearest([P[i] for i in idx], return_distance=True, all_matches=False)
    d = np.full(len(idx), np.inf); d[a[0]] = dist; return d > T
def national(rows):
    libs = []; no = 0
    for r in rows:
        c = coord(r)
        if not c: no += 1; continue
        o, e = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])
        p = Point(tr(c[1], c[0])); at = o is not None and e is not None and o <= 1200 < e
        libs.append((p, U[int(TREE.nearest(p))], at, r['_p']))
    lb = collections.defaultdict(list)
    for l in libs: lb[l[1]].append(l)
    day = lambda ls, d: [l for l in ls if l[2] and d not in l[3]['매주']]
    cell = lambda ls, d, w: [l for l in ls if l[2] and closed_on(l[3], d, w) is not True]
    near = {d: far(np.arange(len(P)), day(libs, d)) for d in WD}
    out = {}
    for u, ix in by.items():
        t = POP[ix].sum(); g = lambda m: float(POP[ix][m].sum())
        own = [g(far(ix, day(lb[u], d))) for d in WD]; c25 = [g(far(ix, cell(lb[u], d, w))) for d in WD for w in range(1, 6)]
        nb_ = [g(near[d][ix]) for d in WD]
        out[u] = dict(own=own, 자기=max(own) / t, 이웃=max(nb_) / t, 칸25=max(c25) / t, 평균25=sum(c25) / 25 / t, n=len(lb[u]))
    print('  관', len(rows), '좌표 없음', no, '20시 여는 관', sum(l[2] for l in libs)); return out
NA, NB = national(A), national(B)
bad = 0
for r in csv.DictReader(open(f'{BOARD}/P049/P049_전국_시군구_참고표_D.csv', encoding='utf-8-sig')):
    x = NA[(r['시도'], r['시군구'])]
    bad += [int(v) for v in x['own']] != [int(r[f'빈틈_{d}']) for d in WD] or f"{100 * x['이웃']:.2f}" != r['이웃넣음_비율%'] or x['n'] != int(r['공공관_좌표있음'])
print('참고표 D 와 다른 시군구(0 이어야):', bad)
C14 = {r['시']: r for r in csv.DictReader(open(f'{BOARD}/P049/P049_도시별_밤빈틈.csv', encoding='utf-8-sig')) if r['군'] == '14곳'}
M14 = {r['시']: r for r in csv.DictReader(open(f'{BOARD}/P049/P049_평일밤_평균빈틈.csv', encoding='utf-8-sig'))}
for lab, N in (('뺀 판', NA), ('넣은 판', NB)):
    c = {u[1]: x for u, x in N.items() if u[1] in C14}; assert len(c) == 14
    print(lab, '14곳 표와 다른 칸:', [(s, a) for s, x in c.items() for a, k in (('자기', '비율%'), ('칸25', '민1_비율%'), ('이웃', '민2_비율%')) if f'{100 * x[a]:.2f}' != C14[s][k]] + [(s, '평균25') for s, x in c.items() if f"{100 * x['평균25']:.2f}" != M14[s]['평균']],
          '· 부천 14곳 자리', {a: 1 + sum(y[a] < c['부천시'][a] for y in c.values()) for a in ('자기', '칸25', '이웃', '평균25')})
b = ('경기도', '부천시')
for a in ('자기', '이웃', '칸25'):
    ch = [(u, f'{100 * NA[u][a]:.2f}→{100 * NB[u][a]:.2f}', u in DONG) for u in by if abs(NA[u][a] - NB[u][a]) > 1e-12]
    print(a, '바뀐 시군구', ch, '· 는 곳(0 이어야)', sum(NB[u][a] > NA[u][a] + 1e-12 for u in by))
    for pl, us in (('읍면 없는 곳', DONG), ('모든 시군구', set(by))):
        for lab, N in (('뺀 판', NA), ('넣은 판', NB)):
            v = [N[u][a] for u in us]; x = N[b][a]
            print(f'  {a} | {pl} {len(us)} | {lab} | 부천 {100 * x:.2f}% | 낮은 곳 {sum(y < x for y in v)} 같은 곳 {sum(y == x for y in v) - 1} 높은 곳 {sum(y > x for y in v)} | 가운데 값 {100 * float(np.median(v)):.2f}% | 0% {sum(y == 0 for y in v)}곳 · 0~10% {sum(0 < y <= .1 for y in v)} · 10~50% {sum(.1 < y <= .5 for y in v)} · 50% 넘고 100% 아래 {sum(.5 < y < 1 for y in v)} · 100% {sum(y == 1 for y in v)}')

print('\n== 덧붙임 (정의 글에 없던 점검) ==')
ch = [(u[0][:2], u[1], ''.join(d for d, x, y in zip(WD, NA[u]['own'], NB[u]['own']) if x != y), [int(v) for v in NA[u]['own']], [int(v) for v in NB[u]['own']]) for u in by if NA[u]['own'] != NB[u]['own']]
print('자기 관만: 어느 요일이든 빈틈이 바뀐 시군구', ch, '· 25칸 평균이 바뀐 곳', [(u[1], f"{100 * NA[u]['평균25']:.2f}→{100 * NB[u]['평균25']:.2f}") for u in by if abs(NA[u]['평균25'] - NB[u]['평균25']) > 1e-12])
nokey = {r['_k'] for r in A if not coord(r)}
miss = {u for u in DONG if u in nokey or NA[u]['n'] == 0}
print('읍면 없는 곳 중 좌표 없는 관이 있거나 좌표 있는 관이 0인 곳', len(miss), '· 빼면', {a: (sum(NA[u][a] < NA[b][a] for u in DONG - miss), sum(NA[u][a] > NA[b][a] for u in DONG - miss)) for a in ('자기', '이웃', '칸25')}, '(부천보다 낮은 곳, 높은 곳)')
v = np.array([max(NA[u]['own']) for u in DONG]); print('읍면 없는 곳에서 화~목이 모두 0명인 곳', sum(all(x == 0 for x in NA[u]['own'][1:4]) for u in DONG), '· 부천', [int(x) for x in NA[b]['own']])
print('== P032 C032-07 ==')
for lab, rows in (('뺀 판', A), ('넣은 판', B)):
    g = collections.defaultdict(lambda: [0, 0]); n = [0, 0]
    for r in rows:
        t = hm(r['WEEKDAY_OPER_COLSE_HHMM'])
        if not t or t > 1440: continue
        n[0] += t > 1200; n[1] += 1
        if r['RDNMADR'].startswith('경기도 '): g[r['SIGNGU_NM']][0] += t > 1200; g[r['SIGNGU_NM']][1] += 1
    q = {k: x[0] / x[1] for k, x in g.items() if x[1] >= 3}
    print(lab, '전국', n, f'{100 * n[0] / n[1]:.1f}%', '경기', sum(x[0] for x in g.values()), sum(x[1] for x in g.values()), '부천', g['부천시'], '· 3관 이상', len(q), '곳 · 앞선 곳', sum(x > q['부천시'] for x in q.values()), '같은 곳', sum(x == q['부천시'] for x in q.values()) - 1)
print('== C044-09·10 ==')
import statistics
from P044_넷째바퀴 import one_move, hav
for lab, rows, res in (('뺀 판', A, ra), ('넣은 판', B, rb)):
    G = collections.defaultdict(list)
    for r in rows: G[r['_k']].append(r)
    S = res['가 매주']['월']; op = [coord(r) for r in rows if coord(r) and not r['_p']['모름'] and '월' not in r['_p']['매주'] | r['_p']['일부주']]
    per = {k: [min(hav(coord(r), x) for x in op) for r in G[k] if coord(r)] for k in S}; al = sum(per.values(), [])
    print(lab, '아무 관·아무 요일이나 옮기면 사라지는 곳', sum(one_move(G[k])[0] == 4 * len(G[k]) for k in S), '/', len(S), f'· 거리 중앙값 {statistics.median(al):.1f} km({len(al)}관, 여는 관 {len(op)}) · 시군구 중앙값 10km 넘는 곳', sum(statistics.median(v) > 10 for v in per.values()))
