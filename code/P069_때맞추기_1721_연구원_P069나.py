#!/usr/bin/env python3
"""P069 한도 조항의 때 맞추기 — lab/board/P069/정의_1721_연구원_P069나.md 를 옮긴 것.
쓰는 법: python3 code/P069_때맞추기_1721_연구원_P069나.py [자료 저장소 폴더] [통계를 푼 data/libsta 폴더] [--read]
둘째 인자를 주면 비공개로 옮긴 자료의 수를 찍는다 — **Actions 금지**, 찍힌 값을 저장소에 옮기지 말 것(어림말만)."""
import collections, csv, glob, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
READ = '--read' in sys.argv; AA = [a for a in sys.argv[1:] if not a.startswith('--')]
LAB = os.path.abspath(AA[0] if AA else os.path.join(HERE, '..', '..')); LS = AA[1] if len(AA) > 1 else None
sys.argv = [sys.argv[0], LAB]
import P069_조례맞대기_1621_다 as T  # noqa: E402
P, J, X = T.P, T.J, T.X; M = X.M
CUT = '2024-01-01'
MARK = re.compile(r'<[^>]*>|〈[^〉]*〉|\[[^\]]*\]|〔[^〕]*〕|\([^()]*(?:개정|신설)[^()]*\)')
DATE = re.compile(r'((?:19|20)\d\d)\s*[.\-]\s*(\d{1,2})\s*[.\-]\s*(\d{1,2})')
ds = lambda s: [f'{a}-{int(b):02d}-{int(c):02d}' for a, b, c in DATE.findall(s)]
ART = re.compile('본조|전문|제목|조에서|종전')
ORDER = ['옛 법규', '줄에 옛 날짜', '표시 없음', '뒤에 고침', '모름', '뒤에 생김']


def limited(s):
    return any(X.P.search(z) and any(X.H.search(z[m.end():m.end() + 40]) for m in X.N.finditer(z)) for z in X.sent(X.clean(s)))


def split_new(mark):
    """표시 하나 → (신설 날짜들, 고친 날짜들)"""
    new, mod = [], []; cur = mod
    for w in re.split('(신설|개정)', mark):
        if w == '신설': cur = new
        elif w == '개정': cur = mod
        else: cur += ds(w)
    return new, mod


def classify(r, body, art, old_b):
    if r['공포일자'] < CUT: return '옛 법규'
    lines = [l for l in art.split('\n') if not l.lstrip().startswith('#')]
    am = [m for m in MARK.findall('\n'.join(lines)) if ART.search(m)]
    hit = [l for l in lines if limited(l)]
    lm = [m for l in hit for m in MARK.findall(l) if not ART.search(m)]
    new = [d for m in lm for d in split_new(m)[0]]; mod = [d for m in lm for d in split_new(m)[1]]
    bon = [d for m in am if '본조' in m and '신설' in m for d in ds(m)]; jeon = [d for m in am if '전문' in m for d in ds(m)]
    if any(d >= CUT for d in new + bon): return '뒤에 생김'
    if any(d >= CUT for d in mod + jeon): return '뒤에 고침'
    if new + mod: return '줄에 옛 날짜'
    late = any(d >= CUT for m in MARK.findall(body) for d in ds(m))
    if late and r['제개정구분'] not in ('제정', '전부개정') and any(d < CUT for d in old_b): return '표시 없음'
    return '모름'


def laws(den):
    for r in csv.DictReader(open(X.G + '/data/ordinance/index.csv', encoding='utf-8-sig')):
        k = X.key(r['광역'], r['기초'])
        if r['기초'].startswith('_') or k in X.Q.GONE or k not in den or r['종류'] not in ('조례', '규칙') or not X.okname(r['자치법규명']): continue
        yield k, r, open(X.G + '/data/ordinance/text/' + r['경로'] + '.md', encoding='utf-8').read()


def times(den):
    C = collections.defaultdict(list); pub = collections.defaultdict(list)
    for k, r, raw in laws(den):
        pub[k].append(r['공포일자']); body = M.strip_front(raw); i = raw.find('## 부칙'); tail = raw[i:] if i >= 0 else ''
        old_b = [d for m in re.finditer(r'부\s*칙', tail) for d in ds(tail[m.end():m.end() + 60])]
        for no, ti, bd in M.split_articles(body):
            c = X.clean(bd); f = ti + ' ' + c
            if not (X.P.search(f) and X.B.search(f) and limited(bd)): continue
            c = classify(r, body, bd, old_b); C[k].append((c, r, no))
            if READ:
                print('@@', c, k[1], r['종류'], r['제개정구분'], r['공포일자'], no, '| 부칙', sorted(set(old_b))[:1], sorted(set(old_b))[-2:], '| 전부', re.findall(r'.{0,25}전부개정.{0,25}', tail)[:3] if c == '표시 없음' else '')
                if c != '옛 법규': print('    ', [l[-150:] for l in bd.split('\n') if limited(l)], [m for m in MARK.findall(bd) if ART.search(m)])
    return {k: min((x[0] for x in v), key=ORDER.index) for k, v in C.items()}, C, pub


BIN = lambda v: 0 if v < 50000 else 1 if v < 100000 else 2


def compare(name, L, yes, no, T_=10000, hide=False):
    """L: [(곳, 크기, 넘음)]"""
    D = collections.defaultdict(lambda: [[0, 0] for _ in range(3)])
    for k, s, z in L:
        if k in yes or k in no: c = D[k][BIN(s)]; c[0] += bool(z); c[1] += 1
    ks = sorted(D); f = [k in yes for k in ks]; tot = [sum(D[k][b][1] for k in ks) for b in range(3)]; allc = [[sum(D[k][b][j] for k in ks) for j in (0, 1)] for b in range(3)]
    def stat(f):
        a = [[0, 0] for _ in range(3)]
        for k, g in zip(ks, f):
            if g:
                for b in range(3): a[b][0] += D[k][b][0]; a[b][1] += D[k][b][1]
        o = [[allc[b][j] - a[b][j] for j in (0, 1)] for b in range(3)]
        A, O = ([sum(q[b][j] for b in range(3)) for j in (0, 1)] for q in (a, o))
        W = [(tot[b], a[b][0] / a[b][1] - o[b][0] / o[b][1]) for b in range(3) if a[b][1] and o[b][1]]
        return A[0] / A[1] - O[0] / O[1], sum(w * d for w, d in W) / sum(w for w, _ in W), A, O, a, o
    d, e, A, O, a, o = stat(f); R = random.Random(1721); g = f[:]; n1 = n2 = 0
    for _ in range(T_):
        R.shuffle(g); q = stat(g); n1 += abs(q[0]) >= abs(d) - 1e-12; n2 += abs(q[1]) >= abs(e) - 1e-12
    print(f'{name}: 있음 {sum(f)}곳 {A[0]}/{A[1]}({P.pct(*A)}) 없음 {len(f)-sum(f)}곳 {O[0]}/{O[1]}({P.pct(*O)}) 차이 {d*100:.2f}%p 우연 {n1/T_:.4f}'
          f' | 크기 맞춤 차이 {e*100:.2f}%p 우연 {n2/T_:.4f} | 묶음 있음 {a} 없음 {o}', '' if min(A[0], O[0]) >= 10 else '** 10관 안 됨: 견줄 수 없음')


def main():
    den = set(X.Q.load(True)[0]); lim = set(X.judge(X.src_text(), den)[0]['좁은 값']); assert (len(den), len(lim)) == (204, 78)
    cls, C, pub = times(den); assert set(cls) == lim, set(cls) ^ lim
    print('조항 수', sum(map(len, C.values())), collections.Counter(x[0] for v in C.values() for x in v)); print('곳', collections.Counter(cls.values()))
    print('부천', cls[('경기도', '부천시')])
    if READ: return
    of = lambda *c: {k for k in lim if cls[k] in c}
    S1 = of('옛 법규', '줄에 옛 날짜'); S2 = S1 | of('표시 없음'); S3 = S2 | of('뒤에 고침'); N0 = den - lim; N1 = {k for k in N0 if pub[k] and max(pub[k]) < CUT}
    print('좁게', len(S1), '넓게', len(S2), '넓게+고침', len(S3), '없음', len(N0), '없음 때 맞춤', len(N1), '읽은 법규가 없는 없음', sum(not pub[k] for k in N0))
    o, n = P.rows(P.OLD), P.rows(P.NEW); co, cn = (collections.Counter(x['instId'] for x in r) for r in (o, n))
    ids = {i for i in co if i and co[i] == cn[i] == 1}; by = {x['instId']: x for x in n if x['instId'] in ids}
    ps = [(x, by[x['instId']]) for x in o if x['instId'] in ids] + [p[:2] for p in J.link([x for x in o if x['instId'] not in ids], [x for x in n if x['instId'] not in ids])[0]]
    big = [(y, (P.num(x[P.C]), P.num(y[P.C]))) for x, y in ps if P.num(x[P.C]) and P.num(y[P.C])]
    G = [(T.place(y), p) for y, p in big if J.F(y) == '지자체' and T.place(y) in den]; assert len(G) == 938
    q = lambda K: (sum(P.over(p, 7) for k, p in G if k in K), sum(k in K for k, _ in G)); assert (q(lim), q(N0)) == ((18, 414), (31, 524)); print('알려진 값 모두 맞음')
    for t in (7, 5, 3):
        L = [(k, p[0], P.over(p, t)) for k, p in G]
        for a, Y in (('앞 바퀴 78곳', lim), ('좁게', S1), ('넓게', S2), ('넓게+고침', S3)):
            compare(f'{t}% {a}', L, Y, N0)
        for a, Y in (('좁게', S1), ('넓게', S2)): compare(f'{t}% {a} · 없음도 때 맞춤', L, Y, N1)
    if LS: private(big, den, (('78곳', lim), ('좁게', S1), ('넓게', S2)), N0)


def private(big, den, sets, N0):
    pre = '소장자료_연간 증가 및 제적 자료 수_연간제적자료수_도서자료'; f = lambda s: float((s or '').replace(',', '').strip() or 0)
    def load(y):
        c = pre if y < 2025 else pre.replace('제적자료수_', '제적자료_'); S = {}; bad = set(); note = {}; nc = None
        for fn in sorted(glob.glob(f'{LS}/{y}/*.csv')):
            for r in csv.DictReader(open(fn, encoding='utf-8-sig')):
                nc = nc or next((x for x in r if x and x.startswith('소장자료_연간') and '제적' in x and x.endswith('비고')), '-')
                k = r['libCode'].strip(); w = (r[c] or '').replace(',', '').strip()
                v = (int(f(r['소장자료_도서자료수_국내서_합계']) + f(r['소장자료_도서자료수_국외서_합계'])), float(w) if w else None)
                if k in S and S[k] != v: bad.add(k)
                S.setdefault(k, v); note[k] = note.get(k) or (r.get(nc) or '').strip()
        return {k: v for k, v in S.items() if k not in bad}, {k: v for k, v in note.items() if k not in bad}, nc
    a, b, c = load(2023), load(2024), load(2025); a0, b0, c0 = a[0], b[0], c[0]
    lp = collections.defaultdict(list); cp = collections.Counter(p for _, p in big)
    for k in a0:
        if k in b0: lp[(a0[k][0], b0[k][0])].append(k)
    N = [(T.place(y), lp[p][0]) for y, p in big if cp[p] == 1 and len(lp.get(p, [])) == 1 and J.F(y) == '지자체' and T.place(y) in den]
    for nm, u, v in (('2024', a0, b0), ('2025', b0, c0)):
        E = [(k, u[i][0], v[i][0], v[i][1]) for k, i in N if i in v and u[i][0] and v[i][0] and v[i][1] is not None]
        for s, Y in sets:
            compare(f'[비공개] {nm} 앞 해 도서 {s}', [(k, x, w * 100 > 7 * x) for k, x, z, w in E], Y, N0)
            compare(f'[비공개] {nm} 새+제적 {s}', [(k, x, w * 100 > 7 * (z + w)) for k, x, z, w in E], Y, N0)
    for nm, q in (('2024', b), ('2025', c)):
        V = q[1]; full = [t for t in V.values() if t and not re.match(r'^[\s\-.·0]*$', t) and not re.match(r'^(없음|해당\s*없음|무)$', t)]
        print('[비공개] 비고', nm, q[2], '관', len(V), '채움', len(full), f'{len(full)/len(V):.1%}', '이관', sum('이관' in t for t in full), '심의', sum(bool(re.search('심의|운영위', t)) for t in full), '제적·폐기', sum(bool(re.search('제적|폐기', t)) for t in full))


if __name__ == '__main__':
    main()
