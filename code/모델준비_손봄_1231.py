#!/usr/bin/env python3
"""12-31 04:17 바퀴 손봄(팀장 코드): 과제-005 를 동해 새 판(2026-12-24 시행)으로, 조례읽기-0004·과태료2-0020 의 가정 고침.
쓰기: python3 code/모델준비_손봄_1231.py <gov-lib-data 경로>   → 모델준비/대기/ 에 손본 것을 둔다(검증 전)."""
import json, os, re, sys
뿌리 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '모델준비')
자료 = sys.argv[1]
원문 = open(os.path.join(자료, 'data/ordinance/text/강원특별자치도/동해시/조례/동해시립도서관 관리 ㆍ 운영 조례.md'), encoding='utf-8').read()
assert "자치법규일련번호: '2202247'" in 원문 and "시행일자: '2026-12-24'" in 원문

def 조(n):
    m = re.search(r'^##### (제%d조 \([^\n]*\))\n\n(.*?)(?=\n#{2,5} )' % n, 원문, re.S | re.M)
    줄 = [m.group(1)] + [l for l in m.group(2).strip().split('\n')]
    return '\n'.join('> ' + l for l in 줄)

# 1) 과제-005
p = os.path.join(뿌리, '대기/과제/과제-005-옛판.md')
t = open(p, encoding='utf-8').read()
머리, 나머지 = t.split('## 줄 자료\n', 1)
옛자료, 채점 = 나머지.split('## 채점 기준\n', 1)
새자료 = ('### 자료 1. 「동해시립도서관 관리 · 운영 조례」\n'
       '- 출처: 동해시립도서관 관리 · 운영 조례(시행 2026-12-24, https://www.law.go.kr/ordinInfoP.do?ordinSeq=2202247) 제16조, 제17조, 제19조, 제21조\n\n'
       + '\n>\n'.join(조(n) for n in (16, 17, 19, 21)) + '\n\n')
assert 머리.count('문화관광국장, 평생학습과장') == 1 and 채점.count('문화관광국장·평생학습과장') == 1
머리 = 머리.replace('문화관광국장, 평생학습과장', '글로벌문화관광국장, 평생학습도서관과장')
채점 = 채점.replace('문화관광국장·평생학습과장', '글로벌문화관광국장·평생학습도서관과장')
머리 = re.sub(r'검증: [^/]*/', '검증: 미검증(1231-0417 팀장 코드가 2026-12-24 시행 판으로 줄 자료·직명 세 곳을 고침. 앞 검증 1224-0621-V3 은 옛 판) /', 머리, count=1)
새 = 머리 + '## 줄 자료\n' + 새자료 + '## 채점 기준\n' + 채점
assert '평생학습과장' not in 새.replace('평생학습도서관과장', '') and 새.count('글로벌문화관광국장') == 3
open(os.path.join(뿌리, '대기/과제/과제-005.md'), 'w', encoding='utf-8').write(새)
os.remove(p)

# 2) 조례읽기-0004: 위원장(부시장) + 당연직 2 + 위촉직 7 = 10명
p = os.path.join(뿌리, '대기/시험-고칠것-옛판-0417.jsonl')
x = json.loads(open(p, encoding='utf-8').readline())
assert x['번호'] == '조례읽기-0004'
x['물음'] = '동해시도서관 운영위원회가 위원장인 부시장, 당연직 위원 2명, 위촉직 위원 7명으로 모두 10명이 꾸려졌다. 위촉직 가운데 한쪽 성별은 많아야 몇 명까지 둘 수 있나?'
한도 = 7 * 6 // 10            # 7명의 10분의 6 = 4.2 → 4명
assert x['보기'][x['정답'] - 1] == '%d명' % 한도
x['검증'] = '미검증(1231-0417 팀장 코드가 위촉직 수를 7명으로 고침)'
x['손봄2'] = '1231-0417: 물음의 가정을 위원장(부시장)·당연직 2·위촉직 7(합 10명)로 고침'
open(os.path.join(뿌리, '대기/시험-손봄-1231.jsonl'), 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False) + '\n')
os.remove(p)

# 3) 과태료2-0020: 앞 처분일을 시행령 시행일(2022-12-08) 뒤로
p = os.path.join(뿌리, '대기/시험-고칠것-0417.jsonl')
y = json.loads(open(p, encoding='utf-8').readline())
assert y['번호'] == '계산-과태료2-0020' and y['물음'].count('2022년 12월 5일') == 1 and y['풀이'].count('2022년 12월 5일') == 1
import datetime
앞, 적발 = datetime.date(2023, 3, 15), datetime.date(2027, 5, 20)
assert 앞 > datetime.date(2022, 12, 8) and 적발 > 앞.replace(year=앞.year + 3)   # 3년이 지남 → 세지 않음 → 1차
for k in ('물음', '풀이'):
    y[k] = y[k].replace('2022년 12월 5일', '2023년 3월 15일')
y['검증'] = '미검증(1231-0417 팀장 코드가 앞 처분일을 2023-03-15 로 고침)'
open(os.path.join(뿌리, '대기/시험-손봄-1231.jsonl'), 'a', encoding='utf-8').write(json.dumps(y, ensure_ascii=False) + '\n')
os.remove(p)
print('손봄: 과제 1 · 시험 2')
