# -*- coding: utf-8 -*-
"""P028(2026-12-22 01시) — gpt 안건 '책 구매': 출판문화산업 진흥법 개정안 두 건 찾기 + 세 법 밖 도서관 관련 개정안 세기.

쓰는 법: python3 code/P028_책구매_0121.py <gov-lib-data 경로>
원천: gov-lib-data data/assembly/culture_bills.csv · summaries.csv (열린국회정보 오픈API, 수집·기준 2026-12-20, 출처 표시).
연결: 두 CSV 를 BILL_NO 로 잇는다.
세 법 = 법률안 이름이 '도서관법 '·'작은도서관 진흥법 '·'독서문화진흥법 ' 으로 시작(C028-01 과 같음).
  (가) 이름에 '도서관' 이 들지만 세 법이 아닌 것
  (나) 이름에는 '도서관' 이 없고 SUMMARY 에 '도서관' 이 든 것(요약이 없는 안은 못 봄 → 아래 수는 적게 잡힌 값)
"""
import csv, re, sys
from collections import Counter

B = sys.argv[1].rstrip('/') + '/data/assembly/'
bills = list(csv.DictReader(open(B + 'culture_bills.csv', encoding='utf-8-sig')))
summ = {r['BILL_NO']: r['SUMMARY'] for r in csv.DictReader(open(B + 'summaries.csv', encoding='utf-8-sig'))}
PICK = re.compile(r'^(도서관법|작은도서관 진흥법|독서문화진흥법) ')
law = lambda n: re.sub(r' (일부|전부)개정법률안.*$', '', n)

for no in ('2220139', '2224040'):
    r = next(b for b in bills if b['BILL_NO'] == no)
    s = summ.get(no, '')
    print(no, r['BILL_NAME'], '제안', r['PROPOSE_DT'], '처리결과', repr(r['PROC_RESULT']), '위원회상정', r['CMT_PRESENT_DT'] or '-',
          '| 전자출판물 제외', '전자출판물은 제외' in s, '| 우선구매', '우선구매' in s, '| 분리하여 발주', '분리하여 발주' in s,
          '| 보고', '보고하도록' in s)
a = [b for b in bills if not PICK.search(b['BILL_NAME']) and '도서관' in b['BILL_NAME']]
n = [b for b in bills if not PICK.search(b['BILL_NAME']) and '도서관' not in b['BILL_NAME'] and '도서관' in summ.get(b['BILL_NO'], '')]
print('전체', len(bills), '요약 있음', sum(bool(summ.get(b['BILL_NO'], '').strip()) for b in bills))
print('(가) 이름에 도서관, 세 법 밖', len(a), dict(Counter(law(b['BILL_NAME']) for b in a)))
print('(나) 요약에만 도서관', len(n), '대별', dict(Counter(b['AGE'] for b in n)), '처리결과 빈칸', sum(not b['PROC_RESULT'] for b in n))
for b in sorted(n, key=lambda b: b['BILL_NO']):
    print('  ', b['BILL_NO'], b['AGE'], b['PROPOSE_DT'], law(b['BILL_NAME']), b['PROC_RESULT'] or '빈칸')
