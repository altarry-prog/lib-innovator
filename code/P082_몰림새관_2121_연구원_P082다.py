"""P082 장서 문턱 둘레 몰림 + 문턱 아래 관이 새 관인가. 정의 lab/board/P082/정의_2121_연구원_P082다.md
원천: gov-lib-data data/chongram-lib/list.csv(커밋 5daeb51f·56124fd9), data/population/by_sigungu_202512.csv(0d26e237) — 모두 공개.
쓰는 법: python3 -I 이파일 <gov-lib-data 경로>. 관·시도 이름은 찍지 않는다."""
import csv, io, subprocess, sys
from collections import Counter, defaultdict
from statistics import median
import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm, beta, fisher_exact
REPO = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data'
NEW, OLD = '5daeb51fb58412cd68fb0178560600bc48d33626', '56124fd99595f7bb2491706bf463c19e0549af55'
def rd(c, p):
    t = subprocess.run(['git', '-C', REPO, 'show', f'{c}:{p}'], capture_output=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(t.decode('utf-8-sig'))))
L, O = rd(NEW, 'data/chongram-lib/list.csv'), rd(OLD, 'data/chongram-lib/list.csv')
P = defaultdict(int)
for x in rd('0d26e237dd13af24471f3f50897425ee2608f0ea', 'data/population/by_sigungu_202512.csv'):
    if ' ' not in x['시군구'].strip(): P[x['행정기관코드'][:2]] += int(x['총인구'])
sd = lambda x: x['sggCd'][:2]
B = lambda x: int(float(x['clctnBkDataCnt'] or 0))
n = Counter(map(sd, L))
H = {k: 10000 if P[k] / n[k] < 20000 else 15000 if P[k] / n[k] < 50000 else 30000 for k in n}
T = [x for x in L if x['lbrryFndnMnbdNm'] in ('지자체', '교육청')]
v = np.array([B(x) for x in T]); s = np.array([sd(x) for x in T]); h = np.array([H[k] for k in s])
print('재현: 줄', len(L), len(O), '국공립', len(T), '구간', Counter(H.values()), '구간별 관', Counter(h.tolist()), '아래', int((v < h).sum()), '3만 아래', int((v < 30000).sum()), '1.5만 아래', int((v < 15000).sum()))

def 셈(x, t, w): return int(((x >= t - w) & (x < t)).sum()), int(((x >= t) & (x < t + w)).sum())
def R(x, t, w):
    a, b = 셈(x, t, w); return b / a if a else float('inf')
def 구간(a, b):
    lo = beta.ppf(.025, b, a + 1) if b else 0.; hi = beta.ppf(.975, b + 1, a) if a else 1.
    f = lambda p: p / (1 - p) if p < 1 else float('inf')
    return round(f(lo), 2), round(f(hi), 2)
def 선(x, lo, hi=500000):
    y = np.log(x[(x >= lo) & (x < hi)]); a, b = np.log(lo), np.log(hi)
    g = lambda p: -(norm.logpdf(y, p[0], np.exp(p[1])).sum() - len(y) * np.log(max(norm.cdf(b, p[0], np.exp(p[1])) - norm.cdf(a, p[0], np.exp(p[1])), 1e-300)))
    r = minimize(g, [y.mean(), np.log(y.std())], method='Nelder-Mead', options=dict(xatol=1e-7, fatol=1e-7, maxiter=5000))
    m, q = r.x[0], np.exp(r.x[1]); F = lambda z: norm.cdf(np.log(z), m, q)
    return F, len(y) / (F(hi) - F(lo)), m, q
거짓, 훑기 = range(40000, 100001, 5000), range(40000, 100001, 1000)
for 표, 고름, t in (('가', h > 0, 15000), ('가', h > 0, 30000), ('나', h == 15000, 15000), ('나', h == 30000, 30000), ('다', h == 15000, 30000)):
    x, g = v[고름], s[고름]
    print(f'\n[{표}] 표본 {len(x)} T={t}')
    for w in (5000, 2500):
        a, b = 셈(x, t, w); f = {q: round(R(x, q, w), 2) for q in 거짓}
        기대 = []
        for lo in (40000, 50000):
            F, k, m, q = 선(x, lo); 기대.append((round(k * (F(t) - F(t - w)), 1), round(k * (F(t + w) - F(t)), 1), round((F(t + w) - F(t)) / (F(t) - F(t - w)), 2)))
        print(f'  w={w} 아래 {a} 위 {b} R {R(x, t, w):.3f} 95% {구간(a, b)} | 거짓 최대 {max(f.values())} 최소 {min(f.values())} {f} | 기대(아래,위,비) {기대}')
    w = 5000; hu = sorted(((R(x, q, w), q) for q in 훑기), reverse=True)[:3]
    c1 = all(R(x, t, u) > max(R(x, q, u) for q in 거짓) for u in (5000, 2500)); c2 = R(x, t, w) > hu[0][0]
    lo95 = 구간(*셈(x, t, w))[0]; c3 = all((lambda F: (F(t + w) - F(t)) / (F(t) - F(t - w)))(선(x, l)[0]) < lo95 for l in (40000, 50000))
    out = [(R(x[g != k], t, w), max(R(x[g != k], q, w) for q in 거짓), max(R(x[g != k], q, w) for q in 훑기)) for k in sorted(set(g))]
    c4 = all(o[0] > o[1] and o[0] > o[2] for o in out)
    print('  훑기 큰 셋', [(round(p, 2), q) for p, q in hu], '| 조건', c1, c2, c3, c4, '| 하나씩 빼기 R', round(min(o[0] for o in out), 2), round(max(o[0] for o in out), 2), '| 딱 T', int((x == t).sum()))
print('칸별(5천, 모두)', [(k, int(((v >= k) & (v < k + 5000)).sum())) for k in range(0, 105000, 5000)])

print('\n== 새 관')
I = lambda x: x['instId'].strip()
cn, co = Counter(map(I, L)), Counter(map(I, O)); om = {I(x): x for x in O}
print('이은 관(사립 포함)', sum(1 for i in cn if i and cn[i] == 1 and co[i] == 1))
nm = lambda x: (x['sggCd'], ''.join(x['lbrryNm'].split())); on = Counter(map(nm, O))
def 갈래(x):
    i = I(x)
    if not i or cn[i] > 1 or co[i] > 1: return '못 가름'
    return '두 해 다' if co[i] == 1 else '새 판에만'
def 표(xs, 이름):
    c = Counter(map(갈래, xs)); k = len(xs)
    print(이름, k, {q: (z, round(100 * z / k, 1)) for q, z in c.items()}, '| 새 판에만 중 이름은 있던', sum(갈래(x) == '새 판에만' and on[nm(x)] > 0 for x in xs), '| 못 가름 중 빈 번호', sum(not I(x) for x in xs), '못 가름 중 이름은 있던', sum(갈래(x) == '못 가름' and on[nm(x)] > 0 for x in xs))
    return c
아 = [x for x in T if B(x) < H[sd(x)]]; 위 = [x for x in T if B(x) >= H[sd(x)]]
a, b = 표(아, '문턱 아래'), 표(위, '문턱 위'); 표(T, '모두')
for t in (15000, 30000): 표([x for x in 아 if H[sd(x)] == t], f' 아래, 문턱 {t}')
m = [[a['새 판에만'], len(아) - a['새 판에만']], [b['새 판에만'], len(위) - b['새 판에만']]]
print('피셔', m, fisher_exact(m))
print('새 판에만 전체 장서 가운데', median(B(x) for x in T if 갈래(x) == '새 판에만'), '두 해 다', median(B(x) for x in T if 갈래(x) == '두 해 다'))
mv = Counter(); 증 = []
for x in T:
    if 갈래(x) != '두 해 다': continue
    o, y, t = B(om[I(x)]), B(x), H[sd(x)]
    if o == 0 or y == 0: mv['값 0', '옛0' if o == 0 else '', '새0' if y == 0 else '', '새 아래' if y < t else '새 위'] += 1; continue
    mv['옛 아래' if o < t else '옛 위', '새 아래' if y < t else '새 위'] += 1
    if o < t and y < t: 증.append((y - o, t - y))
print('자리 옮김', dict(mv)); print('계속 아래인 관: 늚', sum(d > 0 for d, _ in 증), '준', sum(d < 0 for d, _ in 증), '같음', sum(d == 0 for d, _ in 증), '순증 가운데', median(d for d, _ in 증), '모자란 만큼 가운데', median(q for _, q in 증))
