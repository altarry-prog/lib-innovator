#!/usr/bin/env python3
"""P071 첫 바퀴(가). 정의: lab/board/P071/정의_1521_가.md. 책 제목은 출력하지 않는다."""
import csv, gzip, sys, re, unicodedata, calendar
from collections import Counter, defaultdict
from datetime import date, timedelta
from statistics import median
B = (sys.argv[1] if len(sys.argv) > 1 else '/home/claude/culture-files') + '/data/'
def 읽(i): return list(csv.DictReader(gzip.open(f'{B}{i}/latest.csv.gz', 'rt', encoding='utf-8-sig')))
갈래글자 = [('가 이용자가 거둠', ['이용자', '본인요청']), ('나 구입예정', ['구입예정']), ('다 이미 소장', ['소장 도서']),
  ('라 이미 신청', ['이미 신청']), ('마 발행 5년', ['5년 경과']), ('바 세트·전집', ['세트', '전집']), ('사 못 구함', ['절판', '품절']),
  ('아 책의 종류·꼴', '수서부적합 수험서 전공서 문제집 워크북 필사 컬러링 악보 스프링 낱장 연속간행물'.split()),
  ('자 값', ['5만원']), ('차 출판사 이벤트', ['이벤트'])]
def 갈래들(s):
    s = s.strip()
    if not s: return ['빈칸']
    f = sorted((min(s.find(w) for w in ws if w in s), g) for g, ws in 갈래글자 if any(w in s for w in ws))
    return [g for _, g in f] or ['카 그 밖']
def 몫(a, b): return f'{a}/{b}={100*a/b:.1f}%' if b else f'{a}/0'
R = 읽('15092201')
for r in R:
    r['d'] = date.fromisoformat(r['신청일']); r['g'] = 갈래들(r['취소사유']); r['소'] = r['비치상태'] == '소장중'
    r['k'] = ''.join(c for c in unicodedata.normalize('NFKC', r['표제'] + '|' + r['발행자']).lower() if c.isalnum())
print('줄', len(R), '신청일', min(r['d'] for r in R), max(r['d'] for r in R), Counter(r['비치상태'] for r in R))
print('연번 겹침', len(R) - len({r['연번'] for r in R}), '사유 글 꼴', len({r['취소사유'].strip() for r in R} - {''}))
print('\n[4] 소장중 사유 참', Counter(r['취소사유'] for r in R if r['소'] and r['취소사유'].strip()))
C = [r for r in R if not r['소']]
print('\n[3] 글 꼴'); [print('  ', n, repr(k)) for k, n in Counter(r['취소사유'] for r in C).most_common()]
print('갈래'); G = Counter(r['g'][0] for r in C)
for k, n in sorted(G.items()): print('  ', k, 몫(n, len(C)), '전체', 몫(n, len(R)))
print('둘 이상', Counter(tuple(r['g']) for r in C if len(r['g']) > 1))
묶 = lambda g: '이용자' if g[0] == '가' else '있거나 올' if g[0] in '나다라' else '제외 기준' if g[0] in '마바아자차' else '나머지'
print('큰 묶음', {k: 몫(n, len(C)) for k, n in Counter(묶(r['g'][0]) for r in C).items()})
def 값(rs):
    s = sum(r['소'] for r in rs); u = sum(not r['소'] and 묶(r['g'][0]) == '이용자' for r in rs)
    o = sum(not r['소'] and 묶(r['g'][0]) == '있거나 올' for r in rs)
    return f"본 {몫(s, len(rs))} | ㄱ {몫(s, len(rs)-u)} | ㄴ {몫(s+o, len(rs))}"
print('\n소장 몫', 값(R))
print('\n[5] 달별'); M = defaultdict(list); [M[r['d'].month].append(r) for r in R]
하루 = {}
for m in range(1, 13):
    하루[m] = len(M[m]) / calendar.monthrange(2025, m)[1]
    print('  ', m, len(M[m]), 값(M[m]) if M[m] else '', '첫·끝날', min((r['d'].day for r in M[m]), default=''), max((r['d'].day for r in M[m]), default=''),
          dict(Counter(묶(r['g'][0]) for r in M[m] if not r['소'])), '구입예정', sum((not r['소']) and r['g'][0][0]=='나' for r in M[m]))
print('12월 비', round(하루[12] / median(하루[m] for m in range(2, 12)), 3))
있 = {r['d'] for r in R}; 날 = [date(2025, 1, 1) + timedelta(i) for i in range(365)]
a = {}
for w in range(7):
    D = [d for d in 날 if d.weekday() == w and d.month not in (1, 12)]; a[w] = (sum(d in 있 for d in D) + .5) / (len(D) + 1)
i = 0
while i < 365:
    if 날[i] in 있: i += 1; continue
    j = i; p = 365.
    while j < 365 and 날[j] not in 있: p *= 1 - a[날[j].weekday()]; j += 1
    if j - i >= 7: print('  0건', 날[i], 날[j-1], j - i, '일 우연', f'{p:.2g}', '빈 기간' if j - i >= 14 and p < .01 else '')
    i = j
print('신청 있는 날', len(있))
print('\n[6] 발행년 차이'); Y = defaultdict(list)
for r in R: y = r['발행년'].strip(); Y['빈칸' if not y else min(2025 - int(y), 6)].append(r)
for k in sorted(Y, key=str): print('  ', k, len(Y[k]), 몫(len(Y[k]), len(R)), 값(Y[k]), '5년 글자', sum('5년 경과' in r['취소사유'] and not r['소'] for r in Y[k]), dict(Counter(r['g'][0] for r in Y[k] if not r['소'])))
print('\n[7] 같은 책'); K = defaultdict(list); [K[r['k']].append(r) for r in R]
print('  서로 다른 책', len(K), '두 줄 이상', sum(len(v) > 1 for v in K.values()))
for g in ('나 구입예정', '다 이미 소장', '라 이미 신청', '마 발행 5년'):
    X = [r for r in C if r['g'][0] == g]; o = lambda r: [q for q in K[r['k']] if q is not r]
    print('  ', g, len(X), '다른 줄 있음', sum(bool(o(r)) for r in X), '그 가운데 소장중', sum(any(q['소'] for q in o(r)) for r in X),
          '신청일 같거나 앞선 소장중', sum(any(q['소'] and q['d'] <= r['d'] for q in o(r)) for r in X), '발행 차이', dict(Counter(r['발행년'] for r in X)) if g[0] == '나' else '')
print('  소장중 신청이 있는 책의 비율', 몫(sum(any(r['소'] for r in v) for v in K.values()), len(K)))
print('\n[보조]')
for i, y in (('15050253', '출판년도'), ('15135416', None), ('3068859', '출판년'), ('15042822', '발행년도')):
    q = 읽(i); print('  ', i, len(q), Counter(x[y].strip()[:4] for x in q).most_common(6) if y else '')
print('\n[뒤] 값을 본 뒤 더한 것 (정의 9절)')
빈 = [r for r in R if not r['발행년'].strip()]
print('  발행년 빈칸', len(빈), '발행자도 빈칸', sum(not r['발행자'].strip() for r in 빈), '| 전체 발행자 빈칸', sum(not r['발행자'].strip() for r in R),
      '| 이용자가 거둠 중 발행년 빈칸', sum(not r['발행년'].strip() for r in C if r['g'][0][0] == '가'), '달', dict(sorted(Counter(r['d'].month for r in 빈).items())))
for lo, hi in ((1, 7), (8, 14), (15, 21), (22, 31)):
    q = [r for r in M[12] if lo <= r['d'].day <= hi]; print('  12월', lo, hi, 값(q), dict(Counter(r['g'][0] for r in q if not r['소'])))
print('  마지막 소장중 신청일', max(r['d'] for r in R if r['소']))
N = [r for r in C if r['g'][0][0] == '나']; o = lambda r: [q for q in K[r['k']] if q is not r]
print('  구입예정: 다른 줄 없음', sum(not o(r) for r in N), '| 소장중 있음', sum(any(q['소'] for q in o(r)) for r in N), '(엄격히 앞선 날', sum(any(q['소'] and q['d'] < r['d'] for q in o(r)) for r in N),
      ') | 다른 줄은 있으나 소장중 없음', sum(bool(o(r)) and not any(q['소'] for q in o(r)) for r in N), '| 구입예정 책 수', len({r['k'] for r in N}))
print('  차이 5 이상(발행년 있는 것)', 몫(sum(r['소'] for r in Y[5] + Y[6]), len(Y[5] + Y[6])), '| 0~4', 몫(sum(r['소'] for k in range(5) for r in Y[k]), sum(len(Y[k]) for k in range(5))))
q = [r for k in range(5) for r in Y[k]]; print('  0~4 ㄴ', 값(q)); print('  5~ ', 값(Y[5] + Y[6]))
같 = [r for r in R if r['발행년'].strip()]; print('  발행년 있는 줄만', 값(같))
for m in range(1, 13): print('   달', m, '발행년 있는 줄만', 값([r for r in M[m] if r['발행년'].strip()]))
g = sorted(있); print('  1-14 뒤 가장 긴 0건', max((b - x).days - 1 for x, b in zip(g, g[1:])), '일 | 연번', min(int(r['연번']) for r in R), max(int(r['연번']) for r in R),
      '| 12월 하루 평균', round(하루[12], 2), '2~11월 가운데', round(median(하루[m] for m in range(2, 12)), 2))
