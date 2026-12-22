#!/usr/bin/env python3
"""P060 넷째 바퀴 — 공립 작은도서관 19곳을 넣은 판. 정의: lab/board/P060/작은도서관판_정의_1321.md (계산 전에 적음)
쓰는 법: python3 code/P060_작은도서관판_1321.py <HangJeongDong_ver20261001.geojson>   (numpy·shapely·pyproj)
좌표·주소는 찍지 않는다. 최선 배정의 두 관 이름도 찍지 않는다. bucheon-diorama(비공개)는 작은도서관 13곳 자리에만 쓴다."""
import collections, csv, gzip, itertools, json, os, re, sys
import numpy as np
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from P041_중복정리_D import dedup_D
CS = os.environ.get('CULTURE_STANDARD', '/home/claude/culture-standard'); GL = os.environ.get('GOV_LIB_DATA', '/home/claude/gov-lib-data'); DIO = os.environ.get('DIORAMA', '/home/claude/bucheon-diorama')
WD = '월화수목금'; n = 16; SL = list(range(1080, 1320, 30)); T3 = (1080, 1200, 1260); RS = (1000, 1500, 2000)
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
def hm(s):
    m = re.fullmatch(r'(\d\d?):(\d\d)', s.strip()); return int(m[1]) * 60 + int(m[2]) if m else None
off = lambda r: {t for t in r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+') if len(t) == 1}
RAW = list(csv.DictReader(gzip.open(f'{CS}/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
ALL = dedup_D([r for r in RAW if r['LBRRY_SE'] == '공공도서관']); print('규칙 D 뒤', f'{len(ALL):,}'); assert len(ALL) == 1318
L = [r for r in ALL if r['RDNMADR'].startswith('경기도 부천시')]; M = [r for r in RAW if r['LBRRY_SE'] == '작은도서관' and r['RDNMADR'].startswith('경기도 부천시')]
assert (len(L), len(M)) == (16, 19) and len({(r['LBRRY_NM'].replace(' ', ''), r['RDNMADR']) for r in M}) == 19
NM = [r['LBRRY_NM'].replace('도서관', '').strip() for r in L]; P = [Point(tr(float(r['LONGITUDE']), float(r['LATITUDE']))) for r in L]

# ---- 작은도서관 자리(C014-32·C058-04 규칙)
nm = lambda s: re.sub(r'\(.*?\)|\s|작은도서관|도서관|부천시', '', s)
dio = {nm(x['name']): x for x in json.load(open(f'{DIO}/data/libraries.json'))['libraries'] if x['kind'] == 'small' and x.get('founder') == '공립'}
assert {nm(r['LBRRY_NM']) for r in M} == set(dio) and len(dio) == 19
for r in M:
    x = dio[nm(r['LBRRY_NM'])]; r['alt'] = Point(tr(x['lng'], x['lat'])); r['std'] = bool(r['LATITUDE'].strip() and r['LONGITUDE'].strip())
    r['p'] = Point(tr(float(r['LONGITUDE']), float(r['LATITUDE']))) if r['std'] else r['alt']
    r['o'], r['c'], r['off'] = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM']), off(r)
far = [r['std'] and r['p'].distance(r['alt']) > 100 for r in M]
print('작은 좌표: 정리본', sum(r['std'] for r in M), '· 사본', sum(not r['std'] for r in M), '· 100m 넘게 다름', sum(far), '· 시각/휴관일 빈칸', sum(r['o'] is None or r['c'] is None or not r['CLOSE_DAY'].strip() for r in M))
print('작은 폐관 시각', sorted(collections.Counter(r['WEEKDAY_OPER_COLSE_HHMM'] for r in M).items()), '· 휴관 요일', {d: sum(d in r['off'] for r in M) for d in WD})
N20 = [r['o'] <= 1200 < r['c'] for r in M]; assert sum(N20) == 1

# ---- 동·공공 시간표
sg = {r['행정구역코드']: int(r['인구']) for r in csv.DictReader(open(f'{GL}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {str(x['properties']['adm_cd']): transform(tr, shape(x['geometry'])) for x in json.load(open(sys.argv[1], encoding='utf-8'))['features'] if str(x['properties']['adm_cd']) in sg}
ks = sorted(geo); pop = np.array([sg[k] for k in ks]); assert len(ks) == 37 and pop.sum() == 785571
D = np.array([[geo[k].distance(p) for p in P] for k in ks]); DM = np.array([[geo[k].distance(r['p']) for r in M] for k in ks]); DA = np.array([[geo[k].distance(r['alt'] if f else r['p']) for r, f in zip(M, far)] for k in ks])
cur = np.array([next((j for j, d in enumerate(WD) if d in off(r)), -1) for r in L]); assert collections.Counter(cur.tolist()) == {0: 10, 4: 5, -1: 1}
room = {r['도서관'].replace('도서관', ''): [r[d] for d in WD] for r in csv.DictReader(open(f'{HERE}/../lab/board/P032/P032_관별_시간표.csv', encoding='utf-8-sig')) if r['운영시간판'] == '자료실(누리집)'}
HR = {'표준': [(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])) for r in L], '종합': [tuple(map(hm, next(x for x in room[m] if x != '휴관').split('-'))) for m in NM]}
B = np.arange(1 << n); BIT = 1 << np.arange(n); mask = lambda v: int((np.asarray(v) * BIT).sum()); TB = {}
opn = lambda h, t: mask([o <= t < c for o, c in HR[h]])
ALLM = np.ones(19, bool); NONE = ~ALLM; SETS = {'공공만': (NONE, DM), '+작은19': (ALLM, DM), 'ㄱ 밤8시 1곳 뺌(18)': (~np.array(N20), DM), 'ㄴ 정리본 좌표 6곳': (np.array([r['std'] for r in M]), DM), 'ㄷ 자리 다른 1곳 바꿈': (ALLM, DA)}
sopen = lambda S, d, t: np.array([bool(u) and r['o'] is not None and r['c'] is not None and bool(r['CLOSE_DAY'].strip()) and WD[d] not in r['off'] and r['o'] <= t < r['c'] for u, r in zip(SETS[S][0], M)])
def tab(S, r, d, t):   # 그날 여는 작은도서관이 이미 덮은 동을 뺀 빈틈 표(공공 16비트)
    cov = (SETS[S][1][:, sopen(S, d, t)] <= r).any(1); k = (r, cov.tobytes())
    if k not in TB:
        z = np.zeros(1 << n, np.int64)
        for row, x, c in zip(D <= r, pop, cov):
            if not c: z += x * ((B & mask(row)) == 0)
        TB[k] = z
    return TB[k]
def V(A, S, h, r, ts):   # 배정 k x 시각 x 5요일
    A = np.atleast_2d(A); C = [((A == d) * BIT).sum(1) for d in range(5)]
    return np.stack([np.stack([tab(S, r, d, t)[opn(h, t) & ~C[d]] for d in range(5)], 1) for t in ts], 1)
ph = lambda A, S, h, r=1500: V(A, S, h, r, SL).sum(1) * 0.5   # 사람·시간 k x 5

# ---- 배정
wk = np.flatnonzero(cur >= 0); out = []
for k in (1, 2):
    for g in itertools.combinations(wk, k):
        for to in itertools.product(*[[d for d in range(5) if d != cur[i]] for i in g]): a = cur.copy(); a[list(g)] = to; out.append(a)
A = np.array(out); assert len(A) == 1740
def ex(ch):
    a = cur.copy()
    for m, d in ch.items(): a[NM.index(m)] = WD.index(d)
    return a
E1, E2 = ex({'역곡': '금', '상동': '월'}), ex({'오정': '월', '상동': '월'})
P18 = [(h, r, t) for h in HR for r in RS for t in T3]; W18 = lambda X, S: np.stack([V(X, S, h, r, (t,))[:, 0].max(1) for h, r, t in P18], 1)
w0 = W18(cur, '공공만')[0]; mn = (1 - W18(A, '공공만') / w0).round(12).min(1); BS = A[mn == mn.max()]; assert len(BS) == 6 and len({tuple(np.flatnonzero(b != cur)) for b in BS}) == 1
desc = lambda a: ' + '.join(f'{WD[cur[i]]}→{WD[a[i]]}' for i in sorted(np.flatnonzero(a != cur), key=lambda i: cur[i]))
print('최선 6가지', [desc(b) for b in BS], '· 이름이 나온 관인가', [NM[i] in ('역곡', '상동', '오정') for i in np.flatnonzero(BS[0] != cur)])

# ---- 재현
v8 = lambda a, S, h, r=1500: V(a, S, h, r, (1200,))[0, 0]
got = [ph(cur, '공공만', '표준')[0].tolist(), ph(E1, '공공만', '표준').max(), ph(cur, '공공만', '종합').max(), ph(E2, '공공만', '종합').max(), ph(BS, '공공만', '종합').max(1).tolist(), {int(v8(b, '공공만', '표준').max()) for b in BS}, {int(v8(b, '공공만', '종합').max()) for b in BS}, v8(cur, '+작은19', '표준').tolist(), v8(cur, '+작은19', '종합').tolist()]
print('재현', got); assert got == [[686170, 0, 0, 0, 462152], 469398, 1384992, 939913, [686170] * 6, {94208}, {178230}, [94208, 0, 0, 0, 62875], [94208, 0, 0, 0, 129337]]

# ---- 본 추정 + 민감도
print('\n30분 칸별 여는 작은도서관 수(월~금)', {f'{t//60}:{t%60:02d}': [int(sopen('+작은19', d, t).sum()) for d in range(5)] for t in SL})
for h in HR: print(h, '여는 곳 묶음이 서로 다른 칸 수(공공만 → 작은 넣음)', len({opn(h, t) for t in SL}), '→', len({(opn(h, t), *(sopen('+작은19', d, t).tobytes() for d in range(5))) for t in SL}))
for S in SETS:
    print(f'\n== {S}')
    for h in HR:
        z = ph(cur, S, h)[0]; print(f' [{h}] 사람·시간 1,500m 지금', z.tolist(), '최대', z.max(), '합', z.sum(), '· 20시', v8(cur, S, h).tolist())
        for lab, X in (('표준 예', E1[None]), ('종합 예', E2[None]), ('최선6', BS)):
            q = ph(X, S, h); m = q.max(1); e = v8(X[0], S, h)
            print(f'   {lab}: 최대 {sorted(set(m.tolist()))} ({100*(m.min()/z.max()-1):+.1f}~{100*(m.max()/z.max()-1):+.1f}%) 합 {sorted(set(q.sum(1).tolist()))} · 요일 {q[0].tolist()} · 20시 최대 {sorted({int(v8(x, S, h).max()) for x in X})} 요일 {e.tolist()} 20시 합 {sorted({int(v8(x, S, h).sum()) for x in X})}')
    a0 = W18(cur, S)[0]
    for lab, X in (('표준 예', E1[None]), ('종합 예', E2[None]), ('최선6', BS)):
        w = W18(X, S); f = lambda s: sorted({(int((x[s] > a0[s]).sum()), int(((x[s] == a0[s]) & (a0[s] > 0)).sum()), int((x[s] < a0[s]).sum())) for x in w})
        print(f'  밤 18판 {lab} (늘·같·줄) 표준9 {f(slice(0, 9))} 종합9 {f(slice(9, 18))} · 잴 것 없는 판 {int((a0 == 0).sum())} (그중 는 것 {sorted({int(((x > 0) & (a0 == 0)).sum()) for x in w})})')
print('\n18판 값(작은19): 지금 / 표준 예 / 종합 예 / 최선6의 최소~최대')
a0, a1, a2, b = W18(cur, '+작은19')[0], W18(E1, '+작은19')[0], W18(E2, '+작은19')[0], W18(BS, '+작은19')
for j, (h, r, t) in enumerate(P18): print(f'  {h} {r}m {t//60}시: {a0[j]:,} / {a1[j]:,} / {a2[j]:,} / {b[:, j].min():,}~{b[:, j].max():,}')
print('거리별 사람·시간 최대(작은19)', {(h, r): [float(ph(x, '+작은19', h, r).max()) for x in (cur, E1, E2)] + sorted(set(ph(BS, '+작은19', h, r).max(1).tolist())) for h in HR for r in RS})
print('작은도서관 넣은 표준·종합 1,500m 칸별 지금(월~금)'); [print('  ', h, f'{t//60}:{t%60:02d}', V(cur, '+작은19', h, 1500, (t,))[0, 0].tolist(), '최선', V(BS[0], '+작은19', h, 1500, (t,))[0, 0].tolist()) for h in HR for t in SL]

# ---- 5절 넓혀 보기
R = np.stack([1 - ph(A, '+작은19', h).max(1) / ph(cur, '+작은19', h).max() for h in HR], 1).round(12); lo = R.min(1); ib = [int(np.flatnonzero((A == b).all(1))[0]) for b in BS]
print('\n[넓혀] 두 시간표 모두 주는 배정', int((lo > 0).sum()), '/ 1740 · 하나만', int(((R > 0).any(1) & (lo <= 0)).sum()), '· 최선6 순위', sorted({1 + int((lo > lo[i]).sum()) for i in ib}), '값', sorted({float(lo[i]) for i in ib}), '· 1위', float(lo.max()), '동률', int((lo == lo.max()).sum()), sorted({desc(a) for a in A[lo == lo.max()]}), '· 1위에 같은 두 관이 드나', any(tuple(np.flatnonzero(a != cur)) == tuple(np.flatnonzero(BS[0] != cur)) for a in A[lo == lo.max()]))
R0 = np.stack([1 - ph(A, '공공만', h).max(1) / ph(cur, '공공만', h).max() for h in HR], 1).round(12); l0 = R0.min(1); print('  견줌(공공만) 두 시간표 모두 주는 배정', int((l0 > 0).sum()), '· 최선6 순위', sorted({1 + int((l0 > l0[i]).sum()) for i in ib}))
for lab, e in (('표준 예', E1), ('종합 예', E2)): i = int(np.flatnonzero((A == e).all(1))[0]); print(' ', lab, R[i].tolist(), '순위', 1 + int((lo > lo[i]).sum()))
for c, lab in ((0, '월 휴관 1관만'), (4, '금 휴관 1관만')): X = np.array([np.where(cur == c, b, cur) for b in BS]); print(' ', lab, {h: sorted(set((100 * (ph(X, '+작은19', h).max(1) / ph(cur, '+작은19', h).max() - 1)).round(1).tolist())) for h in HR})

# ---- 0 이어야 하는 값
up = sum(int((V(x, '+작은19', h, r, SL) > V(x, '공공만', h, r, SL)).sum()) for x in (cur, E1, E2, *BS) for h in HR for r in RS); bad = 0
for x in (cur, E1, E2, *BS):
    for h in HR:
        for r in RS:
            v = V(x, '+작은19', h, r, SL)[0]
            for i, t in enumerate(SL):
                for d in range(5):
                    o = [P[j] for j in range(n) if HR[h][j][0] <= t < HR[h][j][1] and x[j] != d] + [m['p'] for m in M if WD[d] not in m['off'] and m['o'] <= t < m['c']]
                    bad += int(sum(int(w) for k, w in zip(ks, pop) if not any(geo[k].dwithin(p, r) for p in o)) != v[i, d])
print('\n더했는데 는 칸', up, '· 다른 길로 잰 값과 다른 칸', bad); assert up == bad == 0
