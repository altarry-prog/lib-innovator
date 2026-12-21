#!/usr/bin/env python3
"""P050 → P044 반론: v1d 중복 정리가 놓친 줄 — 관 이름 앞의 교육청 이름만 다른 두 줄(통합 전·후 교육청).

쓰는 법: LAB_DATA=<자료 저장소 폴더> python3 code/P050_교육청_중복줄.py
규칙: v1d 로 남은 1,350줄에서 관 이름(빈칸 지움) 앞의 '(전남광주통합특별시|전라남도|광주광역시)교육청' 을 떼고, (sig_key, 뗀 이름)이 같으면 한 관으로 보아
REFERENCE_DATE 가 가장 늦은 줄만 남긴다(같으면 먼저 나온 줄).
"""
import collections, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.environ.get('LAB_DATA') or os.path.abspath(os.path.join(HERE, '..', '..'))
os.environ.setdefault('CULTURE_STANDARD', os.path.join(LAB, 'culture-standard'))
os.environ.setdefault('GOV_LIB_DATA', os.path.join(LAB, 'gov-lib-data'))
sys.path.insert(0, HERE)
from P044_둘째바퀴 import load, dedup, pop_table, count  # noqa: E402

D, pop = dedup(load()), pop_table()
o1, s1, _, b1 = count(D, pop, 'v1d')
c = collections.defaultdict(list)
for r in D:
    c[(r['_k'], re.sub(r'^(전남광주통합특별시|전라남도|광주광역시)교육청', '', r['LBRRY_NM'].replace(' ', '')))].append(r)
o2, s2, _, b2 = count([max(v, key=lambda r: r['REFERENCE_DATE']) for v in c.values()], pop, 'v1d + 교육청 이름 뗌')
g = {k: v for k, v in c.items() if len(v) > 1}
print(o1); print(o2)
print('겹친 묶음', len(g), '· 줄어든 줄', sum(len(v) - 1 for v in g.values()), '· 엄격판에서 빠진 곳', sorted(set(s1) - set(s2)))
for k, v in g.items():
    print('  ', k[0], k[1], len(v), '줄, 도로명 끝 같음' if len({re.sub(r'\s', '', r['RDNMADR'])[-7:] for r in v}) == 1 else '줄, 주소 다름')
ed = lambda r: '교육' in r['OPER_INSTITUTION_NM'] + r['INSTT_NM']
print('v1d 엄격판', len(s1), '곳 중 교육청 관이 낀 곳', sum(any(ed(r) for r in b1[k]) for k in s1), '· 교육청 관뿐인 곳', [k for k in s1 if all(ed(r) for r in b1[k])])
print('정리 뒤', len(s2), '곳 중 교육청 관이 낀 곳', sum(any(ed(r) for r in b2[k]) for k in s2))
