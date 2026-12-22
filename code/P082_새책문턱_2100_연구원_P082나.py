#!/usr/bin/env python3
"""P082 한 해 순증과 별표 6 '매년 신규 도서관자료' 문턱 — lab/board/P082/정의_2100_연구원_P082나.md 를 옮긴 것.
쓰는 법: python3 code/P082_새책문턱_2100_연구원_P082나.py [자료 저장소들이 있는 폴더]. 관 이름·번호는 찍지 않는다."""
import collections, os, re, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import P069_장서순감_1421 as P
T = (1000, 1500, 3000)


def line(name, ps):
    n = len(ps); d = [b - a for a, b in ps]
    s = ' | '.join(f'{t} 미만 {sum(x < t for x in d)}({P.pct(sum(x < t for x in d), n)}) 이상 {sum(x >= t for x in d)}({P.pct(sum(x >= t for x in d), n)})' for t in T)
    print(f'{name}: {n}관 | {s} | 순감 {sum(x < 0 for x in d)} 같음 {sum(x == 0 for x in d)} | 순증 가운데 값 {statistics.median(d) if d else "-"}')


def main():
    law = re.sub(r'\s', '', open(P.G + '/data/law/도서관법 시행령/20261203_292191.md', encoding='utf-8').read())
    for a, b in (('1만', '1천'), ('1만5천', '1천5백'), ('3만', '3천')):
        assert law.count(f'{a}점이상의도서관자료를갖추고,매년{b}점이상의신규도서관자료를수집할것') == 2
    o, n = P.rows(P.OLD), P.rows(P.NEW)
    assert (len(o), len(n)) == (1271, 1296)
    co, cn = (collections.Counter(x['instId'] for x in r) for r in (o, n))
    ids = {i for i in co if i and co[i] == 1 and cn[i] == 1}
    O = {x['instId']: x for x in o if x['instId'] in ids}; N = {x['instId']: x for x in n if x['instId'] in ids}
    V = {i: (P.num(O[i][P.C]), P.num(N[i][P.C])) for i in ids}
    ok = [i for i in ids if None not in V[i]]
    print('재현(C069-01): 이은 관', len(ids), '값 없음', len(ids) - len(ok), '준 관', sum(V[i][1] < V[i][0] for i in ok), '7% 넘게 준 관', sum(P.over(V[i], 7) for i in ok))
    pub = [i for i in ok if N[i]['lbrryFndnMnbdNm'] != '사립']
    print('새 판 국공립 줄', sum(x['lbrryFndnMnbdNm'] != '사립' for x in n), '그중 못 이은 줄', sum(x['lbrryFndnMnbdNm'] != '사립' and x['instId'] not in ids for x in n), '주체', dict(collections.Counter(N[i]['lbrryFndnMnbdNm'] for i in pub)))
    g = lambda s: [V[i] for i in s]
    line('국공립', g(pub))
    for a, b in ((0, 5), (5, 10), (10, 20), (20, 10**6)): line(f'옛 장서 {a}만~{b}만', g(i for i in pub if a * 10**4 <= V[i][0] < b * 10**4))
    for k in ('지자체', '교육청'): line(k, g(i for i in pub if N[i]['lbrryFndnMnbdNm'] == k))
    nm = lambda x: re.sub(r'\s', '', x['lbrryNm'])
    line('민감도: 이름 같은 관만', g(i for i in pub if nm(O[i]) == nm(N[i])))
    line('민감도: 20% 넘게 변한 관 뺌', g(i for i in pub if not P.over(V[i], 20) and not P.up(V[i], 20)))
    for t in T: print(f'순증이 딱 {t}', sum(V[i][1] - V[i][0] == t for i in pub))


if __name__ == '__main__': main()
