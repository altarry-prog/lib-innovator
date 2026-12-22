"""검증원-5(12-23 04:21): C093-01·C093-04 를 주장 문장만 보고 다시 계산.
쓰는 법: python3 이파일 <schoollib 폴더> <15072352 latest.csv.gz>   보도값은 주장 문장에 적힌 값(보도 원문은 못 엶)."""
import sys,gzip,csv,io,re
from collections import Counter,defaultdict
B,F=sys.argv[1:3]
보도=dict(경기=9.8,서울=13.6,강원=14.9,광주=15.2,대구=15.2,충북=15.6,경남=15.8,전남=17.3,인천=17.4,경북=20.2,부산=20.4,전북=20.7,충남=21.5,제주=27.1,세종=28.8,울산=29.1,대전=29.6)
짧={'충청북도':'충북','충청남도':'충남','전라북도':'전북','전라남도':'전남','경상북도':'경북','경상남도':'경남'}
def sd(x):
    x=x.strip()
    if '(' in x: return x[x.index('(')+1:x.index(')')]
    for k,v in 짧.items():
        if x.startswith(k): return v
    return x[:2]
num=lambda v:int(float((v or '0').replace(',','').strip() or 0))
def load(y,k='운영현황'):
    out={};raw=0
    for g in('초등','중학교','고등학교'):
        for r in csv.DictReader(open(f'{B}/{y}/{g}_{k}.csv',encoding='utf-8-sig')):
            raw+=1
            if r['SCHUL_CODE'] not in out: r['급']=g; out[r['SCHUL_CODE']]=r
    print(y,k,'줄',raw,'학교',len(out)); return out
R,U='LBRRY_CRQFC_RET_STAFF_FGR','LBRRY_CRQFC_UN_RET_STAFF_FGR'
def rank(v):
    s=sorted(v); return [s.index(x)+(s.count(x)+1)/2 for x in v]
def sp(a,b):
    a,b=rank(a),rank(b);m=sum(a)/len(a);n=sum(b)/len(b)
    return sum((x-m)*(y-n) for x,y in zip(a,b))/(sum((x-m)**2 for x in a)*sum((y-n)**2 for y in b))**.5
print('== C093-01')
p=[r for r in load(2026).values() if r['FOND_SC_CODE']=='공립']
print('공립',len(p),'칸>=1',sum(num(r[R])>=1 for r in p))
G=defaultdict(list)
for r in p: G[r['ATPT_OFCDC_ORG_NM']].append(r)
print('교육청',len(G)); A={};C={}
for o,rs in G.items():
    s=sd(o);A[s]=100*sum(num(r[R])>=1 for r in rs)/len(rs);C[s]=100*sum(num(r[R])>=1 or num(r[U])>=1 for r in rs)/len(rs)
assert set(A)==set(보도),set(A)^set(보도)
print('첫칸<보도',sorted(s for s in A if A[s]<보도[s]),sum(A[s]<보도[s] for s in A));print('넓힘<보도',sorted(s for s in A if C[s]<보도[s]),sum(C[s]<보도[s] for s in A))
print('0곳',[s for s in A if A[s]==0]);ks=list(보도);print('스피어만',round(sp([A[k] for k in ks],[보도[k] for k in ks]),4))
print('== C093-04')
s25=load(2025);j25=load(2025,'자료보유')
L=list(csv.DictReader(io.TextIOWrapper(gzip.open(F),encoding='utf-8-sig')));print('파일',len(L),Counter(r['평가년도'] for r in L))
nb=lambda x:re.sub(r'\s+','',x or '')
fw=lambda x:(x.split() or [''])[0]
S={c:(sd(r['ATPT_OFCDC_ORG_NM']),(r['ADRCD_NM'].split()+['',''])[1],nb(r['SCHUL_NM'])) for c,r in s25.items()}
T={i:(sd(r['행정구역']),fw(r['시군구']),nb(r['도서관명'])) for i,r in enumerate(L)}
print('시도 값',sorted({k[0] for k in S.values()}^{k[0] for k in T.values()}))
M={}
def link(key):
    a=defaultdict(list);b=defaultdict(list);done=set(M.values())
    for c,k in S.items():
        if c not in M:a[key(k)].append(c)
    for i,k in T.items():
        if i not in done:b[key(k)].append(i)
    for k,v in a.items():
        if len(v)==1 and len(b.get(k,[]))==1:M[v[0]]=b[k][0]
link(lambda k:k);n1=len(M);link(lambda k:(k[0],k[2]));print('이음',n1,len(M))
a={c for c in M if num(L[M[c]]['사서수'])>=1};b={c for c in M if num(s25[c][R])>=1};print('사서수>=1',len(a),'칸>=1',len(b),'둘다',len(a&b))
q=[c for c in M if s25[c]['FOND_SC_CODE']=='공립'];d={}
for s in 보도:
    z=[c for c in q if S[c][0]==s];d[s]=round(100*sum(num(L[M[c]]['사서수']) for c in z)/len(z)-보도[s],2)
print('차이',d,'4안',sum(abs(v)<=4 for v in d.values()))
for g in('초등','중학교','고등학교'):
    z=[c for c in q if S[c][0]=='서울' and s25[c]['급']==g];print('서울',g,len(z),sum(num(L[M[c]]['사서수']) for c in z),sum(num(s25[c][R]) for c in z))
ok=n=0;ok2=0
for c in M:
    x=num(L[M[c]]['장서수']);y=num(j25[c]['SUMCNT']) if c in j25 else None
    if y is None: continue
    n+=1; ok+= abs(x-y)<=.1*y; ok2+=abs(x-y)<=.1*max(x,y)
print('장서 10%',n,ok,round(100*ok/n,2),ok2,round(100*ok/len(M),2))
