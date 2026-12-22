#!/usr/bin/env python3
"""P060 둘째 바퀴 — 어느 판에서도 나빠지지 않는 휴관 요일 배정이 있나. 정의: lab/board/P060/둘째바퀴_정의_1121.md (계산 전에 적음)
쓰는 법: python3 code/P060_둘째_1121.py <HangJeongDong_ver20261001.geojson> [CSV 폴더]   (numpy·shapely·pyproj)
좌표·학교 이름은 찍지 않는다. 관 이름은 C032-04 예시에만 쓴다."""
import csv, gzip, itertools, json, os, sys
import numpy as np
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from P041_중복정리_D import dedup_D
ADM = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else None
CS = os.environ.get('CULTURE_STANDARD', '/home/claude/culture-standard'); GL = os.environ.get('GOV_LIB_DATA', '/home/claude/gov-lib-data')
WD = '월화수목금'; BD = f'{HERE}/../lab/board'
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
hm = lambda s: int(s.split(':')[0]) * 60 + int(s.split(':')[1])
rd = lambda p: list(csv.DictReader(gzip.open(f'{CS}/data/{p}/latest.csv.gz', 'rt', encoding='utf-8-sig')))
pt = lambda r: Point(tr(float(r['LONGITUDE']), float(r['LATITUDE'])))

# ---- 자료 (첫 바퀴와 같음)
L = [r for r in dedup_D([r for r in rd('lbrry') if r['LBRRY_SE'] == '공공도서관']) if r['RDNMADR'].startswith('경기도 부천시')]; n = len(L); assert n == 16
NM = [r['LBRRY_NM'].replace('도서관', '').strip() for r in L]; P = [pt(r) for r in L]
sg = {r['행정구역코드']: int(r['인구']) for r in csv.DictReader(open(f'{GL}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {str(x['properties']['adm_cd']): transform(tr, shape(x['geometry'])) for x in json.load(open(ADM, encoding='utf-8'))['features'] if str(x['properties']['adm_cd']) in sg}
ks = sorted(geo); pop = np.array([sg[k] for k in ks]); assert len(ks) == 37 and pop.sum() == 785571
D = np.array([[geo[k].distance(p) for p in P] for k in ks])
S = [r for r in rd('school-location') if r['SCHOOL_SE'] == '초등학교' and r['OPER_STTUS'] == '운영' and (r['RDNMADR'] or r['LNMADR']).startswith('경기도 부천시')]; assert len(S) == 64
DS = np.array([[pt(s).distance(p) for p in P] for s in S])
CL = np.array([[d in {t for t in r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+') if len(t) == 1} for d in WD] for r in L])
assert CL.sum(0).tolist() == [10, 0, 0, 0, 5] and CL.sum(1).max() == 1
room = {r['도서관'].replace('도서관', ''): [r[d] for d in WD] for r in csv.DictReader(open(f'{BD}/P032/P032_관별_시간표.csv', encoding='utf-8-sig')) if r['운영시간판'] == '자료실(누리집)'}
HR = {'표준데이터': [(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])) for r in L],
      '종합자료실': [tuple(map(hm, next(x for x in room[m] if x != '휴관').split('-'))) for m in NM]}
assert all([x == '휴관' for x in room[m]] == CL[i].tolist() for i, m in enumerate(NM))

# ---- 여는 관 묶음(16비트) → 빈틈 표
B16 = np.arange(1 << n); BIT = 1 << np.arange(n); mask = lambda v: int((np.asarray(v) * BIT).sum())
def table(near, w):   # near: 동(학교) x 관
    t = np.zeros(1 << n, np.int64)
    for row, x in zip(near, w): t += x * ((B16 & mask(row)) == 0)
    return t
TB = {}
def gap(r):
    if r not in TB: TB[r] = table(D <= r, pop)
    return TB[r]
def sch(r):
    if ('s', r) not in TB: TB['s', r] = table(DS <= r, np.ones(64, np.int64))
    return TB['s', r]
opn = lambda b, t: mask([o <= t < c for o, c in HR[b]]); aft = {b: mask([o <= 900 and c >= 1020 for o, c in HR[b]]) for b in HR}
print('15~17시 내내 여는 관', {b: bin(v).count('1') for b, v in aft.items()}, '· 14시 여는 관', {b: bin(opn(b, 840)).count('1') for b in HR})
BL = ((1080, '18시대'), (1200, '19·20시대'), (1260, '21시대'))
night = lambda dist: [(f'{b} {r}m {nm}', gap(r), opn(b, t)) for b in HR for r in dist for t, nm in BL]
PAN = night((1000, 1500, 2000)); PS = [('하굣길 800m', sch(800), aft['표준데이터'])]
cm = lambda c: np.array([mask(c[:, d]) for d in range(5)])          # 관x요일 → 요일별 휴관 비트
def days(C, pan): return np.stack([T[o & ~C] for _, T, o in pan], 1)   # 배정 x 판 x 요일
def Wof(C, pan):
    out = np.empty((len(C), len(pan)), np.int64)
    for s in range(0, len(C), 200000): out[s:s + 200000] = days(C[s:s + 200000], pan).max(2)
    return out
C0 = cm(CL); W0 = Wof(C0[None], PAN + PS)[0]

# ---- 후보
wk = [i for i in range(n) if CL[i].any()]; cur = {i: int(CL[i].argmax()) for i in wk}; assert len(wk) == 15
def moves(k, dd=range(5)):   # k관 바꾸기 전부
    out = []
    for g in itertools.combinations(wk, k):
        for to in itertools.product(*[[d for d in dd if d != cur[i]] for i in g]):
            c = C0.copy()
            for i, d in zip(g, to): c[cur[i]] ^= 1 << i; c[d] ^= 1 << i
            out.append((c, tuple(zip(g, to))))
    return np.array([x[0] for x in out]), [x[1] for x in out]
ONE, m1 = moves(1); TWO, m2 = moves(2); GA = np.concatenate([ONE, TWO]); mg = m1 + m2; assert len(GA) == 1740
def ex(chg):
    c = C0.copy()
    for m, d in chg.items(): i = NM.index(m); c[cur[i]] ^= 1 << i; c[WD.index(d)] ^= 1 << i
    return c
EX = {'1호 표준 예': ex({'역곡': '금', '상동': '월'}), '1호 종합 예': ex({'오정': '월', '상동': '월'})}
NA = []
for x in range(1 << 15):
    m = sum(1 << i for j, i in enumerate(wk) if x >> j & 1); NA.append([m, 0, 0, 0, sum(1 << i for i in wk) ^ m])
NA = np.array(NA); naN = np.array([sum(bin(int(a ^ b)).count('1') for a, b in zip(c, C0)) // 2 for c in NA])
DA = []; sat = next(i for i in range(n) if i not in wk); fixed = []
for none in range(n):
    rest = [i for i in range(n) if i != none]
    for fr in itertools.combinations(rest, 5):
        f = sum(1 << i for i in fr); DA.append([sum(1 << i for i in rest) ^ f, 0, 0, 0, f]); fixed.append(none == sat)
DA = np.array(DA); fixed = np.array(fixed); assert len(DA) == 48048 and fixed.sum() == 3003

# ---- 재현
t48 = list(csv.DictReader(open(f'{BD}/P060/P060_48판.csv', encoding='utf-8-sig'))); bad = 0
for r in t48:
    p = [('', gap(int(r['거리'])), opn(r['시간표'], hm(r['시각'])))]; e = EX['1호 표준 예' if r['시간표'] == '표준데이터' else '1호 종합 예']
    bad += int(Wof(C0[None], p)[0, 0] != int(r['W'])) + int(Wof(e[None], p)[0, 0] != int(r['바꾼뒤W']))
i20 = [p[0] for p in PAN].index('표준데이터 1500m 19·20시대'); w20 = Wof(DA, [PAN[i20]])[:, 0]; w3 = w20[fixed]
s0, s1, s2 = (int(64 - Wof(c[None], PS)[0, 0]) for c in (C0, *EX.values()))
print('재현: 첫 바퀴 48판과 다른 값', bad, '· 지금', W0[i20], '· 48,048 중 더 작은 것', round(100 * (w20 < W0[i20]).mean(), 2), '% 최소', w20.min(), '· 3,003 중', int((w3 < W0[i20]).sum()), '최소', w3.min(), '· 하굣길 지금/표준 예/종합 예', s0, s1, s2)
assert bad == 0 and W0[i20] == 178230 and round(100 * (w20 < 178230).mean(), 2) == 25.81 and w20.min() == 55015 and (w3 < 178230).sum() == 452 and (s0, s1, s2) == (17, 16, 11)

# ---- 본 계산
N18 = len(PAN); LAB = [p[0] for p in PAN + PS]
def desc(mv): return ' + '.join(sorted(f'{WD[cur[i]]}→{WD[d]}' for i, d in mv))
def red(W): return 1 - W / W0
def report(name, C, cnt=None):
    W = Wof(C, PAN + PS); R = red(W); res = {}
    for lab, k in (('밤 18판', N18), ('밤 18판+하굣길', N18 + 1)):
        ok = (W[:, :k] <= W0[:k]).all(1); real = ok & (W[:, :k] < W0[:k]).any(1); allb = (W[:, :k] < W0[:k]).all(1); mn = R[:, :k].min(1); av = R[:, :k].mean(1)
        o = np.lexsort((np.zeros(len(C)) if cnt is None else cnt, -av.round(12), -mn.round(12))); b = o[0]; res[k] = (real, allb, mn, av, o)
        print(f'[{name}] {len(C):,}가지 · {lab}: 나빠지지 않음(헛바꿈 뺌) {real.sum():,} · 모두 나아짐 {allb.sum():,} · 최선의 판별 줄어든 비율 최소 {100*mn[b]:.1f}% 평균 {100*av[b]:.1f}% 최대 {100*R[b,:k].max():.1f}% (같은 최선 {int(((mn.round(12)==mn[b].round(12))&(av.round(12)==av[b].round(12))).sum())})' + (f' 바꾸는 관 {cnt[b]}' if cnt is not None else ''))
    bl = (W > W0).mean(0); print('     나빠지는 배정의 몫(판별 %):', {l: float(round(100 * x, 1)) for l, x in zip(LAB, bl)})
    return W, R, res
cg = np.array([1] * 60 + [2] * 1680)
W, R, res = report('가 1·2관, 월~금 어디든', GA, cg)
mf = np.array([all(d in (0, 4) for _, d in m) for m in mg]); report('가-월금', GA[mf], cg[mf]); report('가 중 1관만', GA[:60], cg[:60])
for k in (N18, N18 + 1):
    real, allb, mn, av, o = res[k]; print(f'\n-- 가, {k}판: 나빠지지 않는 배정을 옮긴 요일로 나눠 셈'); cc = {}
    for i in np.where(real)[0]: cc[desc(mg[i])] = cc.get(desc(mg[i]), 0) + 1
    print(cc)
    for i in o[:5]: print('  상위', desc(mg[i]), f'최소 {100*mn[i]:.2f}% 평균 {100*av[i]:.2f}%', '나빠지지 않음' if (W[i, :k] <= W0[:k]).all() else '나빠짐', f'· 하굣길 {64-W[i,-1]}곳')
    for e, c in EX.items():
        q = 1 - Wof(c[None], PAN + PS)[0, :k] / W0[:k]; r = 1 + int((mn > q.min() + 1e-12).sum()); print(f'  {e}: 최소 {100*q.min():.1f}% 평균 {100*q.mean():.1f}% 나빠진 판 {(q < -1e-12).sum()}/{k} · 순위 {r}/1740 · 평균으로 {1 + int((av > q.mean() + 1e-12).sum())}번째')
best = res[N18][4][0]; best19 = res[N18 + 1][4][0]
print('\n18판 최선과 19판 최선이 같은가', best == best19)

print(); report('나 월/금 2^15', NA, naN); report('다 48,048', DA); report('다 중 토요일 그대로 3,003', DA[fixed])
BIG = {}
for k in (3, 4):
    c, m = moves(k); w, r_, rs = report(f'라 {k}관', c, np.full(len(c), k)); BIG[k] = (c, m, w, rs)
for k in BIG:
    c, m, w, rs = BIG[k]
    for kk in (N18, N18 + 1): b = rs[kk][4][0]; print(f'라 {k}관 최선({kk}판):', desc(m[b]), f'하굣길 {64-w[b,-1]}곳 · 요일별 휴관 수', [bin(int(x)).count("1") for x in c[b]])

# ---- 고른 배정: 요일별 값, 다른 길로 다시 재기, 고른 뒤 시험
NEW = night((1250, 1750, 2500)) + [(f'14시 {r}m(두 시간표 같음)', gap(r), opn('표준데이터', 840)) for r in (1000, 1500, 2000)] + [(f'하굣길 {r}m', sch(r), aft['표준데이터']) for r in (500, 1000, 1500)]
assert opn('표준데이터', 840) == opn('종합자료실', 840)
def direct(c, b, t, r):   # 표를 쓰지 않는 다른 길
    v = []
    for d in range(5):
        o = [P[i] for i in range(n) if HR[b][i][0] <= t < HR[b][i][1] and not int(c[d]) >> i & 1]
        v.append(sum(int(x) for k, x in zip(ks, pop) if not any(geo[k].dwithin(p, r) for p in o)))
    return v
show = [('가 최선(18판)', GA[best])] + ([('가 최선(19판)', GA[best19])] if best19 != best else []) + list(EX.items())
for nm, c in show:
    d5 = days(c[None], PAN + PS)[0]; d0 = days(C0[None], PAN + PS)[0]; print(f'\n== {nm} · 요일별 휴관 관 수', [bin(int(x)).count('1') for x in c])
    for l, a, b_ in zip(LAB, d0, d5): print(f'  {l}: 지금 {a.tolist()} 최대 {a.max():,} → {b_.tolist()} 최대 {b_.max():,} ({100*(b_.max()/a.max()-1):+.1f}%)')
    bad = sum(int((np.array(direct(c, b, t, r)) != d5[j]).sum()) for j, (b, r, t) in enumerate((b, r, t) for b in HR for r in (1000, 1500, 2000) for t, _ in BL)); print('  다른 길로 잰 값과 차이(0 이어야)', bad); assert bad == 0
    a, z = Wof(np.array([C0, c]), NEW); print(f'  고른 뒤 시험 {len(NEW)}판: 나빠짐 {(z > a).sum()} · 같음 {(z == a).sum()} · 나아짐 {(z < a).sum()}'); print('   ', [(p[0], int(x), int(y)) for p, x, y in zip(NEW, a, z)])
real = res[N18][0]; a = Wof(C0[None], NEW)[0]; Z = Wof(GA[real], NEW); print('\n나빠지지 않는 배정들을 새 판에 넣으면: 새 판에서도 하나도 안 나빠지는 것', int((Z <= a).all(1).sum()), '/', int(real.sum()))

# ---- 계산 뒤에 더한 것(정의에 없던 곁값)
print('\n[뒤에 더함]'); tie = [i for i in res[N18][4] if abs(R[i, :N18].min() - R[best, :N18].min()) < 1e-9 and abs(R[i, :N18].mean() - R[best, :N18].mean()) < 1e-9]
print('같은 최선', len(tie), '가지가 같은 두 관인가', len({frozenset(i for i, _ in mg[x]) for x in tie}) == 1, [desc(mg[x]) for x in tie], '· 예시에 이름이 나온 관인가', [NM[i] in ('역곡', '상동', '오정') for i, _ in mg[best]], '· 평일 20시에 여는 관인가(표준, 종합)', [(bool(opn('표준데이터', 1200) >> i & 1), bool(opn('종합자료실', 1200) >> i & 1)) for i, _ in mg[best]], '· 일요일도 쉬는 관인가', ['일' in L[i]['CLOSE_DAY'].split('국가지정공휴일')[0].split('+') for i, _ in mg[best]])
other = [i for i in res[N18][4] if i not in set(tie)][0]; print('그다음', desc(mg[other]), f'최소 {100*R[other,:N18].min():.2f}% 평균 {100*R[other,:N18].mean():.2f}%')
f5 = lambda c, pan: days(c[None], pan)[0].sum(1)
z0, z1 = f5(C0, PAN + PS), f5(GA[best], PAN + PS); print('다섯 날 합: 늘어난 판', int((z1 > z0).sum()), '/', len(z0), [(l, int(a), int(b), f'{100*(b/a-1):+.1f}%') for l, a, b in zip(LAB, z0, z1)])
D5 = days(GA, PAN + PS); D05 = days(C0[None], PAN + PS); nd = (D5 <= D05).all((1, 2)); print('어느 요일도, 어느 19판에서도 나빠지지 않는 배정', int(nd.sum()), '· 그 가운데 한 값이라도 나아지는 것', int((nd & (D5 < D05).any((1, 2))).sum()))
for e, c in EX.items(): q = Wof(c[None], PAN + PS)[0]; print('가의 최선이', e, '보다 작거나 같은 판', int((W[best] <= q).sum()), '/ 19')
real = res[N18][0]; mfi = [i for i in np.where(real)[0] if mf[i]]; one = [i for i in res[N18][4] if i < 60 and real[i]]
for i in mfi + one[:1]: a, z = Wof(np.array([C0, GA[i]]), NEW); print(('월↔금 안에서 나빠지지 않는 하나' if i in mfi else '1관 최선'), desc(mg[i]), dict(zip(LAB, W[i].tolist())), '하굣길', 64 - int(W[i, -1]), f'곳 · 최소 {100*R[i,:N18].min():.1f}% 평균 {100*R[i,:N18].mean():.1f}% 최대 {100*R[i,:N18].max():.1f}% · 새 {len(NEW)}판에서 나빠짐 {(z > a).sum()}', '· 이름이 나온 관', [NM[j] in ('역곡', '상동', '오정') for j, _ in mg[i]])
for lab, sub in (('표준데이터 9판', range(9)), ('종합자료실 9판', range(9, 18)), ('1,500m 6판', [j for j in range(18) if '1500m' in LAB[j]])):
    sub = list(sub); r = R[:, sub]; b = np.lexsort((-r.mean(1).round(12), -r.min(1).round(12)))[0]; print(f'{lab}만 보고 고르면: 최소 {100*r[b].min():.1f}% · 18판에서는 최소 {100*R[b,:N18].min():.1f}% 나빠진 판 {(W[b,:N18] > W0[:N18]).sum()} · 18판 최선과 같은 두 관인가', {i for i, _ in mg[b]} == {i for i, _ in mg[best]})

if OUT:
    with open(f'{OUT}/P060_둘째_배정별판별_1121.csv', 'w', encoding='utf-8-sig', newline='') as fo:
        w = csv.writer(fo); w.writerow(['배정', '바꾼_관수', *[l + '_값' for l in LAB], '밤18판_줄어든비율_최소%', '밤18판_평균%', '밤18판_최대%', '밤18판_나빠진_판수', '하굣길_나빠짐'])
        def line(nm, k, x): q = 1 - x[:N18] / W0[:N18]; w.writerow([nm, k, *map(int, x), *[f'{100*v + 0:.1f}' for v in (q.min(), q.mean(), q.max())], int((x[:N18] > W0[:N18]).sum()), '예' if x[-1] > W0[-1] else '아니오'])
        line('지금', 0, W0)
        for e, c in EX.items(): line(e, 2, Wof(c[None], PAN + PS)[0])
        for i in mfi: line(f'월↔금 안에서 나빠지지 않는 하나 ({desc(mg[i])})', 2, W[i])
        line(f'1관 최선 ({desc(mg[one[0]])})', 1, W[one[0]])
        for j, i in enumerate(res[N18][4][:30]): line(f'1·2관 상위 {j + 1} ({desc(mg[i])})', int(cg[i]), W[i])
        for k in BIG: c, m, ww, rs = BIG[k]; b = rs[N18][4][0]; line(f'{k}관 최선 ({desc(m[b])})', k, ww[b])
