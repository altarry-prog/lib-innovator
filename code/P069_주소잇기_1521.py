#!/usr/bin/env python3
"""P069 못 이은 줄을 주소 열쇠로 잇고 순감을 다시 센다 — lab/board/P069/정의_1521.md 를 옮긴 것.
쓰는 법: python3 code/P069_주소잇기_1521.py [자료 저장소들이 있는 폴더] [--표본]
이름·번호와 값을 나란히 찍지 않는다."""
import collections, csv, os, random, re, sys
SAMPLE = '--표본' in sys.argv
if SAMPLE: sys.argv.remove('--표본')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P069_장서순감_1421 as P
Cn = collections.Counter
ROAD = re.compile(r'(\S*[가-힣0-9](?:로|길))\s*((?:\d+번?[가-힣]?길)?)\s*(?:지하\s*)?(\d+(?:-\d+)?)(?![\d-]|번?[가-힣]?길)')
nopar = lambda s: re.sub(r'\([^()]*\)', ' ', s)
short = lambda x: re.sub(r'\s', '', nopar(x['lbrryNm']))
plain = lambda x: re.sub(r'\s', '', x['lbrryNm'])
F = lambda x: x['lbrryFndnMnbdNm']


def key(x):
    m = ROAD.search(re.sub(r'\s+', ' ', nopar(x['instAddr'])))
    return (x['sggCd'], m[1] + m[2], m[3]) if m else None


def uniq(A, B, f):
    a, b = collections.defaultdict(list), collections.defaultdict(list)
    for x in A: a[f(x)].append(x)
    for x in B: b[f(x)].append(x)
    return [(k, a[k], b[k]) for k in a if k is not None and k in b]


def link(A, B):
    out, info = [], Cn()
    for k, a, b in uniq(A, B, key):
        if len(a) == len(b) == 1:
            if F(a[0]) == F(b[0]): out.append((a[0], b[0], '가'))
            else: info['주체가 달라 안 이음(열쇠)'] += 1
            continue
        hit = [(p[0], q[0], '나') for _, p, q in uniq(a, b, lambda x: (short(x), F(x))) if len(p) == len(q) == 1]
        out += hit; info['여럿 걸린 열쇠'] += 1; info['여럿 걸려 못 이은 옛 줄'] += len(a) - len(hit); info['여럿 걸려 못 이은 새 줄'] += len(b) - len(hit)
    return out, dict(info)


def cmp(x, y):
    a, b = short(x), short(y)
    return '같음' if a == b else '품음' if a in b or b in a else '다름'


def main():
    o, n = P.rows(P.OLD), P.rows(P.NEW); assert (len(o), len(n)) == (1271, 1296)
    co, cn = (Cn(x['instId'] for x in r) for r in (o, n)); ids = {i for i in co if i and co[i] == cn[i] == 1}
    O, N = [x for x in o if x['instId'] in ids], [x for x in n if x['instId'] in ids]
    byN = {x['instId']: x for x in N}; base = [(x, byN[x['instId']]) for x in O]; assert len(base) == 1140
    A, B = [x for x in o if x['instId'] not in ids], [x for x in n if x['instId'] not in ids]; assert (len(A), len(B)) == (131, 156)
    print('열쇠 없음 — 못 이은 줄 옛', sum(key(x) is None for x in A), '새', sum(key(x) is None for x in B), '| 이은 줄 옛', sum(key(x) is None for x in O), '새', sum(key(x) is None for x in N))
    t, info = link(O, N); bad = [(x, y) for x, y, _ in t if x['instId'] != y['instId']]
    print('[답을 아는 줄] 주소로 이음', len(t), '틀림', len(bad), P.pct(len(bad), len(t)), '못 이음', 1140 - len(t), info, '| 갈래별', dict(Cn(g for *_, g in t)), '틀림', dict(Cn(g for x, y, g in t if x['instId'] != y['instId'])))
    print('  이름견줌별 이음', dict(Cn(cmp(x, y) for x, y, _ in t)), '틀림', dict(Cn(cmp(x, y) for x, y in bad)))
    L, info = link(A, B); order = {id(x): i for i, x in enumerate(o)}; L.sort(key=lambda p: order[id(p[0])])
    print('[못 이은 줄] 주소로 이음', len(L), dict(Cn(g for *_, g in L)), '이름', dict(Cn(cmp(x, y) for x, y, _ in L)), '주체', dict(Cn(F(x) for x, *_ in L)), info)
    used = {id(z) for p in L for z in p[:2]}
    A2, B2 = [x for x in A if id(x) not in used], [x for x in B if id(x) not in used]
    M = [(p[0], q[0], '다') for _, p, q in uniq(A2, B2, lambda x: (x['sggCd'], F(x), short(x))) if len(p) == len(q) == 1]
    used |= {id(z) for p in M for z in p[:2]}; onlyO, onlyN = ([x for x in r if id(x) not in used] for r in (A, B))
    print('  곁값(이름만)', len(M), '| 가·나 뒤 남은 줄', len(A2), len(B2), '| 다까지 뒤 남은 줄 옛', len(onlyO), '새', len(onlyN), '| 새 줄 빈 번호 남음', sum(not x['instId'] for x in onlyN))
    print('  이은 쌍의 새 번호: 빈 번호', sum(not y['instId'] for _, y, _ in L), '겹친 번호', sum(bool(y['instId']) and cn[y['instId']] > 1 for _, y, _ in L), '번호 같음', sum(x['instId'] == y['instId'] for x, y, _ in L))
    with open(os.path.join(P.BOARD, '주소잇기표_1521.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow('옛_instId 옛_이름 새_instId 새_이름 sggCd 설립주체 이음갈래 이름견줌'.split())
        for x, y, g in L + M: w.writerow([x['instId'], x['lbrryNm'].strip(), y['instId'], y['lbrryNm'].strip(), y['sggCd'], F(y), g, cmp(x, y)])
    if SAMPLE:
        for i, (x, y, g) in enumerate(random.Random(1521).sample(L, 30), 1):
            print(i, g, cmp(x, y), F(x)); [print('   ', z['lbrryNm'], '|', z['instAddr'], '|', z['hmpgAddr']) for z in (x, y)]
        print('-- 이름 다름 모두'); [print(x['lbrryNm'], '→', y['lbrryNm'], '|', y['instAddr']) for x, y, _ in L if cmp(x, y) == '다름']
        print('-- 답을 아는 줄에서 틀림'); [print(x['lbrryNm'], '→', y['lbrryNm'], '|', x['instAddr'], '→', y['instAddr']) for x, y in bad]
        print('-- 남은 옛'); [print(x['instId'], x['lbrryNm'], '|', x['instAddr']) for x in onlyO]
        print('-- 이름만'); [print(x['lbrryNm'], '|', x['instAddr'], '→', y['instAddr']) for x, y, _ in M]
        return
    val = lambda ps: [v for v in ((P.num(x[P.C]), P.num(y[P.C])) for x, y, *_ in ps) if None not in v]
    big = base + [p[:2] for p in L]
    P.show('번호로 이은 판', val(base)); P.show('주소로 더 이은 것만', val(L)); P.show('더 이은 판', val(big))
    for k in ('지자체', '교육청', '사립'): P.show(' ' + k, val(p for p in big if F(p[1]) == k))
    P.show(' 국공립', val(p for p in big if F(p[1]) != '사립'))
    P.show(' 이름 다름 뺀 판', val(base + [p[:2] for p in L if cmp(*p[:2]) != '다름'])); P.show(' 곁값까지', val(big + [p[:2] for p in M]))
    # 5절 흔적
    G = lambda x: (x['sggCd'], F(x)); new = {G(x) for x in onlyN}
    ok = [(x, y, P.num(x[P.C]), P.num(y[P.C])) for x, y in big if P.num(x[P.C]) and P.num(y[P.C])]
    ups = Cn(G(y) for x, y, a, b in ok if P.up((a, b), 20))
    def sign(x, y, a, b):
        kx, ky = key(x), key(y)
        return dict(새관=G(y) in new, 이름=plain(x) != plain(y), 주소='모름' if None in (kx, ky) else kx != ky, 크게는관=ups[G(y)] > P.up((a, b), 20))
    b26 = {id(x) for x, _ in base}
    for nm, S in (('20% 넘게 준 관(더 이은 판)', [r for r in ok if P.over(r[2:], 20)]), ('  앞 바퀴 26관', [r for r in ok if P.over(r[2:], 20) and id(r[0]) in b26]),
                  ('  주소로 더 이은 관', [r for r in ok if P.over(r[2:], 20) and id(r[0]) not in b26]), ('나머지 관', [r for r in ok if not P.over(r[2:], 20)]),
                  ('  나머지 중 번호로 이은 관', [r for r in ok if not P.over(r[2:], 20) and id(r[0]) in b26])):
        s = [sign(*r) for r in S]; m = len(s)
        print(nm, m, '|', ' '.join(f"{k} {sum(q[k] is True for q in s)}({P.pct(sum(q[k] is True for q in s), m)})" for k in ('새관', '이름', '주소', '크게는관')), '주소모름', sum(q['주소'] == '모름' for q in s),
              '| 하나라도', sum(any(v is True for v in q.values()) for q in s), P.pct(sum(any(v is True for v in q.values()) for q in s), m), '| 새관·이름만으로 하나라도', sum(q['새관'] or q['이름'] for q in s), P.pct(sum(q['새관'] or q['이름'] for q in s), m))


if __name__ == '__main__':
    main()
