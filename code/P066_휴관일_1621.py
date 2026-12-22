"""P066 넷째 바퀴: 쉬는 날의 희망도서 신청. 정의: lab/board/P066/정의_1621.md
쓰는 법: python3 code/P066_휴관일_1621.py [culture-files 경로]   (원천 모두 공개, 이용조건 "제한 없음")"""
import csv, gzip, io, sys, os, random, math, datetime as dt
from collections import Counter, defaultdict
from statistics import median
CF = sys.argv[1] if len(sys.argv) > 1 else '../culture-files'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
D = dt.date; T = dt.timedelta
def load(p): return list(csv.DictReader(io.TextIOWrapper(gzip.open(f'{CF}/data/{p}/latest.csv.gz'), encoding='utf-8-sig')))
def tab(p): return list(csv.DictReader(open(f'{ROOT}/{p}', encoding='utf-8-sig')))
pub = [r['도서관명'] for r in tab('lab/board/P066/공공41.csv')]
gu = {r['도서관명']: r['구군'] for r in tab('lab/board/P067/관갈래.csv')}
rows = load('15089207'); hr = load('15089208')
C = defaultdict(Counter)
for r in rows: C[r['도서관명']][D.fromisoformat(r['신청일자'])] += 1
H = defaultdict(set); bad = 0
for r in hr:
    try: H[r['도서관명']].add(D.fromisoformat(r['휴관일']))
    except ValueError: bad += 1
공휴 = {D(int('20'+y), int(x[:2]), int(x[2:])) for y, s in {
 '21': '0101 0211 0212 0301 0501 0505 0519 0816 0920 0921 0922 1004 1011',
 '22': '0131 0201 0202 0301 0309 0501 0505 0601 0606 0815 0909 0912 1003 1010',
 '23': '0123 0124 0301 0501 0505 0529 0606 0815 0928 0929 1002 1003 1009 1225',
 '24': '0101 0209 0212 0301 0410 0501 0506 0515 0606 0815 0916 0917 0918 1001 1003 1009 1225',
 '25': '0101 0127 0128 0129 0130 0303 0501 0505 0506 0603 0606 0815 1003 1006 1007 1008 1009 1225'}.items() for x in s.split()}

def rng(a, b): return [a+T(i) for i in range((b-a).days+1)]
def elig(c, a, b): return min(c) < a and max(c) > b and sum(v for d, v in c.items() if a <= d <= b) >= 300
def gaps(c, y):                       # 정의_1321 4절
    ds = rng(D(y, 7, 1), D(y+1, 6, 30)); q = {}
    for w in range(7):
        v = [c.get(d, 0) for d in ds if d.weekday() == w and d.month not in (12, 1)]
        q[w] = 1-(sum(x > 0 for x in v)+.5)/(len(v)+1)
    runs, cur = [], []
    for d in ds+[None]:
        if d and c.get(d, 0) == 0: cur.append(d)
        elif cur: runs.append(cur); cur = []
    return [r for r in runs if len(r) >= 14 and sum(math.log(q[d.weekday()]) for d in r)+math.log(len(ds)) < math.log(.01)]

print('== 1. 알려진 값 재현')
print('신청 줄', len(rows), '(meta 474,368) 관', len(C), '기간', min(min(c) for c in C.values()), max(max(c) for c in C.values()))
print('휴관 줄', len(hr), '(meta 89,204) 관', len({r['도서관명'] for r in hr}), '없는 날짜', bad, '| 이름 같은 관', len(set(C) & set(H)), '공공판', sum(n in H and n in C for n in pub), '/', len(pub))
G = {(n, y): gaps(C[n], y) for n in pub for y in range(2020, 2026)}
E = [(n, y) for n in pub for y in range(2021, 2026) if elig(C[n], D(y, 7, 1), D(y+1, 6, 30))]
mx = [max(G[k], key=len) for k in E if G[k]]
print('C066-01: 대상', len(E), '빈 기간', len(mx), '겨울 걸침', sum(any(d.month in (12, 1) for d in g) for g in mx), '(확인 값 165·139·134)')

YS = range(2021, 2026)
EL = {(n, y) for n in pub for y in YS if elig(C[n], D(y, 1, 1), D(y, 12, 31))}
cut = {n: {d for y in range(2020, 2026) for g in G[n, y] for d in g} for n in pub}
print('달력 해 대상 관×해', len(EL), '관', len({n for n, _ in EL}), '(확인 값 163·37)')
def use(n, d): return (n, d.year) in EL and d.weekday() < 5 and d not in 공휴 and d not in cut[n]
def opn(n, d): return use(n, d) and d not in H[n]
def shut(n, d): return use(n, d) and d in H[n] and d-T(1) not in H[n] and d+T(1) not in H[n]
share = {}
for n, y in EL:
    for w in range(5):
        v = [d for d in rng(D(y, 1, 1), D(y, 12, 31)) if d.weekday() == w and d not in 공휴]
        share[n, y, w] = sum(d in H[n] for d in v)/len(v)
def pair(n, d): return (C[n].get(d, 0), (C[n].get(d-T(7), 0)+C[n].get(d+T(7), 0))/2)
def opn2(n, d): return opn(n, d-T(7)) and opn(n, d+T(7))
def rat(L): e = sum(x[3] for x in L); return sum(x[2] for x in L)/e if e else float('nan')
def ci(L):
    by = defaultdict(lambda: [0, 0])
    for n, d, a, e in L: by[d][0] += a; by[d][1] += e
    ks = sorted(by); R = random.Random(66); o = []
    for _ in range(1000):
        s = R.choices(ks, k=len(ks)); o.append(sum(by[k][0] for k in s)/max(1e-9, sum(by[k][1] for k in s)))
    o.sort(); return round(o[24], 3), round(o[974], 3)
def show(t, L):
    if not L: print(t, '없음'); return
    print(t, '짝', len(L), '관', len({x[0] for x in L}), '날짜', len({x[1] for x in L}), '건수', sum(x[2] for x in L), '견줄', sum(x[3] for x in L), '비', round(rat(L), 3), '95%', ci(L))
def bylib(L):
    g = defaultdict(list)
    for x in L: g[x[0]].append(x)
    v = sorted(rat(x) for x in g.values() if len(x) >= 10 and sum(i[3] for i in x) >= 20)
    if v: print('   관마다 비: 관', len(v), '가운데', round(median(v), 3), '범위', round(v[0], 3), round(v[-1], 3), '| 0.9 이하', sum(x <= .9 for x in v), '1 이상', sum(x >= 1 for x in v))

print('\n== 3. 본: 격주 요일, 앞뒤 주 같은 요일')
days = rng(D(2021, 1, 1), D(2025, 12, 31))
A0 = [(n, d) for n in pub for d in days if shut(n, d) and .2 <= share[n, d.year, d.weekday()] <= .8]
A = [(n, d)+pair(n, d) for n, d in A0 if opn2(n, d)]
print('격주 요일의 쉬는 날', len(A0), '요일', Counter('월화수목금'[d.weekday()] for _, d in A0))
show('본 비', A); bylib(A)
print('   0건 몫: 쉬는 날', round(100*sum(x[2] == 0 for x in A)/len(A), 1), '견줄 날', round(100*sum(C[n].get(d+T(k), 0) == 0 for n, d, *_ in A for k in (-7, 7))/2/len(A), 1))
for y in YS: show(f'   {y}', [x for x in A if x[1].year == y])

print('\n== 4. 곁: 매주 쉬는 관, 같은 주 다른 평일')
def wk(n, d):
    o = [d-T(d.weekday())+T(i) for i in range(5)]; o = [x for x in o if x != d and opn(n, x)]
    return (n, d, C[n].get(d, 0), sum(C[n].get(x, 0) for x in o)/len(o)) if len(o) >= 3 else None
B = [x for n in pub for d in days if shut(n, d) and share[n, d.year, d.weekday()] > .8 for x in [wk(n, d)] if x]
BM = [x for x in B if x[1].weekday() == 0]
OM = [x for n in pub for d in days if d.weekday() == 0 and opn(n, d) for x in [wk(n, d)] if x]
show('매주 요일 모두', B); bylib(B); show('월요일 매주 쉼', BM); bylib(BM); show('월요일 여는 관', OM); bylib(OM)
print('   나눈 값', round(rat(BM)/rat(OM), 3))
show('   (견줌) 격주 관의 쉬는 월요일을 같은 셈으로', [x for n, d in A0 if d.weekday() == 0 for x in [wk(n, d)] if x])

print('\n== 6. 가짜 시험')
for j in range(1, 5):
    show(f'   j={j}', [(n, d+T(j))+pair(n, d+T(j)) for n, d, *_ in A if d.weekday() == 0 and opn(n, d+T(j)) and opn2(n, d+T(j))])

print('\n== 5·7. 멈춤 규칙')
if rat(A) > .9: print('본 비 > 0.9 → 이웃 셈 하지 않음'); sys.exit()
sh = defaultdict(set)
for n, d, *_ in A: sh[d].add(n)
def nb(j, same):
    L = []
    for d in sorted(sh):
        gs = {gu[g] for g in sh[d]}
        for i in pub:
            x = d+T(j)
            if i in sh[d] or (gu[i] in gs) != same: continue
            if j and d.weekday(): continue
            if opn(i, d) and opn2(i, d) and opn(i, x) and opn2(i, x): L.append((i, x)+pair(i, x))
    return L
for j in range(5): show('이웃(같은 구·군)' if j == 0 else f'   가짜 j={j}', nb(j, True))
print('   구·군 수', len({gu[x[0]] for x in nb(0, True)})); bylib(nb(0, True))
show('다른 구·군', nb(0, False))

print('\n== [뒤] 값을 본 뒤 더한 확인 (정의 9절)')
print('쉬는 날이 그 달 몇째 월요일', sorted(Counter((x[1].day-1)//7+1 for x in A).items()))
show('ㄱ 그날 여는 공공판 관 모두(같은 구·군 + 다른 구·군)', nb(0, True)+nb(0, False)); bylib(nb(0, True)+nb(0, False))
F = [(n, d)+pair(n, d+T(j)) for n, d, *_ in A for j in (2, 3, 4) if opn(n, d+T(j)) and opn2(n, d+T(j))]
show('ㄴ 가짜 수·목·금 합침', F)
def ci2(X, Y):
    a = defaultdict(lambda: [0]*4)
    for k, L in ((0, X), (2, Y)):
        for x in L: a[x[1]][k] += x[2]; a[x[1]][k+1] += x[3]
    ks = sorted(a); R = random.Random(66); o = []
    for _ in range(1000):
        s = R.choices(ks, k=len(ks)); t = [sum(a[k][i] for k in s) for i in range(4)]
        o.append(t[0]/t[1]/(t[2]/t[3]))
    o.sort(); return round(rat(X)/rat(Y), 3), (round(o[24], 3), round(o[974], 3))
print('   본 비 ÷ ㄴ', ci2(A, F))
O = nb(0, True)+nb(0, False)
print('   본 비 ÷ ㄱ', ci2(A, O))
def first(x): return any((x[1]+T(k)).day <= 7 for k in (-7, 7))
A2 = [x for x in A if not first(x)]; F2 = [x for x in F if not first(x)]; O2 = [x for x in O if not first(x)]
show('ㄷ 견줄 월요일이 달의 1~7일인 짝을 뺌: 본', A2); show('   여는 관', O2); show('   가짜', F2)
show('   뺀 짝: 본', [x for x in A if first(x)]); show('   뺀 짝: 여는 관', [x for x in O if first(x)])
print('   달 안 자리별 하루 평균(격주 관 12곳, 화~금, 볼 날·여는 날):', end=' ')
g12 = {x[0] for x in A}; s = defaultdict(list)
for n in g12:
    for d in days:
        if d.weekday() and opn(n, d): s[min(5, (d.day-1)//7+1)].append(C[n].get(d, 0))
print({k: round(sum(v)/len(v), 2) for k, v in sorted(s.items())})
def nbf(L): return [(n, d)+pair(n, d+T(j)) for n, d, *_ in L for j in (2, 3, 4) if d.weekday() == 0 and opn(n, d+T(j)) and opn2(n, d+T(j))]
S = nb(0, True)
print('ㄹ 이웃 비 ÷ 그 관들의 같은 주 수·목·금 비: 같은 구·군', round(rat(nbf(S)), 3), ci2(S, nbf(S)), '| 다른 구·군', ci2(nb(0, False), nbf(nb(0, False))), '| 모두', ci2(O, nbf(O)))
L1 = sorted(round(rat([x for x in A if x[0] != n]), 3) for n in g12); L2 = sorted(round(rat([x for x in A if x[0] != n])/rat([x for x in F if x[0] != n]), 3) for n in g12)
print('ㅁ 관 하나씩 빼기: 본 비', L1[0], L1[-1], '| 본 비 ÷ ㄴ', L2[0], L2[-1])
b = defaultdict(list)
for x in A: b[x[0]].append((x[1].day-1)//7+1)
odd = {n for n, v in b.items() if sum(k in (1, 3, 5) for k in v) > len(v)/2}
for t, g in (('첫째·셋째 월요일 무리', odd), ('둘째·넷째 월요일 무리', g12-odd)):
    X = [x for x in A if x[0] in g]; Y = [x for x in F if x[0] in g]
    print('ㅂ', t, '관', len(g), '본 비', round(rat(X), 3), 'ㄴ', round(rat(Y), 3), '나눈 값', ci2(X, Y))
