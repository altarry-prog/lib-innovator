# 검증원 2: C049-04 (경계 파일 경로를 첫 인자로)
import sys,os,json,datetime; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import importlib
globals().update({k:v for k,v in vars(importlib.import_module('검증_P049_1121_검증원2')).items() if not k.startswith('__')})
import numpy as np
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer
TR=Transformer.from_crs(4326,5179,always_xy=True)
raw=[r for r in STD if r['LBRRY_SE']=='공공도서관']; pub=ruleD(raw)
def xy(r):
    try: y,x=float(r['LATITUDE']),float(r['LONGITUDE'])
    except ValueError: return None
    return (x,y) if 33<=y<=39 and 124<=x<=132 else None
print('좌표',sum(xy(r) is not None for r in pub))
sq=lambda s:re.sub(r'\s+',' ',s).strip()
H={}
for t in rd(B+'P044/휴관일_풀기표_v1.csv'):
    H[sq(t['꼴'])]=t
W='월화수목금'
def closed(s):
    t=H.get(sq(s))
    if t is None: return None,False
    c={(d,w) for d in t['매주 요일'] if d in W for w in range(1,6)}; un='모름' in t['일부 주 몇째 주'] or bool(t['모름'])
    for part in t['일부 주 몇째 주'].split():
        d,ws=part.split(':')
        if ws=='모름': continue
        for w in ws.split('·'):
            for k in((4,5) if w=='L' else (int(w),)): c.add((d,k))
    return {x for x in c if x[0] in W},un
CT='창원 화성 성남 청주 부천 남양주 천안 전주 안산 평택 안양 김해 파주 시흥'.split()
GJ=json.load(open(sys.argv[1]))['features']; E=rd(G+'gov-lib-data/data/sgis/emd_2025.csv')
print('연도',{r['연도'] for r in E})
wd=Counter()
d=datetime.date(2026,1,1)
while d.year==2026:
    if d.weekday()<5: wd[(W[d.weekday()],(d.day-1)//7+1)]+=1
    d+=datetime.timedelta(1)
print('평일',sum(wd.values()))
CELL=[(d,w) for d in W for w in range(1,6)]; res={};resw={}
for c in CT:
    c+='시'
    em=[r for r in E if r['시군구'].split() and r['시군구'].split()[0]==c]
    fs=[f for f in GJ if f['properties']['sggnm'].startswith(c)]
    by={f['properties']['adm_cd']:f for f in fs}
    miss=byname=0; P=[];pop=[]
    for r in em:
        f=by.get(r['행정구역코드']); q=lambda s:s.replace(' ','').replace('·','.').replace('ㆍ','.')
        nmf=lambda f:f['properties']['adm_nm'].split()[-1]
        if not(f and q(nmf(f))==q(r['행정구역명'])):
            z=[g for g in fs if q(nmf(g))==q(r['행정구역명'])]; f=z[0] if len(z)==1 else None; byname+=1
        pop.append(int(r['인구']))
        if f is None: miss+=1; P.append(None); print('  못이음',c,r['행정구역명'],r['인구'],len(z));continue
        P.append(transform(TR.transform,shape(f['geometry'])))
    L=[r for r in pub if sig(r)[1]==c]; Lr=[r for r in raw if sig(r)[1]==c]
    O=[r for r in L if open20(r) and xy(r)]; cz=[closed(r['CLOSE_DAY']) for r in O]
    dist=np.array([[p.distance(Point(TR.transform(*xy(r)))) if p is not None else 9e9 for r in O] for p in P]); pop=np.array(pop)
    sh={}
    for ce in CELL:
        on=[i for i,(k,u) in enumerate(cz) if k is None or ce not in k]
        g=pop[dist[:,on].min(axis=1)>1500].sum() if on else pop.sum(); sh[ce]=g
    m=sum(sh.values())/25; w=sum(sh[k]*wd[k] for k in CELL)/sum(wd.values())
    res[c]=m/pop.sum()*100;resw[c]=w/pop.sum()*100
    print(c,'동',len(em),'이름이음',byname,'못',miss,'줄',len(Lr),len(L),'좌표없음',sum(xy(r) is None for r in L),'20시',len(O),'꼴없음',sum(k is None for k,u in cz),'모름',sum(u for k,u in cz),round(m,1),pop.sum(),round(res[c],3),round(resw[c],3))
    if c=='부천시': print('  10%넘는 칸',[''.join(map(str,k)) for k in CELL if sh[k]/pop.sum()>.1],'0명',[k for k in CELL if sh[k]==0].__len__(),{k:int(v) for k,v in sh.items() if v})
a=sorted(res,key=res.get);b=sorted(resw,key=resw.get); print(a,a==b,[round(res[x],2) for x in a],'부천',a.index('부천시')+1)
