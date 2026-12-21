"""검증원 2026-12-21 22:21 바퀴 — C014-11, C010-11~15, C003-05 독립 재계산.
연구원 코드는 보지 않고 claims 문장·진행 글 정의만 보고 새로 짰다. 좌표는 출력하지 않는다.
쓰는 법: python3 -I code/검증_P014_P010_P003_2221.py <HangJeongDong_ver20261001.geojson 경로> [--a8-both]
  자료 경로: <자료>/culture-standard, <자료>/gov-lib-data (읽기만)
  동 경계: github.com/vuski/admdongkor ver20261001 (CC BY 4.0) 을 받아 경로로 넘긴다.
"""
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import sys
GEO=sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--') else None
print('==== P010 ====')
import csv,gzip,re,collections
R=list(csv.DictReader(gzip.open(_os.path.join(LAB_DATA, 'culture-standard/data/lbrry/latest.csv.gz'),'rt',encoding='utf-8-sig')))
TOK=['전남광주통합특별시','전라남도','광주광역시']
def nm(s):
    s=s or ''
    for t in TOK: s=s.replace(t,'@')
    return re.sub(r'\s+','',s)
GJ={'동구','서구','남구','북구','광산구'}
def sido(r):
    c=r['CTPRVN_NM']
    if c in TOK: return '광주광역시' if r['SIGNGU_NM'] in GJ else '전라남도'
    return c
def hascoord(r):
    try: return float(r['LATITUDE'])!=0 and float(r['LONGITUDE'])!=0
    except: return False
# ①
best={}
for i,r in enumerate(R):
    k=(r['LBRRY_SE'],nm(r['LBRRY_NM']),nm(r['RDNMADR']))
    if k not in best or r['REFERENCE_DATE']>R[best[k]]['REFERENCE_DATE']: best[k]=i
S1=[R[i] for i in sorted(best.values())]
def cnt(S): return len(S),sum(r['LBRRY_SE']=='공공도서관' for r in S)
print('raw',cnt(R),'step1',cnt(S1))
def addr2(a): return nm(re.split(r'\(',a or '')[0])
have=set((sido(r),r['SIGNGU_NM'],r['LBRRY_SE'],nm(r['LBRRY_NM']),addr2(r['RDNMADR'])) for r in S1 if hascoord(r))
S2=[r for r in S1 if hascoord(r) or (sido(r),r['SIGNGU_NM'],r['LBRRY_SE'],nm(r['LBRRY_NM']),addr2(r['RDNMADR'])) not in have]
print('step2',cnt(S2))
# 부평 남동 연수 A1
for g in ['부평구','남동구','연수구']:
    for lab,S in [('v2',S1),('v3',S2)]:
        p=[r for r in S if sido(r)=='인천광역시' and r['SIGNGU_NM']==g and r['LBRRY_SE']=='공공도서관']
        print(g,lab,sum(map(hascoord,p)),len(p),round(sum(map(hascoord,p))/len(p),3))

L=list(csv.DictReader(gzip.open(_os.path.join(LAB_DATA, 'culture-standard/data/lifelong-lecture/latest.csv.gz'),'rt',encoding='utf-8-sig')))
B=list(csv.DictReader(open(_os.path.join(LAB_DATA, 'gov-lib-data/data/building/library_building.csv'),encoding='utf-8-sig')))
AB={'서울':'서울특별시','부산':'부산광역시','대구':'대구광역시','인천':'인천광역시','광주':'광주광역시','대전':'대전광역시','울산':'울산광역시','세종':'세종특별자치시','경기':'경기도','강원':'강원특별자치도','충북':'충청북도','충남':'충청남도','전북':'전북특별자치도','전남':'전라남도','경북':'경상북도','경남':'경상남도','제주':'제주특별자치도'}
def bsido(s,g):
    s=AB.get(s,s)
    if s in TOK: s='광주광역시' if g in GJ else '전라남도'
    return s
# A8: 건축물대장 줄 수(연결된 줄 전부 = 연구원 값과 같음). 연면적·사용승인연도 둘 다 찬 줄만 세면 A8<0.8 163, 7.0 이상 18곳
A8_BOTH='--a8-both' in sys.argv
bc=collections.Counter((bsido(b['시도'],b['시군구']),b['시군구']) for b in B if (not A8_BOTH) or (b['연면적㎡'].strip() and b['사용승인연도'].strip()))
# A7
a7=set()
for l in L:
    if not (l['EDC_START_DAY'][:4]=='2026' or l['EDC_END_DAY'][:4]=='2026'): continue
    if '도서관' not in (l['EDC_PLACE']+l['OPER_INSTITUTION_NM']): continue
    p=l['INSTT_NM'].split()
    if len(p)<2: continue
    s=p[0]; g=' '.join(p[1:])
    if s in TOK: s='광주광역시' if g in GJ else '전라남도'
    a7.add((s,g)); 
    if len(p)>2: a7.add((s,p[1]))
def t(x):
    x=(x or '').strip().replace(':','')
    return int(x) if x.isdigit() else None
EMPTY={'','휴관','없음','-','해당없음','없음.','0'}
def score(S):
    g=collections.defaultdict(lambda:{'p':[],'s':[]})
    for r in S:
        k=(sido(r),r['SIGNGU_NM'])
        if r['LBRRY_SE']=='공공도서관': g[k]['p'].append(r)
        elif r['LBRRY_SE']=='작은도서관': g[k]['s'].append(r)
    out={}
    for k,v in g.items():
        p=v['p']
        if not p: continue
        n=len(p)
        def a2(r):
            o,c=t(r['WEEKDAY_OPER_OPEN_HHMM']),t(r['WEEKDAY_OPER_COLSE_HHMM'])
            return o is not None and c is not None and c!=0 and o<c
        def num(x):
            try: return float(x)>0
            except: return False
        A=[sum(map(hascoord,p))/n, sum(map(a2,p))/n,
           sum(r['CLOSE_DAY'].strip() not in EMPTY for r in p)/n,
           sum(bool(r['HOMEPAGE_URL'].strip()) for r in p)/n,
           sum(num(r['BULD_AR']) and num(r['SEAT_CO']) for r in p)/n,
           (sum(map(hascoord,v['s']))/len(v['s'])) if v['s'] else 0,
           1.0 if k in a7 else 0.0,
           min(1,bc.get(k,0)/n)]
        out[k]=A
    return out
for lab,S in [('v3①만',S1),('v3',S2)]:
    o=score(S); print(lab,len(o))
    print(' <0.8', [sum(a[i]<0.8 for a in o.values()) for i in range(8)])
    print(' <0.5', [sum(a[i]<0.5 for a in o.values()) for i in range(8)], '<1.0',[sum(a[i]<1.0 for a in o.values()) for i in range(8)])
    tot={k:sum(a) for k,a in o.items()}
    s=sorted(tot.values(),reverse=True)
    print(' 8.0',sum(abs(x-8)<1e-9 for x in s),'>=7',sum(x>=7-1e-9 for x in s))
    bk=('경기도','부천시'); b=tot.get(bk); print(' 부천',b and round(b,3),1+sum(x>b+1e-9 for x in s),1+sum(v>b+1e-9 for k,v in tot.items() if k[0]=='경기도'))
    for g in ['부평구','남동구','연수구']: print(' ',g,[round(x,3) for x in o[('인천광역시',g)]],round(tot[('인천광역시',g)],3))

print('==== P003 ====')
import csv,re,collections
D=_os.path.join(LAB_DATA, 'gov-lib-data/data/')
P=[r for r in csv.DictReader(open(D+'population/by_sigungu_202512.csv',encoding='utf-8-sig'))]
U=[dict(r,시군구=r['시군구'] or r['시도']) for r in P if (r['시군구'] and ' ' not in r['시군구']) or r['시도'].startswith('세종')]
print('units',len(U),sum(int(r['총인구']) for r in U))
pop={(r['시도'],r['시군구']):int(r['총인구']) for r in U}
code={r['행정기관코드'][:5]:(r['시도'],r['시군구']) for r in U}
sidos=set(r['시도'] for r in U); print(sidos)
ALIAS={'강원도':'강원특별자치도','전라북도':'전북특별자치도','제주도':'제주특별자치도','세종시':'세종특별자치시'}
GJ={'동구','서구','남구','북구','광산구'}
names=collections.defaultdict(list)
for s,g in pop: names[g].append(s)
def unit(addr):
    t=(addr or '').split()
    if len(t)<2: return None
    s=ALIAS.get(t[0],t[0])
    if s in ('전남광주통합특별시','전라남도','광주광역시'):
        s='광주광역시' if t[1] in GJ else '전라남도'
    if s=='세종특별자치시': return (s,'세종특별자치시') if (s,'세종특별자치시') in pop else None
    g=t[1]
    if (s,g) in pop: return (s,g)
    return None
def cnt_ld(f,place):
    c=collections.Counter(); miss=0; seen=set()
    for r in csv.DictReader(open(D+f,encoding='utf-8-sig')):
        if r['SALS_STTS_NM'] not in ('영업/정상',) and r['DTL_SALS_STTS_NM']!='영업중': continue
        a=r['ROAD_NM_ADDR'].strip() or r['LOTNO_ADDR'].strip()
        u=unit(a)
        if not u: miss+=1; continue
        if place:
            k=re.split(r'[,(]',a)[0].strip()
            k=re.sub(r'\s+',' ',k)
            if k in seen: continue
            seen.add(k)
        c[u]+=1
    return c,miss
def cnt_cg(d):
    c=collections.Counter(); miss=0
    for r in csv.DictReader(open(D+d+'/list.csv',encoding='utf-8-sig')):
        sc=r['sggCd'][:5]; u=code.get(sc) or code.get(sc[:4]+'0')
        if not u: miss+=1; continue
        c[u]+=1
    return c,miss
C={}
for nm,d in [('도서관','chongram-lib'),('박물관','chongram-museum'),('미술관','chongram-gallery'),('문예회관','chongram-arts-hall')]:
    C[nm],m=cnt_cg(d); print(nm,'miss',m,sum(C[nm].values()))
    if m: print('  ',collections.Counter(r['sggCd'] for r in csv.DictReader(open(D+d+'/list.csv',encoding='utf-8-sig')) if not (code.get(r['sggCd'][:5]) or code.get(r['sggCd'][:5][:4]+'0'))))
for place in [False,True]:  # False=인허가 건수, True=장소(건물 주소 쉼표·괄호 앞)
    C['공연장'],m1=cnt_ld('localdata-performance_halls/list.csv',place)
    C['영화'],m2=cnt_ld('localdata-movie_theaters/list.csv',place)
    print('place',place,'miss',m1,m2,'부천',C['공연장'][('경기도','부천시')],C['영화'][('경기도','부천시')])
    dens={k:{u:C[k][u]/pop[u]*1e5 for u in pop} for k in C}
    N=len(pop)
    def pct(k,u):
        v=dens[k][u]; vals=dens[k].values()
        return (sum(x<v-1e-12 for x in vals)+0.5*sum(abs(x-v)<=1e-12 for x in vals))/N*100
    idx6={u:sum(pct(k,u) for k in C)/6 for u in pop}
    idx5={u:sum(pct(k,u) for k in C if k!='영화')/5 for u in pop}
    G=[u for u in pop if not re.search('특별시|광역시',u[0]) and u[1].endswith('시') and 500000<=pop[u]<1000000]
    print(len(G),sorted(g[1] for g in G))
    b=('경기도','부천시')
    def rk(m): return 1+sum(m[g]>m[b]+1e-12 for g in G)
    for k in ['공연장','영화']: print(k,C[k][b],round(dens[k][b],4),rk(dens[k]))
    print('idx6',round(idx6[b],2),rk(idx6),'idx5',round(idx5[b],2),rk(idx5))
    print(' idx6 order',[ (g[1],round(idx6[g],1)) for g in sorted(G,key=lambda g:-idx6[g])])

print('==== P014 ====')
if GEO:
    import json,csv,gzip,math,re,collections,sys
    G=json.load(open(GEO))
    F=[f for f in G['features'] if '부천' in f['properties'].get('adm_nm','')]
    print(len(F),F[0]['properties'])
    L=[r for r in csv.DictReader(gzip.open(_os.path.join(LAB_DATA, 'culture-standard/data/lbrry/latest.csv.gz'),'rt',encoding='utf-8-sig')) if r['SIGNGU_NM']=='부천시' and r['LBRRY_SE']=='공공도서관']
    print(len(L))
    for r in L: print(r['LBRRY_NM'],r['WEEKDAY_OPER_OPEN_HHMM'],r['WEEKDAY_OPER_COLSE_HHMM'],r['CLOSE_DAY'])
    def t(x): return int(x.replace(':',''))
    def is_open(r,day): return t(r['WEEKDAY_OPER_COLSE_HHMM'])>=2000 and day not in r['CLOSE_DAY'].split('+')[0:2] and not r['CLOSE_DAY'].startswith(day+'+')
    DAYS={'월':['월'],'화~목':['화'],'금':['금']}
    def opn(day): return [r for r in L if t(r['WEEKDAY_OPER_COLSE_HHMM'])>=2000 and day not in re.split(r'[+(]',r['CLOSE_DAY'])]
    for d in ['월','화','수','목','금']: print(d,len(opn(d)),[r['LBRRY_NM'] for r in opn(d)] if d in '월금' else '')
    P={}
    for r in csv.DictReader(open(_os.path.join(LAB_DATA, 'gov-lib-data/data/sgis/emd_2025.csv'),encoding='utf-8-sig')):
        if r['시군구'].startswith('부천'): P[r['행정구역명']]=int(r['인구'])
    print('sgis 부천',len(P),sum(P.values()))
    def rings(g):
        return [p for p in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']])]
    def area_c(g):
        A=cx=cy=0
        for poly in rings(g):
            for k,ring in enumerate(poly):
                a=x=y=0
                for (x0,y0),(x1,y1) in zip(ring,ring[1:]):
                    c=x0*y1-x1*y0; a+=c; x+=(x0+x1)*c; y+=(y0+y1)*c
                A+=a/2; cx+=x/6; cy+=y/6
        return cx/A,cy/A
    def vert_mean(g):
        pts=[pt for poly in rings(g) for pt in poly[0][:-1]]
        return sum(p[0] for p in pts)/len(pts),sum(p[1] for p in pts)/len(pts)
    def inside(g,x,y):
        c=False
        for poly in rings(g):
            for ring in poly:
                for (x0,y0),(x1,y1) in zip(ring,ring[1:]):
                    if (y0>y)!=(y1>y) and x<x0+(y-y0)*(x1-x0)/(y1-y0): c=not c
        return c
    def interior(g):
        cx,cy=area_c(g)
        if inside(g,cx,cy): return cx,cy,'c'
        xs=[]
        for poly in rings(g):
            for ring in poly:
                for (x0,y0),(x1,y1) in zip(ring,ring[1:]):
                    if (y0>cy)!=(y1>cy): xs.append(x0+(cy-y0)*(x1-x0)/(y1-y0))
        xs.sort(); best=max(zip(xs[::2],xs[1::2]),key=lambda s:s[1]-s[0])
        return (best[0]+best[1])/2,cy,'s'
    def hav(a,b):
        R=6371.0088; la1,la2=math.radians(a[1]),math.radians(b[1]); dl=math.radians(b[0]-a[0])
        h=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin(dl/2)**2
        return 2*R*math.asin(math.sqrt(h))
    D={}
    for f in F:
        n=f['properties']['adm_nm'].split()[-1]
        D[n]={'area':area_c(f['geometry']),'vert':vert_mean(f['geometry']),'int':interior(f['geometry'])[:2]}
    print('geo-pop 이름 안 맞음',set(D)^set(P))
    tot=sum(P.get(n,0) for n in D)
    res={}
    for meth in ['area','vert','int']:
        for d in ['월','화','금']:
            libs=[(float(r['LONGITUDE']),float(r['LATITUDE'])) for r in opn(d)]
            far=sorted(n for n in D if min(hav(D[n][meth],l) for l in libs)>1.5)
            res[(meth,d)]=far
            print(meth,d,len(libs),'관',len(far),'동',sum(P[n] for n in far),f"{sum(P[n] for n in far)/tot*100:.1f}%")
    
    def geos_ip(g):
        best=None
        for poly in rings(g):
            ys=[p[1] for p in poly[0]]; c=(min(ys)+max(ys))/2
            hi=max(ys); lo=min(ys)
            for ring in poly:
                for p in ring:
                    y=p[1]
                    if y<=c: lo=max(lo,y)
                    else: hi=min(hi,y)
            sy=(hi+lo)/2
            xs=[]
            for ring in poly:
                for (x0,y0),(x1,y1) in zip(ring,ring[1:]):
                    if (y0>sy)!=(y1>sy): xs.append(x0+(sy-y0)*(x1-x0)/(y1-y0))
            xs.sort()
            for a,b in zip(xs[::2],xs[1::2]):
                if best is None or b-a>best[0]: best=(b-a,((a+b)/2,sy))
        return best[1]
    D={f['properties']['adm_nm'].split()[-1]:geos_ip(f['geometry']) for f in F}
    for d in ['월','화','금']:
        libs=[(float(r['LONGITUDE']),float(r['LATITUDE'])) for r in opn(d)]
        far=sorted(n for n in D if min(hav(D[n],l) for l in libs)>1.5)
        print('GEOS식 안쪽점',d,len(far),sum(P[n] for n in far))
