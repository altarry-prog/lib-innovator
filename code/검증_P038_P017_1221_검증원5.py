"""검증원 5 (2026-12-22 12시 바퀴): C038-18·19·20, C017-24 — 주장 문장과 원천만 보고 새로 계산."""
import sys, numpy as np, pandas as pd
from multiprocessing import Pool
G='/home/claude/gov-lib-data/data/'
L=['초등','중학교','고등학교']
rd=lambda p: pd.read_csv(G+p,dtype=str,encoding='utf-8-sig',keep_default_na=False)
num=lambda s: pd.to_numeric(s.str.replace(',',''),errors='coerce')

def c18():
    g=rd('gg/Schoollibrryopert/list.csv'); g=g[g.INFO_PBLNTF_SCHOOL_CD!='']
    print('C038-18 해별 HOLD 값 있는 줄', g[g.LIBR_QULFCERT_HOLD_CNT!=''].groupby('STD_YY').size().to_dict())
    for s in range(2016,2026):
        a=g[g.STD_YY==str(s)].drop_duplicates('INFO_PBLNTF_SCHOOL_CD').set_index('INFO_PBLNTF_SCHOOL_CD')
        for y in (2024,2025,2026):
            b=pd.concat([rd(f'schoollib/{y}/{l}_운영현황.csv') for l in L]).drop_duplicates('SCHUL_CODE').set_index('SCHUL_CODE')
            j=a.join(b,how='inner',rsuffix='_s')
            e=(j.LIBR_QULFCERT_HOLD_CNT==j.LBRRY_CRQFC_RET_STAFF_FGR).mean()*100
            u=(num(j.LIBR_QULFCERT_NON_HOLD_CNT).fillna(0)==num(j.LBRRY_CRQFC_UN_RET_STAFF_FGR).fillna(0)).mean()*100
            print(s,y,len(j),f'{e:.2f} non {u:.2f}')

def sample():
    fr=[]
    for y in (2024,2025,2026):
        for l in L:
            a=rd(f'schoollib/{y}/{l}_운영현황.csv'); b=rd(f'schoollib/{y}/{l}_이용현황.csv')
            r=[]
            for d in (a,b):
                if y==2024:
                    dup=d.SCHUL_CODE.duplicated(keep=False)
                    d=d[~(dup&(d['시군구코드_조회']=='41590'))]
                assert d.SCHUL_CODE.is_unique
                r.append(d)
            m=r[0][['SCHUL_CODE','ATPT_OFCDC_ORG_NM','ADRCD_CD','LBRRY_CRQFC_RET_STAFF_FGR']].merge(r[1][['SCHUL_CODE','LBRRY_LN_DTA_FGR','LYR_ALL_STDNT_FGR']],on='SCHUL_CODE')
            fr.append(pd.DataFrame(dict(code=m.SCHUL_CODE,lv=l,yr=y,off=m.ATPT_OFCDC_ORG_NM,adr=m.ADRCD_CD,
              D=(num(m.LBRRY_CRQFC_RET_STAFF_FGR).fillna(0)>=1).astype(int),ln=num(m.LBRRY_LN_DTA_FGR),st=num(m.LYR_ALL_STDNT_FGR))))
    p=pd.concat(fr).pivot(index=['code','lv'],columns='yr'); p.columns=[f'{a}{b}' for a,b in p.columns]
    n=[c for c in p if c[:2] in('ln','st')]; p=p.dropna(subset=n); n0=len(p)
    p=p[~p.off2026.str.contains('광주|전남|세종')]; n1=len(p)
    r=p.st2026/p.st2024
    p=p[(p[['st2024','st2025','st2026']]>=30).all(axis=1)&(p[['ln2024','ln2025','ln2026']]>0).all(axis=1)&(r>=.7)&(r<=1/.7)].reset_index()
    print('표본',n0,n0-n1,len(p),'교육청 이름이 해마다 다른 곳',int(((p.off2024!=p.off2025)|(p.off2025!=p.off2026)).sum()),'주소 앞5 다른 곳',int((p.adr2024.str[:5]!=p.adr2026.str[:5]).sum()))
    for y in (2024,2025,2026): p[f'y{y}']=p[f'ln{y}']/p[f'st{y}']; p[f'l{y}']=np.log(p[f'y{y}'])
    u=pd.read_csv(G+'unified/by_sigungu.csv',dtype=str); 
    return p.sort_values(['code','lv'],kind='stable').reset_index(drop=True),u

def pub(p,u,yy):
    i=u.columns
    a=u[(u['자료id']=='libsta')&(u['기준일']=='2024년 실적')&u['항목'].str.contains('공공도서관')]
    b=u[(u['자료id']=='population')&(u['기준일'].str.replace(r'\D','',regex=True).str[:6]=='202610')]
    return a,b

def one(rng,d,T,dv,off,B=1000):
    e=lambda t: dv[t==1].mean()-dv[t==0].mean()
    real=e(T); groups=[np.flatnonzero(off==o) for o in sorted(set(off))]
    n1=T.sum(); n0=len(T)-n1; S=dv.sum(); c=0; w=np.empty(len(T))
    for _ in range(B):
        for g in groups: w[g]=rng.permutation(T[g])
        s=(w*dv).sum(); f=s/n1-(S-s)/n0
        c+=abs(f)>=abs(real)-1e-12
    return real,(c+1)/(B+1),int(n1),int(n0)

def run(a):
    seed,p,skip=a; rng=np.random.default_rng(seed); o={}
    def t(key,m,T,dv):
        m=m.values; o[key]=one(rng,None,T[m].values.astype(float),dv[m].values,p.off2026.values[m])
    for l in L:
        for x,y in ((2024,2025),(2025,2026)):
            for d in (0,1):
                m=(p.lv==l)&(p[f'D{x}']==d); T=(p[f'D{y}']==1-d).astype(int)
                for v in 'yl': t(('1',l,y,f'{d}→{1-d}',v),m,T,p[f'{v}{y}']-p[f'{v}{x}'])
    for l in L:
        for d in (0,1):
            m=(p.lv==l)&(p.D2024==d)&(p.D2025==d); T=(p.D2026==1-d).astype(int)
            t(('2pre',l,d),m,T,p.y2025-p.y2024)
            if not skip: t(('2post',l,d),m,T,p.y2026-p.y2025)
    for l in L:
        for h in (0,1):
            for x,y in ((2024,2025),(2025,2026)):
                m=(p.lv==l)&(p.D0_hi==h)&(p[f'D{x}']==0); t(('3',l,'많음' if h else '적음',y),m,(p[f'D{y}']==1).astype(int),p[f'y{y}']-p[f'y{x}'])
    return seed,skip,o

def bh(ps):
    s=np.sort(ps); n=len(s); return np.minimum.accumulate((s*n/np.arange(1,n+1))[::-1])[::-1].min()

def c19():
    p,u=sample(); a=u[u['자료id']=='libsta']
    it=a[a['기준일']=='2024년 실적']; print(it['항목'].unique()[:12])
    k=[c for c in u.columns if '코드' in c][0]
    lib=it[it['항목'].isin(LIBITEM)].drop_duplicates(k).set_index(k)['값'].astype(float)
    po=u[(u['자료id']=='population')]; print(po[['항목','기준일']].drop_duplicates().head(8).values.tolist())
    po=po[po['항목'].isin(POPITEM)].drop_duplicates(k).set_index(k)['값'].astype(float)
    for yy in (2024,2026):
        c=p[f'adr{yy}'].str[:5]; c=c.where(c.isin(lib.index),c.str[:4]+'0')
        r=c.map(lib)/c.map(po)*1e5; print(yy,'주소로: 못 붙음',r.isna().sum(),'시군구',c.nunique(),'중앙값',r.median()); hi=(r>=r.median()).astype(int)
        if yy==2024: h24=hi
    print('두 해 나눔이 다른 학교',(h24!=hi).sum()); p['D0_hi']=hi
    jobs=[(3803,p,False),(3803,p,True)]+[(s,p,False) for s in range(1,21)]
    with Pool() as P: R=P.map(run,jobs,chunksize=1)
    S=[]
    for s,sk,o in R:
        one_=[v[1] for q,v in o.items() if q[0]=='1']; pre=[round(v[1],3) for q,v in o.items() if q[0]=='2pre']
        if s==3803: 
            for q,v in o.items():
                if q[0]!='1' or v[1]<.07: print(q,round(v[0],3),round(v[1],4),v[2:])
        t3=[(q[1:],round(v[1],3)) for q,v in o.items() if q[0]=='3' and v[1]<.05]
        z=o[('1','중학교',2026,'1→0','y')][1]
        print(s,'건너뜀' if sk else '',[(q[1:],round(v[1],3)) for q,v in o.items() if q[0]=='1' and v[1]<.05],'중1→0y',round(z,3),'BH',round(bh(one_),3),'본페로니 최소',round(min(one_)*24,2),'사전',pre,'③',t3)
LIBITEM=['공공도서관 수(국가도서관통계)']; POPITEM=['총인구']

def c20():
    f={}
    for l in L+['특수','각종']:
        d=rd(f'schoollib/2025/{l}_운영현황.csv').drop_duplicates('SCHUL_CODE'); n=num(d.LBRRY_FGR); f[l]=(len(d),int(n.sum()),int((n>=1).sum()))
    print('C038-20',f,'초중고 합',sum(f[l][1] for l in L),sum(f[l][2] for l in L),'다섯',[sum(v[i] for v in f.values()) for i in range(3)])
    print('차',[f[l][1]-x for l,x in zip(L,(6251,3252,2380))],6251+3252+2380)
    A=rd('gg/Schoollibrryopert/list.csv');B=rd('gg/Schoollibrryuse/list.csv'); k=['STD_YY','INFO_PBLNTF_SCHOOL_CD']; z=[]
    for d in (A,B):
        e=d[d.INFO_PBLNTF_SCHOOL_CD=='']; print('빈 코드',len(e),sorted(e.STD_YY.unique())); d=d[d.INFO_PBLNTF_SCHOOL_CD!='']; print('중복',d.duplicated(k).sum()); z.append(d)
    m=z[0].merge(z[1],on=k,suffixes=('','_u')); print('결합',len(m))
    al=pd.concat([m[['INFO_PBLNTF_SCHOOL_CD','SCHOOL_RK_NM']]]); al=al[al.SCHOOL_RK_NM!='']
    mo=al.groupby('INFO_PBLNTF_SCHOOL_CD').SCHOOL_RK_NM.agg(lambda s:s.mode().iloc[0])
    m['rk']=m.INFO_PBLNTF_SCHOOL_CD.map(mo)
    q=m[m.rk.isin(['초등학교','중학교','고등학교'])&(m.EXCLSN_YN=='N')&(m.EXCLSN_YN_u=='N')]
    print('코드',q.INFO_PBLNTF_SCHOOL_CD.nunique(),'열한 해',(q.groupby('INFO_PBLNTF_SCHOOL_CD').STD_YY.nunique()==11).sum(),'줄',len(q))
    s,ln,r=num(q.BFYY_ALL_STDNT_CNT),num(q.LIBRRY_LOAN_DATA_CNT),num(q.PERPSN_LOAN_DATA_CNT_RT); w=(s>0)&r.notna()
    x=(ln/s)[w]
    for nm,rr in (('짝수반올림',x.round(1)),('반올림',np.floor(x*10+.5)/10)): 
        print(nm,int(w.sum()),'그대로',int(((rr-r[w]).abs()<=.05).sum()),'+1e-9',int(((rr-r[w]).abs()<=.05+1e-9).sum()))

def c1724():
    cl=lambda s:s.str.strip().str.replace(',','')
    g=rd('gg/Schoollibrrydatahold/list.csv'); g=g[g.INFO_PBLNTF_SCHOOL_CD!='']
    for y,s in ((2024,2024),(2025,2025),(2024,2023)):
        a=rd(f'schoollib/{y}/초등_자료보유.csv'); b=g[g.STD_YY==str(s)]; b=b.assign(k=b.INFO_PBLNTF_SCHOOL_CD.str.strip(),p=cl(b.BOOK_DATA_CNT)+'|'+cl(b.ALL_STDNT_CNT)); a=a.assign(p=cl(a.GNRL_BOKS_FGR)+'|'+cl(a.PBAN_YR_ALL_STDNT_FGR))
        a=a[a.SCHUL_CODE.isin(b.k)]; n=a.groupby('SCHUL_CODE').p.agg(['size','nunique'])
        A=a.groupby('SCHUL_CODE').p.first(); B=b.groupby('k').p.first().reindex(A.index)
        print('C017-24',y,s,(A==B).sum(),len(A),'겹침',(n['size']>1).sum(),'최대 줄',n['size'].max(),'짝 다름',(n['nunique']>1).sum(),'gg 겹침',b.k.duplicated().sum(),'전체 schoollib 겹침',len(a)-len(A))
if __name__=='__main__':
    for f in sys.argv[1:]: globals()[f]()
