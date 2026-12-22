"""검증원-5(12-23 04:21): CM-06·07 을 git 의 budget.md 에서 다시 센다. 쓰는 법: git show 9c6b801:lab/budget.md | python3 이파일"""
import re,sys,statistics as st
t=sys.stdin.read()
rows=[]
for l in t.splitlines():
    if l.startswith('| 2026-'):
        c=[x.strip() for x in l.split('|')]
        rows.append((c[1],c[2],int(re.match(r'\d+',c[4]).group()),int(re.search(r'약\s*(\d+)\s*분',c[5]).group(1)),'토큰' in l,c[5]))
d=[r for r in rows if r[1].startswith('심화')]; n=[r for r in rows if not r[1].startswith('심화')]
print('줄',len(rows),len(n),len(d),rows[0][0],rows[-1][0])
for i,k in((2,'에이전트'),(3,'분')): print(k,sum(r[i] for r in rows),sum(r[i] for r in n),sum(r[i] for r in d))
s=[r[3] for r in rows if r[2]==17]; print('17인 줄',len(s),min(s),st.median(s),max(s),sum(s)); print('토큰',sum(r[4] for r in rows))
print('시간 칸 특이:',[r[5] for r in rows if not re.fullmatch(r'약 \d+분',r[5])])
