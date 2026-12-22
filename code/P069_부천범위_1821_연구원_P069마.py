#!/usr/bin/env python3
"""P069 부천 공공도서관의 한 해 순감이 어느 범위인가 — lab/board/P069/정의_1821_연구원_P069마.md 를 옮긴 것.
원천은 공개(문화기반시설총람 공공도서관, 공공누리 1유형)뿐. 관 이름·관별 값은 찍지 않는다. 파일을 쓰지 않는다.
쓰는 법: python3 code/P069_부천범위_1821_연구원_P069마.py [자료 저장소들이 있는 폴더]"""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P069_장서순감_1421 as P
import P069_주소잇기_1521 as J


def cut(ps):
    c = collections.Counter()
    for a, b in ps:
        d = (a - b) * 100
        c['늚' if d < 0 else '같음' if d == 0 else '3% 이하로 줌' if d <= 3 * a else '3~7%로 줌' if d <= 7 * a else '7~20%로 줌' if d <= 20 * a else '20% 넘게 줌'] += 1
    return dict(c)


def main():
    o, n = P.rows(P.OLD), P.rows(P.NEW)
    co, cn = (collections.Counter(x['instId'] for x in r) for r in (o, n))
    ids = {i for i in co if i and co[i] == cn[i] == 1}
    N = {x['instId']: x for x in n if x['instId'] in ids}
    base = [(x, N[x['instId']], '번호') for x in o if x['instId'] in ids]
    L = J.link([x for x in o if x['instId'] not in ids], [x for x in n if x['instId'] not in ids])[0]
    big = base + [(x, y, '주소') for x, y, _ in L]
    val = [(y, g, (P.num(x[P.C]), P.num(y[P.C]))) for x, y, g in big]
    val = [v for v in val if None not in v[2]]
    al = [p for *_, p in val]
    known = (len(o), len(n), len(base), len(L), len(al), sum(b < a for a, b in al), sum(P.over(p, 7) for p in al), sum(P.over(p, 20) for p in al))
    assert known == (1271, 1296, 1140, 114, 1253, 444, 84, 28), known
    print('알려진 값(C069-01·04·05) 맞음', known)
    B = [v for v in val if v[0]['sggCd'] == '41190']
    s = [sum(P.num(x[P.C]) for x in r if x['sggCd'] == '41190') for r in (o, n)]
    assert s == [2104656, 2112110] and [sum(p[j] for *_, p in B) for j in (0, 1)] == s
    print('부천 합(C069-18) 맞음', s, '| 이은 관', len(B), dict(collections.Counter(g for _, g, _ in B)), dict(collections.Counter(J.F(y) for y, *_ in B)))
    print('부천 모두', cut(p for *_, p in B))
    print('부천 지자체만', cut(p for y, _, p in B if J.F(y) == '지자체'))
    print('부천 번호로만 이은 관', cut(p for _, g, p in B if g == '번호'))
    print('20% 넘게 는 관', sum(P.up(p, 20) for *_, p in B))


if __name__ == '__main__':
    main()
