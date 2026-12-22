# 검증원 5 — 1821 바퀴. C075-01~03(학교알리미), C077-01~03(도서관 강좌 목록). 모두 공개 원천, 정의 글만 보고 새로 씀.
import csv, gzip, re
from collections import Counter
from datetime import date
from statistics import median
B='/home/claude/'
def num(s):
    s=(s or '').strip().replace(',','')
    return float(s) if s else None
def pct(a,b): return f'{a}/{b}={100*a/b:.2f}%'
KINDS=['초등','중학교','고등학교']; Y=[2024,2025,2026]
def load(y,k,t):
    rows=list(csv.DictReader(open(f'{B}gov-lib-data/data/schoollib/{y}/{k}_{t}.csv',encoding='utf-8-sig')))
    c=Counter(r['SCHUL_CODE'] for r in rows)
    d={}
    left=0
    for r in rows:
        if c[r['SCHUL_CODE']]>1 and r['시군구코드_조회']=='41590': continue
        if r['SCHUL_CODE'] in d: left+=1
        d[r['SCHUL_CODE']]=r
    print(y,k,t,'줄',len(rows),'겹친 코드',sum(v>1 for v in c.values()),'남은 겹침',left,'학교',len(d))
    return d
H={(y,k):load(y,k,'자료보유') for y in Y for k in KINDS}
O={(y,k):load(y,k,'운영현황') for y in Y for k in KINDS}
def S(r): return num(r['SUMCNT'])
def N(r): return num(r['PBAN_YR_ALL_STDNT_FGR'])
bad=sum(S(r) is not None and S(r)!=(num(r['GNRL_BOKS_FGR']) or 0)+(num(r['NN_BOS_DTA_FGR']) or 0) for d in H.values() for r in d.values())
print('SUMCNT 합 어긋남',bad)
for a,b in ((2024,2025),(2025,2026)):
    p=[(H[a,k][c],H[b,k][c]) for k in KINDS for c in H[a,k] if c in H[b,k]]
    p=[(x,z) for x,z in p if S(x) and S(z)]
    dn=lambda q:sum(S(z)<S(x) for x,z in q)
    d7=lambda q:sum((S(x)-S(z))*100>7*S(x) for x,z in q)
    print('C075-01',a,b,'준',pct(dn(p),len(p)),'7%',pct(d7(p),len(p)))
    q=[(x,z) for x,z in p if N(x) and N(z)]
    for n,f in (('학생 준',lambda x,z:N(z)<N(x)),('같음',lambda x,z:N(z)==N(x)),('는',lambda x,z:N(z)>N(x))):
        g=[t for t in q if f(*t)]; print('C075-02',a,b,n,'준',pct(dn(g),len(g)),'7%',pct(d7(g),len(g)))
tr=[[H[y,k][c] for y in Y] for k in KINDS for c in H[2024,k] if all(c in H[y,k] for y in Y)]
tr=[[S(r) for r in t] for t in tr]; tr=[t for t in tr if all(t)]
f=lambda a,b:(a-b)*100>7*a
A=[t for t in tr if f(t[0],t[1])]; R=[t for t in tr if not f(t[0],t[1])]
print('C075-01 되풀이',len(tr),pct(sum(f(t[1],t[2]) for t in A),len(A)),pct(sum(f(t[1],t[2]) for t in R),len(R)))
G={k:[] for k in KINDS}
for k in KINDS:
    for c in H[2024,k]:
        if all(c in H[y,k] and c in O[y,k] for y in Y):
            v=[(num(O[y,k][c]['PRTI_DTA_PHS_CST']),N(H[y,k][c])) for y in Y]
            if all(m is not None and n for m,n in v): G[k].append(v)
al=[v for k in KINDS for v in G[k]]
for n,g in [('전체',al)]+list(G.items()):
    print('C075-03',n,len(g),'한 명당',[round(median(v[i][0]/v[i][1] for v in g),1) for i in range(3)],'구입비',[median(v[i][0] for v in g) for i in range(3)],'학생',[median(v[i][1] for v in g) for i in range(3)])

# ---- P077 (강좌 이름은 시험 줄 거르기에만 쓰고 찍지 않는다)
def cf(i,name,tgt):
    rows=list(csv.DictReader(gzip.open(f'{B}culture-files/data/{i}/latest.csv.gz','rt',encoding='utf-8-sig')))
    out=[r for r in rows if not re.search('테스트|test',(r[name] or '')+'\n'+(r[tgt] or ''),re.I)]
    print(i,'줄',len(rows),'시험 뺀',len(out)); return out
def D(s):
    s=(s or '')[:10]
    if not re.fullmatch(r'\d{4}-\d\d-\d\d',s): return None
    try: return date.fromisoformat(s)
    except ValueError: return None
sg=cf('15135693','강좌명','대상'); uw=cf('15136612','강좌명','대상'); dn_=cf('15122630','강좌명','대상'); yi=cf('15137103','제목','대상'); sj=cf('15131237','강좌명','수강 대상')
def seg(lo,hi): return [r for r in sg if (d:=D(r['접수기간시작일'])) and lo<=d<=hi]
for lo,hi in ((date(1900,1,1),date(2025,12,16)),(date(2025,12,17),date(2025,12,31)),(date(2026,1,1),date(2026,9,16)),(date(2026,9,17),date(2099,1,1))):
    g=seg(lo,hi); print('C077-01 서구',lo,hi,len(g),'0보다 큼',sum((num(r['승인인원']) or 0)>0 for r in g),'빈칸',sum(num(r['승인인원']) is None for r in g))
print(' 날짜 못 읽음',sum(D(r['접수기간시작일']) is None for r in sg))
for n,rows,c in (('의왕',uw,'신청인원'),('동래',dn_,'총접수인원')):
    k=Counter()
    for r in rows:
        t=r['대상'] or ''; m=re.findall(r'(\d+)\s*명',t)
        if len(m)!=1 or re.search(r'가족|팀|보호자|부모|\+',t): continue
        v=num(r[c]); m=int(m[0]); k['빈칸' if v is None else '같음' if v==m else '작음' if v<m else '큼']+=1
        k['0']+= v==0
    print('C077-01',n,sum(v for a,v in k.items() if a!='0'),dict(k))
for n,rows,a,b,s in (('서구',sg,'접수기간시작일','접수기간종료일','강좌기간시작일'),('의왕',uw,'신청시작일','신청종료일','교육시작일'),('용인',yi,'신청시작일자','신청종료일자','강좌시작일자'),('세종',sj,'신청 시작일','신청 종료일','운영 시작일')):
    base=[r for r in rows if (d:=D(r[s])) and d>=date(2022,1,1)]
    one=0
    if n=='용인': one=sum(num(r['온라인정원'])==1 for r in base); base=[r for r in base if num(r['온라인정원'])!=1]
    t=[(D(r[a]),D(r[b]),D(r[s])) for r in base]
    # 처음에는 세 날짜가 모두 있는 줄만 셌다(세종 98줄). 정의 2절은 거꾸로 된 줄만 빼라고 하므로 셈마다 쓰는 두 날짜만 본다.
    rev=lambda x:bool((x[0] and x[1] and x[1]<x[0]) or (x[0] and x[2] and x[2]<x[0]))
    ok=[x for x in t if not rev(x)]
    L=[(x[2]-x[0]).days for x in ok if x[0] and x[2]]; P=[(x[1]-x[0]).days+1 for x in ok if x[0] and x[1]]
    print('C077-02',n,'본 판',len(base),'정원1',one,'거꾸로',sum(map(rev,t)),'앞당김',len(L),median(L),'기간',len(P),median(P))
g=[r for r in sg if (d:=D(r['접수기간시작일'])) and d>=date(2026,1,1) and (e:=D(r['접수기간종료일'])) and e<=date(2026,9,16) and (num(r['모집정원']) or 0)>0]
ov=lambda r:(num(r['승인인원']) or 0)+(num(r['대기인원']) or 0)>num(r['모집정원'])
print('C077-03 서구',pct(sum((num(r['승인인원']) or 0)>=num(r['모집정원']) for r in g),len(g)),pct(sum(map(ov,g)),len(g)))
def when(r):
    d=D(r['강좌기간시작일'])
    if d is None: return '모름'
    if d.weekday()>4: return '주말'
    h=num(r['강좌시작시간(시)'])
    return '모름' if not h else '평일 밤' if h>=18 else '평일 낮'
c=Counter(map(when,g)); o=Counter(when(r) for r in g if ov(r)); print('C077-03 때',dict(c),dict(o))
z=[r for r in sj if (num(r['계획 정원']) or 0)>0]; w=[r for r in z if num(r['등록 정원']) is not None]
print('C077-03 세종',pct(sum(num(r['등록 정원'])>=num(r['계획 정원']) for r in w),len(w)),'계획>0',len(z),'등록 빈칸',len(z)-len(w))
# C075 곁 확인: 2024 공시에 없고 2025 에 있는 학교의 시도
print('2025 에만',Counter(H[2025,k][c]['시도코드_조회'] for k in KINDS for c in H[2025,k] if c not in H[2024,k]).most_common(5),'2024 학교',{t:sum(r['시도코드_조회']==t for k in KINDS for r in H[2024,k].values()) for t in ('29','46','36')},'2025 학교',{t:sum(r['시도코드_조회']==t for k in KINDS for r in H[2025,k].values()) for t in ('29','46','36')})
