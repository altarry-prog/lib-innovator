"""P069아(2026-12-22 20:21) — 장서 크기 띠별 7% 넘는 순감(C069-42). 총람(공공누리 1유형)만 쓴다.
정의: lab/board/P069/정의_2021_연구원_P069아.md 4절. 쓰는 법: python3 code/P069_크기띠순감_2021_연구원_P069아.py [자료 저장소들이 있는 폴더]
"""
import importlib, os, random, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
B = importlib.import_module('P069_장서순감_1421')
C = B.C; o, n = B.rows(B.OLD), B.rows(B.NEW)
co, cn = (Counter(x['instId'] for x in r) for r in (o, n)); O = {x['instId']: x for x in o}; N = {x['instId']: x for x in n}
ids = [i for i in co if i and co[i] == cn[i] == 1]
R = [(int(O[i][C]), int(N[i][C]), N[i]['lbrryFndnMnbdNm']) for i in ids if B.num(O[i][C]) and B.num(N[i][C])]
assert (len(ids), len(R), sum(B.over(p, 7) for p in R)) == (1140, 1139, 74)
print('앞 값(1,140 · 1,139 · 74) 맞음')
band = lambda v: 0 if v < 5e4 else 1 if v < 1e5 else 2 if v < 2e5 else 3
for nm, key in (('옛 값', lambda p: p[0]), ('두 해 평균', lambda p: (p[0] + p[1]) / 2), ('새 값', lambda p: p[1])):
    for w in ('모두', '지자체', '교육청'):
        G = [p for p in R if w in ('모두', p[2])]; b = [band(key(p)) for p in G]; y = [B.over(p, 7) for p in G]
        s = lambda b: sum(i * v for i, v in zip(b, y))
        rnd = random.Random(69); t0 = s(b); c = b[:]; hit = 0
        for _ in range(10000): rnd.shuffle(c); hit += s(c) >= t0
        out = []
        for i in range(4):
            g = [p for p, j in zip(G, b) if j == i]; k = sum(B.over(p, 7) for p in g); k2 = sum(B.over(p, 20) for p in g)
            out.append(f'{k}/{len(g)}={B.pct(k, len(g))}[{k - k2}·{k2}]')
        print(nm, w, ' | '.join(out), 'p', round((hit + 1) / 10001, 4))
