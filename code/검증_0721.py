# 주의: 총람 판을 고정하지 않아 지금 돌리면 2024년 실적 판(금액 단위 원)으로 센다 — 옛 값 재현은 gov-lib-data 커밋 56124fd 로 고정할 것(2026-12-22 20:21 정리)
"""검증원 0721: C032-06(규칙 D 판)·C046-04·05·06·C054-01 을 주장·정의 글만 보고 따로 계산.
쓰기: python3 -I code/검증_0721.py <자료 저장소들이 있는 폴더> [행정동 geojson]"""
import sys,re,itertools
import pandas as pd, numpy as np
R=sys.argv[1]
std=pd.read_csv(R+'/culture-standard/data/lbrry/latest.csv.gz',dtype=str,encoding='utf-8-sig',keep_default_na=False)
pub=std[std.LBRRY_SE=='공공도서관'].copy()
print('공공 줄',len(pub))
# ---------- 규칙 D
def sig(sd,sg):
    s=sg.replace('\u3000',' ').strip()
    if s.startswith('서울특별시 '): s=s[6:].strip()
    s={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(s,s)
    if sd=='전남광주통합특별시': sd='광주광역시' if s in('동구','서구','남구','북구','광산구') else '전라남도'
    if sd=='인천광역시':
        if s in('서해구','검단구'): s='서구'
        if s in('제물포구','영종구','중구','동구'): s='중동'
    m=re.match(r'^(\S+시)\s+\S+구$',s)
    if m: s=m[1]
    return sd+'|'+s
pub['sig']=[sig(a,b) for a,b in zip(pub.CTPRVN_NM,pub.SIGNGU_NM)]
pub['nm']=pub.LBRRY_NM.str.replace(r'\s','',regex=True)
def dedupe(d,key):
    """key 가 None 이면 묶지 않음. 기준일 가장 늦은 줄, 같으면 먼저 나온 줄"""
    k=[key(r) for r in d.itertuples()]
    best={}
    for i,(kk,dt) in enumerate(zip(k,d.REFERENCE_DATE)):
        if kk is None: continue
        if kk not in best or dt>d.REFERENCE_DATE.iat[best[kk]]: best[kk]=i
    keep=[kk is None or best[kk]==i for i,kk in enumerate(k)]
    return d[keep]
d1=dedupe(pub,lambda r:(r.sig,r.nm))
H=re.compile('^(전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)')
d2=dedupe(d1,lambda r:(r.sig,H.sub('',r.nm)) if H.match(r.nm) else None)
def k3(r):
    n=r.nm
    m=re.match(r'^(.*?교육청)(?!소속)(.*)$',n)
    if m and m[2] not in('','도서관') and n.find('교육청')+3==len(m[1]): n=m[2]
    a=r.RDNMADR.split('(')[0].split()[-2:]
    return (n,tuple(a)) if len(a)==2 else None
d3=dedupe(d2,k3)
print('규칙 D',len(d1),len(d2),len(d3))
def hm(s):
    m=re.fullmatch(r'(\d{1,2}):(\d{2})',s.strip())
    if not m: return None
    v=int(m[1])*60+int(m[2]); return v or None
def c32(d,t):
    d=d.assign(c=[hm(x) for x in d.WEEKDAY_OPER_COLSE_HHMM]); d=d[d.c.notna()]; d=d.assign(L=d.c>1200)
    print('==',t,d.L.sum(),len(d),round(100*d.L.mean(),2))
    g=d.groupby('CTPRVN_NM').L.agg(['sum','count']); g['p']=g['sum']/g['count']
    print(g.sort_values('p').iloc[[0,1,-2,-1]].to_string()); print(g.loc['경기도'].tolist())
    k=d[d.CTPRVN_NM=='경기도'].groupby('SIGNGU_NM').L.agg(['sum','count']); k=k[k['count']>=3]; k['p']=k['sum']/k['count']
    b=k.loc['부천시']; print('부천',b.tolist(),'순위',(k.p>b.p).sum()+1,'동률',(k.p==b.p).sum(),'곳',len(k))
c32(pub,'원판'); c32(d3,'D판')
# ---------- P046
L=pd.read_csv(R+'/gov-lib-data/data/chongram-lib/list.csv',encoding='utf-8-sig',dtype={'sggCd':str})
P=pd.read_csv(R+'/gov-lib-data/data/population/by_sigungu_202312.csv',encoding='utf-8-sig',dtype={'행정기관코드':str})
P=P[~P['시군구'].fillna('').str.strip().str.contains(' ')]
sd=P['행정기관코드'].str[:2].replace({'42':'51','45':'52'})
pop=P['총인구'].groupby(sd).sum(); n=L.sggCd.str[:2].value_counts()
print('인구',pop.sum(),'관',len(L),'사서 전체',L.lbrjCnnmCnt.sum(),'빈칸',L.lbrjCnnmCnt.isna().sum(),'시도',len(pop),len(n))
pp=pop/n
T=L[L.lbrryFndnMnbdNm.isin(['지자체','교육청'])].copy()
T['A']=T.sggCd.str[:2].map(pp).map(lambda x:int((x-20000)//20000) if x>=20000 else 0)
T['B']=T.fcar.map(lambda x:int((x-330)//330) if x>=330 else 0)
T['std']=4+T.A+T.B; T['b0']=4+T.A; T['w']=T.lbrjCnnmCnt
C=dict(김해='4825',남양주='4136',부천='4119',성남='4113',시흥='4139',안산='4127',안양='4117',전주='5211',창원='4812',천안='4413',청주='4311',파주='4148',평택='4122',화성='4159')
rows=[]
for c,k in C.items():
    q=T[T.sggCd.str[:4]==k]; rows.append((c,len(q),q['std'].sum(),q.w.sum(),round(100*q.w.sum()/q['std'].sum(),1),q.b0.sum(),round(100*q.w.sum()/q.b0.sum(),1)))
Q=pd.DataFrame(rows,columns=['시','관','기준','현원','비율','기준0','비율0']).sort_values('비율',ascending=False); Q['순위']=range(1,15); Q['순위0']=Q['비율0'].rank(ascending=False).astype(int); print(Q.to_string())
b=T[T.sggCd.str[:4]=='4119']; print('부천 B0 이상',(b.w>=b.b0).sum(),b.w[b.w>=b.b0].sum(),b.lbrryFndnMnbdNm.unique())
T['bin']=pd.cut(T.fcar,[-1,660,1500,3000,5000,1e12],right=False,labels=False)
g=T.groupby(['lbrryFndnMnbdNm','bin']).agg(n=('w','size'),s=('std','sum'),w=('w','sum')); g['r']=g.w/g.s; print(g.to_string())
e,j=g.loc['교육청'],g.loc['지자체']; raw=100*j.w.sum()/j.s.sum(); m=100*(j.r*e.s).sum()/e.s.sum(); ed=100*e.w.sum()/e.s.sum()
print('교육청 %.2f 지자체 %.2f 맞춘 %.2f 차이 %.2f 전 %.2f'%(ed,raw,m,ed-m,ed-raw))
z=T[T.w==0]; y=z[z.empCnnmCnt==0]
print('0명',len(z),z.lbrryFndnMnbdNm.value_counts().to_dict(),(z.fcar<1500).sum(),'직원0',len(y),'인건비>0',(y.lbctCt>0).sum(),'방문대출0',((y.ctmrCnt==0)&(y.utlzBkCnt==0)).sum())
for q in(T,T.drop(z.index),T.drop(y.index)): print(len(q),round(100*q.w.sum()/q['std'].sum(),2))
# ---------- C054-01
if len(sys.argv)>2:
    import json; from shapely.geometry import shape,Point; from shapely.ops import transform; from pyproj import Transformer
    tr=Transformer.from_crs(4326,5179,always_xy=True).transform
    B=pub[pub.RDNMADR.str.startswith('경기도 부천시')].reset_index(drop=True)
    F=[f for f in json.load(open(sys.argv[2]))['features'] if '부천시' in f['properties'].get('adm_nm','')]
    E=pd.read_csv(R+'/gov-lib-data/data/sgis/emd_2025.csv',dtype=str,encoding='utf-8-sig')
    print(E.columns.tolist(),F[0]['properties'])
    ec=[c for c in E.columns if E[c].astype(str).str.contains('부천시').any()][0]
    E=E[E[ec].str.contains('부천시')]; print(len(F),len(E)); print(E.head(2).to_string())
    pc=[c for c in E.columns if c in('tot_ppltn','인구','총인구')][0]
    nc=[c for c in E.columns if E[c].astype(str).str.contains('동$').any()][0]
    norm=lambda s:re.sub(r'[·.,ㆍ\s]','',str(s).split()[-1])
    pm={norm(a):float(v) for a,v in zip(E[nc],E[pc])}
    popv=np.array([pm[norm(f['properties']['adm_nm'])] for f in F]); print('인구합',popv.sum())
    G=[transform(tr,shape(f['geometry'])) for f in F]
    X=[Point(*tr(float(o),float(a))) for a,o in zip(B.LATITUDE,B.LONGITUDE)]
    near=np.array([[g.distance(x)<=1500 for x in X] for g in G])
    opn=np.array([hm(o)<=1200<hm(c) for o,c in zip(B.WEEKDAY_OPER_OPEN_HHMM,B.WEEKDAY_OPER_COLSE_HHMM)])
    lab=[]
    for s in B.CLOSE_DAY:
        t=s.split('국가지정공휴일')[0]; q=[x for x in '월화수목금' if x in t]; lab.append(q[0] if len(q)==1 else '없음' if not q else '|'.join(q))
    print(pd.Series(lab).value_counts().to_dict(),'20시',opn.sum(),len(B),B.REFERENCE_DATE.unique())
    def gap(ex):
        o=opn.copy(); o[list(ex)]=False
        return popv[~near[:,o].any(1)].sum()
    i0=[i for i,x in enumerate(lab) if x=='월']; f0=[i for i,x in enumerate(lab) if x=='금']; n0=lab.index('없음'); base=gap([])
    now=max(gap(i0),gap(f0),base); W=[];fix=[];mv=[]
    for nn in range(16):
        rest=[i for i in range(16) if i!=nn]
        for fr in itertools.combinations(rest,5):
            mo=[i for i in rest if i not in fr]; w=max(gap(mo),gap(fr),base); W.append(w)
            new=['월']*16; new[nn]='없음'
            for i in fr: new[i]='금'
            mv.append(sum(a!=b for a,b in zip(new,lab)))
            if nn==n0: fix.append(w)
    W=np.array(W);mv=np.array(mv); mn=W.min()
    print('지금',now,len(W),'작음 %.2f 같음 %.2f'%(100*(W<now).mean(),100*(W==now).mean()),'중앙',np.median(W),'최소',mn,(W==mn).sum(),'바뀐 관 최소',mv[W==mn].min(),'고정',len(fix),min(fix),'매일 빈틈(휴관 없음)',base)
# ---------- P046 비공개 결과표(셋째 인자). 나온 숫자는 공개 글에 옮기지 않는다
if len(sys.argv)>3:
    d=pd.read_csv(sys.argv[3],dtype=str,encoding='utf-8-sig',low_memory=False)
    L=pd.read_csv(R+'/gov-lib-data/data/chongram-lib/list.csv',encoding='utf-8-sig',dtype={'sggCd':str,'instId':str})
    n=lambda c:pd.to_numeric(d[c].str.replace(',',''),errors='coerce').fillna(0)
    d['reg']=n('정규직_사서직_남')+n('정규직_사서직_여'); d['non']=n('비정규직_사서자격증소지자_남')+n('비정규직_사서자격증소지자_여'); d['ar']=n('면적_도서관건물연면적').round(0); d['sv']=n('면적_도서관서비스제공면적')
    print(d['설립주체'].value_counts().to_dict(), d['운영방식'].value_counts().to_dict(), d['도서관코드'].head(3).tolist(), L.instId.head(3).tolist())
    print('합',d.reg.sum(),L.lbrjCnnmCnt.sum(),d.non.sum())
    L['k']=L.instId.str.lstrip('0'); d['k']=d['도서관코드'].fillna('').str.lstrip('0')
    print('코드 겹침',L.k.isin(d.k).sum())
    f=lambda s:s.fillna('').str.replace(r'\s','',regex=True)
    L['nm']=f(L.lbrryNm); d['nm']=f(d['도서관명']); L['ar']=L.fcar.round(0)
    for keys in(['k'],['nm','ar'],['nm']):
        a=L.drop_duplicates(keys,keep=False); b=d.drop_duplicates(keys,keep=False); m=a.merge(b,on=keys,suffixes=('','_y'))
        if not len(m): continue
        print(keys,'붙음',len(m),'현원=정규 사서직',(abs(m.lbrjCnnmCnt-m.reg)<.01).sum(),'현원=정규+비정규',(abs(m.lbrjCnnmCnt-m.reg-m.non)<.01).sum(), '비정규>0 관 중 정규만과 같음',(abs(m.lbrjCnnmCnt-m.reg)<.01)[m.non>0].mean())
    P=pd.read_csv(R+'/gov-lib-data/data/population/by_sigungu_202312.csv',encoding='utf-8-sig',dtype={'행정기관코드':str}); P=P[~P['시군구'].fillna('').str.strip().str.contains(' ')]
    pp=P['총인구'].groupby(P['행정기관코드'].str[:2].replace({'42':'51','45':'52'})).sum()/L.sggCd.str[:2].value_counts()
    # 비공개 표만으로: 시도는 붙인 줄에서
    a=L.drop_duplicates(['nm','ar'],keep=False).merge(d.drop_duplicates(['nm','ar'],keep=False),on=['nm','ar'],suffixes=('','_y'))
    a=a[a.lbrryFndnMnbdNm.isin(['지자체','교육청'])].copy()
    a['std']=4+a.sggCd.str[:2].map(pp).map(lambda x:max(0,int((x-2e4)//2e4)))+a.fcar.map(lambda x:max(0,int((x-330)//330)))
    a['all']=a.reg+a.non; a['bin']=pd.cut(a.fcar,[-1,660,1500,3000,5000,1e12],right=False,labels=False)
    def r(x,t):
        g=x.groupby('lbrryFndnMnbdNm')[['reg','all','std']].sum(); o=[]
        for c in('reg','all'):
            q=g[c]/g['std']*100; h=x.pivot_table(index='bin',columns='lbrryFndnMnbdNm',values=[c,'std'],aggfunc='sum').fillna(0)
            z=(h[c]['지자체']/h['std']['지자체']*h['std']['교육청']).sum()/h['std']['교육청'].sum()*100
            o.append((c,round(q['교육청'],1),round(q['지자체'],1),'차',round(q['교육청']-q['지자체'],1),'크기맞춤 차',round(q['교육청']-z,1)))
        print(t,len(x),o)
    r(a,'전체')
    for v,x in a.groupby('운영방식'):
        if x.lbrryFndnMnbdNm.nunique()==2 and x.groupby('lbrryFndnMnbdNm').size().min()>=10: r(x,'운영 '+v)
