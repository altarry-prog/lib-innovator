#!/usr/bin/env python3
"""결과물 3호 본문의 수를 하나씩, 같은 줄이 부른 `확인` 주장의 문장에서 찾는다(글자 맞대기, 새 계산 없음).
쓰는 법: python3 code/P046_인용훑기_2121_연구원_3호.py [--표]   --표 = 인용주장.md 에 넣을 표를 찍는다.
주장 문장은 원천 이름·정의까지 통째로 보므로, 우연히 같은 글자가 맞을 수 있다. 뜻은 눈으로 따로 본다.
1721 판에 P078·P079(7·8절)만 더했다."""
import collections, os, re, sys, yaml
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = {c['id']: c for f in ('P046', 'P064', 'P078', 'P079') for c in yaml.safe_load(open(f'{R}/lab/claims/{f}.yaml', encoding='utf-8'))}
body = open(f'{R}/lab/results/P046/2026-12-22-사서-배치기준.md', encoding='utf-8').read()
body = body.split('# 도서관마다', 1)[1].split('## 출처')[0]
NUM = r'\d[\d,]*(?:\.\d+)?'
norm = lambda s: float(s.replace(',', ''))
nums = lambda t: {norm(x) for x in re.findall(NUM, t)}
쓴곳, 수, 못, 절, 머리 = collections.defaultdict(list), collections.defaultdict(list), [], '한 줄 답', ''
n = 0
for l in body.splitlines():
    if l.startswith('## '): 절 = l[3:]
    ids = re.findall(r'C\d{3}-\d{2}', l)
    if l.startswith('|') and '차이(C' in l: 머리 = ids[0]
    if not l.startswith('|'): 머리 = ''
    if l.startswith('|') and not ids and 머리: ids = [머리]
    for i in ids:
        if 절 not in 쓴곳[i]: 쓴곳[i].append(절)
    t = re.sub(r'C\d{3}-\d{2}|별표 5|^## \d+\.|\d절', '', l)
    for x in re.findall(NUM, t):
        n += 1
        hit = [i for i in dict.fromkeys(ids) if norm(x) in nums(C[i]['주장'])]
        if hit:
            for i in hit:
                if x not in 수[i]: 수[i].append(x)
        else: 못.append((x, l[:70]))
bad = [i for i in 쓴곳 if C.get(i, {}).get('상태') != '확인']
if '--표' in sys.argv:
    print('| 주장 | 상태 | 쓴 곳 | 이 주장 문장에서 찾은 수 |\n|---|---|---|---|')
    for i in sorted(쓴곳): print(f"| {i} | {C[i]['상태']} | {' / '.join(쓴곳[i])} | {' · '.join(수[i]) or '(수 없음)'} |")
else:
    print(f'주장 {len(쓴곳)}개, 확인 아닌 것 {bad} · 수 {n}개, 못 찾은 수 {len(못)}개')
    for x in 못: print('  못 찾음', x)
