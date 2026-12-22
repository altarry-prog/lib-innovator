#!/usr/bin/env python3
"""C066-10~12 독립 재계산(검증원 4). 연구원 코드를 보지 않고 정의_1621·정의_1321 로만 짬. 원천 모두 공개.
쓰는 법: python3 code/검증_P066_1621_검증원4.py [culture-files 경로]"""
import csv, gzip, io, random, sys
from collections import Counter, defaultdict
from datetime import date, timedelta as T
from pathlib import Path
from statistics import median
R = Path(__file__).resolve().parents[1]
CF = Path(sys.argv[1] if len(sys.argv) > 1 else R.parent / 'culture-files')
D = lambda s: date.fromisoformat(s)
# 평일에 걸린 관공서 공휴일·대체·임시·선거일과 5월 1일 (검증원이 따로 적음)
HOL = {2021: '0101 0211 0212 0301 0505 0519 0816 0920 0921 0922 1004 1011',
       2022: '0131 0201 0202 0301 0309 0505 0601 0606 0815 0909 0912 1003 1010',
       2023: '0123 0124 0301 0501 0505 0529 0606 0815 0928 0929 1002 1003 1009 1225',
       2024: '0101 0209 0212 0301 0410 0501 0506 0515 0606 0815 0916 0917 0918 1001 1003 1009 1225',
       2025: '0101 0127 0128 0129 0130 0303 0501 0505 0506 0603 0606 0815 1003 1006 1007 1008 1009 1225'}
H = {date(y, int(x[:2]), int(x[2:])) for y, s in HOL.items() for x in s.split()}
def rd(p):
    return csv.DictReader(io.StringIO(gzip.open(p).read().decode('utf-8-sig')))
def days(a, b):
    while a <= b:
        yield a; a += T(1)

libs = [r['도서관명'] for r in csv.DictReader(open(R/'lab/board/P066/공공41.csv', encoding='utf-8-sig'))]
gu = {r['도서관명']: r['구군'] for r in csv.DictReader(open(R/'lab/board/P067/관갈래.csv', encoding='utf-8-sig'))}
N = {g: Counter() for g in libs}; n = 0
for r in rd(CF/'data/15089207/latest.csv.gz'):
    n += 1
    if r['도서관명'] in N: N[r['도서관명']][D(r['신청일자'][:10])] += 1
C = {g: set() for g in libs}; m = bad = 0
for r in rd(CF/'data/15089208/latest.csv.gz'):
    m += 1
    if r['도서관명'] in C:
        try: C[r['도서관명']].add(D(r['휴관일'][:10]))
        except ValueError: bad += 1
print('줄', n, m, '달력에 없는 날(41관)', bad, '관', len(libs), '휴관 자료에 이어진 관', sum(bool(C[g]) for g in libs), '공휴 평일', len(H))

def gaps(g, Y):
    ds = list(days(date(Y, 7, 1), date(Y+1, 6, 30)))
    tot, hit = Counter(), Counter()
    for d in ds:
        if d.month not in (12, 1):
            tot[d.weekday()] += 1; hit[d.weekday()] += N[g][d] > 0
    q = {w: 1-(hit[w]+.5)/(tot[w]+1) for w in range(7)}
    out, run = set(), []
    for d in ds+[None]:
        if d and N[g][d] == 0: run.append(d); continue
        if len(run) >= 14:
            p = len(ds)
            for x in run: p *= q[x.weekday()]
            if p < .01: out |= set(run)
        run = []
    return out
def target(g, a, b):
    k = [d for d, v in N[g].items() if v]
    return sum(N[g][d] for d in days(a, b)) >= 300 and min(k) < a and max(k) > b
def ci(items, f, B=1000, seed=66):
    """items: (d, ...) 목록. f(목록)->값"""
    by = defaultdict(list)
    for t in items: by[t[0]].append(t)
    ks = sorted(by); rnd = random.Random(seed)
    v = sorted(f([t for k in rnd.choices(ks, k=len(ks)) for t in by[k]]) for _ in range(B))
    return v[24], v[974]

def run(gapmode, verbose=True):
    G = {g: set().union(*(gaps(g, Y) for Y in range(2020, 2026)
         if gapmode == 'all' or target(g, date(Y, 7, 1), date(Y+1, 6, 30)))) for g in libs}
    TY = {(g, y) for g in libs for y in range(2021, 2026) if target(g, date(y, 1, 1), date(y, 12, 31))}
    see = lambda g, d: (g, d.year) in TY and d.weekday() < 5 and d not in H and d not in G[g]
    op = lambda g, d: see(g, d) and d not in C[g]
    trip = lambda g, d: all(op(g, d+T(7*k)) for k in (-1, 0, 1))
    e = lambda g, d: (N[g][d-T(7)]+N[g][d+T(7)])/2
    P = []; wd = Counter()
    for g, y in sorted(TY):
        for w in range(5):
            ds = [d for d in days(date(y, 1, 1), date(y, 12, 31)) if d.weekday() == w and d not in H]
            sh = sum(d in C[g] for d in ds)/len(ds)
            if not .2 <= sh <= .8: continue
            wd[w] += 1
            for d in ds:
                if d in C[g] and d-T(1) not in C[g] and d+T(1) not in C[g] and see(g, d) and op(g, d-T(7)) and op(g, d+T(7)):
                    P.append((d, g))
    S = lambda X: sum(N[g][d] for d, g in X); E = lambda X: sum(e(g, d) for d, g in X)
    ratio = lambda X: S(X)/E(X) if E(X) else float('nan')
    def fake(X, j): return [(d+T(j), g) for d, g in X if d.weekday() == 0 and trip(g, d+T(j))]
    print('\n### 끊긴 기간:', gapmode, '| 대상 관×해', len(TY), '격주 요일', dict(wd))
    print('C10 짝', len(P), '관', len({g for _, g in P}), S(P), E(P), round(ratio(P), 3), 'CI', ci(P, ratio))
    if not verbose: return
    print(' 0건 몫', sum(N[g][d] == 0 for d, g in P)/len(P), sum((N[g][d-T(7)] == 0)+(N[g][d+T(7)] == 0) for d, g in P)/len(P)/2)
    r = []
    for g in {g for _, g in P}:
        X = [t for t in P if t[1] == g]
        if len(X) >= 10 and E(X) >= 20: r.append(ratio(X))
    print(' 관별', len(r), min(r), median(r), max(r))
    print(' 가짜', [(len(fake(P, j)), round(ratio(fake(P, j)), 3)) for j in (1, 2, 3, 4)])
    # C066-11
    odd = Counter(); al = Counter()
    for d, g in P: al[g] += 1; odd[g] += ((d.day-1)//7+1) % 2
    A = {g for g in al if odd[g]*2 > al[g]}
    FF = {(d, g): [x for j in (2, 3, 4) for x in fake([(d, g)], j)] for d, g in P}
    fr = lambda X: ratio([x for t in X for x in FF[t]])
    div = lambda X: ratio(X)/fr(X)
    for nm, X in (('모두', P), ('첫셋', [t for t in P if t[1] in A]), ('둘넷', [t for t in P if t[1] not in A])):
        print('C11', nm, '관', len({g for _, g in X}), '짝', len(X), '본', round(ratio(X), 3), 'ㄴ', round(fr(X), 3), '나눔', round(div(X), 3), 'CI', ci(X, div))
    # C066-12
    byd = defaultdict(set)
    for d, g in P: byd[d].add(g)
    nb = [(d, i) for d in byd for i in libs if i not in byd[d] and gu[i] in {gu[g] for g in byd[d]} and trip(i, d)]
    ot = [(d, i) for d in byd for i in libs if gu[i] not in {gu[g] for g in byd[d]} and trip(i, d)]
    print('C12 이웃', len(nb), '관', len({g for _, g in nb}), S(nb), E(nb), round(ratio(nb), 3), 'CI', ci(nb, ratio))
    print(' 가짜(이웃 짝을 옮김)', [(len(fake(nb, j)), round(ratio(fake(nb, j)), 3)) for j in (1, 2, 3, 4)])
    f2 = []
    for j in (1, 2, 3, 4):
        fb = defaultdict(set)
        for d, g in fake(P, j): fb[d].add(g)
        X = [(d, i) for d in fb for i in libs if i not in fb[d] and gu[i] in {gu[g] for g in fb[d]} and trip(i, d)]
        f2.append((len(X), round(ratio(X), 3)))
    print(' 가짜(쉬는 짝을 옮긴 뒤 이웃 다시 찾기)', f2)
    f3 = []
    for j in (1, 2, 3, 4):
        X = [(d+T(j), i) for d in byd for i in libs if i not in byd[d] and gu[i] in {gu[g] for g in byd[d]} and trip(i, d+T(j))]
        f3.append((len(X), round(ratio(X), 3)))
    print(' 가짜(이웃 후보 전부에서 d+j 조건만)', f3)
    print(' 다른 구군', len(ot), '관', len({g for _, g in ot}), round(ratio(ot), 3), 'CI', ci(ot, ratio))
    # 이웃 비를 관 하나씩 빼기, 기간 나눔 — 문장 살피기용
    v = [ratio([t for t in nb if t[1] != g]) for g in {g for _, g in nb}]
    print(' 이웃 관 하나씩 빼기', round(min(v), 3), round(max(v), 3))
    # 문장 살피기(곁셈, 정의 밖): C11 의 '견줄 날에 달의 첫 주가 들어가 낮게 나온다'
    nth = lambda d: (d.day-1)//7+1
    B2 = [t for t in P if t[1] not in A]
    X = [t for t in B2 if (t[0]-T(7)).day > 7 and (t[0]+T(7)).day > 7]
    print('곁 둘넷: 견줄 날이 1~7일인 짝 뺌', len(X), round(ratio(X), 3), '| 나머지', len(B2)-len(X), round(ratio([t for t in B2 if t not in X]), 3))
    X = [t for t in P if (t[0]-T(7)).day > 7 and (t[0]+T(7)).day > 7]
    print('곁 모두: 같은 뺌', len(X), round(ratio(X), 3))
    for nm, Z in (('첫셋', [t for t in P if t[1] in A]), ('둘넷', B2)):
        ds = {d for d, _ in Z}; bi = {g for _, g in P}
        X = [(d, i) for d in ds for i in libs if i not in bi and trip(i, d)]
        print('곁', nm, '무리가 쉰 날짜에 격주로 쉬지 않는 관의 비', len(X), '관', len({i for _, i in X}), round(ratio(X), 3))
        print('   몇째 월요일', dict(sorted(Counter(nth(d) for d, _ in Z).items())))
    for w in (0, 2, 3, 4):
        s, k = Counter(), Counter()
        for g in libs:
            for d in days(date(2021, 1, 1), date(2025, 12, 31)):
                if d.weekday() == w and op(g, d): s[nth(d)] += N[g][d]; k[nth(d)] += 1
        print('곁 여는 날 하루 평균, 요일', w, {x: (k[x], round(s[x]/k[x], 2)) for x in sorted(k)})
    # 곁: 같은 날짜에 문을 연, 격주로 쉬지 않는 관의 비로 나눈 값. 날짜 묶음으로 함께 다시 뽑기
    bi = {g for _, g in P}
    for nm, Z in (('모두', P), ('첫셋', [t for t in P if t[1] in A]), ('둘넷', B2)):
        U = [(d, g, 1) for d, g in Z] + [(d, i, 0) for d in {d for d, _ in Z} for i in libs if i not in bi and trip(i, d)]
        f = lambda X: ratio([(d, g) for d, g, z in X if z]) / ratio([(d, g) for d, g, z in X if not z])
        print('곁', nm, '÷ 같은 날 연 관의 비', round(ratio([(d, g) for d, g, z in U if not z]), 3), '=', round(f(U), 3), 'CI', ci(U, f))
        K = {i for _, i, z in U if not z}
        v = [f([t for t in U if t[1] != i]) for i in K]
        print('   견줌 관 하나씩 빼기', round(min(v), 3), round(max(v), 3))
run('all'); run('target', False)
