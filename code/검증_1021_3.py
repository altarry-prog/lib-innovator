"""검증원 3 (2026-12-22 10:17 바퀴): C058-04·05·06, C054-05·06 을 주장 문장과 원천만 보고 다시 계산.
연구원 스크립트·P044_휴관일풀기.py 는 열지 않고 휴관일 풀이를 따로 짰다(C044-01 문장의 줄 수로 맞춰 봄).
쓰는 법: python3 검증_1021_3.py <경계 geojson> [부분: 58 5405 5406]   합계만 찍는다(좌표·관별·학교별 표 없음)."""
import sys, re, json, itertools, collections, math
import numpy as np, pandas as pd, pyproj, shapely
from shapely.geometry import shape
from shapely.ops import transform
PUB='/home/claude/pub/'
rd=lambda p: pd.read_csv(p,dtype=str,keep_default_na=False,encoding='utf-8-sig')
L=rd(PUB+'culture-standard/data/lbrry/latest.csv.gz'); S=rd(PUB+'culture-standard/data/school-location/latest.csv.gz')
TR=pyproj.Transformer.from_crs(4326,5179,always_xy=True)
def xy(lat,lon):
    a=pd.to_numeric(lat,errors='coerce').to_numpy(float); o=pd.to_numeric(lon,errors='coerce').to_numpy(float)
    x,y=TR.transform(o,a); bad=~(np.isfinite(a)&np.isfinite(o)&(a>30)&(a<40)); x=np.array(x);y=np.array(y);x[bad]=np.nan;y[bad]=np.nan
    return np.c_[x,y]
def hm(s):
    m=re.fullmatch(r'\s*(\d{1,2}):(\d{2})(?::\d{2})?\s*',s); return int(m[1])*60+int(m[2]) if m else None
DAYS='월화수목금토일'; HAND=True
# ---------- 휴관일 풀이(내가 따로 짠 것) ----------
ORD=[('첫째|첫번째|첫 번째',1),('둘째|두번째|두 번째',2),('셋째|세째|세번째|세 번째',3),('넷째|네번째|네 번째',4),('다섯째',5)]
def weeks(t):
    w=set()
    for p,n in ORD:
        if re.search(p,t): w.add(n)
    if '마지막' in t: w|={4,5}
    m=re.search(r'([1-5](?:[+·,][1-5])*)\s*주',t)
    if m: w|={int(c) for c in re.findall('[1-5]',m[1])}
    if '격주' in t: w.add(0)     # 몇째 주인지 모름
    return w
def parse(s):
    """→ (매주 쉬는 요일 set, 일부 주 {요일:주 set}, 모름)"""
    if re.search('공사|운영중단|휴관중',s): return set(),{},True
    if s.startswith('매주 월요일(단, 둘째, 넷째 월요일 제외)'): return set(),{'월':{1,3,5}},False
    # 아래 두 꼴(1줄씩)은 도서관과 자료실의 휴관이 달라 문장만으로 못 정한다. HAND=True 는 C044-01 의 줄 수(월 매주 777·일부 212, 일 매주 194)와 맞는 읽기
    if s.startswith('연중무휴(자료실'): return set(),({'월':{2}} if HAND else {}),False
    if s.startswith('마지막 주 월') and '자료실 매주 월' in s: return ({'월'},{},False) if HAND else (set(),{'월':{4,5}},False)
    if s.startswith('연중무휴'): return set(),{},False
    t=re.sub(r'자료실\(([^()]*)\)',r'\1',s)                       # 자료실 괄호만 푼다
    t=re.sub(r'([월화수목금토일])(?:요일)?\(([^()]*주[^()]*)\)',lambda m:re.sub(r'[+·,]','∥',m[2])+'@'+m[1]+'요일',t)
    for _ in range(3): t=re.sub(r'\([^()]*\)|「[^」]*」','',t)
    t=re.sub(r'\d+\s*월\s*\d+\s*일|\d+\.\d+\.?','',t)
    t=re.sub(r'법정공휴일과 겹치는 일요일|명절 연휴와 이어지는 토·일|(?:과\s*)?일요일을?\s*제외\s*한?','+',t)
    t=t.replace('주말','토+일')
    wk,pt,carry=set(),{},set()
    for k in re.split(r'[+,、/·]|및|\s\d\)|^\d\)',t):
        k=k.strip(); m=re.search(r'([월화수목금토일])요일',k)
        body=re.sub(r'매주|매월|\s','',k)
        for p,_ in ORD: body=re.sub(p.replace(' ',''),'',body)
        body=re.sub('마지막|격주|^주','',body)
        d=m[1] if m else (body if body in set(DAYS) else None)
        w=weeks(k.replace('∥','·'))
        if d is None: carry=(carry|w) if w and not re.search('공휴일|청소',k) else set(); continue
        w|=carry; carry=set()
        if w: pt.setdefault(d,set()).update(w)
        else: wk.add(d)
    for d in wk: pt.pop(d,None)
    return wk,pt,False
P=L[L.LBRRY_SE=='공공도서관'].copy(); C=L[L.LBRRY_SE=='어린이도서관'].copy()
def key(r):
    a,b=r.CTPRVN_NM.strip(),r.SIGNGU_NM.replace('\u3000','').strip()
    b=re.sub('^서울특별시 ','',b); b={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(b,b)
    if a=='전남광주통합특별시': a='광주광역시' if b in('동구','서구','남구','북구','광산구') else '전라남도'
    if a=='인천광역시': b={'서해구':'서구','검단구':'서구','제물포구':'중동','영종구':'중동','중구':'중동','동구':'중동'}.get(b,b)
    f=b.split()
    if len(f)>1 and f[0].endswith('시'): b=f[0]
    return a+'|'+b
def dedup(D,by):
    D=D.assign(_k=by).sort_values(['REFERENCE_DATE','_i'],ascending=[False,True],kind='stable')
    return D.drop_duplicates('_k').sort_values('_i').drop(columns='_k')
for D in (P,C): D['_i']=range(len(D)); D['g']=[key(r) for r in D.itertuples()]; D['n']=D.LBRRY_NM.str.replace(r'\s','',regex=True)
def ruleD(D):
    out=[len(D)]
    D=dedup(D,D.g+'#'+D.n); out.append(len(D))
    pre='^(전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)'
    h=D.n.str.match(pre); k=np.where(h,D.g+'##'+D.n.str.replace(pre,'',regex=True),'u'+D._i.astype(str)); D=dedup(D,k); out.append(len(D))
    k=D.g+'#'+D.n.str.replace('^.*?교육청','',regex=True)+'#'+D.RDNMADR.map(lambda a:' '.join(a.split('(')[0].split()[-2:])); D=dedup(D,k); out.append(len(D))
    return D,out
def during(o,c): 
    o,c=hm(o),hm(c); return o is not None and c is not None and o<=900 and c>=1020
def at(o,c,t):
    o,c=hm(o),hm(c); return o is not None and c is not None and o<=t<c
def near(sp,lp,openm,T):
    d=np.hypot(sp[:,None,0]-lp[None,:,0],sp[:,None,1]-lp[None,:,1])<=T
    return [int((d&openm[:,i][None,:]).any(1).sum()) for i in range(5)]
def closed_simple(s):
    if s.startswith('연중무휴'): return set()
    return {x for x in s.split('국가지정공휴일')[0].split('+') if x in set(DAYS)}
def opens(D,cl): 
    h=[during(a,b) for a,b in zip(D.WEEKDAY_OPER_OPEN_HHMM,D.WEEKDAY_OPER_COLSE_HHMM)]
    return np.array([[hh and d not in c for d in '월화수목금'] for hh,c in zip(h,cl)])
def gap(v,n): return round((sum(v[1:4])/3-v[0])/n*100,1)
part=set(sys.argv[2:]) or {'58','5405','5406'}
st=collections.Counter(); pc=collections.Counter(); unk=0
for s in P.CLOSE_DAY:
    a,b,u=parse(s); unk+=u; st.update(a); pc.update(b.keys())
print('휴관일 풀이 줄 수(매주/일부/모름)',{d:st[d] for d in DAYS},{d:pc[d] for d in DAYS},unk)
PD,steps=ruleD(P); print('규칙 D',steps)
if '58' in part:
    A=S[(S.SCHOOL_SE=='초등학교')&(S.OPER_STTUS=='운영')].copy(); A['adr']=np.where(A.RDNMADR.str.strip()=='',A.LNMADR,A.RDNMADR)
    B=A[A.adr.str.startswith('경기도 부천시')]; sp=xy(B.LATITUDE,B.LONGITUDE); n=len(B); print('부천 초',n,'좌표없음',np.isnan(sp[:,0]).sum())
    pb=P[P.SIGNGU_NM=='부천시']; lp=xy(pb.LATITUDE,pb.LONGITUDE); op=opens(pb,[closed_simple(s) for s in pb.CLOSE_DAY]); print('공공',len(pb))
    sm=L[(L.LBRRY_SE=='작은도서관')&L.RDNMADR.str.startswith('경기도 부천시')].copy(); m=xy(sm.LATITUDE,sm.LONGITUDE)
    os_=opens(sm,[closed_simple(s) for s in sm.CLOSE_DAY])
    print('작은',len(sm),'좌표',int((~np.isnan(m[:,0])).sum()),'이름·주소 겹침',int(sm.duplicated(['LBRRY_NM','RDNMADR']).sum()),'빈 시각/휴관',int(((sm.CLOSE_DAY.str.strip()=='')|sm.WEEKDAY_OPER_OPEN_HHMM.map(hm).isna()|sm.WEEKDAY_OPER_COLSE_HHMM.map(hm).isna()).sum()),'여는 곳',os_.sum(0),'휴관꼴',sm.CLOSE_DAY.value_counts().to_dict(),'운영',sm.OPER_INSTITUTION_NM.nunique())
    J=json.load(open('/home/claude/bucheon-diorama/data/libraries.json')); J=J if isinstance(J,list) else next(v for v in J.values() if isinstance(v,list) and v and isinstance(v[0],dict) and 'kind' in v[0])
    nn=lambda s: re.sub(r'\s|작은도서관|도서관|부천시','',re.sub(r'\([^)]*\)','',s))
    J=[j for j in J if j.get('kind')=='small' and j.get('founder')=='공립']; by=collections.defaultdict(list)
    for j in J: by[nn(j['name'])].append(j)
    c=[by[nn(x)] for x in sm.LBRRY_NM]; print('공립 작은 사본',len(J),'이어짐',sum(len(v)==1 for v in c),'열쇠',sorted(J[0].keys()))
    ko=next(k for k in('lon','lng','longitude','x') if k in J[0]); ka=next(k for k in('lat','latitude','y') if k in J[0])
    f=xy(pd.Series([v[0][ka] if v else None for v in c]),pd.Series([v[0][ko] if v else None for v in c]))
    dd=np.hypot(*(m-f).T); print('둘 다 있는 줄 자리 차이 최대 m',np.nanmax(dd))
    full=np.where(np.isnan(m),f,m); ok=~np.isnan(m[:,0])
    for T in(600,800,1000):
        a=near(sp,lp,op,T); b=near(sp,np.r_[lp,m[ok]],np.r_[op,os_[ok]],T); e=near(sp,np.r_[lp,full],np.r_[op,os_],T)
        print(T,'공공',a,gap(a,n),'| +6줄',b,gap(b,n),'| +19줄',e,gap(e,n),[round(v/n*100,1) for v in e],'월 작은만',e[0]-a[0])
    # C058-06
    N=A[(A.adr.str.split().str[0]!='인천광역시')]; q=xy(N.LATITUDE,N.LONGITUDE); q=q[~np.isnan(q[:,0])]; nn_=len(q)
    CD=dedup(C,C.g+'#'+C.n); CD=CD[~(CD.g+'#'+CD.n).isin(set(PD.g+'#'+PD.n))]; Z=pd.concat([PD,CD]); z=xy(Z.LATITUDE,Z.LONGITUDE); k=~np.isnan(z[:,0])
    print('전국 학교',nn_,'어린이',len(CD),'합',len(Z),'좌표 있음',k.sum())
    Z=Z[k];z=z[k]
    from scipy.spatial import cKDTree
    T1=cKDTree(z); nb=T1.query_ball_point(q,800)
    for HAND in(True,False):
      pr=[parse(s) for s in Z.CLOSE_DAY]; print('두 꼴 읽기 HAND =',HAND)
      for nm,cl in(('매주만',[a for a,b,u in pr]),('일부 주도',[a|set(b) for a,b,u in pr])):
          o=opens(Z,cl); v=[sum(bool(o[i,d].any()) for i in nb if i) for d in range(5)]; print(nm,v,[round(x/nn_*100,1) for x in v],gap(v,nn_))
HAND=True
if part&{'5405','5406'}:
    G=json.load(open(sys.argv[1]))['features']; E=rd(PUB+'gov-lib-data/data/sgis/emd_2025.csv')
    def city(nm):
        g=[x for x in G if x['properties']['sggnm'].startswith(nm)]; e=E[E.시군구.str.split().str[0]==nm]; used=set(); r=[]; rest=[]
        code={x['properties']['adm_cd']:i for i,x in enumerate(g)}; last=[x['properties']['adm_nm'].split()[-1] for x in g]
        for t in e.itertuples():
            i=code.get(t.행정구역코드)
            if i is not None and last[i]==t.행정구역명: used.add(i); r.append((i,int(t.인구)))
            else: rest.append(t)
        miss=0
        for t in rest:
            c=[i for i in range(len(g)) if i not in used and last[i]==t.행정구역명]
            if len(c)==1: used.add(c[0]); r.append((c[0],int(t.인구)))
            else: miss+=1
        return [transform(TR.transform,shape(g[i]['geometry'])) for i,_ in r],np.array([p for _,p in r]),len(rest),miss
    def cover(polys,pts): return np.array([[p.distance(shapely.Point(*q))<=1500 for q in pts] for p in polys])
    class Pop:
        def __init__(s,cov,pop): s.c=(cov*(1<<np.arange(cov.shape[1],dtype=np.int64))).sum(1); s.p=pop
        def __call__(s,mask):
            u,i=np.unique(mask,return_inverse=True); v=np.zeros(len(u),np.int64)
            for c,p in zip(s.c,s.p): v+=np.where(u&c,0,p)
            return v[i.reshape(np.shape(mask))]
if '5405' in part:
    b=P[P.RDNMADR.str.startswith('경기도 부천시')].reset_index(drop=True); n=len(b); pol,pop,r2,ms=city('부천시'); pc_=Pop(cover(pol,xy(b.LATITUDE,b.LONGITUDE)),pop); print('부천',n,'동',len(pop),pop.sum(),r2,ms)
    cl=[closed_simple(s) for s in b.CLOSE_DAY]; bit=1<<np.arange(n,dtype=np.int64); full=int(bit.sum())
    mon=[i for i in range(n) if '월' in cl[i]]; fri=[i for i in range(n) if '금' in cl[i]]; non=[i for i in range(n) if i not in mon+fri]; sun=[i for i in range(n) if '일' in cl[i]]
    print('월',len(mon),'금',len(fri),'없음',len(non),'토쉼',[ '토' in cl[i] for i in non],'일쉼',len(sun),'일쉼이 월쉼 안',all(i in mon for i in sun),'토칸 00:00',int((b.SAT_OPER_CLOSE_HHMM=='00:00').sum()),'일칸 00:00',int((b.HOLIDAY_CLOSE_OPEN_HHMM=='00:00').sum()))
    ev=sum(int(bit[i]) for i in range(n) if at(b.WEEKDAY_OPER_OPEN_HHMM[i],b.WEEKDAY_OPER_COLSE_HHMM[i],1200)); print('20시 관',bin(ev).count('1'))
    def satm(t): return sum(int(bit[i]) for i in range(n) if (at(b.WEEKDAY_OPER_OPEN_HHMM[i],b.WEEKDAY_OPER_COLSE_HHMM[i],t) if i in non else at(b.SAT_OPER_OPER_OPEN_HHMM[i],b.SAT_OPER_CLOSE_HHMM[i],t)))
    print('토쉼 관 평일 시각',[(b.WEEKDAY_OPER_OPEN_HHMM[i],b.WEEKDAY_OPER_COLSE_HHMM[i]) for i in non])
    M=[];F=[];O=[]
    for o in range(n):
        rest=[i for i in range(n) if i!=o]
        for f in itertools.combinations(rest,5):
            fm=sum(int(bit[i]) for i in f); F.append(fm); O.append(int(bit[o])); M.append(full-fm-int(bit[o]))
    M,F,O=map(np.array,(M,F,O)); base=pc_(np.array([ev]))[0]
    W=np.maximum(np.maximum(pc_(ev&~M),pc_(ev&~F)),base)
    m0=sum(int(bit[i]) for i in mon); f0=sum(int(bit[i]) for i in fri); o0=int(bit[non[0]]); now=np.flatnonzero((M==m0)&(F==f0))[0]
    chg=np.array([n-bin((a&m0)|(c&f0)|(d&o0)).count('1') for a,c,d in zip(M.tolist(),F.tolist(),O.tolist())])
    best=W==W.min(); print('배정',len(W),'지금W',W[now],'작음%',round((W<W[now]).mean()*100,2),'최소',W.min(),best.sum(),'모두 20시 여는 관',bool(((O[best]&ev)>0).all()))
    sat={t:pc_(satm(t*60)&~O) for t in(14,18,20)}
    for t in sat: print('토',t,'지금',sat[t][now],'최소W 배정',np.unique(sat[t][best]))
    sh=0
    for i in range(n):
        o,c=('09:00','17:00') if i in sun else (b.HOLIDAY_OPER_OPEN_HHMM[i],b.HOLIDAY_CLOSE_OPEN_HHMM[i])
        if at(o,c,840): sh+=int(bit[i])
    s0=sum(int(bit[i]) for i in sun); print('일14 지금',pc_(np.array([sh&~s0]))[0],'일14 여는 관(휴관 전)',bin(sh).count('1'))
    good=[int(bit[i]|bit[j]) for i,j in itertools.combinations(range(n),2) if pc_(np.array([sh&~int(bit[i]|bit[j])]))[0]==0]
    okS=np.zeros(len(M),bool)
    for g in good: okS|=(M&g)==g
    ok=okS.copy()
    for t in sat: ok&=sat[t]<=sat[t][now]
    x=ok&(W==W[ok].min()); print('주말 안 나빠짐',ok.sum(),'W 최소',W[ok].min(),x.sum(),'바뀌는 관 최소',chg[x].min(),'| 일요일 조건 없이',W[(sat[14]<=sat[14][now])&(sat[18]<=sat[18][now])&(sat[20]<=sat[20][now])].min())
if '5406' in part:
    big=0; res={}
    for nm in '창원 화성 성남 청주 부천 남양주 천안 전주 안산 평택 안양 김해 파주 시흥 수원 용인 고양'.split():
        b=PD[PD.g.str.split('|').str[1]==nm+'시']; b=b[~np.isnan(xy(b.LATITUDE,b.LONGITUDE)[:,0])].reset_index(drop=True); n=len(b)
        pol,pop,r2,ms=city(nm+'시'); pp=Pop(cover(pol,xy(b.LATITUDE,b.LONGITUDE)),pop)
        pat=[]
        for s in b.CLOSE_DAY:
            a,q,u=parse(s); pat.append(tuple(d in a or w in q.get(d,()) for d in '월화수목금' for w in range(1,6)))
        ty=sorted(set(pat)); lab=np.array([ty.index(x) for x in pat]); cnt=np.bincount(lab); tot=math.factorial(n)
        for c in cnt: tot//=math.factorial(int(c))
        ev=sum(1<<i for i in range(n) if at(b.WEEKDAY_OPER_OPEN_HHMM[i],b.WEEKDAY_OPER_COLSE_HHMM[i],1200))
        TY=np.array(ty)
        def score(X):  # X: 배정×관 (꼴 번호)
            masks=[]
            for k in range(25): masks.append((TY[:,k][X]*(1<<np.arange(n,dtype=np.int64))).sum(1))
            v=np.stack([pp(ev&~m) for m in masks],1); return v.max(1),v.sum(1)
        w0,a0=score(lab[None,:])
        if tot<=300000:
            rows=[np.full(n,-1,np.int8)]
            for t,c in enumerate(cnt):
                new=[]
                for r in rows:
                    fr=np.flatnonzero(r<0)
                    for cc in itertools.combinations(fr,int(c)): z=r.copy(); z[list(cc)]=t; new.append(z)
                rows=new
            X=np.array(rows).astype(int); assert len(X)==tot
            runs=[('모두',X)]
        else:
            r=np.random.default_rng(54); r2_=np.random.default_rng(2026)
            runs=[('난수54·2만',np.array([r.permutation(lab) for _ in range(20000)])),('다른 난수·20만',np.array([r2_.permutation(lab) for _ in range(200000)]))]
        for t,X in runs:
            w,a=score(X); f=lambda v,v0: round(((v<v0).mean()+(v==v0).mean()/2)*100,4)
            print(nm,'관',n,'꼴',len(ty),'동',len(pop),'못이음',ms,'배정',tot,t,'W25',w0[0],'자리',f(w,w0[0]),'평균자리',f(a,a0[0]),flush=True)
