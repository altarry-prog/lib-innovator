#!/usr/bin/env python3
"""P098 — 따라 할 네 명의 방을 저장소 밖에 만든다.
쓰는 법: python3 방만들기.py <빈 폴더>   → <빈 폴더>/갑 을 병 정 (방마다 과제.md, 사용-설명서.md, 작업폴더/)
열쇠는 옮기지 않는다. 꾸러미가 만든 때와 한 글자라도 다르면 멈춘다."""
import csv, hashlib, os, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); P = H + '/꾸러미'
if len(sys.argv) != 2: sys.exit(__doc__)
T = os.path.abspath(sys.argv[1]); 뿌리 = os.path.abspath(H + '/../../..')
if T.startswith(뿌리 + os.sep) or T == 뿌리: sys.exit('저장소 밖 폴더를 준다')
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
for r in csv.DictReader(open(H + '/열쇠/지문.csv', encoding='utf-8')):
    if not os.path.exists(f"{P}/{r['파일']}") or sha(f"{P}/{r['파일']}") != r['sha256_앞16']: sys.exit('꾸러미가 만든 때와 다름: ' + r['파일'])
if sha(뿌리 + '/출품/사용-설명서.md') != sha(P + '/사용-설명서.md'): print('알림: 출품/사용-설명서.md 가 꾸러미 사본보다 새 판이다. 이 시험은 꾸러미 사본을 잰다(성적에 그렇게 적는다).')
for 이 in '갑을병정':
    d = f'{T}/{이}'
    if os.path.exists(d): sys.exit('이미 있음: ' + d)
    shutil.copytree(P + '/작업폴더', d + '/작업폴더', ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy(P + '/사용-설명서.md', d); shutil.copy(f'{P}/과제/{이}.md', d + '/과제.md'); print(d)
