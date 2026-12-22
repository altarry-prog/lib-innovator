# 검증원 5 — C060-04·05·06 다시 계산 (정의 글과 원천만 보고 새로 짬).
# 쓰는 법: python3 -I 이파일 <pyproj·shapely 폴더> <행정동 geojson>
import sys; sys.path.insert(0,sys.argv[1])
import csv,gzip,json,itertools as it,numpy as np
from pyproj import Transformer
from shapely.geometry import shape,Point
from shapely.ops import transform
B='/home/claude/'; T=Transformer.from_crs(4326,5179,always_xy=True).transform
rd=lambda p:list(csv.DictReader((gzip.open if p.endswith('gz') else open)(p,'rt',encoding='utf-8-sig')))
L=[r for r in rd(B+'culture-standard/data/lbrry/latest.csv.gz') if r['LBRRY_SE']=='공공도서관' and r['RDNMADR'].startswith('경기도 부천시')]
nm=[r['LBRRY_NM'] for r in L]; n=len(L); assert n==len(set(nm))==16
P=[Point(T(float(r['LONGITUDE']),float(r['LATITUDE']))) for r in L]
D5='월화수목금'
cl=[r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+') for r in L]
now=[next((D5.index(x) for x in c if x and x in D5),-1) for c in cl]
assert all(sum(x!='' and x in D5 for x in c)<=1 for c in cl)
print('지금 월·금·없음',now.count(0),now.count(4),now.count(-1))
hh=lambda s:int(s[:2])*60+int(s[3:5])
std=[(hh(r['WEEKDAY_OPER_OPEN_HHMM']),hh(r['WEEKDAY_OPER_COLSE_HHMM'])) for r in L]
jr={r['도서관']:r for r in rd(B+'lib-innovator/lab/board/P032/P032_관별_시간표.csv') if r['운영시간판']=='자료실(누리집)'}
jh=[]
for i,k in enumerate(nm):
    v={jr[k][d] for d in D5}-{'휴관'}; assert len(v)==1
    assert [d for d in D5 if jr[k][d]=='휴관']==([D5[now[i]]] if now[i]>=0 else [])
    a,b=v.pop().split('-'); jh.append((hh(a),hh(b)))
E=[r for r in rd(B+'gov-lib-data/data/sgis/emd_2025.csv') if r['시군구'].startswith('부천')]
pop={r['행정구역코드']:int(r['인구']) for r in E}
F={f['properties']['adm_cd']:transform(T,shape(f['geometry'])) for f in json.load(open(sys.argv[2]))['features'] if f['properties']['adm_cd'] in pop}
print('동',len(pop),len(F),'인구',sum(pop.values()))
K=list(F); dist=np.array([[F[k].distance(p) for p in P] for k in K]); w=np.array([pop[k] for k in K])
Sc=[r for r in rd(B+'culture-standard/data/school-location/latest.csv.gz') if r['SCHOOL_SE']=='초등학교' and r['OPER_STTUS']=='운영' and (r['RDNMADR'].strip() or r['LNMADR']).startswith('경기도 부천시')]
sd=np.array([[Point(T(float(r['LONGITUDE']),float(r['LATITUDE']))).distance(p) for p in P] for r in Sc]); print('학교',len(Sc))
M=np.arange(1<<n)   # 그날 쉬는 관 묶음(비트)
def table(D,r,op,wt):
    t=np.zeros(1<<n,int)
    for row,x in zip(D,wt):
        m=sum(1<<j for j in range(n) if row[j]<=r and op[j]); t+=x*((m&~M)==0)
    return t
pan=[(a,r,h) for a in('표준','종합') for r in(1000,1500,2000) for h in(18,20,21)]
TB=[table(dist,r,[o<=h*60<c for o,c in (std if a=='표준' else jh)],w) for a,r,h in pan]
TB.append(table(sd,800,[o<=900 and c>=1020 for o,c in std],np.ones(len(Sc),int)))
TB=np.array(TB)
def ev(A):   # A: 배정들 × 16관 요일(-1 없음) → 판19 × 배정 × 요일5
    A=np.asarray(A); cm=np.stack([((A==d)*(1<<np.arange(n))).sum(1) for d in range(5)],1)
    return TB[:,cm]
base=ev([now])[:,0]; W0=base.max(1)
for p,b in zip(pan+['하굣길(없는 학교)'],base): print(p,b,b.max())
mv=[i for i in range(n) if now[i]>=0]
def cand(k):
    o=[]
    for S in it.combinations(mv,k):
        for ds in it.product(*[[d for d in range(5) if d!=now[i]] for i in S]):
            a=list(now)
            for i,d in zip(S,ds): a[i]=d
            o.append(a)
    return np.array(o)
def stat(A):
    v=ev(A); W=v.max(2); rat=1-W[:18]/W0[:18,None]
    return v,W,rat,rat.min(0)
def cnt(W): c=W[:18]; o=W0[:18,None]; ok=(c<=o).all(0); return ok&(c<o).any(0),(c<o).all(0)
desc=lambda a:'·'.join(f'{D5[now[i]]}→{D5[a[i]]}' for i in mv if a[i]!=now[i])
c1,c2=cand(1),cand(2); A=np.vstack([c1,c2]); v,W,rat,mn=stat(A); ok,al=cnt(W)
print('\n== C060-04',len(c1),len(c2),'나빠지지않고 하나이상',ok.sum(),'모두',al.sum(),'| 1관',ok[:60].sum(),al[:60].sum())
best=np.flatnonzero(mn==mn.max()); print('최선 최솟값',mn.max(),'동률',len(best),'다음',np.unique(mn)[-2])
for b in best: print(desc(A[b]),{i for i in mv if A[b][i]!=now[i]}==({i for i in mv if A[best[0]][i]!=now[i]}),rat[:,b].min(),rat[:,b].max(),rat[:,b].mean(),'하굣길',64-W[18,b])
r19=np.minimum(mn,1-W[18]/W0[18]); print('19판 최선',r19.max(),set(np.flatnonzero(r19==r19.max()))==set(best),'49가지 하굣길 늘어남',(W[18,al]<W0[18]).sum())
print('요일마다 19판 나빠지지 않음',(v<=base[:,None,:]).all((0,2)).sum(),'(밤18만',(v[:18]<=base[:18,None,:]).all((0,2)).sum(),')')
print('\n== C060-05')
def ex(ch):
    a=list(now)
    for k,d in ch: a[nm.index(k)]=D5.index(d)
    return a
i20s,i20j=pan.index(('표준',1500,20)),pan.index(('종합',1500,20))
for t,ch in(('표준예',[('역곡도서관','금'),('상동도서관','월')]),('종합예',[('오정도서관','월'),('상동도서관','월')])):
    e=ex(ch); q=np.flatnonzero((A==e).all(1))[0]
    print(t,'나빠진 판',(W[:18,q]>W0[:18]).sum(),'최솟값',mn[q],'순위',1+(mn>mn[q]).sum(),'20시1500',W[i20s,q],W[i20j,q],'하굣길',64-W[18,q],
     '최선이 19판 모두 작음',[bool((W[:,b]<W[:,q]).all()) for b in best],'크지 않은 판 수',(W[:,best[0]]<W[:,q]).sum())
for b in best: print(desc(A[b]),'표준',v[i20s,b],v[i20s,b].sum(),'종합',v[i20j,b],1-W[i20s,b]/W0[i20s],1-W[i20j,b]/W0[i20j])
print('지금 합',base[i20s].sum())
print('\n== C060-06')
mf=np.array([all(a[i] in(0,4) for i in mv) for a in A]); print('월금',mf.sum(),'되는 것',(ok&mf).sum())
for q in np.flatnonzero(ok&mf): print(desc(A[q]),rat[:,q].min(),rat[:,q].max(),W[i20s,q],W[i20j,q])
Z=np.tile(now,(1<<15,1)); bits=(np.arange(1<<15)[:,None]>>np.arange(15))&1; Z[:,mv]=bits*4
_,Wz,_,mz=stat(Z); okz,_=cnt(Wz); print('2^15',len(Z),okz.sum(),okz.mean(),'최선',mz.max(),'바꾼 관',sorted((Z[mz==mz.max()]!=np.array(now)).sum(1)))
s=bits.sum(1)==5; print('월10금5',s.sum(),(okz&s).sum(),(okz&s).sum()/s.sum())
for k in(3,4):
    A3=cand(k); m=np.concatenate([stat(x)[3] for x in np.array_split(A3,8)]); print(k,'관',len(A3),'최선',m.max())
print('\n== 덧붙임: 동률 풀기')
m19=np.vstack([rat,1-W[18]/W0[18]]); q=np.flatnonzero(r19==r19.max()); av=m19.mean(0)
print('19판 최솟값 동률',len(q),'여섯 배정 다 듦',set(best)<=set(q),'19판 평균 으뜸',max(av[q]),[desc(A[i]) for i in q if av[i]>av[q].max()-1e-12],'같은 여섯',{i for i in q if av[i]>av[q].max()-1e-12}==set(best))
u=np.flatnonzero(W[18]==W[18].min()); print('하굣길 가장 큰 값',64-W[18].min(),len(u))
g=17/64; r2=np.minimum(mn,(64-W[18])/17-1); b2=np.flatnonzero(r2==r2.max()); print('하굣길을 늘어난 비율로 재면 최솟값 최대',r2.max(),len(b2),'여섯 포함',set(best)<=set(b2),'같은 여섯',set(b2)==set(best))
_,Wz,rz,mz=stat(Z); q=np.flatnonzero(mz==mz.max()); az=rz.mean(0); nc=(Z!=np.array(now)).sum(1)
print('2^15 최솟값 으뜸',len(q),'관 수별',{int(k):[int((nc[q]==k).sum()),float(az[q][nc[q]==k].max())] for k in np.unique(nc[q])})
for i in q[nc[q]<=4]: print(int(nc[i]),desc(Z[i]),'월10금5' if (Z[i]==4).sum()==5 else '월금수 달라짐',rz[:,i].min(),rz[:,i].max(),az[i],'값',Wz[:18,i],'나빠지지 않음',bool(okz[i]))
i=q[nc[q]==3][0]
# 표·비트 없이 도형 거리로 다시
a=Z[i]
for (nmT,r,h),want in zip(pan,Wz[:18,i]):
    op=std if nmT=='표준' else jh; g=[]
    for d in range(5):
        s=0
        for kk in K:
            if not any(op[j][0]<=h*60<op[j][1] and a[j]!=d and F[kk].distance(P[j])<=r for j in range(n)): s+=pop[kk]
        g.append(s)
    assert max(g)==want
print('3관 배정 직접 다시 셈: 18판 모두 같음')
print('\n== 덧붙임: 요일마다 따로 볼 때 밤 18판만')
nw=(v[:18]<=base[:18,None,:]).all((0,2)); nb=(v[:18]<base[:18,None,:]).any((0,2)); wb=(W[:18]<W0[:18,None]).any(0)
print('나빠지는 요일·판 없음',nw.sum(),'그중 한 칸이라도 나아짐',(nw&nb).sum(),'그중 가장 나쁜 평일 값도 줄어듦',(nw&wb).sum())
s=[(o,c) for o,c in std]; late=[max(std[i][1],jh[i][1])>1080 for i in range(n)]
print('바꾼 관이 모두 18시 전에 닫는(두 시간표 다) 것',sum(all(not late[i] for i in mv if a[i]!=now[i]) for a in A[nw]))
print('하굣길에서 나빠지는 요일 있음',((v[18]>base[18]).any(1)&nw).sum())
print('문턱에 가까운 거리(±5m)',[(r,int((abs(dist-r)<5).sum())) for r in(1000,1500,2000)],'학교 800',int((abs(sd-800)<2).sum()))
