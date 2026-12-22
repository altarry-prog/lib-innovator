# 검증원 6 — C035-13·14 새로 짠 것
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
import collections, itertools
B=G+'gov-lib-data/data/'
SH={'서울':['서울특별시'],'부산':['부산광역시'],'대구':['대구광역시'],'인천':['인천광역시'],'광주':['광주광역시'],'대전':['대전광역시'],'울산':['울산광역시'],
'세종':['세종특별자치시'],'경기':['경기도'],'강원':['강원특별자치도','강원도'],'충북':['충청북도'],'충남':['충청남도'],'전북':['전북특별자치도','전라북도'],
'전남':['전라남도'],'경북':['경상북도'],'경남':['경상남도'],'제주':['제주특별자치도','제주도']}
L2S={l:s for s,v in SH.items() for l in v}; UNI='전남광주통합특별시'; GJ=('동구','서구','남구','북구','광산구')
def nk(s,g):
    s=s.strip(); g=g.replace('\u3000',' ').strip()
    if g.startswith('서울특별시 '): g=g[6:]
    g={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(g,g)
    if s==UNI: s='광주' if g in GJ else '전남'
    s=L2S.get(s,s)
    if s=='인천': g='서구' if g in('서해구','검단구') else '중구+동구' if g in('제물포구','영종구','중구','동구') else g
    m=re.match(r'(\S+시)\s+(\S+구)$',g)
    return (s,m[1]) if m else (s,g)
raw=pd.read_csv(G+'culture-standard/data/lbrry/latest.csv.gz',dtype=str,keep_default_na=False); raw=raw[raw.LBRRY_SE=='공공도서관']
D=load(); bd=pd.read_csv(B+'building/library_building.csv',dtype=str,keep_default_na=False)
bd['y']=pd.to_numeric(bd['사용승인연도'],errors='coerce')
uni=pd.read_csv(B+'unified/by_sigungu.csv',dtype=str,keep_default_na=False,usecols=['시도','시군구','시군구코드']).drop_duplicates()
uni=uni[uni['시군구코드'].str.match(r'^\d{4}0$')&uni['시군구'].str.match(r'^\S+[시군구]$')]
SG=collections.defaultdict(set)
for s,g in itertools.chain(zip(raw.CTPRVN_NM,raw.SIGNGU_NM),zip(bd['시도'],bd['시군구']),zip(uni['시도'],uni['시군구'])):
    k=nk(s,g)
    if k[0]=='전남광주': k=('광주' if k[1] in GJ else '전남',k[1])
    if k[0] not in SH: continue  # 시도 칸이 깨진 줄
    g=g.replace('\u3000',' ').strip().replace('서울특별시 ','')
    g={'깅화군':'강화군','하양읍':'경산시'}.get(g,g)
    if g in L2S or g==UNI or not re.search(r'[시군구]$',g): continue
    m=re.match(r'(\S+시)\s+(\S+구)$',g)
    if m: SG[m[1]].add(k); SG[m[2]].add(k)
    else: SG[g].add(k)
rx=re.compile(r'(?<![가-힣])('+'|'.join(sorted(map(re.escape,SG),key=len,reverse=True))+')')
print('시군구 이름',len(SG))
def sidos(t):
    o={L2S[l] for l in L2S if l in t}
    if UNI in t: o|={'광주','전남'}
    return o
def find_sg(t):
    m=rx.search(t)
    if not m: return None
    c=SG[m[1]]
    if len(c)==1: return next(iter(c))
    s=sidos(t); c=[k for k in c if k[0] in s]
    return c[0] if len(c)==1 else None
# ---- 거르기
w=pd.read_csv(B+'g2b_culture/works.csv',dtype=str,keep_default_na=False)
w=w[(w.cntrctCnclsDate<='2026-12-19')&(w.rgstDt<'2026-12-20')]  # 12-22 다시 수집된 뒤라 주장 기간까지로 자름
q=w.cntrctDtlInfoUrl
w['no']=q.str.extract(r'ctrtNo=([^&]*)')[0]; w['cd']=pd.to_numeric(q.str.extract(r'ctrtChgOrd=([^&]*)')[0])
print('줄',len(w),'쌍',len(w.drop_duplicates(['no','cd'])),'계약',w.no.nunique())
w=w.drop_duplicates(['no','cd'])
first=w.sort_values('cd').drop_duplicates('no').set_index('no').cntrctCnclsDate
w=w.sort_values('cd').drop_duplicates('no',keep='last').copy()
w['yr']=w.no.map(first).str[:4]; w=w[w.yr.between('2016','2026')]
def dm(s):
    m=re.match(r'\[?([^\]]*)',s); a=m[1].split('^') if m else []
    return a[2] if len(a)>2 else ''
w['dm']=w.dminsttList.map(dm)
SCH=re.compile('학교|대학|교대|캠퍼스|유치원|교육대'); AB=re.compile(r'[가-힣](초|중|고|여중|여고)\s*(도서관|체육관|급식|및|,| )')
STR=re.compile('리모델링|증축|대수선|개보수|개축|재건축|리뉴얼|환경개선')
nm,ci=w.cnstwkNm,w.cntrctInsttNm
bad=nm.str.contains(SCH)|ci.str.contains(SCH)|w.dm.str.contains(SCH)|nm.str.contains(AB)|nm.str.contains('작은도서관')
off=ci.str.contains('교육지원청')&~w.dm.str.contains('도서관')
for c in('totCntrctAmt','thtmCntrctAmt'): w[c]=pd.to_numeric(w[c],errors='coerce').fillna(0)
def biz(x):
    lt=x.lngtrmCtnuDivNm.str.contains('장기|계속')
    k=[('L',a,b) if l else ('C',n) for l,a,b,n in zip(lt,x.cntrctInsttNm,x.cnstwkNm,x.no)]
    x=x.assign(k=k); g=x.groupby('k',sort=False)
    r=g.agg(cnstwkNm=('cnstwkNm','first'),ci=('cntrctInsttNm','first'),dm=('dm','first'),amt=('totCntrctAmt','max'),nos=('no',list)).reset_index(drop=True)
    return r
s=nm.str.contains(STR); nw=nm.str.contains('건립|신축|조성')
oldS=biz(w[~bad&~off&s]); newS=biz(w[~bad&s])
print('C035-09 재현',(~bad&~off&s).sum(),len(oldS),(oldS.amt>=5e8).sum(),(oldS.amt>=1e9).sum(),'| C035-12',(newS.amt>=5e8).sum(),(newS.amt>=1e9).sum())
# ---- 이름
COM={x+'도서관' for x in '공공 중앙 어린이 시립 군립 구립 도립 교육 영어 기적의 대표 작은 공립 청소년 시민'.split()}|{'평생학습관'}
ALLS=sorted(list(L2S)+list(SH)+[UNI],key=len,reverse=True)
def strip_sd(t):
    for a in ALLS:
        if t.startswith(a): return t[len(a):]
    return t
def full(n):
    n=re.sub(r'\s','',n); h=len(n)//2
    return n[:h] if len(n)%2==0 and n[:h]==n[h:] else n
def core(n,g):
    n=strip_sd(re.sub(r'\s','',n))
    if n.startswith('교육청'): n=n[3:]
    forms=[]
    for z in g.split('+')+g.split():
        forms+=[z]+([z[:-1]] if len(z)>=3 else [])
    for z in sorted(set(forms),key=len,reverse=True):
        if z and n.startswith(z): n=n[len(z):]; break
    for z in('광역시립','특별시립','시립','구립','군립','도립','립'):
        if n.startswith(z): n=n[len(z):]; break
    return n
def third(n,edu):
    n=strip_sd(re.sub(r'\s','',n)); o=set()
    if n.startswith('교육청'): n=n[3:]
    n=re.sub(r'(광역|특별)?(시립|구립|군립)','',n,count=1)
    o.add(n); n2=n.replace('교육도서관','도서관'); o.add(n2)
    if edu: o|={re.sub('(공공)?도서관$','공공도서관',z) for z in list(o) if z.endswith('도서관')}
    return {z for z in o if len(z)>=4 and z not in COM}
# 배정 재현
SN=collections.defaultdict(set)
for r in raw.itertuples():
    k=nk(r.CTPRVN_NM,r.SIGNGU_NM)
    for n in{full(r.LBRRY_NM),core(r.LBRRY_NM,r.SIGNGU_NM.replace('\u3000',' ').strip().split(' ')[0] if ' ' in r.SIGNGU_NM.strip() and '시 ' in r.SIGNGU_NM and not r.SIGNGU_NM.startswith('서울') else k[1])}:
        if len(n)>=4 and n not in COM: SN[n].add(k)
def assign(r):
    for i,t in enumerate((r.dm,r.ci,r.cnstwkNm),1):
        k=find_sg(t)
        if k: return i,k
    sd=sidos(' '.join((r.dm,r.ci,r.cnstwkNm))); t=re.sub(r'\s','',r.cnstwkNm); best=[]
    for n,ks in SN.items():
        if n in t:
            c=[k for k in ks if not sd or k[0] in sd]
            if len(c)==1: best.append((len(n),n,c[0]))
    return (4,max(best)[2]) if best else (5,None)
o5=oldS[oldS.amt>=5e8]; print('배정(확인값 202/0/1/43/20)',collections.Counter(assign(r)[0] for r in o5.itertuples()))
# ---- 관 잇기
def build(mode):
    """mode: 대장 관과 표준 관을 하나로 보는 법 — 'full' 전체명 같음, 'core' 전체명끼리 또는 핵심명끼리 같음, 'cross' 전체명·핵심명 엇갈려 같음까지"""
    U=[] ; idx=collections.defaultdict(list)
    for r in bd.itertuples():
        k=nk(r.시도,r.시군구); edu=r.연결id[:4]=='L205'
        U.append(dict(id=r.연결id,k=k,f=full(r.이름),c=core(r.이름,k[1]),edu=edu,n=re.sub(r'\s','',r.이름))); idx[k].append(U[-1])
    j=0
    for r in D.itertuples():
        k=nk(r.CTPRVN_NM,r.SIGNGU_NM); f=full(r.LBRRY_NM); c=core(r.LBRRY_NM,k[1]); edu='교육' in r.OPER_INSTITUTION_NM+r.INSTT_NM
        m=[u for u in idx[k] if u['id'][0]=='L' and (u['f']==f or (mode!='full' and u['c']==c) or (mode=='cross' and {u['f'],u['c']}&{x for x in(f,c) if len(x)>=4 and x not in COM}))]
        if m:
            for u in m[:1]: u.setdefault('alias',set()).update({f,c})
            j+=1; continue
        U.append(dict(id=f'S{r.ord}',k=k,f=f,c=c,edu=edu,n=re.sub(r'\s','',r.LBRRY_NM)))
    return U,j
TIE='공사명'  # 길이가 같은 서로 다른 이름: '공사명'=공사명에 든 쪽 / '안 이음'
def link(P,U,par,use3,concat):
    byk=collections.defaultdict(list); bys=collections.defaultdict(list)
    for u in U: byk[u['k']].append(u); bys[u['k'][0]].append(u)
    cl=(lambda t:re.sub(r'[\s()\[\]（）]','',t)) if par=='글자만' else (lambda t:re.sub(r'\s|[()\[\]]','',re.sub(r'\([^)]*\)','',t)))
    out=[]
    for r in P.itertuples():
        nm=cl(r.cnstwkNm); T=[nm,cl(r.dm),cl(r.ci)]; T=[''.join(T)] if concat else T
        st_,k=assign(r); hit=None
        def pick(us,names,common):
            D_=collections.defaultdict(set)
            for u in us:
                for n in names(u):
                    if len(n)<4: continue
                    if n in COM:
                        if common and n in nm: D_[n].add(u['id'])
                    elif any(n in t for t in T): D_[n].add(u['id'])
            if not D_: return None
            m=max(len(n) for n in D_); L=[n for n in D_ if len(n)==m]
            if TIE=='공사명' and len(L)>1: L=[n for n in L if n in nm] or L
            ids=set().union(*[D_[n] for n in L])
            return next(iter(ids)) if len(ids)==1 else 'multi'
        nf=lambda u:{u['f'],u['c']}|u.get('alias',set())
        def sido_pick(names):
            sd=sidos(' '.join((r.dm,r.ci,r.cnstwkNm))); D_=collections.defaultdict(set)
            for s_ in sd:
                for u in bys[s_]:
                    for n in names(u):
                        if len(n)>=4 and n not in COM: D_[n].add(u['id'])
            z=[(len(n),next(iter(i))) for n,i in D_.items() if len(i)==1 and any(n in t for t in T)]
            return max(z)[1] if z else None
        hit=pick(byk[k],nf,True) if k else sido_pick(nf)
        if use3 and hit in(None,'multi'):
            e='교육' in r.cnstwkNm+r.dm+r.ci
            n3=lambda u:{n for n in third(u['n'],u['edu']) if u['edu']==e and not('분관' in nm and '분관' not in u['n'])}
            h=pick(byk[k],n3,False) if k else sido_pick(n3)
            hit=h or hit
        out.append(hit)
    return out
big=newS[newS.amt>=5e8]; allb=biz(w[~bad]); t14=biz(w[~bad&(s|nw)]); t14=t14[t14.amt>=5e8]
old=bd[bd.y<=1996]; yng=bd[bd.y.between(2018,2025)&bd['건물 고른 방법'].isin(['건물 이름','주용도'])]
J=set(old[old.연결id.str[:4]=='L206'].연결id); E=set(old[old.연결id.str[:4]=='L205'].연결id)
print('옛 관',len(old),len(J),len(E),'새 관',len(yng),yng.연결id.str[:4].value_counts().to_dict())
Y=set(yng.연결id); YJ={i for i in Y if i[:4]=='L206'}; YE={i for i in Y if i[:4]=='L205'}
if __name__=='__main__':
  for mode in('core','cross','full'):
    U,j=build(mode)
    for TIE in('공사명','안 이음'):
      for par in('글자만','속까지'):
        h=link(big,U,par,True,True); H=set(h); k=[x for x in h if x in J|E]
        h0=set(link(o5,U,par,False,True)); y=set(link(t14,U,par,True,True)); z=set(link(allb,U,par,True,True))
        print(mode,TIE,par,'합쳐진 표준 관',j,'| 13 안 이어짐 지자체·교육청',len(J-H),len(E-H),'이어진 사업·관',len(k),len(set(k)),'먼저판',len(J-h0),len(E-h0),
          '| 14 큰 공사',len(Y&y),len(YJ&y),len(YE&y),'전체 공사',len(Y&z))
