"""검증원 6 (2026-12-22 0921): C035-11, C035-10 을 주장 문장(+C035-09 정의)과 원천만 보고 새로 계산.
인자 --own : 핵심명에서 떼는 시군구 이름을 그 도서관 자기 시군구로만(기본은 목록 전체에서 가장 긴 것)."""
import csv,gzip,re,sys,collections as C
G='/home/claude/gov-lib-data/data/';OWN='--own' in sys.argv
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
W=rd(G+'g2b_culture/works.csv')
for r in W:
    m=re.search(r'ctrtNo=([^&]*)',r['cntrctDtlInfoUrl']);o=re.search(r'ctrtChgOrd=([^&]*)',r['cntrctDtlInfoUrl'])
    r['no'],r['ord']=m.group(1),o.group(1)
P=C.defaultdict(list)
for r in W:P[r['no'],r['ord']].append(r)
nos={r['no'] for r in W}
print('## C035-11',len(W),len(P),len(nos),round(len(W)/len(nos),3))
for c in('cntrctDate','cntrctCnclsDate'):
    v=[r[c] for r in W if r[c]];print(c,min(v),max(v),'빈칸',len(W)-len(v))
D=[v for v in P.values() if len(v)>1];print('겹친 쌍',len(D),'남는 줄',sum(len(v)-1 for v in D))
print(C.Counter('섞임' if len({r['rgstDt'][:4]>='2025' for r in v})==2 else '모두2025+' if v[0]['rgstDt'][:4]>='2025' else '모두전' for v in D),'rgst 빈칸',sum(not r['rgstDt'] for r in W))
# --- 사업
ct=C.defaultdict(list)
for v in P.values():ct[v[0]['no']].append(v[0])
STR=re.compile('리모델링|증축|대수선|개보수|개축|재건축|리뉴얼|환경개선')
SCH=re.compile('학교|대학|교대|캠퍼스|유치원|교육대');AB=re.compile(r'[가-힣](초|중|고|여중|여고)\s*(도서관|체육관|급식|및|,|\s)')
E=[]
for no,v in ct.items():
    v.sort(key=lambda r:int(r['ord'] or 0));r=dict(v[-1]);r['yr']=v[0]['cntrctCnclsDate'][:4]
    f=(r['dminsttList'].split('],[')[0].strip('[]').split('^')+['','',''])[2]
    r['dm']=f;n,i=r['cnstwkNm'],r['cntrctInsttNm']
    if any(SCH.search(x) for x in(n,i,f)) or AB.search(n) or('교육지원청' in i and '도서관' not in f) or '작은도서관' in n or not STR.search(n):continue
    E.append(r)
g=C.defaultdict(list)
for r in E:g[(r['cntrctInsttNm'],r['cnstwkNm']) if r['lngtrmCtnuDivNm'] in('장기','계속비') else r['no']].append(r)
amt=lambda v:max(float(r['totCntrctAmt'] or 0) for r in v)
B=[v for v in g.values() if amt(v)>=5e8]
print('## C035-10 계약',len(E),'사업',len(g),'5억+',len(B),'10억+',sum(amt(v)>=1e9 for v in g.values()),'합',sum(float(r['thtmCntrctAmt'] or 0) for r in E))
# --- 지명
FULL={'서울특별시':'서울','부산광역시':'부산','대구광역시':'대구','인천광역시':'인천','광주광역시':'광주','대전광역시':'대전','울산광역시':'울산','세종특별자치시':'세종','경기도':'경기','강원특별자치도':'강원','강원도':'강원','충청북도':'충북','충청남도':'충남','전북특별자치도':'전북','전라북도':'전북','전라남도':'전남','경상북도':'경북','경상남도':'경남','제주특별자치도':'제주','제주도':'제주'}
MG='전남광주통합특별시';GJ={'동구','서구','남구','북구','광산구'}
CODE=dict(zip('11 26 27 28 29 30 31 36 41 43 44 46 47 48 50 51 52'.split(),'서울 부산 대구 인천 광주 대전 울산 세종 경기 충북 충남 전남 경북 경남 제주 강원 전북'.split()))
def norm(sido,sg):
    t=sg.replace('\u3000',' ').split()
    t=[x for x in t if x not in FULL]
    if not t or not re.search('[시군구]$',t[0]) or t[0]==MG:return None
    s=t[0]
    if sido in(MG,'전남광주'):sd='광주' if s in GJ else '전남'
    else:sd=FULL.get(sido,sido if sido in FULL.values() else None)
    return (sd,s) if sd else None
std=[r for r in csv.DictReader(gzip.open('/home/claude/culture-standard/data/lbrry/latest.csv.gz','rt',encoding='utf-8-sig')) if r['LBRRY_SE']=='공공도서관']
bd=rd(G+'building/library_building.csv')
Z=set()
for r in std:Z.add(norm(r['CTPRVN_NM'],r['SIGNGU_NM']))
for r in bd:Z.add(norm(r['시도'],r['시군구']))
for r in rd(G+'unified/by_sigungu.csv'):
    c,s=r['시군구코드'],r['시군구']
    if len(c)==5 and c[-1]=='0' and s[-1:] in tuple('시군구') and s not in FULL and s!=MG:
        Z.add((('광주' if s in GJ else '전남') if c[:2]=='12' else CODE.get(c[:2]),s))
Z.discard(None);Z={z for z in Z if z[0]}
N=C.defaultdict(set)
for a,b in Z:N[b].add(a)
print('시군구 목록',len(Z))
rx=re.compile('(?<![가-힣])('+'|'.join(sorted(N,key=lambda x:(-len(x),x)))+')')
def sidos(t):
    s={v for k,v in FULL.items() if k in t}
    if MG in t:s|={'광주','전남'}
    return s
def pick(t):
    for m in rx.finditer(t):
        a=N[m.group(1)]
        if len(a)>1:a=a&sidos(t)
        if len(a)==1:return(next(iter(a)),m.group(1))
    return None
COMMON={x+'도서관' for x in'공공 중앙 어린이 시립 군립 구립 도립 교육 영어 기적의 대표 작은 공립 청소년 시민'.split()}|{'평생학습관'}
SP=sorted(set(FULL)|set(FULL.values())|{MG},key=len,reverse=True)
def cut(s,L):
    for x in L:
        if s.startswith(x):return s[len(x):]
    return s
stem=lambda b:[b]+([b[:-1]] if len(b)>2 else [])
ALL=sorted({x for b in N for x in stem(b)},key=lambda x:(-len(x),x))
LN=C.defaultdict(set)
for r in std:
    z=norm(r['CTPRVN_NM'],r['SIGNGU_NM'])
    if not z:continue
    f=re.sub(r'\s','',r['LBRRY_NM']);h=len(f)//2
    one=f[:h] if len(f)%2==0 and f[:h]==f[h:] else f
    c=cut(cut(cut(cut(f,SP),['교육청']),stem(z[1]) if OWN else ALL),['광역시립','특별시립','시립','구립','군립','도립','립'])
    for x in{one,c}:
        if len(x)>=4 and x not in COMMON:LN[x].add(z)
def lib(t3,name):
    s=set().union(*map(sidos,t3));n=re.sub(r'\s','',name);h=[]
    for x,z in LN.items():
        if x in n:
            y={a for a in z if a[0] in s} if s else z
            if len(y)==1:h.append((len(x),x,next(iter(y))))
    if not h:return None
    m=max(h)[0];t={a[2] for a in h if a[0]==m}
    if len(t)>1:print('동점',name,t)
    return max(h)[2]
res={}
for v in B:
    r=min(v,key=lambda r:(r['yr'],r['no']));t3=[r['dm'],r['cntrctInsttNm'],r['cnstwkNm']]
    k=5;z=None
    for i,t in enumerate(t3,1):
        z=pick(t)
        if z:k=i;break
    if not z:
        z=lib(t3,t3[2]);k=4 if z else 5
    res[frozenset(x['no'] for x in v)]=(k,z,t3)
print('단계',sorted(C.Counter(x[0] for x in res.values()).items()))
bz=C.defaultdict(list)
for r in bd:
    z=norm(r['시도'],r['시군구'])or(r['시도'],r['시군구']);bz[z].append(r['사용승인연도'])
old={k:sum(1 for y in v if y.strip() and int(y)<=1996) for k,v in bz.items()}
hit={x[1] for x in res.values()}
O=[k for k in old if old[k]];Y=[k for k in old if not old[k]]
o0=[k for k in O if k not in hit];y0=[k for k in Y if k not in hit]
print('옛',len(O),sum(old.values()),'0건',len(o0),sum(old[k] for k in o0),'| 견줌',len(Y),len(y0))
print('건물 밖 배정',sorted({z for z in hit if z and z not in bz}))
# --- 명단 양방향
L={frozenset(re.split(r'\s*;\s*',r['계약번호'])):(int(r['단계_C035-10']),(r['시도'],r['시군구'])) for r in rd('/home/claude/lib-innovator/lab/board/P035/P035_배정단계.csv')}
print('명단',len(L),'내것만',len(set(res)-set(L)),'명단만',len(set(L)-set(res)))
for k in set(res)&set(L):
    a=res[k];b=L[k]
    if a[0]!=b[0] or (a[1] or('',''))!=b[1]:print('다름',sorted(k),a,b)
