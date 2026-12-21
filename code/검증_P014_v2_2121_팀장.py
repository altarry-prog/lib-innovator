"""C014-06·08 독립 재계산(21시 바퀴 팀장). 100m 격자·haversine·직접 짠 점-다각형 판정.
쓰기: python3 code/검증_P014_v2_2121_팀장.py <행정동 geojson> <culture-standard 경로> <gov-lib-data 경로>
좌표는 계산에만 쓰고 찍지 않는다."""
import sys, json, math, csv, gzip
import numpy as np
geo, cs, gl = sys.argv[1:4]
feats=[f for f in json.load(open(geo,encoding='utf8'))['features'] if '부천시' in f['properties'].get('adm_nm','')]
pop={}
for r in csv.DictReader(open(f'{gl}/data/sgis/emd_2025.csv',encoding='utf-8-sig')):
    pop[r['행정구역코드']]=int(r['인구'])
libs=[]
for r in csv.DictReader(gzip.open(f'{cs}/data/lbrry/latest.csv.gz','rt',encoding='utf-8-sig')):
    if r['SIGNGU_NM'].startswith('부천시') and r['CTPRVN_NM'].startswith('경기') and r['LBRRY_SE']=='공공도서관' and r['LATITUDE']:
        libs.append(r)
print('부천 공공도서관(좌표 있음):',len(libs),'| 동:',len(feats))
def hav(la1,lo1,la2,lo2):
    p=np.pi/180; a=np.sin((la2-la1)*p/2)**2+np.cos(la1*p)*np.cos(la2*p)*np.sin((lo2-lo1)*p/2)**2
    return 6371.0088*2*np.arcsin(np.sqrt(a))
def inpoly(x,y,ring):
    ins=np.zeros(x.shape,bool); n=len(ring)
    for i in range(n):
        x1,y1=ring[i]; x2,y2=ring[(i+1)%n]
        c=((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/((y2-y1) if y2!=y1 else 1e-30)+x1)
        ins^=c
    return ins
STEP=int(sys.argv[4]) if len(sys.argv)>4 else 100
def pts(geom,step_m=STEP):
    polys=geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
    X=[];Y=[]
    for poly in polys:
        o=np.array(poly[0]); dlat=step_m/111320; dlon=step_m/(111320*math.cos(math.radians(o[:,1].mean())))
        gx,gy=np.meshgrid(np.arange(o[:,0].min(),o[:,0].max(),dlon),np.arange(o[:,1].min(),o[:,1].max(),dlat))
        gx=gx.ravel();gy=gy.ravel(); m=inpoly(gx,gy,poly[0])
        for h in poly[1:]: m&=~inpoly(gx,gy,h)
        X.append(gx[m]);Y.append(gy[m])
    return np.concatenate(X),np.concatenate(Y)
def open20(r,day):
    o,c=r['WEEKDAY_OPER_OPEN_HHMM'],r['WEEKDAY_OPER_COLSE_HHMM']
    if not o or not c: return False
    closed=r['CLOSE_DAY'].split('국가지정')[0].split('+')  # 맨 앞 요일 토막만
    return o<='20:00'<c and (day is None or day not in closed)
grid={}
for f in feats:
    grid[f['properties']['adm_cd']]=(f['properties']['adm_nm'].split()[-1],)+pts(f['geometry'])
print('격자점:',sum(len(g[1]) for g in grid.values()),'격자 간격 m:',STEP)
def run(sel,thr,label):
    lo=hi=est=0; nlo=nhi=0
    for cd,(nm,x,y) in grid.items():
        d=np.min([hav(y,x,float(l['LATITUDE']),float(l['LONGITUDE'])) for l in sel],axis=0)
        fr=(d>thr).mean(); n=pop[cd]
        est+=fr*n
        if fr==1: lo+=n; nlo+=1
        if fr>0: hi+=n; nhi+=1
    print(f'{label} {thr}km 밖: 하한 {nlo}동 {lo:,} / 추정 {est:,.0f} / 상한 {nhi}동 {hi:,} (여는 곳 {len(sel)})')
run(libs,1.5,'16곳'); run(libs,1.0,'16곳')
for day in '월금':
    run([l for l in libs if open20(l,day)],1.5,day+' 20시')
