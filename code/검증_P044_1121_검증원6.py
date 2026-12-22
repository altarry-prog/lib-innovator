# 검증원 6 — 규칙 D(C044-08 문장)대로 새로 짠 것
import pandas as pd, re, math
G='/home/claude/'
def load():
    d=pd.read_csv(G+'culture-standard/data/lbrry/latest.csv.gz',dtype=str,keep_default_na=False)
    d=d[d.LBRRY_SE=='공공도서관'].copy(); d['ord']=range(len(d))
    def key(r):
        s=r.CTPRVN_NM.strip(); g=r.SIGNGU_NM.replace('\u3000',' ').strip()
        if g.startswith('서울특별시 '): g=g[6:].strip()
        g={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(g,g)
        if s=='전남광주통합특별시': s='광주광역시' if g in('동구','서구','남구','북구','광산구') else '전라남도'
        if s=='인천광역시': g='서구' if g in('서해구','검단구','서구') else '중구+동구' if g in('제물포구','영종구','중구','동구') else g
        m=re.match(r'(\S+시)\s+\S+구$',g)
        if m: g=m[1]
        return s,g
    d['key']=[key(r) for r in d.itertuples()]
    d['N']=d.LBRRY_NM.str.replace(r'\s','',regex=True)
    def keep(d,k):
        return d.assign(_k=k).sort_values(['REFERENCE_DATE','ord'],ascending=[False,True],kind='stable').drop_duplicates('_k').sort_values('ord').drop(columns='_k')
    n=[len(d)]
    d=keep(d,[(a,b) for a,b in zip(d.key,d.N)]); n.append(len(d))
    P=('전라남도교육청','광주광역시교육청','전남광주통합특별시교육청')
    def k2(r):
        for p in P:
            if r.N.startswith(p): return ('P',r.key,r.N[len(p):])
        return ('O',r.ord)
    d=keep(d,[k2(r) for r in d.itertuples()]); n.append(len(d))
    def k3(r):
        i=r.N.find('교육청'); s=r.N[i+3:] if i>=0 else r.N
        return (r.key,s,tuple(r.RDNMADR.split('(')[0].split()[-2:]))
    d=keep(d,[k3(r) for r in d.itertuples()]); n.append(len(d))
    print('규칙 D',n)
    return d
import statistics as st
d=load()
f=pd.read_csv(G+'lib-innovator/lab/board/P044/휴관일_풀기표_v1.csv',dtype=str,keep_default_na=False).set_index('꼴')
miss=d[~d.CLOSE_DAY.isin(f.index)]; print('풀기표에 없는 꼴',len(miss))
f2=f; D='월화수목금'
def weeks(s):
    o={}
    for p in s.split():
        a,b=p.split(':')
        o[a]={1,2,3,4,5} if b=='모름' else set().union(*[{4,5} if c=='L' else {int(c)} for c in b.split('·')])
    return o
d['W']=[set(f2.at[c,'매주 요일']) for c in d.CLOSE_DAY]
d['P']=[set(f2.at[c,'일부 주 요일']) for c in d.CLOSE_DAY]
d['K']=[weeks(f2.at[c,'일부 주 몇째 주']) for c in d.CLOSE_DAY]
d['U']=[f2.at[c,'모름']!='' for c in d.CLOSE_DAY]; d['B']=[f2.at[c,'방별 표기']!='' for c in d.CLOSE_DAY]
print('모름 관',d.U.sum(),'방별 관',d.B.sum(),'부분주인데 몇째 없음',sum(bool(p-set(k)) for p,k in zip(d.P,d.K)))
p=pd.read_csv(G+'gov-lib-data/data/population/by_sigungu_202512.csv',dtype=str,keep_default_na=False)
pop={}
for r in p.itertuples():
    s=r.시도.strip(); g=r.시군구.strip()
    if s=='인천광역시' and g in('중구','동구'): g='중구+동구'
    pop[(s,g)]=pop.get((s,g),0)+int(r.총인구.replace(',',''))
print('인구 안 맞음',[k for k in set(d.key) if k not in pop])
def run(d,lab,allopen=None):
    W=[set() if (u or (allopen is not None and a)) else w for w,u,a in zip(d.W,d.U,allopen if allopen is not None else [0]*len(d))]
    K=[{} if (u or (allopen is not None and a)) else k for k,u,a in zip(d.K,d.U,allopen if allopen is not None else [0]*len(d))]
    e=d.assign(W=W,K=K); g=[(k,x) for k,x in e.groupby('key') if len(x)>=3]
    A={};B={}
    for day in D:
        A[day]=[k for k,x in g if all(day in w for w in x.W)]
        B[day]=[k for k,x in g if any(all(day in w or n in kk.get(day,()) for w,kk in zip(x.W,x.K)) for n in range(1,6))]
    sz=dict((k,len(x)) for k,x in g)
    for nm,Z in (('가',A),('나',B)):
        print(lab,f'관 {len(d)} 3관이상 {len(g)}',nm,{x:(len(v),sum(sz[k] for k in v),sum(pop[k] for k in v)) for x,v in Z.items()})
    return A['월'],e
a0,e0=run(d,'본판')
a1,_=run(d,'ㄱ',d.B); print('빠짐',set(a0)-set(a1),'더함',set(a1)-set(a0))
d2=d[d.REFERENCE_DATE>='2025-01-01']; a2,_=run(d2,'ㄴ'); print('빠짐',set(a0)-set(a2),'더함',set(a2)-set(a0))
# (1) 옮겨 보기
bad=0; noedu=0; tot=0
for k in a0:
    x=e0[e0.key==k]; Ws=list(x.W)
    for i in range(len(Ws)):
        for to in '화수목금':
            Z=[set(w) for w in Ws]; Z[i].discard('월'); Z[i].add(to); tot+=1
            if any(all(q in w for w in Z) for q in D): bad+=1
    if not any('교육' not in o+n for o,n in zip(x.OPER_INSTITUTION_NM,x.INSTT_NM)): noedu+=1
print('옮긴 경우',tot,'안 없어진 경우',bad,'교육 없는 관이 없는 곳',noedu)
# C044-10
def fl(v):
    try: return float(v)
    except: return None
def ok(r):
    a,b=fl(r.LATITUDE),fl(r.LONGITUDE); return a is not None and b is not None and 33<=a<=39 and 124<=b<=132
C=[(fl(r.LATITUDE),fl(r.LONGITUDE)) for r in d.itertuples() if ok(r) and not r.U and '월' not in r.W and '월' not in r.P]
print('월요일 여는 관(좌표)',len(C))
def hv(a,b):
    p,q=math.radians(a[0]),math.radians(b[0]); h=math.sin((p-q)/2)**2+math.cos(p)*math.cos(q)*math.sin(math.radians(a[1]-b[1])/2)**2
    return 2*6371*math.asin(math.sqrt(h))
s=d[d.key.isin(a0)]; T=[(r.key,min(hv((fl(r.LATITUDE),fl(r.LONGITUDE)),c) for c in C)) for r in s.itertuples() if ok(r)]
v=[x for _,x in T]; print('관',len(s),len(T),'중앙',st.median(v),'사분위',st.quantiles(v,n=4),'최대',max(v),'>10',sum(x>10 for x in v),'>20',sum(x>20 for x in v))
M={k:st.median([x for q,x in T if q==k]) for k in a0 if any(q==k for q,_ in T)}
for c in(10,20): z=[k for k in M if M[k]>c]; print(c,len(z),sum(pop[k] for k in z))
print(len(M),[(k,round(m,2)) for k,m in sorted(M.items(),key=lambda z:z[1])[:5]], '경계 10·20 가까운', [round(m,2) for m in M.values() if min(abs(m-10),abs(m-20))<.3])
