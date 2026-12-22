# -*- coding: utf-8 -*-
"""P028 1021 — ① 발의안 요약에 지자체·도서관이 '하는 쪽'으로 적힌 건수(정규식만) ② 세 법 밖 도서관 관련 개정안과 소관위원회 ③ 두 출판법안 낱말.
쓰는 법: python3 code/P028_하는쪽_1021.py [gov-lib-data 경로]   정의: lab/board/P028/2026-12-22-1021-정의.md
원천: gov-lib-data data/assembly/culture_bills.csv·summaries.csv (출처: 국회사무처 열린국회정보)
"""
import csv, re, sys
from collections import Counter
B = (sys.argv[1] if len(sys.argv) > 1 else '/home/claude/pub/gov-lib-data').rstrip('/') + '/data/assembly/'
CUT = '2026-12-20'
rd = lambda f: list(csv.DictReader(open(B + f, encoding='utf-8-sig')))
raw = rd('culture_bills.csv'); S = {r['BILL_NO']: r['SUMMARY'].strip() for r in rd('summaries.csv')}
bills = [r for r in raw if r['PROPOSE_DT'] <= CUT]
LAW = re.compile(r'^(도서관법|작은도서관 진흥법|독서문화진흥법) ')
N = r'(?:지방자치단체(?:의 장)?|시ㆍ도지사|시ㆍ도|시장ㆍ군수ㆍ구청장|대도시 시장|교육감|(?<!국립중앙)(?<!국립장애인)도서관)'
E = r' [^.]{0,200}?도록 ?(?:하|함|명시|통일|규정)'
NARROW = re.compile(N + r'(?:이|가|은|는|으로 하여금|로 하여금)' + E)
WIDE = re.compile(N + r'(?:별로|에서|에게)' + E)
START = re.compile(r'(?:^|\. )이에,? |주요\s?내용 가\. ')
def part(s):
    s = re.sub(r'\s+', ' ', s); m = START.search(s)
    return s[m.start():] if m else s
print('전체', len(raw), '→ 제안', CUT, '까지', len(bills), '· 요약 있음', sum(bool(S.get(r['BILL_NO'])) for r in bills), '· 번호 겹침', len(bills) - len({r['BILL_NO'] for r in bills}))
three = [r for r in bills if LAW.search(r['BILL_NAME'])]
have = sorted(r['BILL_NO'] for r in three if S.get(r['BILL_NO']))
print('세 법', len(three), '· 요약 있음', len(have))
print('읽는 곳을 못 찾아 전체를 읽은 것', [n for n in have if not START.search(re.sub(r'\s+', ' ', S[n]))])
na = [n for n in have if NARROW.search(part(S[n]))]
wi = [n for n in have if n in na or WIDE.search(part(S[n]))]
print('좁은판', len(na), na); print('넓은판에만', len(wi) - len(na), sorted(set(wi) - set(na)), '→ 넓은판', len(wi))
for n in have:
    for nm, p in (('좁', NARROW), ('넓', WIDE)):
        m = p.search(part(S[n]))
        if m: print('  ', n, nm, m.group(0)[:45], '…', m.group(0)[-25:])
law = lambda n: re.sub(r' (일부|전부)개정법률안.*$', '', n)
a = [r for r in bills if not LAW.search(r['BILL_NAME']) and '도서관' in r['BILL_NAME']]
b = [r for r in bills if not LAW.search(r['BILL_NAME']) and '도서관' not in r['BILL_NAME'] and '도서관' in S.get(r['BILL_NO'], '')]
print('(가)', len(a), Counter(law(r['BILL_NAME']) for r in a), Counter(r['COMMITTEE'] for r in a))
print('(나)', len(b), Counter(law(r['BILL_NAME']) for r in b), Counter(r['COMMITTEE'] for r in b), '빈칸', sorted(r['BILL_NO'] for r in b if not r['PROC_RESULT']))
print('소관위', Counter(r['COMMITTEE'] or '(빈칸)' for r in bills).most_common(5)); print('판정', Counter(r['판정'] for r in bills), '· 교육위 판정', Counter(r['판정'] for r in bills if r['COMMITTEE'] == '교육위원회'))
late = [r for r in raw if r['PROPOSE_DT'] > CUT]; print('기준 뒤 새 안', [(r['BILL_NO'], r['BILL_NAME'], r['PROPOSE_DT']) for r in late])
for n in ('2220139', '2224040'):
    r = next(x for x in bills if x['BILL_NO'] == n); print(n, r['PROPOSE_DT'], repr(r['PROC_RESULT']), repr(r['CMT_PRESENT_DT']), re.sub(r'\s+', ' ', S[n]))
