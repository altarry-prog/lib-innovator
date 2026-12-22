#!/usr/bin/env python3
"""P050 — 글의 휴관 요일과 표준데이터의 휴관 요일(월~금) 맞대기. 규칙: lab/board/P050/정의_C050-02_1221.md
쓰는 법: python3 code/P050_요일맞대기_1221.py   (자료 폴더는 LAB_DATA, 기본 /home/claude)
관 이름 × 판정 표는 만들지 않는다. '안 듦'·'평일 없음'·'더 있음'만 이름을 찍는다."""
import collections, csv, gzip, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P050_글자그대로_1121 import J, G, KEYS, LAB, key, yo
from P041_중복정리_D import dedup_D
from P044_휴관일풀기 import parse

GRP = re.compile(r'(?<![매\d])([월화수목금토일](?:\s*[ㆍ·,]\s*[월화수목금토일])*)\s*요일')
WK = set('월화수목금')
rows = dedup_D(list(csv.DictReader(gzip.open(LAB + '/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig'))))
pub = [r for r in rows if r['LBRRY_SE'] == '공공도서관']
print('규칙 D 뒤', f'{len(pub):,}')
LN = {}
for k in KEYS:
    LN[k] = [({c for g in GRP.findall(s) for c in g} & WK, re.sub(r'\s', '', s)) for s in yo(J[k]) + yo(G.get(k, []))]
res, sg, bc, odd, n, many, none = collections.Counter(), set(), collections.Counter(), [], 0, 0, 0
for r in pub:
    k = key(r['CTPRVN_NM'], r['SIGNGU_NM'].strip())
    if '교육' in r['OPER_INSTITUTION_NM'] + r['INSTT_NM'] or k not in LN: continue
    n += 1
    t = re.sub(r'\s', '', r['LBRRY_NM'])
    if t.startswith(k[1]): t = t[len(k[1]):]
    t = re.sub('^(시립|군립|구립)', '', t)
    if t in ('', '도서관'): continue
    D = set().union(*[d for d, s in LN[k] if len(d) == 1 and t in s])
    if len(D) != 1:
        many += len(D) > 1; none += not D; continue
    p = parse(r['CLOSE_DAY']); S = (set(p['매주']) | set(p['일부주'])) & WK
    v = '모름' if p['모름'] else '평일 없음' if not S else '같음' if S == D else '더 있음' if D < S else '안 듦'
    res[v] += 1; sg.add(k)
    if k == ('경기도', '부천시'): bc[v] += 1
    if v != '같음': odd.append((v, k[1], r['LBRRY_NM'], ''.join(D), r['CLOSE_DAY']))
N = sum(res.values())
print('지자체에 이어진 관(교육 뺌)', n, '| 글에 이름 없음', none, '| 요일 둘 이상', many)
print('센 관', N, '시군구', len(sg), dict(res), f"같음 {res['같음']/N:.1%}", '| 부천', dict(bc))
for o in sorted(odd): print('  ', o)
