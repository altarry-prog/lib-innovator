#!/usr/bin/env python3
"""P069 한 해 사이 인쇄 도서 순감 — lab/board/P069/정의_1421.md 를 옮긴 것.
쓰는 법: python3 code/P069_장서순감_1421.py [자료 저장소들이 있는 폴더]
이름·번호와 값을 나란히 찍지 않는다."""
import collections, csv, io, os, re, statistics, subprocess, sys
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LAB = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..'))
G = os.path.join(LAB, 'gov-lib-data'); BOARD = os.path.join(HERE, '..', 'lab', 'board', 'P069')
OLD, NEW = '56124fd99595f7bb2491706bf463c19e0549af55', '5daeb51fb58412cd68fb0178560600bc48d33626'
C = 'clctnBkDataCnt'
P7 = '도서관자료의폐기및제적의범위는연간해당도서관전체장서의100분의7을초과할수없다.다만,법제34조제2항에따른도서관운영위원회또는그에준하는위원회의심의를거쳐결정한경우에는연간도서관전체장서의100분의7을초과하여도서관자료의폐기및제적을할수있다.'


def rows(c):
    t = subprocess.check_output(['git', '-C', G, 'show', c + ':data/chongram-lib/list.csv']).decode('utf-8-sig')
    r = list(csv.DictReader(io.StringIO(t)))
    for x in r: x['instId'] = x['instId'].strip()
    return r


def pct(a, b): return str((Decimal(a) * 100 / Decimal(b)).quantize(Decimal('0.1'), ROUND_HALF_UP)) + '%' if b else '-'
def num(s): return int(s) if s.strip().isdigit() and int(s) > 0 else None
def over(p, t): return (p[0] - p[1]) * 100 > t * p[0]
def up(p, t): return (p[1] - p[0]) * 100 > t * p[0]


def show(name, ps):
    n = len(ps); f = lambda k: f'{k}({pct(k, n)})'; c = lambda t: sum(over(p, t) for p in ps)
    print(f'{name}: {n}관 | 줌 {f(sum(b < a for a, b in ps))} 늚 {f(sum(b > a for a, b in ps))} 같음 {sum(a == b for a, b in ps)}'
          f' | 넘게 줌 3% {f(c(3))} 5% {f(c(5))} 7% {f(c(7))} [7~20 {c(7)-c(20)} · 20넘음 {c(20)}] | 20% 넘게 늚 {sum(up(p, 20) for p in ps)}')


def main():
    o, n = rows(OLD), rows(NEW)
    law = re.sub(r'\s', '', open(G + '/data/law/도서관법 시행령/20261203_292191.md', encoding='utf-8').read())
    assert (len(o), len(n)) == (1271, 1296) and {x['crtrYr'] for x in o} == {'2023'} and {x['crtrYr'] for x in n} == {'2024'}
    assert sum(Decimal(x['lbrjCnnmCnt']) for x in o) == 5896 and P7 in law
    print('알려진 값: 줄 수 1271·1296, 사서 합 5896, 별표 7 제3호 글자 그대로 — 맞음')
    co, cn = (collections.Counter(x['instId'] for x in r) for r in (o, n))
    ids = {i for i in co if i and co[i] == 1 and cn[i] == 1}
    with open(os.path.join(BOARD, '잇기표_1421.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['instId', '옛판_줄수', '새판_줄수', '이음'])
        for i in sorted(set(co) | set(cn)): w.writerow([i, co[i], cn[i], int(i in ids)])
    for nm, r, a, b in (('옛 판', o, co, cn), ('새 판', n, cn, co)):
        why = collections.Counter('이음' if x['instId'] in ids else '빈 번호' if not x['instId'] else
                                  '겹친 번호' if a[x['instId']] > 1 or b[x['instId']] > 1 else '다른 판에 없음' for x in r)
        print(nm, dict(why), '| 못 이은 줄 주체', dict(collections.Counter(x['lbrryFndnMnbdNm'] for x in r if x['instId'] not in ids)))
    O = {x['instId']: x for x in o if x['instId'] in ids}; N = {x['instId']: x for x in n if x['instId'] in ids}
    V = {i: (num(O[i][C]), num(N[i][C])) for i in ids}; ok = {i for i in ids if None not in V[i]}
    nm = lambda x: re.sub(r'\s', '', x['lbrryNm'])
    diff = {i for i in ok if nm(O[i]) != nm(N[i])}; F = lambda i: N[i]['lbrryFndnMnbdNm']
    print('이은 관', len(ids), '값 없음', len(ids) - len(ok), '이름 다름', len(diff), '주체 다름', sum(O[i]['lbrryFndnMnbdNm'] != F(i) for i in ids), '시군구 코드 다름', sum(O[i]['sggCd'] != N[i]['sggCd'] for i in ids))
    g = lambda s: [V[i] for i in s]
    show('전체', g(ok)); show('국공립', g(i for i in ok if F(i) != '사립'))
    for k in ('지자체', '교육청', '사립'): show(k, g(i for i in ok if F(i) == k))
    show('이름 같은 관만', g(ok - diff)); show('이름 다른 관', g(diff))
    for a, b in ((0, 5), (5, 10), (10, 20), (20, 10**6)): show(f'옛 {a}만~{b}만', g(i for i in ok if a*10**4 <= V[i][0] < b*10**4))
    show('부천', g(i for i in ok if N[i]['sggCd'] == '41190')); print('부천 줄 수', sum(x['sggCd'] == '41190' for x in o), sum(x['sggCd'] == '41190' for x in n))
    print('변화율 가운데 값', round(statistics.median((b - a) / a * 100 for a, b in g(ok)), 3), '| 합', sum(a for a, _ in g(ok)), sum(b for _, b in g(ok)), '| 판 전체 합', sum(int(x[C]) for x in o), sum(int(x[C]) for x in n))
    bundle(o, n, N, V, ok)
    match([(N[i], V[i]) for i in ok if F(i) == '지자체'])


def bundle(o, n, N, V, ok):
    key = lambda x: (x['sggCd'], x['lbrryFndnMnbdNm']); S = collections.defaultdict(lambda: [0, 0]); K = collections.defaultdict(lambda: [0, 0])
    for j, r in enumerate((o, n)):
        for x in r: S[key(x)][j] += int(x[C]); K[key(x)][j] += 1
    cls = lambda p: '묶음도 7% 넘게 줌' if over(p, 7) else '묶음은 7% 안에서 줌' if p[1] < p[0] else '묶음은 늘거나 같음'
    for t in (7, 20):
        h = [key(N[i]) for i in ok if over(V[i], t)]
        print(f'묶음 판 {t}% 넘게 준 관', len(h), dict(collections.Counter(cls(S[k]) for k in h)), '| 한 관뿐인 묶음', dict(collections.Counter(cls(S[k]) for k in h if K[k] == [1, 1])))
    both = [k for k in S if min(K[k]) > 0]
    print(' 두 판에 다 있는 묶음', len(both), '합이 준 묶음', sum(S[k][1] < S[k][0] for k in both), '7% 넘게 준 묶음', sum(over(S[k], 7) for k in both), '| 한 판에만 있는 묶음', len(S) - len(both))


def match(L):
    sys.argv = [sys.argv[0], LAB]
    import P023_폐기상한_1321 as X
    den = set(X.Q.load(True)[0]); lim = set(X.judge(X.src_text(), den)[0]['좁은 값'])
    assert (len(den), len(lim)) == (204, 78)
    A = {'강원도': '강원특별자치도', '전라북도': '전북특별자치도', '전라남도': X.Q.GJ, '광주광역시': X.Q.GJ, '서울': '서울특별시', '경기': '경기도'}
    D = collections.defaultdict(list); out = collections.defaultdict(list)
    for x, p in L:
        w = x['instAddr'].split(); k = (A.get(w[0], w[0]), '세종시' if w[0].startswith('세종') else w[1])
        (D if k in den else out)[k].append(p)
    print('맞댈 수 있는 곳', len(D), '관', sum(map(len, D.values())), '| 맞댈 수 없는 곳', len(out), '관', sum(map(len, out.values())), '그중 7% 넘게 준 관', sum(over(p, 7) for v in out.values() for p in v))
    print(' 이름 확인용(맞댈 수 없는 곳, 값 없음):', ' '.join(sorted('/'.join(k) for k in out)))
    print(' 204곳 중 이은 지자체 관이 없는 곳', len(den - set(D)))
    for t in (7, 20):
        h = {k for k, v in D.items() if any(over(p, t) for p in v)}
        print(f' {t}% 넘게 준 관이 있는 곳 {len(h)}: 상한 있음 {len(h & lim)}/{len(lim & set(D))}, 없음 {len(h - lim)}/{len(set(D) - lim)}', '| 관', sum(over(p, t) for v in D.values() for p in v))
    h = {k for k, v in D.items() if any(over(p, 7) and not over(p, 20) for p in v)}
    print(f' 7% 넘고 20% 이하로 준 관이 있는 곳 {len(h)}: 상한 있음 {len(h & lim)}, 없음 {len(h - lim)}')


if __name__ == '__main__':
    main()
