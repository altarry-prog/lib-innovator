#!/usr/bin/env python3
"""P075 — 학교도서관 장서 순감과 학생 한 명당 자료구입비 (공시 2024·2025·2026)
원천: gov-lib-data data/schoollib (교육부·한국교육학술정보원 학교알리미, 출처표시 후 자유 이용 — 공개)
정의: lab/board/P075/정의_1821_연구원_P075.md
학교 이름·코드는 찍지 않는다. 표준 라이브러리만 쓴다. 자료 폴더는 환경변수 SCHOOLLIB.
"""
import csv, json, os
from collections import Counter
from statistics import median
B = os.environ.get('SCHOOLLIB', '/home/claude/gov-lib-data/data/schoollib')
LV = ['초등', '중학교', '고등학교']
YR = [2024, 2025, 2026]
PAIR = [(2024, 2025), (2025, 2026)]
N = lambda s: int(float(s)) if s not in ('', None) else None
pc = lambda a, b: f'{a}/{b}({100*a/b:.1f}%)' if b else '-'

def read(y, l, t):
    with open(f'{B}/{y}/{l}_{t}.csv', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

meta = json.load(open(f'{B}/meta.json', encoding='utf-8'))['줄 수']
D = {}
print('== 0. 재현: 줄 수, 장서 합 칸, 한 명당 장서 칸')
for y in YR:
    for l in LV:
        a, b = read(y, l, '자료보유'), read(y, l, '운영현황')
        assert len(a) == meta[f'{y} {l} 자료보유'] and len(b) == meta[f'{y} {l} 운영현황']
        dup = {c for c, n in Counter(r['SCHUL_CODE'] for r in a).items() if n > 1}
        keep = lambda r: not (r['SCHUL_CODE'] in dup and r['시군구코드_조회'] == '41590')
        a, b = [r for r in a if keep(r)], [r for r in b if keep(r)]
        cost = {r['SCHUL_CODE']: r for r in b}
        assert len(cost) == len(b) == len(a) == len({r['SCHUL_CODE'] for r in a})
        d = D[y, l] = {}
        s_ok = r_ok = r_n = 0
        for r in a:
            c = r['SCHUL_CODE']; s, g, k = N(r['SUMCNT']), N(r['GNRL_BOKS_FGR']), N(r['PBAN_YR_ALL_STDNT_FGR'])
            d[c] = dict(s=s, g=g, k=k, c=N(cost[c]['PRTI_DTA_PHS_CST']), bn=r['BNHH_YN'],
                        bc='부천시' in r['ADRCD_NM'], ed=r['ATPT_OFCDC_ORG_NM'], fd=r['FOND_SC_CODE'], nm=r['SCHUL_NM'])
            s_ok += s == (g or 0) + (N(r['NN_BOS_DTA_FGR']) or 0)
            if s and k and r['RATIO'] != '':
                r_n += 1; r_ok += abs(s / k - float(r['RATIO'])) <= 0.0501
        print(y, l, '줄=meta', meta[f'{y} {l} 자료보유'], '겹친 학교', len(dup), '학교', len(d), '| 합=도서+비도서', pc(s_ok, len(d)),
              '| 비율 칸=장서÷공시해 학생', pc(r_ok, r_n), '| 장서 빈칸', sum(v['s'] is None for v in d.values()), '0', sum(v['s'] == 0 for v in d.values()),
              '| 구입비 0', sum(v['c'] == 0 for v in d.values()), '1만원 단위', pc(sum(bool(v['c']) and v['c'] % 10000 == 0 for v in d.values()), sum(bool(v['c']) for v in d.values())))

print('\n== 1. 잇기')
for o, n in PAIR:
    for l in LV:
        A, C = D[o, l], D[n, l]
        other = {c for m in LV if m != l for c in D[n, m]}
        only_o, only_n = set(A) - set(C), set(C) - set(A)
        print(o, n, l, '이음', len(set(A) & set(C)), '앞에만', len(only_o), '(다른 급에 있음', len(only_o & other), ') 뒤에만', len(only_n),
              '(광주·전남·세종', sum(any(w in C[c]['ed'] for w in ('광주', '전남', '세종')) for c in only_n), ')',
              '| 못 이은 앞쪽 가운데 뒤쪽에 이름·교육청 같은 곳', len({(A[c]['nm'], A[c]['ed']) for c in only_o} & {(C[c]['nm'], C[c]['ed']) for c in only_n}))

def link(o, n, ls, key='s', zero=False):
    """(코드, 옛 칸들, 새 칸들). 빈칸은 늘 뺌. zero=False 면 0 인 줄도 뺌, True 면 옛 값>0 만 요구."""
    out = []
    for l in ls:
        for c in sorted(set(D[o, l]) & set(D[n, l])):
            a, b = D[o, l][c], D[n, l][c]
            if a[key] is None or b[key] is None or a[key] <= 0 or (b[key] <= 0 and not zero): continue
            out.append((c, a, b))
    return out
dn = lambda a, b, t, k='s': (a[k] - b[k]) * 100 > t * a[k]
jump = lambda a, b: b['s'] >= 10 * a['s'] or a['s'] >= 10 * b['s']
def line(R, k='s'):
    n = len(R); g = lambda t: sum(dn(a, b, t, k) for _, a, b in R)
    return f"n={n} 준 {pc(g(0), n)} 같음 {pc(sum(a[k]==b[k] for _,a,b in R), n)} 는 {pc(sum(a[k]<b[k] for _,a,b in R), n)} | " + ' '.join(f'>{t}% {pc(g(t), n)}' for t in (3, 5, 7, 20))

print('\n== 2. 순감(장서 합 SUMCNT)')
for o, n in PAIR:
    for ls in [[l] for l in LV] + [LV]:
        R = link(o, n, ls); nm = '+'.join(ls); print(o, n, nm, line(R))
        Z = link(o, n, ls, zero=True); J = [r for r in R if jump(r[1], r[2])]
        print('   0 넣은 판', line(Z), '| 10배 넘는 뜀', len(J), '| 10배 뺀 판', line([r for r in R if not jump(r[1], r[2])]))
        print('   분교 뺀 판', line([r for r in R if r[1]['bn'] == r[2]['bn'] == 'N']), '| 장서 합', sum(a['s'] for _, a, b in R), sum(b['s'] for _, a, b in R), '가운데', median(a['s'] for _, a, b in R))
    print('   도서만(GNRL)', line(link(o, n, LV, 'g'), 'g'))

print('\n== 2b. 24→25 를 25→26 과 같은 학교로(세 공시 모두 장서>0)')
P3 = [(c, *[D[y, l][c] for y in YR]) for l in LV for c in sorted(set(D[2024, l]) & set(D[2025, l]) & set(D[2026, l])) if all(D[y, l][c]['s'] for y in YR)]
print(line([(c, a, b) for c, a, b, d in P3])); print(line([(c, b, d) for c, a, b, d in P3]))
x = [(dn(a, b, 7), dn(b, d, 7)) for _, a, b, d in P3]; p = sum(i for i, _ in x)
print('앞 구간 7% 넘은 학교 중 뒤 구간도', pc(sum(i and j for i, j in x), p), '| 앞이 아닌 학교 중 뒤', pc(sum(j and not i for i, j in x), len(x) - p), '| 두 구간 중 한 번이라도', pc(sum(i or j for i, j in x), len(x)))
q = [(a, b, d) for _, a, b, d in P3 if dn(a, b, 20)]
print('앞 구간 20% 넘게 준 학교', len(q), '중 뒤 구간에 앞 값의 90% 이상으로 돌아온 곳', sum(d['s'] >= .9 * a['s'] for a, b, d in q))

print('\n== 3. 학생 수 증감별')
def sg(a, b): return '줄음' if b['k'] < a['k'] else '늘음' if b['k'] > a['k'] else '같음'
def bd(a, b):
    if b['k'] == a['k']: return '2 같음'
    if b['k'] > a['k']: return '3 늘음'
    return '0 10%넘게 줄음' if (a['k'] - b['k']) * 10 > a['k'] else '1 10%안 줄음'
def sz(k): return '0 60명 미만' if k < 60 else '1 60~299' if k < 300 else '2 300~599' if k < 600 else '3 600 이상'
for o, n in PAIR:
    R = [r for r in link(o, n, LV) if r[1]['k'] and r[2]['k']]
    print(o, n, '학생 수 있는 이은 학교', len(R))
    for f, nm in ((sg, '방향'), (bd, '띠')):
        for g in sorted({f(a, b) for _, a, b in R}): print('  ', nm, g, line([r for r in R if f(r[1], r[2]) == g]))
    for l in LV:
        Q = [r for r in link(o, n, [l]) if r[1]['k'] and r[2]['k']]
        for g in ('줄음', '같음', '늘음'): print('  ', l, g, line([r for r in Q if sg(r[1], r[2]) == g]))
    tot = {z: sum(sz(a['k']) == z for _, a, b in R) for z in sorted({sz(a['k']) for _, a, b in R})}
    std = {}
    for z in tot:
        for g in ('줄음', '늘음'):
            Q = [r for r in R if sz(r[1]['k']) == z and sg(r[1], r[2]) == g]
            for t in (0, 7): std[g, t] = std.get((g, t), 0) + tot[z] / len(R) * sum(dn(a, b, t) for _, a, b in Q) / len(Q)
            print('   크기', z, g, line(Q))
    print('   옛 학생 수 네 띠의 무게를 같게 하면:', {k: round(100 * v, 1) for k, v in std.items()})

print('\n== 4. 학생 한 명당 자료구입비(원, 명목)')
def cost(ls, zero, bc=False, bn=True):
    Q = []
    for l in ls:
        for c in sorted(set(D[2024, l]) & set(D[2025, l]) & set(D[2026, l])):
            v = [D[y, l][c] for y in YR]
            if any(not w['k'] or w['c'] is None for w in v) or (not zero and any(w['c'] == 0 for w in v)): continue
            if bc and not all(w['bc'] for w in v): continue
            Q.append(v)
    return Q
for ls in [[l] for l in LV] + [LV]:
    for zero in (True, False):
        Q = cost(ls, zero); m = lambda f: [round(median(f(v[i]) for v in Q)) for i in range(3)]
        u = lambda i, j: pc(sum(v[j]['c'] * v[i]['k'] < v[i]['c'] * v[j]['k'] for v in Q), len(Q))
        w = lambda i, j: pc(sum(v[j]['c'] < v[i]['c'] for v in Q), len(Q))
        print('+'.join(ls), '0 넣음' if zero else '0 뺌', 'n', len(Q), '한 명당', m(lambda r: r['c'] / r['k']), '학교 한 곳', m(lambda r: r['c']), '학생 수', m(lambda r: r['k']),
              '| 합÷합', [round(sum(v[i]['c'] for v in Q) / sum(v[i]['k'] for v in Q)) for i in range(3)], '| 구입비 합(억)', [round(sum(v[i]['c'] for v in Q) / 1e8, 1) for i in range(3)],
              '| 한 명당 준 학교', u(0, 1), u(1, 2), '| 구입비 준 학교', w(0, 1), w(1, 2))
    for y in YR:
        z = [r['c'] / r['k'] for l in ls for r in D[y, l].values() if r['k'] and r['c'] is not None]; print('   그해 모든 학교', y, len(z), round(median(z)))
    Q = cost(ls, True); hi = [max(v[i]['c'] / v[i]['k'] for v in Q) for i in range(3)]; print('   가장 큰 값', [round(h) for h in hi], '| 구입비가 10배 뛴/준 학교(0 아닌)', [sum(bool(v[i]['c'] and v[i+1]['c']) and (v[i+1]['c'] >= 10*v[i]['c'] or v[i]['c'] >= 10*v[i+1]['c']) for v in Q) for i in (0, 1)])

print('\n== 5. 부천')
for l in LV:
    for o, n in PAIR:
        R = [r for r in link(o, n, [l]) if r[1]['bc'] and r[2]['bc']]; print(l, o, n, line(R), '0 인 곳 뺀 수', sum(D[n, l][c]['bc'] for c in set(D[o, l]) & set(D[n, l])) - len(R))
    Q = cost([l], True, bc=True); M = median(v[2]['c'] / v[2]['k'] for v in cost([l], True))
    print('  세 공시 학교', len(Q), '| 2026 한 명당 구입비가 전국 가운데 값보다 적은 곳', sum(v[2]['c'] / v[2]['k'] < M for v in Q), '| 2025보다 준 곳', sum(v[2]['c'] * v[1]['k'] < v[1]['c'] * v[2]['k'] for v in Q))
for o, n in PAIR: print('합', o, n, line([r for r in link(o, n, LV) if r[1]['bc'] and r[2]['bc']]))

print('\n== 6. 시도교육청별 7% 넘게 준 몫의 범위(25→26, 50곳 이상)')
R = link(2025, 2026, LV); E = {}
for r in R: E.setdefault(r[2]['ed'], []).append(dn(r[1], r[2], 7))
v = sorted(100 * sum(x) / len(x) for x in E.values() if len(x) >= 50); print(len(v), '곳', [round(i, 1) for i in v])

print('\n== 7. (값을 본 뒤 더함) 옛 장서 크기 띠별, 도서만(GNRL) — 공공도서관(P069)과 나란히 놓을 때 크기 차이를 보려고')
def cb(s): return '0 1만 권 미만' if s < 10000 else '1 1만~2만' if s < 20000 else '2 2만~3만' if s < 30000 else '3 3만 권 이상'
for o, n in PAIR:
    R = link(o, n, LV, 'g'); print(o, n, '옛 도서 가운데 값', median(a['g'] for _, a, b in R))
    for z in sorted({cb(a['g']) for _, a, b in R}): print('  ', z, line([r for r in R if cb(r[1]['g']) == z], 'g'))
