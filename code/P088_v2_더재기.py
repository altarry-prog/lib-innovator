#!/usr/bin/env python3
"""P088 v2 덧붙여 잰 것(시험 밖): B=2·3 을 그대로 다 세어 두 재는 법의 가장 좋은 값을 견주고, 책마루 다섯 밤과 나란히 둔다.
쓰는 법(저장소 맨 위에서): python3 code/P088_v2_더재기.py <gov-lib-data> <culture-standard> <경계 geojson>"""
import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P088_밤배정_v2 import 밤문제, 동읽기, 관읽기

G, C, GEO = sys.argv[1:4]
dongs, _ = 동읽기(f'{G}/data/sgis/emd_2025.csv', GEO, '부천시')
자료실 = dict(시간표='lab/board/P032/P032_관별_시간표.csv', 판='자료실(누리집)')
for 더 in ([], ['시정담벼락']):
    for 판, kw in (('표준판', {}), ('자료실판', 자료실)):
        p = 밤문제(dongs, 관읽기(f'{C}/data/lbrry/latest.csv.gz', '부천시', 더, **kw)[0])
        책 = [x for x in p.짝 if p.libs[x[1]].name == '책마루도서관']; h, e = p.W(책)
        print(f"\n{판} {'+작은도서관 ' if 더 else ''}| 책마루 {len(책)}밤: 하한 {h:,} 추정 {e:,.0f}")
        for B in (2, 3):
            모두 = [(p.W(x), x) for x in itertools.combinations(p.짝, B)]
            for 이름, g in (('하한', 0), ('추정', 1)):
                m = min(w[g] for w, _ in 모두); 답 = [(w, x) for w, x in 모두 if w[g] == m]; 딴 = sorted({round(w[1 - g]) for w, _ in 답})
                print(f"  B={B} ({len(모두):,}가지) {이름} 가장 작은 값 {m:,.0f}, {len(답)}가지, 다른 법 값 {딴[0]:,}~{딴[-1]:,} | 보기 {p.글(답[0][1])}")
