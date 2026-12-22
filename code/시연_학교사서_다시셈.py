# P093 둘째 시험을 시연_학교사서*.py 를 부르지 않고 다시 셈(같은 연구원이 짠 것 — 독립 검증이 아님). 합계만 찍는다.
# 쓰는 법: LIBFILE=<latest.csv.gz> python3 code/시연_학교사서_다시셈.py
import os,csv,gzip,math,re,collections as C
import numpy as np
from sklearn.linear_model import LogisticRegression
P=os.environ.get('SCHOOLLIB','/home/claude/gov-lib-data/data/schoollib')+'/'
def f(x):
    try:return float(x)
    except:return None
def load(y):
    D={}
    for k in('초등','중학교','고등학교'):
        for t in('운영현황','이용현황','자료보유'):
            seen=set()
            for r in csv.DictReader(open(f'{P}{y}/{k}_{t}.csv',encoding='utf-8-sig')):
                c=r['SCHUL_CODE']
                if (t,c) in seen: continue
                seen.add((t,c))
                if t=='운영현황':
                    if c not in D: D[c]=dict(r,급=k)
                elif c in D and D[c]['급']==k: D[c][t]=r
    return D
Y={y:load(y) for y in(2024,2025,2026)}
ret=lambda r:f(r['LBRRY_CRQFC_RET_STAFF_FGR']) or 0
stu=lambda r:f(r['자료보유']['PBAN_YR_ALL_STDNT_FGR']) or 0
loan=lambda r:f(r['이용현황']['DATA1'])
SI=[('서울','서울'),('부산','부산'),('대구','대구'),('인천','인천'),('대전','대전'),('울산','울산'),('세종','세종'),('경기','경기'),('강원','강원'),('충청북','충북'),('충청남','충남'),('전북','전북'),('(광주)','광주'),('(전남)','전남'),('경상북','경북'),('경상남','경남'),('제주','제주')]
sd=lambda o:next(v for k,v in SI if k in o)
ns=lambda s:re.sub(r'\s','',s)
L=list(csv.DictReader(gzip.open(os.environ['LIBFILE'],'rt',encoding='utf-8-sig')))
fw=lambda s,i:(s.split()+['']*3)[i]
link={}
for full in(1,0):
    a=C.defaultdict(list);b=C.defaultdict(list)
    for c,r in Y[2025].items():
        if c not in link: a[(sd(r['ATPT_OFCDC_ORG_NM']),fw(r['ADRCD_NM'],1) if full else '',ns(r['SCHUL_NM']))].append(c)
    for r in L: b[(r['행정구역'],fw(r['시군구'],0) if full else '',ns(r['도서관명']))].append(f(r['사서수']))
    for k,v in a.items():
        if len(v)==1 and len(b.get(k,[]))==1: link[v[0]]=b[k][0]
print('이음',len(link))
def pool(y):
    A,B=Y[y],Y[y+1]
    return sorted(c for c,r in A.items() if ret(r)==0 and (f(r['LBRRY_FGR'])or 0)>=1 and stu(r)>=1 and c in B and link.get(c)==0)
def X(y,cs):
    A=Y[y];g=C.defaultdict(list);h=C.defaultdict(list)
    for r in A.values():
        g[r['ADRCD_CD'][:5]].append(ret(r)>=1);h[r['ATPT_OFCDC_ORG_NM'],r['급']].append(ret(r)>=1)
    med=np.median([loan(A[c]) for c in cs if loan(A[c]) is not None]);o=[]
    for c in cs:
        r=A[c];s=stu(r);l=loan(r)
        o.append([math.log(s),math.log1p(med if l is None else l)]+[math.log1p((f(v)or 0)/s) for v in(r['자료보유']['SUMCNT'],r['PRTI_DTA_PHS_CST'],r['PRTI_LBRRY_OPER_CST'])]+[(f(r['LBRRY_CRQFC_UN_RET_STAFF_FGR'])or 0)>=1,r['FOND_SC_CODE']=='공립']+[r['LCTN_SC_CODE']==v for v in('02','03','04')]+[r['급']=='중학교',r['급']=='고등학교',np.mean(g[r['ADRCD_CD'][:5]]),np.mean(h[r['ATPT_OFCDC_ORG_NM'],r['급']])])
    return np.array(o,float)
tr,te=pool(2024),pool(2025)
new=lambda y,cs:np.array([ret(Y[y+1][c])>=1 for c in cs],int)
yt,ye=new(2024,tr),new(2025,te);xt=X(2024,tr);mu,sdv=xt.mean(0),xt.std(0)
m=LogisticRegression(max_iter=2000).fit((xt-mu)/sdv,yt);p=m.predict_proba((X(2025,te)-mu)/sdv)[:,1]
back=[int(c in Y[2024] and ret(Y[2024][c])>=1) for c in te]
def hit(ix,key):
    g=C.defaultdict(list)
    for i in ix:g[Y[2025][te[i]]['ATPT_OFCDC_ORG_NM']].append(i)
    H=set()
    for v in g.values():
        n=sum(ye[i] for i in v);H|={i for i in sorted(v,key=lambda i:(key(i),te[i]))[:n] if ye[i]}
    return H
R=[Y[2025][c] for c in te];A=range(len(te));inf=math.inf
hi=lambda i:-loan(R[i]) if loan(R[i]) is not None else inf
lo=lambda i:loan(R[i]) if loan(R[i]) is not None else inf
print('후보',len(tr),yt.sum(),len(te),ye.sum())
for n,k in(('학생',lambda i:-stu(R[i])),('적은',lo),('많은',hi),('되돌리기',lambda i:(-back[i],-stu(R[i]))),('주',lambda i:(-back[i],-p[i])),('곁',lambda i:-p[i])):print(n,len(hit(A,k)),round(len(hit(A,k))/ye.sum(),4))
f0=[i for i in A if te[i] in Y[2024] and ret(Y[2024][te[i]])==0]
print('처음',len(f0),sum(ye[i] for i in f0),[len(hit(f0,k)) for k in(lambda i:-stu(R[i]),lo,hi,lambda i:-p[i])])
h1,h0=hit(A,lambda i:(-back[i],-p[i])),hit(A,lambda i:(-back[i],-stu(R[i])))
sg=sorted({r['ADRCD_CD'][:5] for r in R});G=np.zeros((len(sg),3));ix={s:i for i,s in enumerate(sg)}
for i in A:G[ix[R[i]['ADRCD_CD'][:5]]]+=[i in h1,i in h0,ye[i]]
q=np.random.default_rng(93);d=[]
for _ in range(1000):
    z=G[q.integers(0,len(sg),len(sg))].sum(0);d.append((z[0]-z[1])/z[2])
print('묶음',len(sg),100*np.percentile(d,[2.5,97.5]),'5%p 이상인 뽑기 몫',np.mean(np.array(d)>=.05))
