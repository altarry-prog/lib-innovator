# 검증원 1: C049-09 를 문장만 보고 다시 계산
import pandas as pd,json,re,numpy as np,importlib.util
from shapely.geometry import shape,Point
from shapely import STRtree,make_valid
from shapely.ops import transform
from pyproj import Transformer
sp=importlib.util.spec_from_file_location('v','/home/claude/lib-innovator/code/검증_1021_1.py'); v=importlib.util.module_from_spec(sp); sp.loader.exec_module(v)
D,n=v.ruleD(['공공도서관']); print(n)
GJ='/tmp/claude-0/-home-claude/34eaec3a-0316-521d-b29c-0a140fc938a1/scratchpad/v1/hj.geojson'
F=json.load(open(GJ))['features']; tr=Transformer.from_crs(4326,5179,always_xy=True).transform
P=pd.DataFrame([f['properties'] for f in F]); P['nm']=P.adm_nm.str.split().str[-1]
E=pd.read_csv(v.P+'gov-lib-data/data/sgis/emd_2025.csv',dtype=str,encoding='utf-8-sig'); E['p']=E['인구'].astype(float)
E['g']=E['시도']+' '+E['시군구'].str.split().str[0]; print(len(E),E.g.nunique())
code={c:i for i,c in P.adm_cd.items()}; m={}
for i,r in E.iterrows():
    j=code.get(r['행정구역코드'])
    if j is not None and P.nm[j]==r['행정구역명']: m[i]=j
used=set(m.values()); print('①',len(m))
for i,r in E.iterrows():
    if i in m: continue
    c=[j for j in P.index[(P.nm==r['행정구역명'])] if P.adm_cd[j][:2]==r['시도코드'][:2]]
    c2=[j for j in c if P.sggnm[j][:2]==r['시군구'][:2]]
    if len(c2)==1: m[i]=c2[0]
    elif not c2 and len(c)==1: m[i]=c[0]
    else: print('못이음',r['시도'],r['시군구'],r['행정구역명'],len(c),len(c2))
E=E.loc[list(m)].copy(); E['j']=[m[i] for i in E.index]; print('이음',len(E),'겹침',E.j.duplicated().sum())
geo=[transform(tr,shape(f['geometry'])) for f in F]; geo=[g if g.is_valid else make_valid(g) for g in geo]
E['geo']=[geo[j] for j in E.j]
ok=E.groupby('g')['행정구역명'].apply(lambda s:s.str.contains('[동가]$').all()); T=list(ok[ok].index); print('견줌',len(T))
D=D.copy(); D['x']=pd.to_numeric(D.LONGITUDE,errors='coerce');D['y']=pd.to_numeric(D.LATITUDE,errors='coerce'); D=D[D.x.notna()&D.y.notna()&(D.x!=0)]; print('좌표',len(D))
pt=[Point(tr(a,b)) for a,b in zip(D.x,D.y)]; D['pt']=pt
eg=E.geo.to_list(); tree=STRtree(eg)
def loc(p):
    q=tree.query(p,predicate='intersects'); return E.g.iloc[q[0]] if len(q) else E.g.iloc[tree.nearest(p)]
D['g']=[loc(p) for p in pt]
def hm(s):
    m=re.match(r'^(\d\d):(\d\d)$',s); return int(m[1])*60+int(m[2]) if m else None
D['e']=[(hm(a) is not None) and bool(hm(b)) and hm(a)<=1200<hm(b) for a,b in zip(D.WEEKDAY_OPER_OPEN_HHMM,D.WEEKDAY_OPER_COLSE_HHMM)]; print('여는',D.e.sum())
H=pd.read_csv('/home/claude/lib-innovator/lab/board/P044/휴관일_풀기표_v1.csv',dtype=str,keep_default_na=False,encoding='utf-8-sig')
if __name__=='__main__': print(H.columns.to_list(),H['일부 주 요일'].unique()[:20],H['일부 주 몇째 주'].unique()[:40])
key=lambda s:re.sub(r'\s','',s)
hd={key(a):(b,c,w) for a,b,c,w in zip(H['꼴'],H['매주 요일'],H['일부 주 요일'],H['일부 주 몇째 주'])}
D['h']=[hd.get(key(x)) for x in D.CLOSE_DAY]; print('풀기표에 없음',D.h.isna().sum(),D[D.h.isna()].CLOSE_DAY.unique()[:10])
days='월화수목금'
def weeks(w,d):
    for t in w.split():
        a,b=t.split(':')
        if a==d: return set(re.findall('[1-5]',b))|({'4','5'} if 'L' in b else set())
    return set()
def closed(h,d,k=None):
    if not h: return False
    if d in h[0]: return True
    return bool(k and d in h[1] and k in weeks(h[2],d))
O=D[D.e]; opt=O.pt.to_list(); og=O.g.to_numpy()
import shapely
M={}
def run(nat,part):
    best={}
    for d in days:
        for k in('12345' if part else [None]):
            op=np.array([not closed(h,d,k) for h in O.h])
            if nat:
                t=STRtree([p for p,o in zip(opt,op) if o]); 
                hit=np.zeros(len(E),bool); q=t.query(eg,predicate='dwithin',distance=1500); hit[np.unique(q[0])]=True
            for g in T:
                if g not in idx: idx[g]=np.where(E.g.to_numpy()==g)[0]
                I=idx[g]; pop=E.p.to_numpy()[I]
                if nat: far=~hit[I]
                else:
                    ps=[p for p,o,z in zip(opt,op,og) if o and z==g]
                    if ps: mp=shapely.MultiPoint(ps); far=np.array([eg[i].distance(mp)>1500 for i in I])
                    else: far=np.ones(len(I),bool)
                best[g]=max(best.get(g,0),pop[far].sum()/pop.sum())
    s=pd.Series(best); b=s['경기도 부천시']; print('전국' if nat else '자기',part,round(b*100,2),'낮',(s<b).sum(),'높',(s>b).sum(),'같',(s==b).sum()-1,'중앙',round(s.median()*100,2))
idx={}
run(False,False);run(True,False);run(False,True)
