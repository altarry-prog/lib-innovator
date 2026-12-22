#!/usr/bin/env python3
"""P075 둘째 바퀴 — 부천 초등 견줌, 시도교육청 차이의 되풀이
원천: gov-lib-data data/schoollib (교육부·한국교육학술정보원 학교알리미, 출처표시 후 자유 이용 — 공개)
정의: lab/board/P075/정의_1921_연구원_P075.md
학교 이름·코드는 찍지 않는다. 표준 라이브러리만. 자료 폴더는 환경변수 SCHOOLLIB.
"""
import csv, json, os, random
from collections import Counter, defaultdict
from statistics import median
B = os.environ.get('SCHOOLLIB', '/home/claude/gov-lib-data/data/schoollib')
LV = ['초등', '중학교', '고등학교']; YR = [2024, 2025, 2026]; PAIR = [(2024, 2025), (2025, 2026)]
N = lambda s: int(float(s)) if s not in ('', None) else None
pc = lambda a, b: f'{a}/{b}({100*a/b:.1f}%)' if b else '-'
half = lambda x: int(x + 0.5)            # 0.5 는 올림
def read(y, l, t):
    with open(f'{B}/{y}/{l}_{t}.csv', encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))
meta = json.load(open(f'{B}/meta.json', encoding='utf-8')); print(meta['이용조건']); D = {}
for y in YR:
    for l in LV:
        a, b = read(y, l, '자료보유'), read(y, l, '운영현황')
        assert len(a) == meta['줄 수'][f'{y} {l} 자료보유'] and len(b) == meta['줄 수'][f'{y} {l} 운영현황']
        dup = {c for c, n in Counter(r['SCHUL_CODE'] for r in a).items() if n > 1}
        keep = lambda r: not (r['SCHUL_CODE'] in dup and r['시군구코드_조회'] == '41590')
        cost = {r['SCHUL_CODE']: N(r['PRTI_DTA_PHS_CST']) for r in b if keep(r)}
        D[y, l] = {r['SCHUL_CODE']: dict(s=N(r['SUMCNT']), k=N(r['PBAN_YR_ALL_STDNT_FGR']), c=cost[r['SCHUL_CODE']],
                   sg=r['시군구코드_조회'], ad=r['ADRCD_NM'], ed=r['ATPT_OFCDC_ORG_NM'], bc=r['ADRCD_NM'].startswith('경기도 부천시')) for r in a if keep(r)}
def link(o, n, ls):
    return [(l, D[o, l][c], D[n, l][c]) for l in ls for c in sorted(set(D[o, l]) & set(D[n, l])) if (D[o, l][c]['s'] or 0) > 0 and (D[n, l][c]['s'] or 0) > 0]
dn = lambda a, b, t: (a['s'] - b['s']) * 100 > t * a['s']
print('== 0 재현(C075-01)')
for o, n in PAIR:
    R = link(o, n, LV); print(o, n, len(R), sum(dn(a, b, 0) for _, a, b in R), sum(dn(a, b, 7) for _, a, b in R), '교육청이 바뀐 학교', sum(a['ed'] != b['ed'] for _, a, b in R))
for y in YR:
    d = D[y, '초등'].values()
    print(y, '부천 초등', sum(r['bc'] for r in d), '조회 코드', Counter(r['sg'] for r in d if r['bc']), '주소는 부천 아닌데 코드가 4119x', sum(r['sg'].startswith('4119') and not r['bc'] for r in d))
print('\n== 1 부천 초등')
G = {'부천': lambda a: a['bc'], '경기': lambda a: a['ed'] == '경기도교육청', '전국': lambda a: True}
def sgk(r): return ' '.join(r['ad'].split()[:2])
for o, n in PAIR:
    R = link(o, n, ['초등'])
    for g, f in G.items():
        Q = [(a, b) for _, a, b in R if f(a) and f(b)]
        print(o, n, g, '준', pc(sum(dn(a, b, 0) for a, b in Q), len(Q)), '7%', pc(sum(dn(a, b, 7) for a, b in Q), len(Q)), '장서 합 증감 %.2f%%' % (100 * (sum(b['s'] for a, b in Q) / sum(a['s'] for a, b in Q) - 1)))
    E = defaultdict(list)
    for _, a, b in R:
        if a['ed'] == '경기도교육청' and sgk(a) == sgk(b): E[sgk(a)].append((dn(a, b, 0), dn(a, b, 7)))
    E = {k: v for k, v in E.items() if len(v) >= 30}
    for i, t in enumerate(('준', '7%')):
        m = {k: sum(x[i] for x in v) / len(v) for k, v in E.items()}
        me = m['경기도 부천시']; print('  경기 시군(초등 30곳 이상)', len(m), t, '부천보다 큰 곳', sum(v > me for v in m.values()), '같은 곳', sum(v == me for v in m.values()) - 1, '폭 %.1f~%.1f' % (100 * min(m.values()), 100 * max(m.values())))
P3 = [tuple(D[y, '초등'][c] for y in YR) for c in sorted(set.intersection(*[set(D[y, '초등']) for y in YR]))]
C = [v for v in P3 if all(r['k'] and r['c'] is not None for r in v)]
S = [v for v in P3 if all(r['s'] for r in v)]
for g, f in G.items():
    Q = [v for v in S if all(map(f, v))]; x = [(dn(a, b, 7), dn(b, c, 7)) for a, b, c in Q]
    print(g, '세 공시 장서', len(Q), '두 구간 모두 7%', sum(i and j for i, j in x), '한 번이라도', pc(sum(i or j for i, j in x), len(x)), '| 세 공시 통틀어(24→26) 준', pc(sum(dn(a, c, 0) for a, b, c in Q), len(Q)), '7%', pc(sum(dn(a, c, 7) for a, b, c in Q), len(Q)))
ed = [100, 200, 300, 400, 500, 600, 800, 1000]
band = lambda k: sum(k >= e for e in ed)
print('한 명당 구입비')
for g, f in G.items():
    Q = [v for v in C if all(map(f, v))]
    print(g, len(Q), '한 명당', [half(median(v[i]['c'] / v[i]['k'] for v in Q)) for i in range(3)], '한 곳', [half(median(v[i]['c'] for v in Q)) for i in range(3)], '학생', [median(v[i]['k'] for v in Q) for i in range(3)], '0원', [sum(v[i]['c'] == 0 for v in Q) for i in range(3)])
def pct(x, ref): return (sum(r < x for r in ref) + sum(r == x for r in ref) / 2) / len(ref)
for i, y in enumerate(YR):
    bu = [v[i] for v in C if all(r['bc'] for r in v)]
    for g in ('경기', '전국'):
        ref = [v[i] for v in C if all(map(G[g], v)) and not any(r['bc'] for r in v)]
        T = defaultdict(list)
        for r in ref: T[band(r['k'])].append(r['c'] / r['k'])
        M = {b: median(x) for b, x in T.items()}
        # 크기 맞춘 견줌값: 부천 학교마다 같은 띠의 다른 학교 가운데 값
        print(y, g, '같은 크기 띠의 가운데 값보다 적은 부천 학교', pc(sum(r['c'] / r['k'] < M[band(r['k'])] for r in bu), len(bu)), '맞춘 견줌값의 가운데', half(median(M[band(r['k'])] for r in bu)),
              '띠 안 백분위 가운데 %.1f' % (100 * median(pct(r['c'] / r['k'], T[band(r['k'])]) for r in bu)), '| 안 맞춘 전체 가운데보다 적은 곳', pc(sum(r['c'] / r['k'] < median(q['c'] / q['k'] for q in ref) for r in bu), len(bu)))
        if g == '전국': print('   띠별 부천 학교 수', sorted(Counter(band(r['k']) for r in bu).items()), '견줌 학교 최소', min(len(T[band(r['k'])]) for r in bu))
print('\n== 2 시도교육청 되풀이')
def rank(v):
    s = sorted(v); return [(s.index(x) + 1 + len(s) - s[::-1].index(x)) / 2 for x in v]
def pear(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** .5
rho = lambda x, y: pear(rank(x), rank(y))
def perm(x, y, n=100000):
    rx, ry = rank(x), rank(y); r0 = pear(rx, ry); rnd = random.Random(75); c = 0
    for _ in range(n): rnd.shuffle(ry); c += pear(rx, ry) >= r0 - 1e-12
    return c / n
def tab(ls, t, mode='all'):
    out = []
    for o, n in PAIR:
        m = defaultdict(lambda: [0, 0])
        for l in ls:
            for c in sorted(set(D[o, l]) & set(D[n, l])):
                a, b = D[o, l][c], D[n, l][c]
                if not (a['s'] and b['s']): continue
                if mode == 'same' and not (c in D[2024, l] and c in D[2025, l] and c in D[2026, l] and all(D[y, l][c]['s'] for y in YR)): continue
                m[b['ed']][0] += dn(a, b, t); m[b['ed']][1] += 1
        out.append(m)
    return out
def show(nm, A, Bm, drop=(), p=True):
    K = [k for k in sorted(set(A) & set(Bm)) if not any(d in k for d in drop)]
    x, y = [A[k][0] / A[k][1] for k in K], [Bm[k][0] / Bm[k][1] for k in K]
    rx, ry = rank([-v for v in x]), rank([-v for v in y])
    print(f'{nm}: n={len(K)} rho={rho(x, y):.3f}', f'섞기 p={perm(x, y):.4f}' if p else '', '| 폭 %.1f~%.1f / %.1f~%.1f' % (100*min(x), 100*max(x), 100*min(y), 100*max(y)), '| 두 해 모두 위 6', sum(a <= 6 and b <= 6 for a, b in zip(rx, ry)), '| 최소 학교 수', min(A[k][1] for k in K), min(Bm[k][1] for k in K))
    return K, x, y, rx, ry
A, Bm = tab(LV, 7)
K, x, y, rx, ry = show('기본(초중고, 7%)', A, Bm)
for i in sorted(range(len(K)), key=lambda i: rx[i]): print('  ', K[i], pc(*A[K[i]]), rx[i], '|', pc(*Bm[K[i]]), ry[i])
D3 = ('광주', '전라남도', '전남', '세종')
show('광주·전남·세종 뺌', A, Bm, D3)
for k in K: show('  하나씩 뺌 ' + k, A, Bm, (k,), False)
for t in (0, 3, 5, 20): show(f'문턱 {t}%', *tab(LV, t)); show(f'   셋 뺌 {t}%', *tab(LV, t), D3)
for l in LV: show(l, *tab([l], 7)); show('   셋 뺌', *tab([l], 7), D3)
show('같은 학교만', *tab(LV, 7, 'same'))
# 구성 맞춤: 시도마다 (실제 7% 넘게 준 학교 수) / (칸마다 전국 몫을 댄 기댓값) x 전국 몫. 칸 = 학교급, 또는 학교급 x 앞 공시 장서 띠
def adj(cell):
    Z = []
    for o, n in PAIR:
        R = link(o, n, LV); c = defaultdict(lambda: [0, 0]); e = defaultdict(lambda: [0, 0.0])
        for l, a, b in R: c[cell(l, a)][0] += dn(a, b, 7); c[cell(l, a)][1] += 1
        for l, a, b in R: e[b['ed']][0] += dn(a, b, 7); e[b['ed']][1] += c[cell(l, a)][0] / c[cell(l, a)][1]
        p = sum(v[0] for v in e.values()) / len(R); Z.append({k: (v[0] * p, v[1]) for k, v in e.items()})
    return Z
sb = lambda s: sum(s >= e for e in (10000, 20000, 30000))
show('학교급 구성 맞춤', *adj(lambda l, a: l)); show('학교급 x 장서 띠 맞춤', *adj(lambda l, a: (l, sb(a['s'])))); show('   셋 뺌', *adj(lambda l, a: (l, sb(a['s']))), D3)
sz = lambda k: -1 if not k else sum(k >= e for e in (60, 300, 600))
show('학교급 x 학생 수 띠 맞춤', *adj(lambda l, a: (l, sz(a['k']))))
# 시도 안에서 학교가 되풀이하는가: 세 공시 학교, 시도마다 두 구간이 서로 상관없을 때의 기댓값
W = defaultdict(list)
for l in LV:
    for c in set(D[2024, l]) & set(D[2025, l]) & set(D[2026, l]):
        v = [D[y, l][c] for y in YR]
        if all(r['s'] for r in v): W[v[2]['ed']].append((dn(v[0], v[1], 7), dn(v[1], v[2], 7)))
tot = [i for x in W.values() for i in x]
print('두 구간 모두 7%% 넘게 준 학교: 실제 %d, 전국 한 덩어리 기댓값 %.0f, 시도마다 낸 기댓값의 합 %.0f' % (sum(i and j for i, j in tot), sum(i for i, _ in tot) * sum(j for _, j in tot) / len(tot), sum(sum(i for i, _ in x) * sum(j for _, j in x) / len(x) for x in W.values())))
# 우연만으로 생길 폭: 시도 이름표를 학교 사이에서 섞음
rnd = random.Random(75)
for nm, m in (('24→25', A), ('25→26', Bm)):
    tot = [sum(v[i] for v in m.values()) for i in (0, 1)]; p0 = tot[0] / tot[1]; f = lambda z: sum((z[k] - m[k][1] * p0) ** 2 / (m[k][1] * p0 * (1 - p0)) for k in m)
    obs = f({k: v[0] for k, v in m.items()}); pool = [1] * tot[0] + [0] * (tot[1] - tot[0]); c = 0; sp = []
    for _ in range(1000):
        rnd.shuffle(pool); i = 0; z = {}
        for k in m: z[k] = sum(pool[i:i + m[k][1]]); i += m[k][1]
        c += f(z) >= obs; q = [z[k] / m[k][1] for k in m]; sp.append(max(q) - min(q))
    q = [v[0] / v[1] for v in m.values()]; sp.sort()
    print(nm, '시도 사이 카이제곱 %.1f' % obs, '섞기에서 이만큼 큰 번', c, '/1000 | 폭(p) %.1f, 섞은 폭 가운데 %.1f, 95%% %.1f' % (100 * (max(q) - min(q)), 100 * sp[500], 100 * sp[950]))

print('\n== 3 덧댐')
from math import comb
hyp = lambda x, n, K, M: sum(comb(K, i) * comb(M - K, n - i) for i in range(x, min(n, K) + 1)) / comb(M, n)
for o, n in PAIR:
    for g in ('경기', '전국'):
        Q = [(a, b) for _, a, b in link(o, n, ['초등']) if G[g](a)]; U = [(a, b) for a, b in Q if a['bc']]
        print(o, n, g, '에서 64곳을 아무렇게나 뽑아 부천만큼 나올 몫: 준', *['%.3f' % hyp(sum(dn(a, b, t) for a, b in U), len(U), sum(dn(a, b, t) for a, b in Q), len(Q)) for t in (0, 7)])
        # 장서 띠 맞춤
        T = defaultdict(list); [T[sb(a['s'])].append((dn(a, b, 0), dn(a, b, 7))) for a, b in Q if not a['bc']]
        print('   같은 장서 띠 몫을 댄 기대 몫', *['%.1f%%' % (100 * sum(sum(x[i] for x in T[sb(a['s'])]) / len(T[sb(a['s'])]) for a, b in U) / len(U)) for i in (0, 1)])
for i, y in enumerate(YR):
    U = [v[i] for v in C if v[0]['bc']]
    for g in ('경기', '전국'):
        ref = [v[i] for v in C if G[g](v[0]) and not v[0]['bc']]
        lo = sum(r['c'] / r['k'] < median(q['c'] / q['k'] for q in sorted(ref, key=lambda q: abs(q['k'] - r['k']))[:100]) for r in U)
        lt = sum(r['c'] < median(q['c'] for q in sorted(ref, key=lambda q: abs(q['k'] - r['k']))[:100]) for r in U)
        print(y, g, '학생 수가 가장 가까운 100곳의 가운데 값보다 적은 부천 학교: 한 명당', lo, '| 학교 한 곳 구입비', lt)
    for w, f in (('경기 밖', lambda v: v[0]['ed'] != '경기도교육청'), ('서울', lambda v: '서울' in v[0]['ed'])):
        T = defaultdict(list); [T[band(v[i]['k'])].append(v[i]['c'] / v[i]['k']) for v in C if f(v)]
        print('  ', w, '같은 띠 가운데 값보다 적은 부천 학교', sum(r['c'] / r['k'] < median(T[band(r['k'])]) for r in U))
    T = defaultdict(list); [T[band(v[i]['k'])].append(v[i]['c'] / v[i]['k']) for v in C if not v[0]['bc']]
    X = [v[i] for v in C if v[0]['ed'] == '경기도교육청' and not v[0]['bc']]
    print('   경기(부천 뺌) 학교 가운데 전국 같은 띠 가운데 값보다 적은 곳', pc(sum(r['c'] / r['k'] < median(T[band(r['k'])]) for r in X), len(X)))
print('C075-03 반올림 앞의 값')
for ls in [LV] + [[l] for l in LV]:
    Q = [v for l in ls for c in set(D[2024, l]) & set(D[2025, l]) & set(D[2026, l]) for v in [[D[y, l][c] for y in YR]] if all(r['k'] and r['c'] is not None for r in v)]
    print(ls, len(Q), [median(v[i]['c'] / v[i]['k'] for v in Q) for i in range(3)], [median(v[i]['c'] for v in Q) for i in range(3)], [median(v[i]['k'] for v in Q) for i in range(3)])
for l in LV:
    J = [[D[y, l][c] for y in YR] for c in set(D[2024, l]) & set(D[2025, l]) & set(D[2026, l])]
    print(l, '겹친 줄 버린 뒤', [len(D[y, l]) for y in YR], '세 공시에 다 있음', len(J), '학생 수 0·빈칸', sum(not all(r['k'] for r in v) for v in J), '구입비 빈칸(학생 있음)', sum(all(r['k'] for r in v) and any(r['c'] is None for r in v) for v in J))
