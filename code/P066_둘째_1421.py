"""P066 둘째 바퀴. 정의: lab/board/P066/정의_1421.md (+ 정의_1321.md)
쓰는 법: python3 code/P066_둘째_1421.py [culture-files 경로]   (lib-innovator 어디서 돌려도 됨)"""
import csv, gzip, io, re, sys, datetime as dt
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import numpy as np
from scipy.stats import binomtest

CF = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/culture-files'
ROOT = Path(__file__).resolve().parent.parent
D, one = dt.date, dt.timedelta(days=1)
rows = list(csv.DictReader(io.TextIOWrapper(gzip.open(f'{CF}/data/15089207/latest.csv.gz'), encoding='utf-8-sig')))
글 = (ROOT/'lab/board/P066/공공41.csv').read_text(encoding='utf-8-sig')
이름들 = {r['도서관명'] for r in rows}
공공 = [n for n in dict.fromkeys(x.strip().strip('"') for l in 글.splitlines() for x in l.split(',')) if n in 이름들]
C = defaultdict(Counter)
for r in rows: C[r['도서관명']][D.fromisoformat(r['신청일자'])] += 1
print('줄', len(rows), '이름', len(C), '공공판', len(공공)); assert len(공공) == 41

def span(a, b): return [a+one*i for i in range((b-a).days+1)]
def elig(n, a, b):
    c = C[n]; return min(c) < a and max(c) > b and sum(v for d, v in c.items() if a <= d <= b) >= 300
def gaps(n, y, minlen=14):
    c = C[n]; ds = span(D(y, 7, 1), D(y+1, 6, 30)); q = {}
    for w in range(7):
        v = [d in c for d in ds if d.weekday() == w and d.month not in (12, 1)]
        q[w] = 1-(sum(v)+.5)/(len(v)+1)
    out, cur = [], []
    for d in ds+[None]:
        if d and d not in c: cur.append(d); continue
        if len(cur) >= minlen and sum(np.log(q[x.weekday()]) for x in cur)+np.log(len(ds)) < np.log(.01): out.append(cur)
        cur = []
    return out
def 겨울(g): return any(d.month in (12, 1) for d in g)
def qs(v): return [round(float(x), 3) for x in np.percentile(v, [25, 50, 75])]
def pc(a, b): return f'{a}/{b} {100*a/b:.1f}%'
YS = range(2021, 2026)

def c01(E, G):
    mx = [max(G[k], key=len) for k in E if G[k]]
    print('  빈 기간', pc(len(mx), len(E)), '사분위', qs([len(g) for g in mx]), '30+', sum(len(g) >= 30 for g in mx),
          '60+', sum(len(g) >= 60 for g in mx), '겨울', pc(sum(map(겨울, mx)), len(mx)))
def mm(n, y, m):
    ds = span(D(y, m, 1), D(y+(m == 12), m % 12+1, 1)-one); return sum(C[n].get(d, 0) for d in ds)/len(ds)
def c02(E):
    v = [mm(n, y, 12)/median(mm(n, y, m) for m in range(2, 12)) for n, y in E]
    print('  12월 비', len(v), qs(v), '0.5 미만', pc(sum(x < .5 for x in v), len(v)), '0건', pc(sum(x == 0 for x in v), len(v)))
    for y in YS:
        L = [n for n, yy in E if yy == y]; t = [sum(mm(n, y, m) for n in L) for m in range(1, 13)]
        print('   ', y, len(L), round(t[11]/median(t[1:11]), 3), end='')
    print()

E = [(n, y) for y in YS for n in 공공 if elig(n, D(y, 7, 1), D(y+1, 6, 30))]
G = {k: gaps(*k) for k in E}
F = [(n, y) for y in YS for n in 공공 if elig(n, D(y, 1, 1), D(y, 12, 31))]
온 = [n for n in 공공 if sum(a == n for a, _ in F) == 5]
print('== 재현(37관)'); c01(E, G); c02(F)
print('== 온전판', len(온), '관'); c01([k for k in E if k[0] in 온], G); c02([k for k in F if k[0] in 온])

print('== C066-03 다시 셈')
doy = {n: [(lambda d: d.timetuple().tm_yday-(y == 2024))(max(d for d in C[n] if d.year == y)) for y in YS] for n in 온}
S = [sum(np.sign(v[j]-v[i]) for i in range(5) for j in range(i+1, 5)) for v in doy.values()]
a, b = sum(s < 0 for s in S), sum(s > 0 for s in S)
print('  가운데', [median(v[i] for v in doy.values()) for i in range(5)], '음', a, '양', b, '0', len(S)-a-b, 'p', round(binomtest(a, a+b).pvalue, 4),
      '12-16 전', [sum(v[i] < 350 for v in doy.values()) for i in range(5)])

print('== 늘 / 거의 안')
def 무리(lab, f, libs):
    X = {k: f(k) for k in E if k[0] in libs}
    p = {y: np.mean([v for k, v in X.items() if k[1] == y]) for y in YS}
    cnt, obs, exp = Counter(), Counter(), Counter()
    for n in libs:
        ys = [y for m, y in X if m == n]; s = sum(X[n, y] for y in ys); T = len(ys); cnt[f'{s}/{T}'] += 1
        pmf = np.array([1.])
        for y in ys: pmf = np.convolve(pmf, [1-p[y], p[y]])
        for j, pr in enumerate(pmf):
            g = '늘' if j == T else '거의 안' if j/T <= .25 else '사이'; exp[g] += pr
            if j == s: obs[g] += 1
    print(' ', lab, len(libs), '관', dict(obs), '기대', {k: round(v, 2) for k, v in exp.items()}, '분포', dict(sorted(cnt.items())), '철별', {y: round(100*v, 1) for y, v in p.items()})
볼 = [n for n in 공공 if sum(a == n for a, _ in E) >= 4]
무리('본', lambda k: bool(G[k]), 볼)
무리('겨울만', lambda k: any(map(겨울, G[k])), 볼)
for L in (21, 30): 무리(f'{L}일', lambda k: bool(gaps(*k, L)), 볼)
무리('온전판', lambda k: bool(G[k]), [n for n in 볼 if n in 온])

print('== 달별', len(E), '관×철, 빈 기간', sum(map(len, G.values())))
날, 분, 걸 = Counter(), Counter(), Counter(); 시겨, 시밖 = Counter(), Counter()
for (n, y), gs in G.items():
    for d in span(D(y, 7, 1), D(y+1, 6, 30)): 분[d.month] += 1
    for m in {d.month for g in gs for d in g}: 걸[m] += 1
    for g in gs:
        for d in g: 날[d.month] += 1
        (시겨 if 겨울(g) else 시밖)[g[0].month] += 1
for m in (7, 8, 9, 10, 11, 12, 1, 2, 3, 4, 5, 6):
    print(f'  {m}월 끊긴 날 {100*날[m]/분[m]:.1f}% ({날[m]}/{분[m]}) 걸친 관×철 {걸[m]} 시작 겨울 {시겨[m]} 밖 {시밖[m]}')
allg = [g for gs in G.values() for g in gs]; 밖 = [g for g in allg if not 겨울(g)]
print('  모두', f'{100*sum(날.values())/sum(분.values()):.1f}%', '12·1월 몫', pc(날[12]+날[1], sum(날.values())), '10~2월 몫', pc(sum(날[m] for m in (10, 11, 12, 1, 2)), sum(날.values())),
      '| 겨울 걸침', len(allg)-len(밖), '밖', len(밖), '밖 길이', qs([len(g) for g in 밖]), '밖이 있는 관×철', sum(any(not 겨울(g) for g in gs) for gs in G.values()), '관', len({k[0] for k, gs in G.items() if any(not 겨울(g) for g in gs)}))
print('  밖만 있는 관×철', sum(bool(gs) and not any(map(겨울, gs)) for gs in G.values()), '| 7-1 시작', sum((g[0].month, g[0].day) == (7, 1) for g in allg), '6-30 끝', sum((g[-1].month, g[-1].day) == (6, 30) for g in allg),
      '| 철별 밖', dict(Counter(y for (_, y), gs in G.items() for g in gs if not 겨울(g))))

print('== 취소 꼬리표')
K = re.compile(r'[\[(<]\s*(이용자\s*(중도)?\s*취소|취소함?|구입중취소)\s*[\])>]')
T = Counter((r['도서관명'], r['신청일자'][:4]) for r in rows); X = Counter((r['도서관명'], r['신청일자'][:4]) for r in rows if K.search(r['서명']))
print('  줄', sum(X.values()), '관', len({n for n, _ in X}), '관×해 몫(이름 없이)', sorted((y, X[n, y], T[n, y], round(100*X[n, y]/T[n, y], 1)) for n, y in X))
print('  [전공도서로 구입불가]', sum('전공도서로 구입불가' in r['서명'] for r in rows), '관', len({r['도서관명'] for r in rows if '전공도서로 구입불가' in r['서명']}),
      '겹치는 관', len({r['도서관명'] for r in rows if '전공도서로 구입불가' in r['서명']} & {n for n, _ in X}))

# --- 아래는 값을 본 뒤 더한 확인(정의_1421.md 6절) ---
print('== [뒤] 7월 1일에서 자르지 않음')
A, Z = D(2021, 7, 1), D(2026, 6, 30); 이은 = []; 넘 = 0
for n in 온:
    q = {}
    for y in YS:
        ds = span(D(y, 7, 1), D(y+1, 6, 30))
        for w in range(7):
            v = [d in C[n] for d in ds if d.weekday() == w and d.month not in (12, 1)]; q[y, w] = 1-(sum(v)+.5)/(len(v)+1)
    cur = []
    for d in span(A, Z)+[None]:
        if d and d not in C[n]: cur.append(d); continue
        if len(cur) >= 14 and sum(np.log(q[x.year-(x.month < 7), x.weekday()]) for x in cur)+np.log(365) < np.log(.01): 이은.append(cur)
        cur = []
자른 = [g for k, gs in G.items() if k[0] in 온 for g in gs]
tot = Counter(d.month for d in span(A, Z))
for lab, L in (('자른', 자른), ('안 자른', 이은)):
    m = Counter(d.month for g in L for d in g)
    print(' ', lab, len(온), '관 빈 기간', len(L), '겨울 밖', sum(not 겨울(g) for g in L), {k: round(100*m[k]/tot[k]/len(온), 1) for k in range(1, 13)}, '7-1 걸침', sum((7, 1) in {(d.month, d.day) for d in g} for g in L))
print('  볼 관과 온전 관이 같은가', set(볼) == set(온))
