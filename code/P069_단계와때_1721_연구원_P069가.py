#!/usr/bin/env python3
"""P069 주소 잇기 단계별 수 · 섞기 흔들림 · 한도의 '전체 장서'는 어느 때 값인가 — lab/board/P069/정의_1721_연구원_P069가.md 를 옮긴 것.
쓰는 법: python3 code/P069_단계와때_1721_연구원_P069가.py [자료 저장소들이 있는 폴더] [--read]   (공개 원천만 읽는다)"""
import collections, os, random, re, sys
READ = '--read' in sys.argv; sys.argv = [a for a in sys.argv if a != '--read']
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LAB = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')); sys.argv = [sys.argv[0], LAB]
import P069_조례맞대기_1621_다 as D
P, J, X = D.P, D.J, D.X; Cn = collections.Counter
T = re.compile(r'전년|전\s*년도|지난\s*해|직전|(?:연도|년도|연|년|월|분기)\s*(?:말|초)(?![가-힣])|말일|현재|기준일|\d+월\s*\d+일')
Y = re.compile(r'연간|년간|매년|매\s*년|해마다|당해(?!\s*도서관)|해당\s*연도|해당\s*년도|그\s*해|1년|회계연도|연도')
S = re.compile(r'(?:당해|해당|그)\s*(?:연도|년도|해)(?:의|에)?\s*(?:(?:전체|총|보유|소장)\s*)*(?:장서|자료|도서(?!관))')
S2 = re.compile(S.pattern.replace('보유|소장)', '보유|소장|도서관)(?:의)?'))  # 값을 본 뒤 고침(정의 글 5절): '해당 연도 도서관 전체 자료의'
NEW = re.compile('수집|구입|수입|입수|증가|신규|확충')


def heads(s):
    """한도 문장의 앞토막들(들인 책 한도는 뺌)"""
    out, prev = [], 0
    if X.P.search(s):
        for m in X.N.finditer(s):
            h = s[prev:m.start()]
            if X.H.search(s[m.end():m.end() + 40]) and not NEW.search(h[-40:]): out.append(h)
            prev = m.end()
    return out


def part1():
    o, n = P.rows(P.OLD), P.rows(P.NEW); co, cn = (Cn(x['instId'] for x in r) for r in (o, n))
    ids = {i for i in co if i and co[i] == cn[i] == 1}
    O, N, A, B = ([x for x in r if (x['instId'] in ids) == w] for w in (True, False) for r in (o, n))
    print('줄', len(o), len(n), '| ① 번호', len(ids), '| 못 이은 줄', len(A), len(B))
    for nm, a, b in (('못 이은 줄', A, B), ('번호를 가린 시험', O, N)):
        t, info = J.link(a, b); g = Cn(z for *_, z in t)
        print(f'[{nm}] ② 주소만 {g["가"]} ③ 주소+이름 {g["나"]} 합 {len(t)} 남은 줄 {len(a)-len(t)}·{len(b)-len(t)}', info, '번호 어긋남', sum(x['instId'] != y['instId'] for x, y, _ in t) if a is O else '-')
    by = {x['instId']: x for x in N}; miss = [(J.key(x), J.key(by[x['instId']])) for x in O if J.key(x) != J.key(by[x['instId']]) or J.key(x) is None]
    print('시험에서 못 이은 관', len(miss), '열쇠 없음', sum(None in m for m in miss), '열쇠 다름', sum(None not in m for m in miss))
    base = [(x, by[x['instId']]) for x in O]; more = [p[:2] for p in J.link(A, B)[0]]
    return [(y, (P.num(x[P.C]), P.num(y[P.C]))) for x, y in base + more if P.num(x[P.C]) and P.num(y[P.C])]


def shuffle(G, places, lim, seed):
    ks = sorted(places); t = [(sum(G.get(k, [])), len(G.get(k, []))) for k in ks]; f = [k in lim for k in ks]
    U, V = map(sum, zip(*t))
    def d(f):
        a = sum(v[0] for v, g in zip(t, f) if g); b = sum(v[1] for v, g in zip(t, f) if g); return a / b - (U - a) / (V - b)
    real = d(f); R = random.Random(seed); c = 0
    for _ in range(10000): R.shuffle(f); c += abs(d(f)) >= abs(real) - 1e-12
    return c / 10000


def part2(big, den, lim):
    G = D.group([(D.place(y), p) for y, p in big if J.F(y) == '지자체' and D.place(y) in den], lambda p: P.over(p, 7))
    print('관', sum(map(len, G.values())), '| 관이 있는 곳', len(G), '있음', len(set(G) & lim), '| 관이 없는 곳', len(den - set(G)), '그중 있음', len(lim - set(G)))
    print('씨앗 1621 관이 있는 곳만', shuffle(G, G, lim, 1621))
    for nm, pl in (('관이 있는 곳만', G), ('204곳', den)):
        v = [shuffle(G, pl, lim, s) for s in range(1, 21)]; print(' 씨앗 1~20', nm, min(v), '~', max(v))


def part3(den, lim):
    W = collections.defaultdict(set); wide = collections.defaultdict(set); show = []
    for k, kind, nm, no, ti, bd in X.src_text():
        if k not in den or not (X.P.search(ti + ' ' + bd) and X.B.search(ti + ' ' + bd)): continue
        for s in X.sent(bd):
            if X.B.search(s) and T.search(s): wide[k].add(kind); show.append(('넓', k, kind, no, ti, s))
            for h in heads(s):
                W['모두'].add(k); q = 'T' if T.search(h) else 'S' if S.search(h) else 'Y' if Y.search(h) else '-'
                W[q].add(k); show.append((q, k, kind, no, ti, h.strip()))
    assert W['모두'] == lim, (W['모두'] ^ lim)
    gg = lambda s: f'{len(s)} (경기 {sum(k[0] == "경기도" for k in s)})'; seen = set()
    print('한도가 있는 곳', gg(W['모두']))
    for q, nm in (('T', '㉠ 센 때'), ('S', '㉢ 장서에 바로 붙은 해'), ('Y', '㉡ 한 해라는 말만'), ('-', '없음')): print(' ', nm, gg(W[q] - seen), '| 겹쳐 세면', gg(W[q])); seen |= W[q]
    print('  고친 식 ㉢', gg({r[1] for r in show if r[0] in 'SY' and S2.search(r[5])}), '| ㉡만', gg(W['Y'] - {r[1] for r in show if r[0] in 'SY' and S2.search(r[5])}))
    print('넓은판 T', gg(set(wide)), '그중 한도 있는 곳', gg(set(wide) & lim))
    print('부천', [q for q in 'TSY-' if ('경기도', '부천시') in W[q]])
    law = open(LAB + '/gov-lib-data/data/law/도서관법 시행령/20261203_292191.md', encoding='utf-8').read(); law = X.clean(re.sub(r'(?<=\S)\n(?=\S)', '', law))
    i = law.index('도서관자료의 폐기 및 제적의 범위는'); z = law[i:i + 230]
    for s in X.sent(z): print('시행령', [('T' if T.search(h) else 'S' if S.search(h) else 'Y' if Y.search(h) else '-', h) for h in heads(s)])
    if READ:
        for r in sorted(show, key=lambda r: r[0]): print(r[0], r[1][1], r[2], r[3], r[4], '|', r[5][:300])


if __name__ == '__main__':
    big = part1(); den = set(X.Q.load(True)[0]); lim = set(X.judge(X.src_text(), den)[0]['좁은 값']); assert (len(den), len(lim)) == (204, 78)
    part2(big, den, lim); part3(den, lim)
