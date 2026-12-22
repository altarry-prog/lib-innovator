# 검증원 3 — C064-07 을 정의 글만 보고 따로 계산. python3 code/검증_1421_3_P064.py <gov-lib-data>
import csv, sys, re, importlib, numpy as np
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0]); V = importlib.import_module('검증_1421_3_시각')
R = sys.argv[1]
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))
G = rd(R+'/data/gg/TBGGIBLLBR/list.csv'); A = rd(R+'/data/chongram-lib/list.csv')
print('총람', len(A), '사서 합', sum(float(r['lbrjCnnmCnt'] or 0) for r in A))
A = [r for r in A if r['sggCd'].startswith('41')]
L = [(r['시군구'].split()[0], r['LIBRRY_NM'], r['LOCPLC_ADDR'], r) for r in G]; K = [(r['instAddr'].split()[1], r['lbrryNm'], r['instAddr'], r) for r in A]
def road(s):
    m = re.search(r'([가-힣0-9A-Za-z·.]+(?:로|길))\s*(\d+(?:-\d+)?)', re.sub(r'로\s+(?=\d+번?길)', '로', re.sub(r'\([^)]*\)', '', s))); return m and m[1]+' '+m[2]
def sub(a, b): x, y = V.n2(a[1], a[0]), V.n2(b[1], b[0]); return min(len(x), len(y)) >= 2 and (x in y or y in x)
pair, c = V.link(L, K, [lambda a, b: V.n1(a[1]) == V.n1(b[1]), lambda a, b: V.n2(a[1], a[0]) == V.n2(b[1], b[0]), sub, lambda a, b: road(a[2]) and road(a[2]) == road(b[2])])
print('이음', c, sum(c))
D = []; drop = Counter()
for i, j in pair.items():
    g, a = L[i][3], K[j][3]
    if a['lbrryFndnMnbdNm'] not in ('지자체', '교육청'): drop['사립']+=1; continue
    e = V.recs(g['RECSROOM_OPEN_TM_INFO'])
    if e is None: drop['모름']+=1; continue
    if not float(a['fcar'] or 0): drop['면적0']+=1; continue
    w = '없음' if e == '' else '전' if e < 1200 else '정각' if e == 1200 else '넘어'
    D.append((L[i][0], w, a['lbrryFndnMnbdNm'], float(a['fcar']), float(a['lbrjCnnmCnt'])))
print(len(D), dict(drop), sorted(Counter((d[2], d[1]) for d in D).items()))
B = [660, 1500, 3000, 5000]; band = lambda x: sum(x >= b for b in B)
def T(X, hi, lo, bands=None):
    v = []; use = []
    for b in (bands if bands is not None else range(5)):
        h = [d[4] for d in X if d[1] in hi and band(d[3]) == b]; l = [d[4] for d in X if d[1] in lo and band(d[3]) == b]
        if bands is None and min(len(h), len(l)) < 5: continue
        if not h or not l: continue
        v.append((np.mean(h)-np.mean(l), len(h)+len(l))); use.append((b, len(h), len(l)))
    return (sum(x*n for x, n in v)/sum(n for x, n in v) if v else float('nan')), use
def boot(X, hi, lo):
    t, use = T(X, hi, lo); bs = [u[0] for u in use]
    Y = [d for d in X if d[1] in hi+lo]; C = sorted({d[0] for d in Y}); by = {k: [d for d in Y if d[0] == k] for k in C}
    g = np.random.default_rng(64); r = [T([d for k in g.integers(0, len(C), len(C)) for d in by[C[k]]], hi, lo, bs)[0] for _ in range(2000)]
    return f'{t:+.2f} ({np.nanpercentile(r, 2.5):+.2f}~{np.nanpercentile(r, 97.5):+.2f})', use, sum(u[1]+u[2] for u in use)
gov = [d for d in D if d[2] == '지자체']
for nm, hi, lo in (('C064-02 꼴 밤-아님', ['넘어'], ['전', '정각', '없음']), ('정각-전', ['정각'], ['전']), ('넘어-정각', ['넘어'], ['정각']), ('넘어-전', ['넘어'], ['전'])):
    for t, X in (('포함', D), ('지자체만', gov)): print(nm, t, *boot(X, hi, lo))
E2 = [d for d in D if d[2] == '교육청' and d[1] != '넘어']
print('밤 아닌 교육청', len(E2), '두 구간', Counter(d[1] for d in E2 if band(d[3]) in (1, 2)), '두 구간 정각', Counter((d[2], band(d[3])) for d in D if d[1] == '정각' and band(d[3]) in (1, 2)), '두 구간 교육청 전/넘어', sum(d[2] == '교육청' and d[1] in ('전', '넘어') and band(d[3]) in (1, 2) for d in D))
if '-v' in sys.argv:
    u = set(pair.values())
    for i in range(len(L)):
        if i not in pair: print('G', L[i][:3])
    for j in range(len(K)):
        if j not in u: print('K', K[j][:3])
