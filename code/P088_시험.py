#!/usr/bin/env python3
"""P088 시험 — lab/board/P088/2026-12-22-2221-정의와-시험.md 4절의 통과 조건 ①~⑤와 5절의 가름을 그대로 돌린다.
쓰는 법: python3 code/P088_시험.py <gov-lib-data> <culture-standard> <geojson>   (저장소 맨 위에서)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P088_밤배정 import *

결과 = {}
def 네모(x, w=1000): return [[[(x, 0), (x+w, 0), (x+w, w), (x, w), (x, 0)]]]
def 관(n, x, 여는='', y=500): return Lib(n, x, y, {d: ((540, 1320) if d in 여는 else None) for d in 평일})
def 장난감():
    ok = []
    def 본다(이름, p, k, 답, 값):
        r = p.풀기(k) if k else dict(이름=(), 최대=p.최대())
        o = (k == 0 or r['이름'] == 답) and r['최대'] == 값; ok.append(o)
        print(f"  {이름} k={k}: {'·'.join(r['이름'])} {r['최대']:.0f} (정답 {'·'.join(답)} {값}) {'맞음' if o else '틀림'}")
    p = 문제([Dong(n, w, 네모(x)) for n, w, x in (('1', 100, 0), ('2', 200, 5000), ('3', 300, 10000))], [관('첫', 500), 관('둘', 5500), 관('셋', 10500)])
    본다('가', p, 1, ('셋',), 300); 본다('가', p, 2, tuple(sorted(('둘', '셋'))), 100); 본다('가', p, 3, tuple(sorted(('첫', '둘', '셋'))), 0)
    d = [Dong('1', 100, 네모(0))]
    본다('나', 문제(d, [관('꼭1500', 2500), 관('1501', 2501)]), 1, ('꼭1500',), 0); 본다('나', 문제(d, [관('1501', 2501)]), 1, ('1501',), 100)
    p = 문제([Dong(n, w, 네모(x)) for n, w, x in (('가', 2, 0), ('나', 3, 2000), ('다', 3, 4000), ('라', 2, 6000))], [관('X', 3500), 관('Y', 1500), 관('Z', 5500)])
    본다('다', p, 1, ('X',), 4); 본다('다', p, 2, ('Y', 'Z'), 0)
    p = 문제([Dong('갑동', 100, 네모(0)), Dong('을동', 80, 네모(9000))], [관('갑', 500, '화수목금'), 관('을', 9500, '월화수목')])
    본다('라', p, 0, (), 100); 본다('라', p, 1, ('갑',), 80); 본다('라', p, 2, ('갑', '을'), 0)
    return all(ok)

G, C, GEO = sys.argv[1:4]
인구, 관표, 시간표 = f'{G}/data/sgis/emd_2025.csv', f'{C}/data/lbrry/latest.csv.gz', 'lab/board/P032/P032_관별_시간표.csv'
판들 = {'표준판': {}, '자료실판': dict(시간표=시간표, 판='자료실(누리집)')}
print('① 장난감'); 결과['①'] = 장난감()

dongs, _ = 동읽기(인구, GEO, '부천시')
P = {n: 문제(dongs, 관읽기(관표, '부천시', **kw)[0]) for n, kw in 판들.items()}
km = sum(넓이(d.polys) for d in dongs) / 1e6
앎 = {'표준판': (178230, 0, 0, 0, 115538), '자료실판': (178230, 84022, 84022, 84022, 372567)}
print(f'② 지금 값: 넓이 {km:.3f}㎢'); 결과['②'] = abs(km - 53.556) <= 0.01
for n, p in P.items():
    v = tuple(round(x) for x in p.값().values()); 결과['②'] &= v == 앎[n]; print(f'  {n} {v} / 확인된 값 {앎[n]}')

print('③ 바닥선'); R = {}; 결과['③'] = True
for n, p in P.items():
    for k in (1, 2, 3):
        r = R[n, k] = p.풀기(k); o = r['최대'] <= r['무작위'] and r['최대'] <= r['큰관값']; 결과['③'] &= o
        print(f"  {n} k={k} {짧게(r['이름'])} {r['최대']:,.0f} / 무작위 {r['무작위']:,.0f} / 큰 관부터 {r['큰관값']:,.0f} {'낫거나 같음' if o else '짐'}")

print('④ 안양'); ad, 빠짐 = 동읽기(인구, GEO, '안양시'); al, 못 = 관읽기(관표, '안양시'); q = 문제(ad, al); v = q.값()
결과['④'] = round(v['월']) == 160912 == round(max(v.values()))
print(f'  {len(ad)}동(못 이음 {len(빠짐)}) {len(al)}관(못 푼 것 {len(못)}) 요일별 {[round(x) for x in v.values()]} / C049-01 월 160,912')

print('⑤ 고를 때 안 쓴 잣대'); 셈 = dict(이김=0, 비김=0, 짐=0); 나쁨 = []
잣대들 = [('하한1.0km', dict(거리=1000)), ('하한2.0km', dict(거리=2000)), ('19시', dict(시각=1140)), ('21시', dict(시각=1260)), ('추정', dict(잣대='추정'))]
for n, p in P.items():
    for 이름, kw in 잣대들:
        t = 문제(dongs, p.libs, **kw)
        print(f'  {n} {이름} 지금 ' + ' '.join(f'{d}{x:,.0f}' for d, x in t.값().items()))
        for k in (1, 2, 3):
            r = R[n, k]; x = t.최대(r['고른']); b = t.최대(r['큰관번호'])
            cs = list(itertools.combinations(p.후보, k)); m = sum(t.최대(c) for c in cs) / len(cs)   # 후보는 고를 때와 같은 관
            셈['이김' if x < b - .5 else '짐' if x > b + .5 else '비김'] += 1
            if x > m + 1e-6: 나쁨.append(f'{n}·{이름}·k={k}')
            print(f"    k={k} 고른 관 {x:,.0f} / 무작위 {m:,.0f} / 큰 관부터 {b:,.0f}{'  ← 무작위보다 나쁨' if x > m + 1e-6 else ''}")
결과['⑤'] = not 나쁨 and 셈['짐'] <= 15
print(f'  무작위보다 나쁜 칸 {len(나쁨)}: {나쁨} / 큰 관부터와 {셈}')

print('가름(5절)')
for k in (1, 2, 3):
    겹 = set(R['표준판', k]['동점']) & set(R['자료실판', k]['동점'])
    print(f"  1. 두 판에 맞는 답 k={k}: {len(겹)}가지 {[짧게(t) for t in sorted(겹)][:6]}")
def 다시(제목, n, **kw):
    p = 문제(dongs, 관읽기(관표, '부천시', **{**판들[n], **kw})[0]); print(f"  {제목} {n} 지금 {[round(x) for x in p.값().values()]}")
    for k in (1, 2, 3):
        r = p.풀기(k); print(f"    k={k} {짧게(r['이름'])} {r['최대']:,.0f} 동점 {len(r['동점'])} → {'그대로' if r['이름'] == R[n, k]['이름'] else '바뀐다'}"
              f" (원래 고른 관의 값 {p.최대([i for i, L in enumerate(p.libs) if L.name in R[n, k]['이름']]):,.0f})")
for n in 판들: 다시('4. 시정담벼락 넣음', n, 늘여는관=['시정담벼락'])
다시('5. 역곡 21시', '자료실판', 평일시각={'역곡도서관': (540, 1260)})
print('\n결과:', ' '.join(f"{k} {'통과' if v else '실패'}" for k, v in 결과.items()))
sys.exit(0 if all(결과.values()) else 1)
