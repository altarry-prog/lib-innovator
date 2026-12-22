"""검증원1 — C060-07·08·09 처음부터 다시 계산. 연구원 코드는 보지 않음.
쓰는 법: python 검증_P060_1221_검증원1.py <저장소 폴더> <행정동 geojson>"""
import sys,csv,gzip,json,itertools,collections
import numpy as np
from pyproj import Transformer
from shapely.geometry import shape,Point
from shapely.ops import transform
R,G=sys.argv[1:3]
T=Transformer.from_crs(4326,5179,always_xy=True).transform
rows=lambda p:list(csv.DictReader(gzip.open(p,'rt',encoding='utf-8-sig')))
hm=lambda s:int(s[:2])*60+int(s[3:])
D='월화수목금'
L=[r for r in rows(R+'/culture-standard/data/lbrry/latest.csv.gz') if r['LBRRY_SE']=='공공도서관' and r['RDNMADR'].startswith('경기도 부천시')]
nm=[r['LBRRY_NM'] for r in L]; n=len(L)
off=[[c for c in r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+') if c in D and c] for r in L]
assert n==16 and all(len(o)<=1 for o in off)
mov=[i for i in range(n) if off[i]]; cur=np.array([D.index(o[0]) if o else -1 for o in off])
print('관',n,'평일휴관',len(mov),collections.Counter(o[0] for o in off if o))
P=[Point(T(float(r['LONGITUDE']),float(r['LATITUDE']))) for r in L]
A=[(hm(r['WEEKDAY_OPER_OPEN_HHMM']),hm(r['WEEKDAY_OPER_COLSE_HHMM'])) for r in L]
B={}
for r in csv.DictReader(open(R+'/lib-innovator/lab/board/P032/P032_관별_시간표.csv',encoding='utf-8-sig')):
    if r['운영시간판']=='자료실(누리집)':
        s={r[d] for d in D if r[d]!='휴관'}; assert len(s)==1
        B[r['도서관']]=tuple(map(hm,s.pop().split('-')))
        assert [d for d in D if r[d]=='휴관']==off[nm.index(r['도서관'])]
B=[B[x] for x in nm]
pop={r['행정구역코드']:int(r['인구']) for r in csv.DictReader(open(R+'/gov-lib-data/data/sgis/emd_2025.csv',encoding='utf-8-sig'))}
F=[f for f in json.load(open(G))['features'] if f['properties']['adm_nm'].startswith('경기도 부천시')]
N=np.array([pop[f['properties']['adm_cd']] for f in F]); print('동',len(F),N.sum())
poly=[transform(T,shape(f['geometry'])) for f in F]
dist=np.array([[g.distance(p) for p in P] for g in poly])
M=np.arange(1<<n)
def gaptab(rad):
    out=np.zeros(1<<n,dtype=np.int64)
    for j in range(len(F)):
        near=sum(1<<i for i in range(n) if dist[j,i]<=rad); out+=np.where(M&near,0,N[j])
    return out
GT={r:gaptab(r) for r in(1000,1250,1500,1750,2000,2500)}
def closed(X):  # X (K,16) 요일번호 -> (K,5) 휴관 비트
    return np.stack([((X==d)*(1<<np.arange(n))).sum(1) for d in range(5)],1)
def gaps(X,tt,rad,t):
    o=sum(1<<i for i in range(n) if tt[i][0]<=t<tt[i][1]); return GT[rad][o&~closed(X)]
C0=cur[None]
pans=[(k,tt,r,t) for k,tt in(('㉮',A),('㉯',B)) for r in(1000,1500,2000) for t in(1080,1200,1260)]
def Wall(X,ps=pans): return np.stack([gaps(X,tt,r,t).max(1) for _,tt,r,t in ps],1)
W0=Wall(C0)[0]; print('지금 W',W0)
def red(W,w0=W0): return 1-W/w0
def moves(k,days=range(5)):
    out=[]
    for c in itertools.combinations(mov,k):
        for ds in itertools.product(*[[d for d in days if d!=cur[i]] for i in c]):
            x=cur.copy(); x[list(c)]=ds; out.append(x)
    return np.array(out)
def good(W): return (W<=W0).all(1)&(W<W0).any(1)
print('=== C060-07')
X=np.concatenate([moves(1,(0,4)),moves(2,(0,4))]); W=Wall(X); g=good(W); print(len(X),'가지, 좋은',g.sum())
i20=pans.index(next(p for p in pans if p[0]=='㉮' and p[2]==1500 and p[3]==1200)); j20=i20+9
for w in W[g]: print(' 비율',red(w).min(),red(w).max(),'20시1.5km',W0[i20],w[i20],W0[j20],w[j20])
X=np.tile(cur,(1<<15,1)); X[:,mov]=np.array(list(itertools.product((0,4),repeat=15))); W=Wall(X); g=good(W); ch=(X!=cur).sum(1); m=red(W).min(1).round(12)
print('2^15 좋은',g.sum(),g.mean(),'최솟값 최대',m.max(),'동률',(m==m.max()).sum(),'관수별',collections.Counter(ch[m==m.max()].tolist()),'2관이하 최대',m[(ch<=2)&(ch>0)].max())
s=(X[:,mov]==0).sum(1)==10; print('C(15,5)',s.sum(),(g&s).sum(),(g&s).sum()/s.sum())
for k in(2,3,4):
    X=moves(k); print(k,'관',len(X),red(np.concatenate([Wall(X[a:a+50000]) for a in range(0,len(X),50000)])).min(1).max())
print('=== C060-08')
X=np.concatenate([moves(1),moves(2)]); W=Wall(X); m=red(W).min(1).round(12); best=np.where(m==m.max())[0]
print(len(X),'최선',m.max(),len(best),'관 짝 수',len({tuple(np.where(X[b]!=cur)[0]) for b in best}))
for b in best: c=np.where(X[b]!=cur)[0]; print('  옛→새',[(D[cur[i]],D[X[b][i]]) for i in c])
c=np.where(X[best[0]]!=cur)[0]; mon=[i for i in c if cur[i]==0][0]; fri=[i for i in c if cur[i]==4][0]
print(' 월 휴관 관의 종합자료실 폐관',B[mon][1]/60)
def one(**k):
    x=cur.copy()
    for a,d in k.items(): x[nm.index(a)]=D.index(d)
    return x[None]
ex=one(오정도서관='월',상동도서관='월')
pt=lambda X,tt=B:(sum(gaps(X,tt,1500,t) for t in range(1080,1291,30))*.5).max(1)
XB=X[best]
a=pt(C0)[0]; print('(1)',a,pt(XB),1-pt(XB)/a,'예',pt(ex),1-pt(ex)/a)
q=[('',B,r,t) for r in(1250,1750,2500) for t in(1080,1200,1260)]
w0=Wall(C0,q)[0]; print('(2) 9판 줄어든 판',(Wall(XB,q)<w0).sum(1),'예 늘어난 판',(Wall(ex,q)>w0).sum(), '지금',w0)
B2=list(B); k=nm.index('역곡도서관'); B2[k]=(B[k][0],1260)
q=[('',B2,r,t) for r in(1000,1500,2000) for t in(1080,1200,1260)]
w0=Wall(C0,q)[0]; r=1-Wall(XB,q)/w0; print('(3)',(r>0).sum(1),r.min(),r.max())
q=pans[9:]; w0=Wall(C0,q)[0]
for b in best:
    y=cur.copy(); y[fri]=X[b][fri]; z=cur.copy(); z[mon]=X[b][mon]
    print('(4) 금만=둘',(Wall(y[None],q)==Wall(X[b][None],q)).all(),'월만=지금',(Wall(z[None],q)==w0).all(), end=' ')
print(); g0=gaps(C0,B,1500,1200)[0]; print('(5)',g0,g0.sum()); 
for b in best: v=gaps(X[b][None],B,1500,1200)[0]; print('  ',v,v.sum(),'금 휴관이 간 날',D[X[b][fri]])
print('=== C060-09')
ok=np.ones(len(X),bool); same=ok.copy()
for _,tt,r,t in pans:
    v,v0=gaps(X,tt,r,t),gaps(C0,tt,r,t); ok&=(v<=v0).all(1); same&=(v==v0).all(1)
print('안 늘음',ok.sum(),'하나도 안 바뀜(요일별)',(ok&same).sum(),'W 안 바뀜',(ok&(W==W0).all(1)).sum(),'W 한 판이라도 줄음',(ok&(W<W0).any(1)).sum(),'18판 모두 줄음',(ok&(W<W0).all(1)).sum())
print('㉮20·1.5',set(W[ok][:,i20].tolist()),'㉯',W0[j20],W[ok][:,j20].min())
S=[]
for r in rows(R+'/culture-standard/data/school-location/latest.csv.gz'):
    if r['SCHOOL_SE']=='초등학교' and r['OPER_STTUS']=='운영' and (r['RDNMADR'].strip() or r['LNMADR']).startswith('경기도 부천시'): S.append(T(float(r['LONGITUDE']),float(r['LATITUDE'])))
o=sum(1<<i for i in range(n) if A[i][0]<=900 and A[i][1]>=1020)
near=[sum(1<<i for i,p in enumerate(P) if np.hypot(p.x-x,p.y-y)<=800) for x,y in S]
def sch(X): z=o&~closed(X); return sum((z&q==0).astype(int) for q in near)
s0=sch(C0); print('학교',len(S),'여는 관 있는 학교',len(S)-s0,'하굣길까지',(ok&(sch(X)<=s0).all(1)).sum(),'나빠진 요일 수 분포',collections.Counter((sch(X)>s0).sum(1)[ok].tolist()))
