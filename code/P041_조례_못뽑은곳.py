#!/usr/bin/env python3
"""C041-07 의 '방별 시각을 못 뽑은 136곳' 을 나눈다. 쓰는 법: python3 code/P041_조례_못뽑은곳.py <gov-lib-data 경로>
방 이름 없는 시각만 = 그 지자체 법규 본문(부칙 앞)의 어느 줄에든 시각 범위(P041_조례_이용시간.py RNG)가 있음.
별표 가능 = 시각 범위가 없는 곳 중, 법규 한 건 안에 '별표' 와 정규식 (이용|운영|개관)\\s*시간 이 함께 있는 것이 하나라도 있음(두 낱말이 다른 법규에 나뉘어 있으면 안 셈).
"""
import collections, csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = sys.argv[:2] + ['-']
import importlib  # noqa: E402
m = importlib.import_module('P041_조례_이용시간')
W = re.compile(r'(이용|운영|개관)\s*시간')
P = collections.defaultdict(lambda: [set(), set(), []])
for r in csv.DictReader(open(os.path.join(m.ORD, 'index.csv'), encoding='utf-8-sig')):
    p = os.path.join(m.ORD, 'text', r['경로'] + '.md')
    if r['기초'].startswith('_') or '도서관' not in r['자치법규명'] or m.EXCL.search(r['자치법규명']) or not os.path.exists(p):
        continue
    t = open(p, encoding='utf-8').read()
    R, Y = m.extract(t)
    d = P[(r['광역'], r['기초'])]
    d[0] |= R; d[1] |= Y; d[2].append(re.split(r'\n#+\s*부칙', t)[0])
rest = [d for d in P.values() if not d[0] and not d[1]]
some = [d for d in rest if any(m.RNG.search(l) for t in d[2] for l in t.split('\n'))]
none = [d for d in rest if d not in some]
print('못 뽑은 곳', len(rest), '· 방 이름 없는 시각만', len(some), '· 시각 없음', len(none), '· 그중 별표 가능',
      sum(any('별표' in t and W.search(t) for t in d[2]) for d in none))
