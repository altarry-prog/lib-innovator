"""검증원 6 (2026-12-22 0921): C057-01, C057-02 를 주장 문장과 원천만 보고 새로 계산."""
import csv,gzip,random,collections as C
from datetime import date,timedelta as TD
F='/home/claude/culture-files/data/'
rd=lambda p:list(csv.DictReader(gzip.open(p,'rt',encoding='utf-8-sig')))
mean=lambda v:sum(v)/len(v);D=date.fromisoformat;nth=lambda d:(d.day-1)//7+1
random.seed(6)
def pct(v):v=sorted(v);n=len(v);return f'{100*v[int(.025*n)]:.1f}~{100*v[int(.975*n)]:.1f}%'
R=rd(F+'15031936/latest.csv.gz');print('## C057-01',len(R),C.Counter(r['도서관명'] for r in R),min(r['이용일자'] for r in R),max(r['이용일자'] for r in R))
n=C.Counter((r['도서관명'],D(r['이용일자'])) for r in R)
for r in rd('/home/claude/culture-standard/data/lbrry/latest.csv.gz'):
    if r['SIGNGU_NM']=='광산구' and any(x in r['LBRRY_NM'] for x in('장덕','이야기꽃','첨단','운남')):print(r['LBRRY_NM'],r['LBRRY_SE'],r['CLOSE_DAY'],r['REFERENCE_DATE'])
libs=sorted({k[0] for k in n});L=lambda s:next(x for x in libs if s in x)
hol={D('2025-'+x) for x in('01-27','03-03','05-05','10-06')}
mon=[d for d in(date(2025,1,1)+TD(i) for i in range(365)) if d.weekday()==0 and d not in hol]
print('월요일',len(mon),[str(d) for d in mon if nth(d)==5])
rest={'장덕':(1,3),'이야기꽃':(1,3),'첨단':(2,4),'운남':(2,4)}
# 2025 법정·대체공휴일
H25={D('2025-'+x) for x in '01-01 01-27 01-28 01-29 01-30 03-01 03-03 05-05 05-06 06-03 06-06 08-15 10-03 10-05 10-06 10-07 10-08 10-09 12-25'.split()}
def run(a,b,sh=0,nb=20000):
    f=lambda ds:[d+TD(sh) for d in ds if sh==0 or((d+TD(sh)).year==2025 and d+TD(sh) not in H25)]
    c=[]
    for x,y in((a,b),(b,a)):
        c.append(([n[L(x),d] for d in f([m for m in mon if nth(m) in rest[y]])],[n[L(x),d] for d in f([m for m in mon if nth(m)==5])]))
    g=lambda c:sum(mean(p) for p,_ in c)/sum(mean(q) for _,q in c)-1
    bs=[]
    for _ in range(nb):
        s=[(random.choices(p,k=len(p)),random.choices(q,k=len(q))) for p,q in c]
        if sum(mean(q) for _,q in s):bs.append(g(s))
    print(a,b,sh,f'{100*g(c):.1f}%',pct(bs),[(len(p),round(mean(p),2),len(q),round(mean(q),2)) for p,q in c])
run('장덕','운남');run('첨단','이야기꽃');run('장덕','운남',3)
R=rd(F+'15044589/latest.csv.gz');T=R[-1];R=R[:-1]
print('## C057-02',len(R),len({r['일자'] for r in R}),R[0]['일자'],R[-1]['일자'],C.Counter(r['소속기관'] for r in R),sum(int(r['합계']) for r in R),T['합계'])
v={D(r['일자']):int(r['합계']) for r in R if r['소속기관']=='광진정보도서관'}
H={D('2014-'+x) for x in '01-01 01-30 01-31 02-01 03-01 05-05 05-06 06-04 06-06 08-15 09-07 09-08 09-09 09-10 10-03 10-09 12-25'.split()}
tu=[d for d in v if d.weekday()==1 and not any(d+TD(i) in H for i in(-1,0,1,2)) and d+TD(2) in v]
A=[d for d in tu if nth(d) in(2,4)];B=[d for d in tu if nth(d) not in(2,4)]
def s(o,A=A,B=B):
    p=[v[d+TD(o)] for d in A if d+TD(o) in v and d+TD(o) not in H];q=[v[d+TD(o)] for d in B if d+TD(o) in v and d+TD(o) not in H];return mean(p),mean(q)
for o in(0,1,-2):p,q=s(o);print(o,len(A),len(B),round(p,1),round(q,1),f'{100*(p/q-1):.1f}%')
t,w=s(0),s(1);print('몫',f'{100*(w[0]-w[1])/(t[1]-t[0]):.1f}%')
b1,b2=[],[]
for _ in range(20000):
    a,b=random.choices(A,k=len(A)),random.choices(B,k=len(B));t,w=s(0,a,b),s(1,a,b);b1.append(w[0]/w[1]-1);b2.append((w[0]-w[1])/(t[1]-t[0]))
print('구간',pct(b1),pct(b2))
