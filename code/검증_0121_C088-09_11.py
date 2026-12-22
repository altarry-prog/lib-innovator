import csv,gzip,json,math,re
H='/home/claude/lib-innovator/'
W='월화수목금'
rows=[r for r in csv.DictReader(gzip.open('/home/claude/culture-standard/data/lbrry/latest.csv.gz','rt',encoding='utf-8-sig')) if r['LBRRY_SE']=='공공도서관']
for n,r in enumerate(rows): r['n']=n
def key(r):
    a=r['CTPRVN_NM'].strip(); b=r['SIGNGU_NM'].replace('\u3000','').strip()
    if b.startswith('서울특별시 '): b=b[6:].strip()
    b={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(b,b)
    if a=='전남광주통합특별시': a='광주광역시' if b in('동구','서구','남구','북구','광산구') else '전라남도'
    if a=='인천광역시':
        if b in('서해구','검단구'): b='서구'
        if b in('제물포구','영종구','중구','동구'): b='중구+동구'
    m=re.match(r'(\S+시) \S+구$',b)
    return a,(m[1] if m else b)
for r in rows: r['k']=key(r); r['N']=re.sub(r'\s','',r['LBRRY_NM'])
def dedup(R,f):
    best={}
    for r in R:
        g=f(r); g=('u',r['n']) if g is None else g
        if g not in best or r['REFERENCE_DATE']>best[g]['REFERENCE_DATE']: best[g]=r
    return sorted(best.values(),key=lambda r:r['n'])
c=[len(rows)]
R=dedup(rows,lambda r:(r['k'],r['N'])); c.append(len(R))
def f2(r):
    for h in('전라남도교육청','광주광역시교육청','전남광주통합특별시교육청'):
        if r['N'].startswith(h): return r['k'],r['N'][len(h):]
R=dedup(R,f2); c.append(len(R))
def f3(r):
    N=r['N']; i=N.find('교육청'); s=N
    if i>=0 and not N[i+3:].startswith('소속') and N[i+3:] not in('','도서관'): s=N[i+3:]
    return r['k'],s,tuple(r['RDNMADR'].split('(')[0].split()[-2:])
R=dedup(R,f3); c.append(len(R)); print('줄 수',c)
T={r['꼴']:r for r in csv.DictReader(open(H+'lab/board/P044/휴관일_풀기표_v1.csv',encoding='utf-8-sig'))}
def fl(x):
    try: return float(x)
    except: return 0.
C={}; nof=0
for r in R:
    la,lo=fl(r['LATITUDE']),fl(r['LONGITUDE'])
    if not(33<=la<=39 and 124<=lo<=132): continue
    t=T.get(r['CLOSE_DAY']) or T.get(r['CLOSE_DAY'].strip())
    if t is None: nof+=1; t={'매주 요일':'','일부 주 요일':'','모름':'x'}
    d=frozenset(x for x in t['매주 요일'] if x in W); unk=bool(t['모름'].strip())
    if unk: d=frozenset()
    mv=not('교육' in r['OPER_INSTITUTION_NM']+'|'+r['INSTT_NM']) and not unk and not t['일부 주 요일'].strip() and len(d)==1
    C.setdefault(r['k'],[]).append(dict(nm=r['LBRRY_NM'].strip(),n=r['n'],la=la,lo=lo,d=d,mv=mv))
print('좌표 있는 관',sum(map(len,C.values())),'시군구',len(C),'풀기표에 없음',nof)
def hav(a,b):
    p,q=math.radians(a['la']),math.radians(b['la'])
    h=math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(math.radians(b['lo']-a['lo'])/2)**2
    return 2*6371*math.asin(min(1,math.sqrt(h)))
G={}
for k,L in C.items():
    L.sort(key=lambda x:(x['nm'],x['n'])); n=len(L)
    near=[sorted((j for j in range(n) if j!=i),key=lambda j:(hav(L[i],L[j]),j)) for i in range(n)]
    G[k]=dict(L=L,near=near,pairs=sorted({tuple(sorted((i,near[i][0]))) for i in range(n) if near[i]}),mv=[i for i in range(n) if L[i]['mv']],now=[x['d'] for x in L])
same=lambda g,D:sum(bool(D[a]&D[b]) for a,b in g['pairs'])
allc=lambda D:sum(all(w in d for d in D) for w in W)
def tool(g,D,cap,days):
    D=list(D); moved=[]
    while len(moved)<cap:
        best=None
        for i in g['mv']:
            if i in moved: continue
            for w in days:
                if w in D[i]: continue
                E=D[:]; E[i]=frozenset(w)
                s=(allc(E),same(g,E),max(sum(v in d for d in E) for v in W),W.index(w),g['L'][i]['nm'],i)
                if best is None or s<best: best=s
        if best is None or best[:2]>=(allc(D),same(g,D)): break
        D[best[5]]=frozenset(W[best[3]]); moved.append(best[5])
    return D,len(moved)
hit=lambda g,D,i:sum(bool(D[a]&D[b]) for a,b in g['pairs'] if i in(a,b))
def b2(g,D,cap,days):
    D=list(D); left=set(g['mv']); m=0
    while m<cap:
        c=[(-hit(g,D,i),i) for i in left if hit(g,D,i)]
        if not c: break
        h,i=min(c); left.discard(i); o=[]
        for w in days:
            if w in D[i]: continue
            E=D[:]; E[i]=frozenset(w); o.append((hit(g,E,i),W.index(w)))
        if o and min(o)[0]<-h: D[i]=frozenset(W[min(o)[1]]); m+=1
    return D,m
def b1(g,D,cap,days,m0,skipcount=False):
    D0=list(D); D=list(D); ds=[w for w in days if w!=m0]; m=0; t=0
    for i in sorted(g['mv'],key=lambda i:(-hit(g,D0,i),i)):
        if m>=cap or not ds: break
        w=ds[t%len(ds)]
        if w in D[i]:
            if skipcount: t+=1
            continue
        D[i]=frozenset(w); t+=1; m+=1
    return D,m
def ra(g,D):
    v=[sum(w not in D[j] for j in g['near'][i][:3])/len(g['near'][i][:3]) for i in range(len(D)) for w in W if w in D[i] and g['near'][i]]
    return sum(v)/len(v) if v else None
# ---- C088-09
S=[(r['시도'],r['시군구']) for r in csv.DictReader(open(H+'lab/board/P050/P050_규칙D_월요일전관휴관_층.csv',encoding='utf-8-sig'))]
t=[0]*6; zero=[]; one=[]; mx=0
for k in S:
    g=G[k]; D,m=tool(g,g['now'],999,'월금'); s=same(g,D)
    for z,v in enumerate((len(g['L']),len(g['mv']),len(g['pairs']),sum('월' in g['now'][a]&g['now'][b] for a,b in g['pairs']),m,s)): t[z]+=v
    if s==0: zero.append(k)
    if not g['pairs']: one.append(k)
    mx=max(mx,m)
print('09: 관·옮길수·쌍·월요일쌍·옮긴·남은',t,'0인 곳',len(zero),'처음부터 쌍 없음',one,'최대 옮김',mx)
# ---- 표본을 직접 뽑아 문제 파일과 견줌
Q=json.load(open(H+'출품/시연/휴관일-나눔/채점/둘째_문제.json')); P={}
def md(g):
    c=[sum(w in g['now'][i] for i in g['mv']) for w in W]; return W[c.index(max(c))]
for k,g in G.items():
    if len(g['mv'])<4: continue
    m=md(g); M=sum(m not in g['now'][i] for i in g['mv'])
    if M>=2: P[k]=('가',m,''.join(w for w in W if any(w in g['now'][i] for i in g['mv'])),M)
for k,g in G.items():
    if len(g['mv'])<4 or k in P or k in S: continue
    ms=set(g['mv'])
    if any(g['now'][a]&g['now'][b] and (a in ms or b in ms) for a,b in g['pairs']):
        m=md(g); P[k]=('나',m,''.join(w for w in W if w in {m,'금'}|({'월'} if m=='금' else set())),max(1,len(ms)//3))
q={tuple(k.split(' ',1)):v for k,v in Q.items()}
print('표본 수',[sum(v[0]==x for v in P.values()) for x in'가나'],'상한 합',[sum(v[3] for v in P.values() if v[0]==x) for x in'가나'],'문제 파일과 다름',
 [(k,P.get(k),q.get(k)) for k in set(P)|set(q) if k not in P or k not in q or P[k]!=(q[k]['표본'],q[k]['몰린요일'],q[k]['쓰는요일'],q[k]['상한']) or [G[k]['L'][i]['nm'] for i in G[k]['mv']]!=q[k]['옮길수있는관']])
eq=lambda a,b:a is not None and b is not None and abs(a-b)<=1e-9
for x in'가나':
    z=dict.fromkeys(['지금쌍','시작쌍','도구쌍','ㅂ2쌍','도구옮김','ㅂ2옮김','쌍다름','라다름'],0); cmp_={}
    for k,(s,m,days,cap) in P.items():
        if s!=x: continue
        g=G[k]; st=[frozenset(m) if i in g['mv'] else d for i,d in enumerate(g['now'])] if s=='가' else g['now']
        A,a=tool(g,st,cap,days); B,b=b2(g,st,cap,days)
        z['지금쌍']+=same(g,g['now']); z['시작쌍']+=same(g,st); z['도구쌍']+=same(g,A); z['ㅂ2쌍']+=same(g,B); z['도구옮김']+=a; z['ㅂ2옮김']+=b
        z['쌍다름']+=same(g,A)!=same(g,B); z['라다름']+=not eq(ra(g,A),ra(g,B))
        for nm,O in(('지금',g['now']),('ㅂ1',b1(g,st,cap,days,m)[0]),('ㅂ1(건너뛸 때도 요일 넘김)',b1(g,st,cap,days,m,True)[0])):
            u,v=ra(g,A),ra(g,O); r='같음' if eq(u,v) else '나음' if u>v else '못함'
            cmp_.setdefault(nm,{}).setdefault(r,[]).append(k[1])
    print('10/11 표본',x,z); 
    for nm,v in cmp_.items(): print('   도구 대',nm,{r:len(l) for r,l in v.items()},'못한 곳',v.get('못함'))
