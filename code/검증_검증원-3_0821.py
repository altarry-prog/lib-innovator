"""검증원-3 (2026-12-23 08:21): 주장 문장과 원천만 보고 따로 셈. C088-20·23, C112-01~03. 이름·주소·좌표는 찍지 않는다."""
import csv,gzip,re,hashlib,math,itertools
from collections import defaultdict,Counter
R='/home/claude/'
PAT=re.compile(r'(\S+)\s+(산\s*)?(\d+)(?:-(\d+))?')
def d8(s): 
    s=re.sub(r'\D','',s or ''); return s[:8] if len(s)>=8 else ''
def key(a):
    m=PAT.search(a)
    if not m: return re.sub(r'\s','',a)
    w,s,b,c=m.groups(); c='' if not c or int(c)==0 else '-'+c
    return f"{w} {'산' if s else ''}{b}{c}"
for nm,f in (('영화관','movie_theaters'),('공연장','performance_halls')):
    rows=list(csv.DictReader(open(f'{R}gov-lib-data/data/localdata-{f}/list.csv',encoding='utf-8-sig')))
    use=[];drop=Counter()
    for r in rows:
        st=r['SALS_STTS_CD'].strip();c=d8(r['CLSBIZ_YMD']);l=d8(r['LCPMT_YMD'])
        if st=='05': drop['05']+=1;continue
        if st not in('01','02') and not c: drop['폐업일 빔']+=1;continue
        if not l: drop['인허가일 빔(셈에는 닫힌 줄)']+=1
        use.append((r['OPN_ATMY_GRP_CD'],key(r['LOTNO_ADDR']),l,c,r))
    def op(D):
        g=defaultdict(list)
        for s,k,l,c,r in use:
            if l and l<=D and (not c or c>D): g[s,k].append((l,r))
        return g
    A,B=op('20231231'),op('20251231')
    closed={k for k in A if k not in B}
    print(nm,'줄',len(rows),'뺌',dict(drop),'후보',len(A),'닫음',len(closed),'기저%.4f'%(len(closed)/len(A)))
    n=math.ceil(len(A)/10); cnt=Counter(s for s,_ in A)
    h=lambda k:hashlib.sha256(f'P112|{nm}|{k[0]} {k[1]}'.encode()).hexdigest()
    first={k:int(min(x[0] for x in v)) for k,v in A.items()}
    def size(k):
        if nm=='영화관': return len(A[k])
        t=sum(float(x[1]['FCLT_SCL'].replace(',','') or 0) for x in A[k]); return t if t else math.inf
    for t,fn in {'많은':lambda k:-cnt[k[0]],'새로':lambda k:-first[k],'오래된':lambda k:first[k],'작은':size}.items():
        o=sorted(A,key=lambda k:(fn(k),h(k)));print(' ',t,sum(k in closed for k in o[:n]),'/',n)
    cb=Counter(s for s,_ in B); o1={s for s in cnt if cnt[s]==1}
    print('  하나뿐',len(o1),sum(v==1 for v in cb.values()),'하나->0',sum(cb[s]==0 for s in o1))

L=list(csv.DictReader(gzip.open(R+'culture-standard/data/lbrry/latest.csv.gz','rt',encoding='utf-8-sig')))
P=[r for r in L if r['LBRRY_SE']=='공공도서관']
E=[r for r in P if (r['RDNMADR'].split()+['',''])[1]=='의정부시']
def hv(a,b):
    p,q,x,y=(math.radians(float(v)) for v in(a['LATITUDE'],b['LATITUDE'],a['LONGITUDE'],b['LONGITUDE']))
    return 2*6371*math.asin(math.sqrt(math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin((y-x)/2)**2))
N=[r['LBRRY_NM'] for r in E]; n=len(E); D=[[hv(a,b) for b in E] for a in E]
def off(r):
    s=re.split('국가지정|법정공휴일',r['CLOSE_DAY'])[0]
    return frozenset(re.findall('매주([월화수목금토일])',s) or [s.strip('+ ')[0]])
pre=[off(r) for r in E]
pairs={tuple(sorted((i,min((j for j in range(n) if j!=i),key=lambda j:D[i][j])))) for i in range(n)}
W=set('월화수목금')
def ev(o):
    same=[p for p in pairs if o[p[0]]&o[p[1]]&W]; ds=[]
    for i in range(n):
        for w in o[i]&W: ds.append(min((D[i][j] for j in range(n) if w not in o[j]),default=math.inf))
    return len(same),[N[a]+'-'+N[b] for a,b in same],round(max(ds),4),round(sum(ds)/len(ds),4),len(ds),{w:sum(w not in x for x in o) for w in '월금'}
print(n,[(N[i],''.join(pre[i]),E[i]['REFERENCE_DATE']) for i in range(n)],'쌍',len(pairs))
print('전',ev(pre))
mv=lambda T:[frozenset('금') if any(t in N[i] for t in T) else pre[i] for i in range(n)]
print('뒤',ev(mv(['과학','미술','영어'])))
for T in itertools.combinations(['과학','미술','영어','음악','정보'],2): print(T,ev(mv(T))[:4:1])
for sg in('해운대구','송파구'):
    q=[r for r in P if sg in r['RDNMADR'].split()[:3]]
    print(sg,len(q)); [print('  ',r['LBRRY_NM'],'|',r['CLOSE_DAY']) for r in q]
