# 검증원 6 — C051-04·05·06 독립 재계산. 합계만 찍는다(아이디 50개 아래 묶음은 비중을 찍지 않음).
import numpy as np, pandas as pd
SRC='/home/claude/culture-files/data/15111938/latest.csv.gz'
HOL=pd.to_datetime(['2019-01-01','2019-02-04','2019-02-05','2019-02-06','2019-03-01','2019-05-06','2019-06-06',
 '2019-08-15','2019-09-12','2019-09-13','2019-10-03','2019-10-09','2019-12-25'])
d=pd.read_csv(SRC,dtype=str,usecols=['아이디','대출연령','대출일시'])
t=pd.to_datetime(d['대출일시'],errors='coerce'); print('줄',len(d),'시각 못 읽음',t.isna().sum())
d['t']=t; d['day']=t.dt.normalize(); d['h']=t.dt.hour
art=(t.dt.hour==0)&(t.dt.minute<10)
x=d[~art&(t.dt.year==2019)&(t.dt.dayofweek<5)].copy()
w=x[~x.day.isin(HOL)].copy()
print('평일 줄',len(w),'날',w.day.nunique(),'18-22',w.h.between(18,21).mean()*100,'20-22',w.h.between(20,21).mean()*100)
w['a']=pd.to_numeric(w['대출연령'],errors='coerce'); print('나이 못 읽음',w.a.isna().sum(),'0 이하',(w.a<=0).sum())
w['띠']=pd.cut(w.a,[-1e9,20,30,40,50,60,70,1e9],right=False,labels=['<20','20','30','40','50','60','70+'])
w['n']=w.h.between(20,21)
def show(g,label):
    ids=g['아이디'].nunique()
    print(label,len(g),'가림' if ids<50 else f'{g.n.mean()*100:.3f}% (아이디 50 이상)')
for b,g in w.groupby('띠',observed=False): show(g,b)
g=w[w.띠=='40']
show(g[g.t.dt.month<=6],'40대 1~6월'); show(g[g.t.dt.month>6],'40대 7~12월')
for lab,m in(('1~6월',w.t.dt.month<=6),('7~12월',w.t.dt.month>6)):
    for b,q in w[m].groupby('띠',observed=False): show(q,f'{lab} {b}')
# 날 표
days=pd.date_range('2019-01-01','2019-12-31'); days=days[days.dayofweek<5]
T=pd.DataFrame({'n':x.groupby('day').size(),'e':x[x.h.between(18,21)].groupby('day').size(),
 'm':x[x.h.between(6,8)].groupby('day').size()}).reindex(days).fillna(0)
print('평일 달력날',len(days),'빈 날',(T.n==0).sum())
V=T.to_numpy(float); cell=(days.month*10+days.dayofweek).to_numpy(); ish=days.isin(HOL)
def ev(pick,avoid):
    base=~avoid; exp=np.zeros(3)
    for i in pick:
        c=base&(cell==cell[i])
        if not c.any(): return None
        exp+=V[c].mean(0)
    o=V[pick].sum(0)
    return o[0]/exp[0],(o[1]/o[0]-exp[1]/exp[0])*100,(o[2]/o[0]-exp[2]/exp[0])*100,o,exp
hi=np.where(ish)[0]; r=ev(hi,ish.copy()); print('공휴일',r, '18-22',r[3][1]/r[3][0]*100,r[4][1]/r[4][0]*100,'06-09',r[3][2]/r[3][0]*100,r[4][2]/r[4][0]*100)
pool=np.where(~ish)[0]; print('견줄 날',len(pool))
def sim(draws,lab):
    R=[]
    for p in draws:
        av=ish.copy(); av[p]=True; q=ev(np.array(p),av)
        if q: R.append(q[:3])
    R=np.array(R); S=np.sort(R,0); k=len(R)
    print(lab,'판',k,'건수비 %.3f~%.3f'%(S[24,0],S[k-25,0]),'18-22 %.2f~%.2f'%(S[24,1],S[k-25,1]),'06-09 최저 %.2f 95%% %.2f~%.2f'%(S[0,2],S[24,2],S[k-25,2]),'이만큼 낮은 판',(R[:,2]<=r[2]).sum())
for s in range(5):
    g=np.random.default_rng(s); sim([g.choice(pool,13,replace=False) for _ in range(1000)],f'numpy seed {s}')
import random
for s in (0,20261222,1121,42):
    g=random.Random(s); sim([g.sample(list(pool),13) for _ in range(1000)],f'random seed {s}')
g=np.random.default_rng(99); sim([g.choice(pool,13,replace=False) for _ in range(20000)],'20000판(끝 25번째는 비교 못 함)')
