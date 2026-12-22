#!/usr/bin/env python3
"""P069다 조례의 폐기 한도와 맞대기 — lab/board/P069/정의_1621_다.md 를 옮긴 것.
쓰는 법: python3 code/P069_조례맞대기_1621_다.py [자료 저장소들이 있는 폴더] [국가도서관통계를 푼 data/libsta 폴더]
둘째 인자를 주면 비공개로 옮긴 자료의 관 수를 찍는다 — **Actions 에서 돌리지 말 것**, 찍힌 값을 저장소에 옮기지 말 것(어림말만)."""
import collections, csv, glob, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LAB = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')); LS = sys.argv[2] if len(sys.argv) > 2 else None
sys.argv = [sys.argv[0], LAB]
import P069_장서순감_1421 as P
import P069_주소잇기_1521 as J
import P023_폐기상한_1321 as X
A = {'강원도': '강원특별자치도', '전라북도': '전북특별자치도', '전라남도': X.Q.GJ, '광주광역시': X.Q.GJ, '서울': '서울특별시', '경기': '경기도'}


def place(x):
    w = x['instAddr'].split(); return (A.get(w[0], w[0]), '세종시' if w[0].startswith('세종') else w[1])


def compare(name, D, lim, T=10000, within=False):
    """D: 곳 → [넘음 여부]. within: 같은 시도 안에서만 섞음"""
    ks = sorted(D); t = [(sum(D[k]), len(D[k])) for k in ks]; f = [k in lim for k in ks]
    def diff(f):
        a = [sum(v[j] for v, g in zip(t, f) if g) for j in (0, 1)]; b = [sum(v[j] for v, g in zip(t, f) if not g) for j in (0, 1)]
        return a[0] / a[1] - b[0] / b[1], a, b
    d, a, b = diff(f); R = random.Random(1621); g = f[:]; s = []
    zone = collections.defaultdict(list)
    for i, k in enumerate(ks): zone[k[0] if within else ''].append(i)
    for _ in range(T):
        for ix in zone.values():
            q = [g[i] for i in ix]; R.shuffle(q)
            for i, z in zip(ix, q): g[i] = z
        s.append(diff(g)[0])
    s2 = sorted(s)
    print(f'{name}: 있음 {sum(f)}곳 {a[0]}/{a[1]}({P.pct(*a)}) 없음 {len(f)-sum(f)}곳 {b[0]}/{b[1]}({P.pct(*b)}) 차이 {d*100:.2f}%p'
          f' | 섞은 차이 {s2[int(T*.025)]*100:.1f}~{s2[int(T*.975)]*100:.1f} 우연의 몫 {sum(abs(x) >= abs(d) - 1e-12 for x in s)/T:.4f}'
          f' | 넘은 관이 있는 곳 {sum(v[0] > 0 for v, q in zip(t, f) if q)}·{sum(v[0] > 0 for v, q in zip(t, f) if not q)}')


def group(L, test):
    D = collections.defaultdict(list)
    for k, p in L: D[k].append(bool(test(p)))
    return D


def main():
    o, n = P.rows(P.OLD), P.rows(P.NEW); co, cn = (collections.Counter(x['instId'] for x in r) for r in (o, n))
    ids = {i for i in co if i and co[i] == cn[i] == 1}; by = {x['instId']: x for x in n if x['instId'] in ids}
    base = [(x, by[x['instId']]) for x in o if x['instId'] in ids]
    more = [p[:2] for p in J.link([x for x in o if x['instId'] not in ids], [x for x in n if x['instId'] not in ids])[0]]
    val = lambda ps: [(y, (P.num(x[P.C]), P.num(y[P.C]))) for x, y in ps if P.num(x[P.C]) and P.num(y[P.C])]
    big, bas = val(base + more), val(base); gov = lambda L: [(y, p) for y, p in L if J.F(y) == '지자체']
    assert (len(big), sum(P.over(p, 7) for _, p in big), len(gov(big)), sum(P.over(p, 7) for _, p in gov(big))) == (1253, 84, 992, 56)
    den = set(X.Q.load(True)[0]); lim = set(X.judge(X.src_text(), den)[0]['좁은 값']); assert (len(den), len(lim)) == (204, 78)
    pl = lambda L: [(place(y), p) for y, p in gov(L) if place(y) in den]
    B0 = group(pl(bas), lambda p: P.over(p, 7)); h = {k for k in B0 if any(B0[k])}
    assert (len(h & lim), len(set(B0) & lim), len(h - lim), len(set(B0) - lim)) == (16, 77, 17, 120); print('알려진 값 모두 맞음')
    G = pl(big); out = [p for y, p in gov(big) if place(y) not in den]
    print('맞댄 관', len(G), '| 맞댈 수 없는 관', len(out), '그중 7% 넘음', sum(P.over(p, 7) for p in out))
    for t in (7, 5, 3): compare(f'더 이은 판 {t}%', group(G, lambda p: P.over(p, t)), lim)
    compare('7% 넘고 20% 이하', group(G, lambda p: P.over(p, 7) and not P.over(p, 20)), lim)
    compare('번호로만 이은 판 7%', B0, lim)
    b = [[x for x in r if x['sggCd'] == '41190'] for r in (o, n)]; s = [sum(int(x[P.C]) for x in r) for r in b]
    v = [p for y, p in big if y['sggCd'] == '41190']
    print('부천 줄', [len(r) for r in b], '합', s, s[1] - s[0], f'{(s[1]-s[0])/s[0]:.2%}', '주체', collections.Counter(J.F(x) for x in b[1]), '이은 관', len(v), '이은 관 합', [sum(p[j] for p in v) for j in (0, 1)],
          '준 관', sum(p[1] < p[0] for p in v), '7% 넘음', sum(P.over(p, 7) for p in v), '20% 넘음', sum(P.over(p, 20) for p in v), '20% 넘게 늚', sum(P.up(p, 20) for p in v))
    if LS: stat(big, den, lim)


def stat(big, den, lim):
    pre = '소장자료_연간 증가 및 제적 자료 수_연간제적자료수_도서자료'
    f = lambda s: float((s or '').replace(',', '').strip() or 0)
    def load(y):
        pre_ = pre if y < 2025 else pre.replace('제적자료수_', '제적자료_'); S = {}; bad = set()
        for fn in sorted(glob.glob(f'{LS}/{y}/*.csv')):
            for r in csv.DictReader(open(fn, encoding='utf-8-sig')):
                k = r['libCode'].strip(); w = (r[pre_] or '').replace(',', '').strip()
                v = (int(f(r['소장자료_도서자료수_국내서_합계']) + f(r['소장자료_도서자료수_국외서_합계'])), float(w) if w else None, os.path.basename(fn)[:-4])
                if k in S and S[k][:2] != v[:2]: bad.add(k)
                S.setdefault(k, v)
        return {k: v for k, v in S.items() if k not in bad}
    a, b = load(2023), load(2024); lp = collections.defaultdict(list); cp = collections.Counter(p for _, p in big)
    for k in a:
        if k in b: lp[(a[k][0], b[k][0])].append(k)
    M = [(y, p, b[lp[p][0]][1]) for y, p in big if cp[p] == 1 and len(lp.get(p, [])) == 1]; M = [m for m in M if m[2] is not None]
    print('[비공개] 이어진 관', len(M), '/', len(big)); L = [(place(y), (p, w)) for y, p, w in M if J.F(y) == '지자체' and place(y) in den]
    t7 = lambda q: q[1] * 100 > 7 * q[0][0]
    compare('[비공개] 제적 7%', group(L, t7), lim); compare('[비공개] 제적 0 뺀 판', group([x for x in L if x[1][1] > 0], t7), lim)
    compare('[비공개] 제적 0', group(L, lambda q: q[1] == 0), lim)
    compare('[비공개] 분모 새+제적', group(L, lambda q: q[1] * 100 > 7 * (q[0][1] + q[1])), lim)
    # 값을 본 뒤 더한 것(정의 글 8절): 다음 해로 되풀이, 시도 안에서만 섞기, 크기 구간, 한 곳씩 빼기
    compare('[비공개] 8절 제적 7% 시도 안 섞기', group(L, t7), lim, within=True)
    c = load(2025); L2 = [(place(y), ((c0, c[k][0]), c[k][1])) for y, p, w in M if J.F(y) == '지자체' and place(y) in den
                          for k in [lp[p][0]] for c0 in [p[1]] if k in c and c[k][0] and c[k][1] is not None]
    compare('[비공개] 8절 다음 해(2024→2025) 제적 7%', group(L2, t7), lim); compare('[비공개] 8절 다음 해 시도 안 섞기', group(L2, t7), lim, within=True)
    compare('[비공개] 8절 다음 해 분모 새+제적', group(L2, lambda q: q[1] * 100 > 7 * (q[0][1] + q[1])), lim)
    for u, w_ in ((0, 5), (5, 10), (10, 1000)): compare(f'[비공개] 8절 옛 {u}만~{w_}만', group([x for x in L if u * 10**4 <= x[1][0][0] < w_ * 10**4], t7), lim)
    D = group(L, t7); r = lambda K: sum(sum(D[k]) for k in K) / sum(len(D[k]) for k in K)
    dd = [r([k for k in D if k in lim and k != q]) - r([k for k in D if k not in lim and k != q]) for q in D]; print('[비공개] 8절 한 곳씩 뺀 차이', f'{min(dd):.2%}~{max(dd):.2%}')
    z = [k for k in a if k in b and b[k][2] == '경기-부천시']; W = sum(b[k][1] or 0 for k in z); S0 = sum(a[k][0] for k in z)
    print('[비공개] 부천', len(z), f'{W/S0:.2%}', '제적 0', sum(not b[k][1] for k in z), '7% 넘음', sum((b[k][1] or 0) * 100 > 7 * a[k][0] for k in z if a[k][0]))


if __name__ == '__main__':
    main()
