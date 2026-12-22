# 검증원 5 — C046-10·11·12 다시 계산 (주장 문장과 원천만 보고 새로 짬)
import csv, collections, numpy as np
from decimal import Decimal as D
R=list(csv.DictReader(open('/home/claude/gov-lib-data/data/chongram-lib/list.csv',encoding='utf-8-sig')))
print('줄',len(R),collections.Counter(r['lbrryFndnMnbdNm'] for r in R),collections.Counter(r['crtrYr'] for r in R),'instId겹침',len(R)-len({r['instId'] for r in R}))
G=[r for r in R if r['lbrryFndnMnbdNm'] in('지자체','교육청')]
cols=['lbrjCnnmCnt','crqfOnePstnCnt','crqfTwoPstnCnt','aslbCnt','empCnnmCnt','fcar','sggCd']
print('빈칸',{c:sum(r[c].strip()=='' for r in G) for c in cols})
for r in G:
    r['정규']=D(r['lbrjCnnmCnt']); r['자격']=sum(D(r[c]) for c in cols[1:4]); r['면']=D(r['fcar'])
N=len(G)
def pc(a,b): return f'{a}/{b}={100*a/b:.2f}%'
for k in('정규','자격'):
    print(k,pc(sum(r[k]<4 for r in G),N),'모자람',sum(4-r[k] for r in G if r[k]<4),
     {t:pc(sum(r[k]<4 for r in G if r['lbrryFndnMnbdNm']==t),sum(r['lbrryFndnMnbdNm']==t for r in G)) for t in('지자체','교육청')})
print('둘다/정규만/자격만',sum(r['정규']<4 and r['자격']<4 for r in G),sum(r['정규']<4<=r['자격'] for r in G),sum(r['자격']<4<=r['정규'] for r in G))
z=[r for r in G if r['정규']==0]; print('정규0',len(z),'자격>=1',sum(r['자격']>=1 for r in z),'>=4',sum(r['자격']>=4 for r in z))
print('자격>직원',sum(r['자격']>D(r['empCnnmCnt']) for r in G))
cut=[330,660,990,1320,1980,3630]
band=lambda a: sum(a>=c for c in cut)
for r in G: r['띠']=band(r['면'])
bn=[sum(r['띠']==b for r in G) for b in range(7)]; print('띠',bn,'면적0',sum(r['면']==0 for r in G))
for k in('정규','자격'): print(k,[pc(sum(r[k]<4 for r in G if r['띠']==b),bn[b]) for b in range(7)])
sd=collections.Counter(r['sggCd'][:2] for r in G); print('시도수',len(sd),'20미만',sum(v<20 for v in sd.values()),'코드',sorted(sd))
met={'11','26','27','28','29','30','31','36'}
for r in G: r['갈']=r['sggCd'][:2] in met
print('갈래 특광',sum(r['갈'] for r in G),'도',sum(not r['갈'] for r in G))
print('갈래x띠',[[sum(r['갈']==g and r['띠']==b for r in G) for b in range(7)] for g in(0,1)])
for k in('정규','자격'):
    v=[100*sum(r[k]<4 for r in G if r['sggCd'][:2]==s)/n for s,n in sd.items() if n>=20]
    print(k,len(v),np.percentile(v,[0,25,50,75,100]).round(2),'>=50',sum(x>=50 for x in v))
    for g,nm in((False,'도'),(True,'특광')):
        h=[r for r in G if r['갈']==g]
        st=sum(bn[b]/N*sum(r[k]<4 for r in h if r['띠']==b)/sum(r['띠']==b for r in h) for b in range(7))
        print('  ',nm,pc(sum(r[k]<4 for r in h),len(h)),f'맞춤 {100*st:.2f}%')
