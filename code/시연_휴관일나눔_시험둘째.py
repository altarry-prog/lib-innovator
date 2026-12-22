#!/usr/bin/env python3
"""휴관일 나눔 시험 둘째(출품/시연/휴관일-나눔/시험.md 9~15절). 도구(시연_휴관일나눔.py)는 불러다 쓰기만 하고 고치지 않는다.
쓰는 법: LAB_DATA=<gov-lib-data·culture-standard 가 든 폴더> python3 code/시연_휴관일나눔_시험둘째.py <출력 폴더>
만드는 것: 둘째_문제.json · 둘째_답.json(도구·ㅂ1·ㅂ2) · 몰린곳30_답.json(C088-09) · 둘째_연구원값.csv
"""
import csv, json, os, sys
OUT = sys.argv[1]; sys.argv = sys.argv[:1]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import 시연_휴관일나눔 as T  # noqa: E402
WD = T.WD


def near3(c):
    n = len(c.L)
    return [sorted((j for j in range(n) if j != i), key=lambda j: (c.D[i][j], j))[:3] for i in range(n)]


def ra(c, A):
    N, v = near3(c), []
    for i, x in enumerate(A):
        for d in x:
            if N[i]: v.append(sum(d not in A[j] for j in N[i]) / len(N[i]))
    return sum(v) / len(v) if v else 1.0


def load(c, A, i): return sum(bool(A[a] & A[b]) for a, b in c.E if i in (a, b))


def b1(c, S, days, m, M):
    A, oth = list(S), [d for d in WD if d in days and d != m]
    L = sorted((i for i in c.mv if load(c, S, i) > 0), key=lambda i: (-load(c, S, i), i)); mv = []
    for i in L:
        if len(mv) >= M: break
        d = oth[len(mv) % len(oth)]
        if d in A[i]: continue
        A[i] = frozenset(d); mv.append((i, d))
    return A, mv


def b2(c, S, days, M):
    A, left, mv = list(S), set(c.mv), []
    while len(mv) < M:
        C = [i for i in left if load(c, A, i) > 0]
        if not C: break
        i = min(C, key=lambda i: (-load(c, A, i), i)); left.discard(i)
        f = lambda d: load(c, A[:i] + [frozenset(d)] + A[i + 1:], i)
        d = min((d for d in WD if d in days and d not in A[i]), key=lambda d: (f(d), WD.index(d)))
        if f(d) < load(c, A, i): A[i] = frozenset(d); mv.append((i, d))
    return A, mv


def main():
    os.makedirs(OUT, exist_ok=True); G, _ = T.cities()
    F = [(r['시도'], r['시군구']) for r in csv.DictReader(open(HERE + '/../lab/board/P050/P050_규칙D_월요일전관휴관_층.csv', encoding='utf-8-sig'))]
    prob, ans, R = {}, {}, []
    for k in sorted(G):
        c = T.City(G[k])
        if len(c.mv) < 4: continue
        m, C = T.mode(c); M = len(c.mv) - C[m]
        if M >= 2:
            p, days, S = '가', ''.join(d for d in WD if C[d]), [frozenset(m) if i in c.mv else x for i, x in enumerate(c.now)]
        else:
            if k in F or not any(c.now[a] & c.now[b] and (a in c.mv or b in c.mv) for a, b in c.E): continue
            p, days, M, S = '나', ('월금' if m == '금' else ''.join(d for d in WD if d in m + '금')), max(1, len(c.mv) // 3), c.now
        t, mt = c.solve(S, days, M); x1, m1 = b1(c, S, days, m, M); x2, m2 = b2(c, S, days, M)
        n = ' '.join(k).strip(); nm = lambda q: [[c.L[i]['n'], d] for i, d in q]
        prob[n] = dict(표본=p, 몰린요일=m, 쓰는요일=days, 상한=M, 옮길수있는관=[c.L[i]['n'] for i in c.mv])
        ans[n] = {'도구': nm([(i, d) for i, _, d in mt]), 'ㅂ1': nm(m1), 'ㅂ2': nm(m2)}
        R.append((p, n, M, len(mt), len(m1), len(m2), *[(c.ga(A), c.na(A), c.da(A), ra(c, A)) for A in (c.now, t, x1, x2)]))
    for f, o in (('둘째_문제', prob), ('둘째_답', ans)): json.dump(o, open(f'{OUT}/{f}.json', 'w'), ensure_ascii=False, indent=1)
    with open(OUT + '/둘째_연구원값.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['표본', '시군구', '상한', '도구_옮긴관', 'ㅂ1_옮긴관', 'ㅂ2_옮긴관'] + [f'{a}_{b}' for a in ('지금', '도구', 'ㅂ1', 'ㅂ2') for b in '가나다라'])
        for r in R: w.writerow([*r[:6], *[f'{x:.4f}' if q > 1 else x for v in r[6:] for q, x in enumerate(v)]])
    e = 1e-9
    for p in '가나':
        X = [r for r in R if r[0] == p]; N = len(X); print(f'표본 {p}: {N}곳 · 상한 합 {sum(r[2] for r in X)} · 옮긴 관 도구/ㅂ1/ㅂ2', *[sum(r[q] for r in X) for q in (3, 4, 5)])
        for q, a in ((6, '지금'), (7, '도구'), (8, 'ㅂ1'), (9, 'ㅂ2')): print(f'  {a}: 가 합 {sum(r[q][0] for r in X)} · 나 합 {sum(r[q][1] for r in X)} · 다 평균 {sum(r[q][2] for r in X)/N:.3f} · 라 평균 {sum(r[q][3] for r in X)/N:.4f}')
        for q, a in ((6, '지금'), (8, 'ㅂ1'), (9, 'ㅂ2')):
            f = lambda g: f'{sum(map(g, X))}({sum(map(g, X))/N:.1%})'
            print(f'  도구 대 {a}: 나 적음 {f(lambda r: r[7][1] < r[q][1])} 많음 {f(lambda r: r[7][1] > r[q][1])} | 라 나음 {f(lambda r: r[7][3] > r[q][3] + e)} 못함 {f(lambda r: r[7][3] < r[q][3] - e)} | 다 짧음 {f(lambda r: r[7][2] < r[q][2] - .001)} 긺 {f(lambda r: r[7][2] > r[q][2] + .001)}')
    o, z = {}, []
    for k in F:
        c = T.City(G[k]); A, mv = c.solve(c.now, '월금', len(c.mv))
        o[' '.join(k)] = dict(좌표있는관=len(c.L), 옮길수있는관=len(c.mv), 이웃쌍=len(c.E), 지금같은날쌍=c.na(c.now), 남은쌍=c.na(A), 옮긴관=[[c.L[i]['n'], d] for i, _, d in mv]); z.append((len(c.L), len(c.mv), len(c.E), c.na(c.now), c.na(A), len(mv)))
    json.dump(o, open(OUT + '/몰린곳30_답.json', 'w'), ensure_ascii=False, indent=1)
    print('30곳: 관·옮길 수 있는 관·쌍·지금·남은 쌍·옮긴 관', [sum(x) for x in zip(*z)], '| 0쌍', sum(x[4] == 0 for x in z), '그중 처음부터 이웃 쌍이 없는 곳', [n for n, v in o.items() if not v['이웃쌍']], '| 가장 많이 옮긴 곳', max(x[5] for x in z))


main()
