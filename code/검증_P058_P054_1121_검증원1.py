"""검증원 1 (2026-12-22 11:21) C058-07·08·09, C054-02·03 처음부터 다시 셈. 좌표·학교 이름은 찍지 않는다.
쓰는 법: PYTHONPATH=<pyproj·shapely·numpy> python3 이파일 <HangJeongDong_ver20261001.geojson>"""
import csv,gzip,json,re,sys,itertools,math,collections
import numpy as np, shapely
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
sys.path.insert(0,'/home/claude/lib-innovator/code')
from P044_휴관일풀기 import parse as p044   # 주장이 이름으로 가리킨 정의
R='/home/claude/'
TR=Transformer.from_crs(4326,5179,always_xy=True)
rd=lambda p:list(csv.DictReader(gzip.open(p,'rt',encoding='utf-8-sig')))
LIB=rd(R+'culture-standard/data/lbrry/latest.csv.gz'); SCH=rd(R+'culture-standard/data/school-location/latest.csv.gz')
D='월화수목금'
def mins(s):
    m=re.fullmatch(r'\s*(\d{1,2}):(\d{2})(:\d{2})?\s*',s or ''); return int(m[1])*60+int(m[2]) if m else None
def xy(r,a='LONGITUDE',b='LATITUDE'):
    try: x,y=float(r[a]),float(r[b])
    except (ValueError,TypeError): return None
    return TR.transform(x,y) if 124<=x<=132 and 33<=y<=39 else None
def span(r):
    o,c=mins(r['WEEKDAY_OPER_OPEN_HHMM']),mins(r['WEEKDAY_OPER_COLSE_HHMM'])
    return (o,c) if o is not None and c is not None else (None,None)
allday=lambda r,a,b:(lambda o,c:o is not None and o<=a and c>=b)(*span(r))
some=lambda r,a,b:(lambda o,c:o is not None and o<b and c>a)(*span(r))
night=lambda r:(lambda o,c:o is not None and o<=1200<c)(*span(r))
def sgg(r):   # 주장 문장에 적힌 규칙대로 새로 씀
    sd,sg=r['CTPRVN_NM'].strip(),r['SIGNGU_NM'].strip()
    if sg.startswith('서울특별시 '): sg=sg[6:].strip()
    sg={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(sg,sg)
    if sd=='전남광주통합특별시': sd='광주광역시' if sg in('동구','서구','남구','북구','광산구') else '전라남도'
    if sd=='인천광역시':
        if sg in('서해구','검단구'): sg='서구'
        elif sg in('제물포구','영종구','중구','동구'): sg='중동'
    t=sg.split()
    if len(t)>1 and t[0].endswith('시'): sg=t[0]
    return sd,sg
nm=lambda r:re.sub(r'\s+','',r['LBRRY_NM'])
def keep(rows,key):
    b={}
    for i,r in enumerate(rows):
        k=key(r,i)
        if k not in b or r['REFERENCE_DATE']>rows[b[k]]['REFERENCE_DATE']: b[k]=i
    return [rows[i] for i in sorted(b.values())]
PUB=[r for r in LIB if r['LBRRY_SE']=='공공도서관']
a=keep(PUB,lambda r,i:(sgg(r),nm(r)))
H=('전라남도교육청','광주광역시교육청','전남광주통합특별시교육청')
def k2(r,i):
    for h in H:
        if nm(r).startswith(h): return (sgg(r),nm(r)[len(h):])
    return i
b=keep(a,k2)
def k3(r,i):
    n=nm(r); j=n.find('교육청'); n=n[j+3:] if j>=0 else n
    return (sgg(r),n,tuple(r['RDNMADR'].split('(')[0].split()[-2:]))
PUBD=keep(b,k3)
print('겹친 줄',len(PUB),len(a),len(b),len(PUBD))
# ---- 07
def part07():
    kid=keep([r for r in LIB if r['LBRRY_SE']=='어린이도서관'],lambda r,i:(sgg(r),nm(r)))
    S0={(sgg(r),nm(r)) for r in PUBD}; kid=[r for r in kid if (sgg(r),nm(r)) not in S0]
    L=PUBD+kid; L2=[r for r in L if xy(r)]
    sc=[r for r in SCH if r['SCHOOL_SE']=='초등학교' and r['OPER_STTUS']=='운영' and xy(r) and ((r['RDNMADR'].strip() or r['LNMADR']).split() or [''])[0]!='인천광역시']
    print('어린이',len(kid),'합',len(L),'좌표',len(L2),'학교',len(sc))
    from scipy.spatial import cKDTree
    SP=np.array([xy(r) for r in sc]); LP=np.array([xy(r) for r in L2])
    ok=np.array([allday(r,900,1020) for r in L2]); P=[p044(r['CLOSE_DAY']) for r in L2]
    G='연중무휴(자료실 휴실 : 신정 명절연휴 매월 둘째 월요일)'; N='마지막 주 월+국가지정 공휴일+12월 31일(자료실 매주 월 휴관)'
    print('ㄱㄴ 줄',sum(r['CLOSE_DAY']==G for r in L2),sum(r['CLOSE_DAY']==N for r in L2))
    room=collections.Counter(r['CLOSE_DAY'] for r in L2 if re.search('자료실|열람실|공부방|학습실|종합실|열람',r['CLOSE_DAY']))
    for k,v in room.items(): p=p044(k); print('  방',v,repr(k),'매주',p['매주'],'일부',p['일부주'])
    def cnt(PP,part):
        out=[]
        for d in D:
            o=ok&np.array([not(d in p['매주'] or (part and d in p['일부주'])) for p in PP])
            dist,_=cKDTree(LP[o]).query(SP); out.append(int((dist<=800).sum()))
        return out
    def show(t,PP):
        for part in(0,1):
            c=cnt(PP,part); n=len(sc); print(t,'일부도쉼' if part else '본',c,[round(100*x/n,2) for x in c],'차',round(100*(sum(c[1:4])/3-c[0])/n,2))
    show('자료실쪽',P)
    alt={G:{'매주':set(),'일부주':set()},N:{'매주':set(),'일부주':{'월'}}}
    for t,ks in(('도서관쪽 둘',(G,N)),('ㄱ만',(G,)),('ㄴ만',(N,))):
        show(t,[alt[r['CLOSE_DAY']] if r['CLOSE_DAY'] in ks else p for r,p in zip(L2,P)])
    # 자체 풀이와 parse 비교: 매주/일부주가 단순 규칙과 어긋나는 꼴
    forms=collections.Counter(r['CLOSE_DAY'] for r in L2); diff=0
    for k,v in forms.items():
        t=re.sub(r'\d+\s*월\s*\d+\s*일|\([^)]*\)','',k); e=set(); q=set()
        for s in re.split(r'[+,，、/]|및',t):
            ds=set(re.findall(r'([월화수목금토일])요일',s))|set(re.findall(r'(?<![가-힣])([월화수목금토일])(?![가-힣])',s))|set(re.findall(r'(?<=주)([월화수목금토일])(?![가-힣])',s))
            (q if re.search('첫|둘|셋|넷|다섯|마지막|격주|\d ?주|번째|주째',s) else e).update(ds)
        q-=e; p=p044(k)
        if (e&set(D),q&set(D))!=(p['매주']&set(D),p['일부주']&set(D)): diff+=1; print('  꼴 어긋남',v,repr(k),'나',e,q,'정의',p['매주'],p['일부주'],p['까닭'])
    print('꼴',len(forms),'어긋남',diff)
# ---- 부천
def shut(r):
    s=r['CLOSE_DAY'].split('국가지정공휴일')[0]
    return {t.strip() for t in s.split('+') if t.strip() in set('월화수목금토일') and len(t.strip())==1}
B=[r for r in PUB if r['RDNMADR'].startswith('경기도 부천시')]
BS=[r for r in PUB if r['SIGNGU_NM']=='부천시']; assert [nm(r) for r in B]==[nm(r) for r in BS]
SM=[r for r in LIB if r['LBRRY_SE']=='작은도서관' and r['RDNMADR'].startswith('경기도 부천시')]
print('부천 공공',len(B),'작은',len(SM),collections.Counter(r['CLOSE_DAY'] for r in B+SM),collections.Counter(span(r) for r in B+SM))
short=lambda s:re.sub(r'\([^)]*\)|\s|작은도서관|도서관|부천시','',s)
def part089(gapfun):
    J=json.load(open(R+'bucheon-diorama/data/libraries.json'))['libraries']
    M=collections.defaultdict(list)
    for l in J:
        if l['kind']=='small' and l['founder']=='공립': M[short(l['name'])].append((l['lng'],l['lat']))
    pos=[];blank=0
    for r in SM:
        p=xy(r)
        if p is None: blank+=1; m=M[short(r['LBRRY_NM'])]; assert len(m)==1,len(m); p=TR.transform(*m[0])
        pos.append(p)
    print('작은 빈 좌표',blank,'이름 이어짐',sum(len(M[short(r['LBRRY_NM'])])==1 for r in SM))
    sc=[r for r in SCH if r['SCHOOL_SE']=='초등학교' and r['OPER_STTUS']=='운영' and (r['RDNMADR'].strip() or r['LNMADR']).startswith('경기도 부천시')]
    SP=np.array([xy(r) for r in sc]); PP=np.array([xy(r) for r in B]); QQ=np.array(pos); print('학교',len(sc),'시각 빈칸',sum(span(r)[0] is None for r in B+SM))
    dist=lambda A:np.hypot(SP[:,None,0]-A[None,:,0],SP[:,None,1]-A[None,:,1])
    dP,dQ=dist(PP),dist(QQ)
    cb=[shut(r) for r in B]; cs=[shut(r) for r in SM]
    def cnt(cl,small,T=800,f=allday,w=(900,1020),mon_drop=()):
        out=[]
        for d in D:
            o=np.array([f(r,*w) and d not in c for r,c in zip(B,cl)]); h=(dP[:,o]<=T).any(1)
            if small:
                q=np.array([f(r,*w) and d not in c for r,c in zip(SM,cs)]); h=h|(dQ[:,q]<=T).any(1)
            out.append(int(h.sum()))
        return out
    idx=lambda k:[i for i,r in enumerate(B) if k in r['LBRRY_NM']]
    def swap(ch):
        c=[set(x) for x in cb]
        for k,d0,d1 in ch:
            i=idx(k); i=[j for j in i if not(k=='역곡' and '밝은' in B[j]['LBRRY_NM'])]; assert len(i)==1 and d0 in c[i[0]],(k,i)
            c[i[0]]=(c[i[0]]-{d0})|{d1}
        return c
    for t,c in(('지금',cb),('표준',swap([('역곡','월','금'),('상동','금','월')])),('종합',swap([('오정','금','월'),('상동','금','월')]))): print(t,'넣음',cnt(c,1),'공공만',cnt(c,0))
    N=[i for i,r in enumerate(B) if night(r)]; print('20시',len(N),[ (B[i]['LBRRY_NM'],cb[i]) for i in N])
    res=[]
    for v in itertools.product('월금',repeat=len(N)):
        c=[set(x) for x in cb]
        for i,d in zip(N,v): c[i]=(c[i]-{'월','금'})|{d}
        g=max(gapfun(tuple(i for i in N if d not in c[i])) for d in '월금'); res.append((g,c))
    m=min(g for g,_ in res); best=[c for g,c in res if g==m]
    v1=[min(cnt(c,1)[0],cnt(c,1)[4]) for c in best]; v0=[min(cnt(c,0)[0],cnt(c,0)[4]) for c in best]
    print('밤 최소',m,len(best),'넣음',min(v1),max(v1),'많음/같음/적음',sum(x>51 for x in v1),sum(x==51 for x in v1),sum(x<51 for x in v1),'공공만',min(v0),max(v0))
    A=[];seen={}
    for T in(600,800,1000):
        for w in((900,1020),(840,1080)):
            for f in(allday,some):
                for s in(0,1): x=cnt(cb,s,T,f,w); A.append(x); seen.setdefault((T,s),set()).add(tuple(x))
    print(seen); print('판',len(A),'월<화수목',sum(x[0]<min(x[1:4]) for x in A),'월<금도',sum(x[0]<min(x[1:]) for x in A),'가장 늦은 개관',max(span(r)[0] for r in B+SM)/60,'가장 이른 폐관',min(span(r)[1] for r in B+SM)/60)
    ph=(dP[:,[i for i in range(len(B)) if '월' not in cb[i]]]<=800).any(1); q=[i for i in range(len(SM)) if '월' not in cs[i]]
    H=(dQ[:,q]<=800)[~ph]; base=int(ph.sum()); print('월 여는 작은',len(q))
    bits=[sum(1<<k for k in range(len(q)) if row[k]) for row in H]
    for k in range(1,6):
        v=[]
        for cb_ in itertools.combinations(range(len(q)),k):
            keepm=((1<<len(q))-1)&~sum(1<<j for j in cb_); v.append(base+sum(1 for x in bits if x&keepm))
        print(' 닫힘',k,min(v),max(v),len(v))
# ---- 54
GEO=json.load(open(sys.argv[1]))['features']
EMD=[r for r in csv.DictReader(open(R+'gov-lib-data/data/sgis/emd_2025.csv',encoding='utf-8-sig'))]
def city(c):
    E=[r for r in EMD if r['시군구'].split()[0]==c+'시']
    F=[f for f in GEO if f['properties']['sggnm'].startswith(c+'시')]; used=set(); out={}
    last=lambda f:f['properties']['adm_nm'].split()[-1]
    for i,r in enumerate(E):
        for j,f in enumerate(F):
            if j not in used and str(f['properties']['adm_cd'])==r['행정구역코드'] and last(f)==r['행정구역명']: out[i]=j; used.add(j); break
    n1=len(out)
    for i,r in enumerate(E):
        if i in out: continue
        for j,f in enumerate(F):
            if j not in used and last(f)==r['행정구역명']: out[i]=j; used.add(j); break
    pol=[transform(TR.transform,shape(F[out[i]]['geometry'])) for i in out]; pop=np.array([int(float(E[i]['인구'])) for i in out])
    return pol,pop,(len(E),n1,len(out))
def near(pol,P): return np.array([[shapely.distance(g,shapely.Point(p))<=1500 for p in P] for g in pol])
def gapper(nr,pop):
    c={}
    def g(open_):
        if open_ not in c: c[open_]=int(pop[~nr[:,list(open_)].any(1)].sum()) if open_ else int(pop.sum())
        return c[open_]
    return g
def summarize(cnt,now):
    T=sum(cnt.values()); lo=sum(v for k,v in cnt.items() if k<now); eq=cnt.get(now,0)
    it=sorted(cnt.items()); 
    def at(q):
        s=0
        for k,v in it:
            s+=v
            if s>q: return k
    med=(at((T-1)//2)+at(T//2))/2
    return f'배정 {T:,} 지금 {now:,} 작음 {100*lo/T:.4f}% 같음 {100*eq/T:.4f}% 중앙 {med:,.0f} 최소 {it[0][0]:,}'
def shuffle(labels,ns,gap):
    """이름표(평일 요일 묶음) 섞기 전부. 밤에 여는 관에 붙는 이름표만 W 를 바꾸므로 나머지 관은 다항계수로 센다."""
    ks=sorted(set(labels),key=sorted); C=[labels.count(k) for k in ks]; n=len(labels); m=len(ns); cnt=collections.Counter()
    # 이름표마다 밤 관 부분집합(비트)을 차례로 고름
    full=(1<<m)-1; memo={}
    def G(mask):  # mask=그날 쉬는 밤 관
        if mask not in memo: memo[mask]=gap(tuple(ns[i] for i in range(m) if not mask>>i&1))
        return memo[mask]
    def rec(t,left,rem,closed):
        if t==len(ks)-1:
            z=bin(left).count('1')
            if z>C[t]: return
            rem2=rem+[C[t]-z]; cl=dict(closed)
            for d in ks[t]: cl[d]=cl.get(d,0)|left
            w=math.factorial(sum(rem2))
            for x in rem2: w//=math.factorial(x)
            cnt[max(G(cl.get(d,0)) for d in D)]+=w; return
        bs=[i for i in range(m) if left>>i&1]
        for z in range(min(C[t],len(bs))+1):
            for s in itertools.combinations(bs,z):
                M=sum(1<<i for i in s); cl=dict(closed)
                for d in ks[t]: cl[d]=cl.get(d,0)|M
                rec(t+1,left&~M,rem+[C[t]-z],cl)
    rec(0,full,[],{})
    tot=math.factorial(n)
    for c in C: tot//=math.factorial(c)
    assert sum(cnt.values())==tot,(sum(cnt.values()),tot)
    now=max(gap(tuple(i for i in ns if d not in labels[i])) for d in D)
    return cnt,now,tot
pol,pop,info=city('부천'); nrB=near(pol,[xy(r) for r in B]); gB=gapper(nrB,pop); print('부천 동',info,pop.sum())
lab=[frozenset(shut(r)&set(D)) for r in B]; ns=[i for i,r in enumerate(B) if night(r)]
W=lambda ns:max(gB(tuple(i for i in ns if d not in lab[i])) for d in D)
print('C054-01',summarize(*shuffle(lab,ns,gB)[:2]))
c=collections.Counter(W(x) for x in itertools.combinations(range(16),11)); print('02①',summarize(c,W(ns)))
KEY=['상동','원미','한울빛','송내','오정','별빛마루','수주','꿈여울']; n8=[]
for k in KEY:
    i=[j for j,r in enumerate(B) if k in r['LBRRY_NM']]; assert len(i)==1,(k,[B[j]['LBRRY_NM'] for j in i]); n8+=i
print('02②',summarize(*shuffle(lab,sorted(n8),gB)[:2]))
part089(gB); part07()
def part03():
    for c in '창원 화성 성남 청주 부천 남양주 천안 전주 안산 평택 안양 김해 파주 시흥 수원 용인 고양'.split():
        L=[r for r in PUBD if sgg(r)[1]==c+'시']; ad=[r for r in PUBD if ((r['RDNMADR'].strip() or r['LNMADR'] if 'LNMADR' in r else r['RDNMADR']).split()+['',''])[1]==c+'시']
        P=[p044(r['CLOSE_DAY']) for r in L]; part=sum(bool(p['일부주']&set(D)) for p in P); unk=sum(p['모름'] for p in P); nox=sum(xy(r) is None for r in L)
        print(c,'관',len(L),'주소로',len(ad),'일부주',part,'모름',unk,'좌표없음',nox,end=' ')
        if part: print(); continue
        L2=[(r,p) for r,p in zip(L,P) if xy(r)]
        pol,pop,info=city(c); g=gapper(near(pol,[xy(r) for r,_ in L2]),pop)
        lb=[frozenset(p['매주']&set(D)) for _,p in L2]; ns=[i for i,(r,_) in enumerate(L2) if night(r)]
        tot=math.factorial(len(lb))
        for v in collections.Counter(lb).values(): tot//=math.factorial(v)
        print('밤',len(ns),info,{''.join(sorted(k)):v for k,v in collections.Counter(lb).items()},f'배정 {tot:,}',flush=True)
        if tot>3e6 or c=='수원':
            nr=near(pol,[xy(r) for r,_ in L2]); now=max(g(tuple(i for i in ns if d not in lb[i])) for d in D)
            for seed in(54,1,2):
                rng=np.random.default_rng(seed); lo=eq=0
                for _ in range(20000):
                    p=rng.permutation(len(lb)); w=max(g(tuple(i for i in ns if d not in lb[p[i]])) for d in D); lo+=w<now; eq+=w==now
                print('   무작위',seed,now,lo/200,eq/200,flush=True)
        if tot<3e8 : print('   모두',summarize(*shuffle(lb,ns,g)[:2]),flush=True)
part03()
