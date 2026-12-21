#!/usr/bin/env python3
"""P049 둘째 잣대 — 평일 20시 빈틈의 25칸(요일×몇째 주) 평균. 정의: lab/board/P049/나쁜밤_정의.md
쓰는 법: python3 code/P049_나쁜밤평균.py <gov-lib-data> <admdongkor geojson> <CSV 폴더>  (culture-standard 위치는 CULTURE_STANDARD 환경변수)
code/P049_전국밤빈틈.py 를 규칙 D 로 바꿔 끼워 돌리고 그 함수(link·gap·worst)를 그대로 쓴다. 좌표는 찍지 않는다."""
import collections, contextlib, csv, datetime, io, os, runpy, sys, tempfile, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import P044_둘째바퀴 as p44
from P041_중복정리_D import dedup_D
G, ADM, OUT = sys.argv[1:4]
p44.dedup = lambda rows: dedup_D(rows)
sys.argv = ['x', G, ADM, tempfile.mkdtemp()]
with contextlib.redirect_stdout(io.StringIO()): N = runpy.run_path(f'{HERE}/P049_전국밤빈틈.py', run_name='m')
cal = collections.Counter(); d = datetime.date(2026, 1, 1)
while d.year == 2026:
    if d.weekday() < 5: cal[('월화수목금'[d.weekday()], (d.day - 1) // 7 + 1)] += 1
    d += datetime.timedelta(1)
assert sum(cal.values()) == 261 and len(cal) == 25
out = []
for city in N['C14']:
    nm, pop, polys, _, _ = N['link'](city); own = [L for L in N['LIB'] if L['k'][1] == city]; t = pop.sum()
    slots, v, i = N['worst'](polys, pop, own, True); g = [x[0] for x in v]
    if city == '부천시':
        assert all(len({x for s, x in zip(slots, g) if s[0] == w}) == 1 for w in '월화수목금') and abs(sum(g) / 25 - 58753.6) < 1e-6; print('부천 0 시험·손셈 맞음', sum(g) / 25)
    out.append(dict(시=city, 인구=int(t), 평균=sum(g) / 25 / t, 달력평균=sum(x * cal[s] for s, x in zip(slots, g)) / 261 / t, 가장나쁜칸=max(g) / t, 가장좋은칸=min(g) / t, 넘는칸10=sum(x / t > .1 for x in g), 빈틈0칸=sum(x == 0 for x in g),
                    주모름_관=sum(any(w is None for w in L['c']['주'].values()) or any(q not in L['c']['주'] for q in L['c']['일부주']) for L in own if L['at20'])))
for a in ('평균', '달력평균', '가장나쁜칸'):
    for r in out: r[a + '_순위'] = 1 + sum(x[a] < r[a] for x in out)
out.sort(key=lambda r: r['평균'])
for r in out:
    for a in ('평균', '달력평균', '가장나쁜칸', '가장좋은칸'): r[a] = f'{100 * r[a]:.2f}'
    print(r)
with open(f'{OUT}/P049_평일밤_평균빈틈.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
