"""검증원 6 (2026-12-22 12:21) — C045-01·02·03. 주장 문장과 P041 정의_D판 만 보고 새로 짬."""
import csv,gzip,io,re,sys
from collections import Counter,defaultdict
R='/home/claude/'
rd=lambda p:list(csv.DictReader(io.TextIOWrapper(gzip.open(R+p),'utf-8-sig')))
F=rd('culture-standard/data/facility-open/latest.csv.gz'); L=rd('culture-standard/data/lbrry/latest.csv.gz')
G=set('동구 서구 남구 북구 광산구'.split())
ws=lambda s:re.sub(r'\s','',s or '')
kn=lambda s:re.sub(r'[^가-힣A-Za-z0-9]','',s or '')
def norm(sd,sg):
    if sd=='전남광주통합특별시': sd='광주광역시' if sg in G else '전라남도'
    if sd=='인천광역시':
        if sg in('서해구','검단구'): sg='서구'
        if sg in('제물포구','영종구','중구','동구'): sg='중동'
    return sd,sg
# ---- 규칙 D
def sigL(r):
    sg=(r['SIGNGU_NM'] or '').replace('\u3000',' ').strip()
    sg=re.sub('^서울특별시 ','',sg); sg={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(sg,sg)
    m=re.match(r'(\S+시) \S+구$',sg)
    if m: sg=m[1]
    return norm(r['CTPRVN_NM'].strip(),sg)
def dedup(rows,key):
    best={};out=[]
    for i,r in enumerate(rows):
        k=key(r) or ('#',i)
        if k not in best or r['REFERENCE_DATE']>best[k][1]['REFERENCE_DATE']: best[k]=(i,r)
    return [r for i,r in sorted(best.values(),key=lambda x:x[0])]
def ruleD(rows):
    a=dedup(rows,lambda r:(sigL(r),ws(r['LBRRY_NM'])))
    P=re.compile('^(전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)')
    n1=len(a)
    b=dedup(a,lambda r:(sigL(r),P.sub('',ws(r['LBRRY_NM']))) if P.match(ws(r['LBRRY_NM'])) else None); n2=len(b)
    def k3(r):
        n=ws(r['LBRRY_NM']); m=re.match(r'^.*?교육청(?!소속)',n); t=n[m.end():] if m else n
        if t in('','도서관'): t=n
        ad=(r['RDNMADR'] or '').split('(')[0].split()
        return (sigL(r),t,tuple(ad[-2:])) if len(ad)>=2 else None
    c=dedup(b,k3); return c,(len(rows),n1,n2,len(c))
pub,st=ruleD([r for r in L if r['LBRRY_SE']=='공공도서관']); print('규칙 D',st)
oth_all=[r for r in L if '학교' not in r['LBRRY_SE'] and r['LBRRY_SE']!='공공도서관']
print(Counter(r['LBRRY_SE'] for r in L))
oth=[]
for se in sorted({r['LBRRY_SE'] for r in oth_all}): oth+=ruleD([r for r in oth_all if r['LBRRY_SE']==se])[0]
libs=pub+oth
# ---- 개방시설
def sigF(r):
    a=(r['RDNMADR'] or '').strip() or (r['LNMADR'] or '').strip()
    p=a.split()
    return norm(p[0],p[1]) if len(p)>1 else (p[0] if p else '','')
for r in F: r['s']=sigF(r); r['k']=(r['s'],kn(r['OPEN_LC_NM']),kn(r['OPEN_FCLTY_NM']))
g=defaultdict(list)
for r in F: g[r['k']].append(r)
keep=[]
for r in F:
    v=g[r['k']]
    if len({x['INSTT_CODE'] for x in v})>1:
        if r['INSTT_CODE']!=max(v,key=lambda x:x['REFERENCE_DATE'])['INSTT_CODE']: continue
    keep.append(r)
wide=[r for r in keep if '도서관' in r['OPEN_FCLTY_NM'] or '도서관' in r['OPEN_LC_NM']]
c2=[r for r in wide if not re.search('주차장|마당',r['OPEN_FCLTY_NM'])]
print('겹침',len(F),len(keep),'넓은',len(wide),'주차장·마당 뺌',len(wide)-len(c2))
def short(r):
    n=kn(r['LBRRY_NM']); sd,_=sigL(r); sg=(r['SIGNGU_NM'] or '').split(); sg=sg[0] if sg else ''
    if sg=='서울특별시': sg=r['SIGNGU_NM'].split()[-1]
    t=re.sub(r'^[가-힣]*?교육청','',n)
    base=re.sub('[시군구]$','',sg) if len(sg)>2 else sg
    for p in [base+x+'립' for x in ('시','군','구','')]+[sg,base]:
        if p and t.startswith(p): t=t[len(p):]; break
    return t if len(re.sub('도서관|작은','',t))>=2 else n
by=defaultdict(list)
for r in libs: r['n']=short(r); by[sigL(r)].append(r)
S=[];un=[]
for r in c2:
    t=[kn(r['OPEN_LC_NM']),kn(r['OPEN_FCLTY_NM'])]
    m=[l for l in by[r['s']] if any(l['n'] in x for x in t)]
    (S if m else un).append(r); r['m']=sorted(m,key=lambda l:-len(l['n']))
hm=lambda s:(int(s[:2])*60+int(s[3:5])) if re.match(r'\d\d:\d\d',s or '') else None
def end(o,c):
    a,b=hm(o),hm(c)
    if b is None or (a==0 and b==0): return None
    return 1440 if b==0 else b
def wk(r):
    a,b=r['WKEND_OPER_OPEN_HHMM'],r['WKEND_OPER_CLOSE_HHMM']
    if not(a and b) or (a=='00:00' and b=='00:00'): return False
    if not hm(a)<(hm(b) or 1440): return False
    d=re.sub(r'명절\s*연휴와\s*이어지는\s*토[·ㆍ,+]?\s*일(요일)?','',r['RSTDE'] or ''); d2=d.replace('토요일','토').replace('일요일','일')
    toks=re.split(r'[+,·ㆍ/\s]+',d2)
    return not ('주말' in d or ('토' in toks and '일' in toks) or '토일' in d2)
n=len(S);late=sum((end(r['WEEKDAY_OPER_OPEN_HHMM'],r['WEEKDAY_OPER_COLSE_HHMM']) or 0)>1080 for r in S)
w=sum(map(wk,S)); fr=sum(r['PCHRG_USE_YN']=='N' for r in S)
print('C045-01 공간',n,'시군구',len({r['s'] for r in S}),'못맞춤',len(un),'| 18시 뒤',late,round(100*late/n,1),'주말',w,round(100*w/n,1),'무료',fr,round(100*fr/n,1))
print('유료여부',Counter(r['PCHRG_USE_YN'] for r in S),'2025이후',sum(r['REFERENCE_DATE']>='2025' for r in S))
print('쉬는날에 토·일 비슷',Counter(r['RSTDE'] for r in S if re.search('토|주말',r['RSTDE'])))
# ---- 02
pop=[]
for r in csv.DictReader(open(R+'gov-lib-data/data/population/by_sigungu_202512.csv',encoding='utf-8-sig')):
    pop.append(norm(r['시도'],(r['시군구'].split() or ['세종시'])[0]))
P=set(pop); a=lambda s:('세종특별자치시','세종시') if s[0].startswith('세종') else s
P={a(s) for s in P}; allF={a(r['s']) for r in keep}; SS={a(r['s']) for r in S}
print('C045-02 시군구',len(P),'개방 오름',len(P&allF),'밖',allF-P,'도서관',len(SS),SS-P,round(100*len(SS)/len(P),1),'경기',sum(s[0]=='경기도' for s in SS),sum(s[0]=='경기도' for s in P),'넓은 시군구',len({a(r['s']) for r in wide}))
pid={id(r) for r in pub}
top={id(r['m'][0]) for r in S}&pid; anym={id(l) for r in S for l in r['m']}&pid
O={'전라북도':'전북특별자치도','강원도':'강원특별자치도','울산':'울산광역시','서울특별서':'서울특별시'}
f2={(O.get(x,x),y) for x,y in allF}; print('옛·틀린 시도 이름을 고치면 개방 오름',len(f2&P),'남는 밖',f2-P,'안 오른 곳',len(P-f2))
print('오른 공공도서관(가장 긴 이름)',len(top),'(맞는 이름 모두)',len(anym),round(100*len(top)/len(pub),1),len(pub))
b=[r for r in F if (r['RDNMADR'] or '').startswith('경기도 부천시')]
print('부천',len(b),Counter(r['REFERENCE_DATE'] for r in b),'도서관 낱말',sum('도서관' in r['OPEN_LC_NM']+r['OPEN_FCLTY_NM'] for r in b),'공공',sum(sigL(r)==('경기도','부천시') for r in pub))
# ---- 03
c=Counter();lst=[]
for r in S:
    l=r['m'][0]; x=end(r['WEEKDAY_OPER_OPEN_HHMM'],r['WEEKDAY_OPER_COLSE_HHMM']); y=end(l['WEEKDAY_OPER_OPEN_HHMM'],l['WEEKDAY_OPER_COLSE_HHMM'])
    q='모름' if None in(x,y) else '일찍' if x<y else '같음' if x==y else '늦게'; c[q]+=1
    if q=='늦게': lst.append((r['s'],l['LBRRY_NM'],x,y))
print('C045-03',{k:(v,round(100*v/n,1)) for k,v in c.items()},lst)
tie=[(r['s'],[l['LBRRY_NM'] for l in r['m'] if len(l['n'])==len(r['m'][0]['n'])]) for r in S if len(r['m'])>1 and len(r['m'][1]['n'])==len(r['m'][0]['n'])]
print('같은 길이 이름 여럿',len(tie),tie[:6])
if '-v' in sys.argv:
    for r in un: print('못맞춤',r['s'],r['OPEN_LC_NM'],'/',r['OPEN_FCLTY_NM'])
if '--sig' in sys.argv:
    import json; json.dump(sorted(SS),open(sys.argv[-1],'w'))
