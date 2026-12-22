# 검증원 5번 (2026-12-22 09:21) — C053-04·05 를 주장 문장과 원천만 보고 다시 센다. 업체 칸(corpList)은 읽지 않는다.
import csv,re,sys
from collections import Counter
from datetime import date
import statistics
csv.field_size_limit(10**8)
B='/home/claude/gov-lib-data/data/g2b_culture/'
rows=[]
for f in [f'contract-{y}.csv' for y in range(2016,2025)]+['contract.csv']:
    for r in csv.DictReader(open(B+f,encoding='utf-8-sig')):
        d=r['dminsttList'].split('],[')[0].strip('[]').split('^')
        r['su']=d[2] if len(d)>2 else ''
        r.pop('corpList',None)
        if any('도서관' in x for x in(r['cntrctNm'],r['cntrctInsttNm'],r['su'])): rows.append(r)
n1=len(rows);best={};noid=0
for i,r in enumerate(rows):
    u=r['cntrctDtlInfoUrl'];m=re.search(r'ctrtNo=([^&]*)',u);o=re.search(r'ctrtChgOrd=(\d*)',u)
    if not m: noid+=1
    k=m.group(1) if m else ('x',i);v=(int(o.group(1) or 0) if o else 0,r['rgstDt'])
    if k not in best or v>best[k][0]: best[k]=(v,r)
u2={}
for _,r in best.values():
    r['nm']=re.sub(r'\s','',r['cntrctNm']);k=(r['cntrctInsttNm'],r['nm'],r['wbgnDate'])
    if k not in u2 or r['rgstDt']>u2[k]['rgstDt']: u2[k]=r
X='버스|공연장|산책|강사|공사|설계|실태조사|콜센터|행사|프로그램|무인경비|기계경비|야간경비|야간인력경비|야간방호|야간당직|당직|숙직'
N='야간|심야|저녁|24시간|개관시간|개관연장|연장개관|연장운영|시간연장'
def cls(r):
    n=r['nm']
    if re.search('학교|대학|유치원',n+'|'+r['cntrctInsttNm']+'|'+r['su']) or re.search(X,n): return '뺌'
    if re.search('주말|휴일',n) and re.search('개관|자료실|이용서비스|운영|안전요원|주말용역',n): return '휴일'
    if re.search(N,n): return '밤' if re.search('개관|열람실|자료실|운영|이용서비스',n) else '밤_모름'
    if '자료실' in n and '운영' in n: return '자료실운영'
    return '뺌'
for r in u2.values(): r['c']=cls(r)
U=list(u2.values())
print(n1,len(best),len(U),'번호없음',noid,Counter(r['c'] for r in U))
print('국중 개관시간연장',Counter(r['c'] for r in U if '국립중앙도서관개관시간연장' in r['nm']))
def dt(s):
    s=re.sub(r'\D','',s or '')
    return date(int(s[:4]),int(s[4:6]),int(s[6:8])) if len(s)>=8 else None
T=[r for r in U if r['c']=='밤']
for r in sorted(T,key=lambda r:(r['cntrctInsttNm'],r['wbgnDate'])):
    a,b=dt(r['wbgnDate']),dt(r['thtmScmpltDate']);r['d']=(b-a).days+1 if a and b else None
    r['st']='시설청소' if re.search('시설관리|청소',r['nm']) else '기간' if r['d'] is None or not 300<=r['d']<=400 else ''
    m=re.search(r'외\s*(\d+)\s*개소',r['cntrctNm']);r['g']=int(m.group(1))+1 if m else None
    # 계약 하나하나는 화면에 찍지 않는다
# 관 수: '외 N개소' 있으면 N+1, '순천시립도서관'만 적었으면 모름, 그 밖(관 이름 하나) 1
V=[]
for r in T:
    if r['st']: continue
    if r['g'] is None and '순천시립도서관' in r['nm']: continue
    V.append((float(r['thtmCntrctAmt'])*365/r['d']/(r['g'] or 1),r['nm'],r['wbgnDate'],r['ctr'] if 'ctr' in r else r['cntrctInsttNm']))
V.sort();x=[v[0] for v in V]
print(len(V),x[0],x[-1],statistics.quantiles(x,n=4,method='inclusive'))
print([round(a) for a in x])
