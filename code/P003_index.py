"""P003 문화 사각지대 지수. 사용: python3 P003_index.py <gov-lib-data/data 경로> [인구파일 by_sigungu_202512.csv]
- 인구: population/<파일> (행안부 주민등록). 단위=일반시(구 합산)·군·자치구·세종·제주 행정시.
- 총람(chongram-*): list.csv 의 sggCd(5자리)==인구 행정기관코드[:5]. 시 아래 구 코드는 시로 올림.
- 인허가(localdata-*): list.csv 의 도로명/지번 주소 앞 낱말로 시도·시군구 이름 연결. 영업 중(영업/영업중)만. (지방문화원은 상태칸이 비어 전부)
- 지수: 시설 종류별 '인구 10만 명당 개수'를 전체 단위(229)에서 중간순위 백분위(0~100)로 바꿔 평균.
"""
import csv,sys,collections,json
D=sys.argv[1]; POPF=sys.argv[2] if len(sys.argv)>2 else 'by_sigungu_202512.csv'
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
pop=rd(f'{D}/population/{POPF}')
def is_gu_of_si(n): return ' ' in n and n.split(' ')[0].endswith('시')
units={}   # code5 -> dict
for r in pop:
    if is_gu_of_si(r['시군구']): continue
    c=r['행정기관코드'][:5]; units[c]=dict(code=c,sido=r['시도'],name=r['시군구'] or r['시도'],pop=int(r['총인구']))
print('인구 단위 수',len(units),'합계',sum(u['pop'] for u in units.values()),'행 수',len(pop))
byname=collections.defaultdict(list)
for u in units.values(): byname[u['name']].append(u)
SIDO_ALIAS={'전남광주통합특별시':{'광주광역시','전라남도'},'강원도':{'강원특별자치도'},'전라북도':{'전북특별자치도'}}
def sido_ok(a,u):
    return a==u['sido'] or u['sido'] in SIDO_ALIAS.get(a,()) or (a.startswith(u['sido'][:2]) )
def addr_to_code(addr):
    t=addr.replace(',',' ').split()
    if len(t)<2: return None
    s=t[0]; 
    if s.startswith('세종'): return '36110'
    for k in (t[1],):
        k={'여주군':'여주시'}.get(k,k)
        c=[u for u in byname.get(k,[]) if sido_ok(s,u)]
        if len(c)==1: return c[0]['code']
    return None
def code_to_unit(c):
    if c in units: return c
    if c[:4]+'0' in units: return c[:4]+'0'
    return None
counts={}; unm={}
CH=[('공공도서관','chongram-lib'),('박물관','chongram-museum'),('미술관','chongram-gallery'),('문예회관','chongram-arts-hall')]
for nm,d in CH:
    cnt=collections.Counter(); bad=0
    rows=rd(f'{D}/{d}/list.csv')
    for r in rows:
        u=code_to_unit(r['sggCd'].strip()) if r['sggCd'].strip() else None
        if u: cnt[u]+=1
        else: bad+=1
    counts[nm]=cnt; unm[nm]=(len(rows),bad)
LD=[('공연장','localdata-performance_halls'),('영화상영관','localdata-movie_theaters')]
for nm,d in LD:
    cnt=collections.Counter(); bad=0; rows=[r for r in rd(f'{D}/{d}/list.csv') if r['DTL_SALS_STTS_NM'] in('영업','영업중')]
    for r in rows:
        c=addr_to_code(r['ROAD_NM_ADDR'] or r['LOTNO_ADDR'])
        if c: cnt[c]+=1
        else: bad+=1
    counts[nm]=cnt; unm[nm]=(len(rows),bad)
print('연결 못 한 행(전체,못 붙음):',unm)
TYPES=[t for t,_ in CH+LD]
out=[]
for c,u in units.items():
    row=dict(u); 
    for t in TYPES: row['n_'+t]=counts[t].get(c,0); row['r_'+t]=counts[t].get(c,0)/u['pop']*1e5
    out.append(row)
def pct(vals,v):  # 중간순위 백분위
    lo=sum(1 for x in vals if x<v); eq=sum(1 for x in vals if x==v)
    return 100*(lo+0.5*eq)/len(vals)
def index(types,tag):
    for t in types:
        vals=[o['r_'+t] for o in out]
        for o in out: o[f'p_{t}']=pct(vals,o['r_'+t])
    for o in out: o[tag]=sum(o[f'p_{t}'] for t in types)/len(types)
index(TYPES,'idx6'); index(TYPES[:4],'idx4'); 
for o in out: o['idx5']=sum(o[f'p_{t}'] for t in TYPES if t!='영화상영관')/5
json.dump(out,open(sys.argv[3] if len(sys.argv)>3 else '/dev/null','w'),ensure_ascii=False)
# 비교군
def grp(lo,hi): return [o for o in out if o['name'].endswith('시') and not o['name'].startswith(('제주','서귀')) and lo<=o['pop']<hi]
for lo,hi in [(500000,1000000),(400000,1200000)]:
    g=sorted(grp(lo,hi),key=lambda o:-o['pop']); print(f'\n비교군 {lo}~{hi} 일반시 {len(g)}곳')
    b=[o for o in out if o['name']=='부천시'][0]
    for t in TYPES+['idx6','idx5','idx4']:
        key=('r_'+t) if t in TYPES else t
        s=sorted(g,key=lambda o:-o[key]); rk=[o['name'] for o in s].index('부천시')+1
        gt=sum(1 for o in g if o[key]>b[key]); tie=sum(1 for o in g if o[key]==b[key])
        print(f' {t}: 부천 {b[key]:.2f} 순위 {gt+1}/{len(g)}(동률{tie})  전체229중 상위 {sum(1 for o in out if o[key]>b[key])+1}위')
    if (lo,hi)==(500000,1000000):
        print('\n표(비교군): 시, 인구, 도서관/박물관/미술관/문예회관/공연장/영화관 (10만명당), idx6')
        for o in sorted(g,key=lambda o:-o['idx6']):
            print(o['sido'][:2],o['name'],o['pop'],*[f"{o['r_'+t]:.2f}" for t in TYPES],f"{o['idx6']:.1f}",f"n={[o['n_'+t] for t in TYPES]}")
b=[o for o in out if o['name']=='부천시'][0]; print('\n부천',{k:(round(v,2) if isinstance(v,float) else v) for k,v in b.items()})
print('시설 합 연결:',{t:sum(counts[t].values()) for t in TYPES})
