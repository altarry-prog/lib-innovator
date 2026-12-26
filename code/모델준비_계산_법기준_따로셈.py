#!/usr/bin/env python3
"""법 기준 셈 학습(계산-법기준-1판·2판)을 물음에 적힌 수만으로 따로 다시 센다.

만든 코드(모델준비_계산_법기준*.py)와 "넣은수" 칸을 쓰지 않는다. 물음의 글에서 수를 읽어
도서관법 시행령 별표 5(4명 + 인구 식 + 면적 식)·별표 1(16명 + 인구 식 + (면적-3,300)/330)로
셈한 값이 답의 첫 값(과 풀이의 끝 값)과 같은지 본다. 어긋남이 있으면 종료값 1.
2026-12-27 03:25 심화 바퀴가 감사에 쓴 것. 쓰는 법: python3 code/모델준비_계산_법기준_따로셈.py [파일 …]
"""
import json,re,sys
def nums(s): return [int(x.replace(',','')) for x in re.findall(r'\d[\d,]*',s)]
def staff(base,thr,pop,n,area):
    per=pop/n
    a=int((per-20000)//20000) if per>=20000 else 0
    b=int((area-thr)//330) if area>=thr else 0
    return base+a+b,a,b
bad=0;tot=0
for f in (sys.argv[1:] or ['모델준비/학습/계산-법기준-1판.jsonl','모델준비/학습/계산-법기준-2판.jsonl']):
    for l in open(f):
        d=json.loads(l);q=d['질문'];a=d['답'];tot+=1
        qn=nums(q.split('「')[0]) if '(가정)' in q else nums(q)
        first=nums(a.split('입니다')[0])
        if '가지 운영' in q:
            exp=[qn[0]]
        elif '두 곳 가운데' in q:
            pop,n,a1,a2=qn[:4]
            x=staff(4,330,pop,n,a1)[0];y=staff(4,330,pop,n,a2)[0]
            exp=None
            an=nums(a)
            ok= (x in an and y in an and abs(x-y) in an)
            # 첫 문장에 각각 값과 차이가 순서대로 있는지
            fs=nums(a.split('. ')[0])
            ok=ok and (fs[:3]==[x,y,abs(x-y)] or set([x,y,abs(x-y)])<=set(fs))
            if not ok: bad+=1;print('BAD',d['id'],x,y,fs)
            continue
        elif '되려면' in q:
            k=qn[0]
            if '공공도서관당 인구' in q: exp=[20000+20000*k]
            elif '광역대표' in q: exp=[3300+330*k]
            else: exp=[330+330*k]
        elif '광역대표도서관은' in q:
            pop,n,area=qn[:3]; r=staff(16,3300,pop,n,area); exp=[r[0]]
            if area<3300: print('면적<3300',d['id'])
        else:
            pop,n,area=qn[:3]; r=staff(4,330,pop,n,area); exp=[r[0]]
            if area<330: print('면적<330',d['id'])
        if first[:1]!=exp:
            bad+=1;print('BAD',d['id'],exp,first,a[:80])
        # 풀이의 마지막 합도 같은지
        m=re.search(r'= (\d[\d,]*)명입니다\.?$',a.strip())
        if m and '되려면' not in q and '가지' not in q and int(m.group(1).replace(',',''))!=exp[0]:
            bad+=1;print('BAD-끝',d['id'])
print('본 수',tot,'어긋남',bad)
sys.exit(1 if bad else 0)
