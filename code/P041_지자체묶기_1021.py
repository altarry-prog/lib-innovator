#!/usr/bin/env python3
"""C041-07 을 지자체 이름을 합쳐 다시 센다(P050 연구원 1021). 글자 규칙은 P041_조례_이용시간.py 그대로, 묶는 열쇠만 바꿈.
열쇠: 광역 '전라남도'·'광주광역시' → '전남광주통합특별시'(+기초). 인천광역시 중구·동구(없어진 구) 법규는 뺌.
쓰는 법: python3 code/P041_지자체묶기_1021.py [gov-lib-data 경로]"""
import collections, csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
G = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/pub/gov-lib-data'; sys.argv = [sys.argv[0], G, '-']
import P041_조례_이용시간 as m  # noqa: E402
W = re.compile(r'(이용|운영|개관)\s*시간'); GJ = '전남광주통합특별시'


def run(merge):
    P = collections.defaultdict(lambda: [set(), set(), [], set()]); n = 0
    for r in csv.DictReader(open(os.path.join(m.ORD, 'index.csv'), encoding='utf-8-sig')):
        k = (r['광역'], r['기초'])
        if k[1].startswith('_') or '도서관' not in r['자치법규명'] or m.EXCL.search(r['자치법규명']): continue
        if merge:
            if k in (('인천광역시', '중구'), ('인천광역시', '동구')): continue
            if k[0] in ('전라남도', '광주광역시'): k = (GJ, k[1])
        t = open(os.path.join(m.ORD, 'text', r['경로'] + '.md'), encoding='utf-8').read(); n += 1
        R, Y = m.extract(t); d = P[k]; d[0] |= R; d[1] |= Y; d[2].append(re.split(r'\n#+\s*부칙', t)[0])
        if R or Y: d[3].add(r['종류'])
    cls = {k: ('따로 적음' if d[0] and d[1] and not d[0] & d[1] else '같은 시각' if d[0] and d[1] else '자료실만' if d[0] else '열람실만' if d[1] else '못 뽑음') for k, d in P.items()}
    rest = [d for k, d in P.items() if cls[k] == '못 뽑음']
    some = [d for d in rest if any(m.RNG.search(l) for t in d[2] for l in t.split('\n'))]; none = [d for d in rest if not any(d is x for x in some)]
    sep = [k for k in P if cls[k] == '따로 적음']; e = {k: [x[1] for x in P[k][0]] for k in sep}
    N = len(P); hit = N - len(rest)
    print('묶음' if merge else '그대로', '법규', n, '지자체', N, dict(collections.Counter(cls.values())), f'하나라도 {hit} ({hit/N:.1%})', '방 이름 없는 시각만', len(some), '시각 없음', len(none),
          '별표 가능', sum(any('별표' in t and W.search(t) for t in d[2]) for d in none))
    print('  따로 적은 곳: 종류', dict(collections.Counter('+'.join(sorted(P[k][3])) for k in sep)), '끝 모두 18:00 이하', sum(max(v) <= 1080 for v in e.values()), '하나라도 20:00 이상', [(k[1], max(v) / 60) for k, v in e.items() if max(v) >= 1200])
    return P, cls


a, ca = run(False); b, cb = run(True)
z = lambda k: (GJ if k[0] in ('전라남도', '광주광역시') else k[0], k[1])
print('두 이름으로 갈린 곳', sorted(x for x, c in collections.Counter(z(k)[1] + '|' + z(k)[0] for k in ca).items() if c > 1))
print('따로 적은 곳 명단 차이', {z(k) for k in ca if ca[k] == '따로 적음'} ^ {k for k in cb if cb[k] == '따로 적음'})
print('인천 옛 구 분류', {k[1]: ca[k] for k in ca if k in (('인천광역시', '중구'), ('인천광역시', '동구'))})
F = lambda S: ' / '.join(f'{m.fmt(x)}-{m.fmt(y)}' for x, y in sorted(S))
with open(os.path.join(HERE, '..', 'lab', 'board', 'P041', 'P041_조례_시각_지자체_1021.csv'), 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo); w.writerow(['시도', '시군구', '자료실', '열람실', '분류'])
    for k in sorted(b): w.writerow([*k, F(b[k][0]), F(b[k][1]), cb[k]])
