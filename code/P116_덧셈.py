#!/usr/bin/env python3
"""P116 문지기 결과를 본 뒤 더 셈한 것(판정에 안 씀): 흔들림, 종류 안 비율, 같은 글 묶음, 앞으로 맞히기 후보 수."""
import collections, contextlib, csv, io, pathlib, random, sys
G = {'__name__': 'gate'}
src = pathlib.Path(__file__).with_name('P116_문지기.py').read_text(encoding='utf-8')
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, G)
rows, train, test, rate, crowd, top, ROOT = (G[k] for k in ('rows', 'train', 'test', 'rate', 'crowd', 'top', 'ROOT'))
cr = {r['BILL_NO']: crowd(r) for r in test}
f = {'①': rate('법'), '②': lambda r: cr[r['BILL_NO']], '③': rate('종류')}
for k in ('일부개정', '전부개정', '폐지', '그밖'):
    p = [r for r in test if r['종류'] == k]
    print(k, len(p), sum(r['y'] for r in p))
for s in (.1, .2, .3):
    print('짚는 몫', s, {n: '%d/%d' % top(g, test, s) for n, g in f.items()})
laws = collections.defaultdict(list)
for r in test:
    laws[r['법']].append(r)
random.seed(116)
names = sorted(laws)
for n, g in f.items():
    v = []
    for _ in range(1000):
        p = [r for x in random.choices(names, k=len(names)) for r in laws[x]]
        h, k = top(g, p)
        v.append(100 * (h / k - sum(r['y'] for r in p) / len(p)))
    v.sort()
    print(n, '법 묶음으로 다시 뽑은 차이(%p) 2.5/50/97.5%:', *(round(v[i], 1) for i in (25, 500, 975)))
summ = {x['BILL_NO']: x['SUMMARY'] for x in csv.DictReader(open(ROOT + '/data/assembly/summaries.csv', encoding='utf-8-sig'))}
c = collections.Counter(summ[r['BILL_NO']] for r in test)
print('시험 몫에서 주요내용 글이 똑같은 묶음', sum(v > 1 for v in c.values()), '법안', sum(v for v in c.values() if v > 1))
pend = [r for r in rows if r['AGE'] == '22' and not r['PROC_RESULT']]
print('결과 빈 22대', len(pend), '그 가운데 2025-07-01 뒤 발의', sum(r['PROPOSE_DT'] > '2025-06-30' for r in pend))
m = collections.Counter(r['PROC_DT'][:7] for r in rows if r['AGE'] == '22' and r['PROC_RESULT'] in G['OK'])
print('22대 달마다 반영', sorted(m.items()))
