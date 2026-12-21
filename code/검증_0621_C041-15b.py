"""C041-15 뒷부분(맞댄 280·① 240·② 4·③ 36) 독립 재계산. 정의_D판 2~6절 글만 보고 씀."""
import csv,re,sys,os,importlib.util
from collections import Counter,defaultdict
H=os.path.dirname(os.path.abspath(__file__)); R=sys.argv[1] if len(sys.argv)>1 else '/home/claude'
sp=importlib.util.spec_from_file_location('v',H+'/검증_0621_C041-15.py'); v=importlib.util.module_from_spec(sp); sp.loader.exec_module(v)
D=v.dedup(v.dedup(v.D1,lambda r:None if v.k2(r) is None else (v.key(r),v.k2(r))),v.k3)
ids={id(r) for r in D}; ALL=[r for r in v.rows if r['LBRRY_SE']!='공공도서관' or id(r) in ids]
G=R+'/gov-lib-data/data/'
rr=list(csv.DictReader(open(G+'reading-rooms/list.csv',encoding='utf-8-sig')))
J={'전라남도','광주광역시','전남광주통합특별시'}
sido=lambda a,b:a==b or (b=='전남광주통합특별시' and a in J)
def nn(s):
    s=re.sub(r'\s','',re.sub(r'\([^)]*\)','',s)); return s[:-3] if len(s)>=4 and s.endswith('도서관') else s
ad=lambda s:re.sub(r'\s','',re.sub(r'\([^)]*\)','',s))
def t(s):
    s=s.strip(); m=re.fullmatch(r'(\d\d):(\d\d)',s) or re.fullmatch(r'(\d\d)(\d\d)\d\d',s)
    if not m: return None
    x=int(m[1])*60+int(m[2]); return x or None
Y={}; cnt=0
for a in rr:
    lc=(a['lclgvNm'].split()+['',''])[1]
    C=[r for r in ALL if sido(a['ctpvNm'],r['CTPRVN_NM']) and r['SIGNGU_NM'] in (a['sggNm'],lc)]
    n=nn(a['pblibNm']); k=[r for r in C if nn(r['LBRRY_NM'])==n]
    if len(k)!=1:
        q=ad(a['pblibRoadNmAddr']); k=[r for r in C if q and ad(r['RDNMADR'])==q]
    if len(k)!=1: k=[r for r in C if min(len(n),len(nn(r['LBRRY_NM'])))>=3 and (n in nn(r['LBRRY_NM']) or nn(r['LBRRY_NM']) in n)]
    if len(k)==1: cnt+=1; Y.setdefault(id(k[0]),[]).append((k[0],a))
print('붙음',cnt,'겹침',sum(len(x)>1 for x in Y.values()))
Yok={i:t(x[0][0]['WEEKDAY_OPER_COLSE_HHMM'])==t(x[0][1]['wkdyOperEndTm']) for i,x in Y.items() if len(x)==1}
# 조례
BAD='작은 장난감 기증 이동도서관 사립 위탁 제적 사람책 학교마을 청사도서관 상생 영어도서관 공용어'.split()
SP=r"\s*" if "엄격" not in sys.argv else ""  # 정의에 없던 점: "08 : 00" 처럼 쌍점 앞뒤 빈칸(남양주시). 인자에 "엄격"을 주면 글자 그대로
TM=r"(?:(오전|오후)\s*(\d{1,2})\s*시(?:\s*(\d{1,2})\s*분)?|(\d{1,2})"+SP+":"+SP+r"(\d{2}))"
RG=re.compile(TM+r'(?:(?!'+TM+r').){0,12}?(?:~|∼|～|-|부터)\s*'+TM)
def mt(g):
    if g[0]:
        h=int(g[1]); 
        if g[0]=='오후' and h<12: h+=12
        return h*60+int(g[2] or 0)
    return int(g[3])*60+int(g[4])
T=defaultdict(lambda:{'자':set(),'열':set()})
for o in csv.DictReader(open(G+'ordinance/index.csv',encoding='utf-8-sig')):
    if o['기초'].startswith('_') or '도서관' not in o['자치법규명'] or any(b in o['자치법규명'] for b in BAD): continue
    p=G+'ordinance/text/'+o['경로']+'.md'
    if not os.path.exists(p): print('본문 없음'); continue
    for l in open(p,encoding='utf-8'):
        if re.match(r'#+\s*부칙',l): break
        l=l.strip(); w=re.sub(r'^[\s\-\*\d\.\)①-⑳가-하]{0,4}?(?=토요일|일요일|주말|공휴일)','',l)
        if l.startswith('|') or re.match('토요일|일요일|주말|공휴일',l): continue
        a,b='자료실' in l,'열람실' in l
        if a==b: continue
        m=RG.search(l)
        if not m: continue
        g=m.groups(); s,e=mt(g[:5]),mt(g[-5:])
        if e>s: T[o['광역'],o['기초']]['자' if a else '열'].add((s,e))
sep={k:x for k,x in T.items() if x['자'] and x['열'] and not x['자']&x['열']}
print('시각 뽑은 지자체',len(T),'따로 적음',len(sep))
O={};A=Counter()
for r in D:
    if '교육' in r['OPER_INSTITUTION_NM']: continue
    for (c,g),x in sep.items():
        if sido(c,r['CTPRVN_NM']) and r['SIGNGU_NM']==g:
            s,e=t(r['WEEKDAY_OPER_OPEN_HHMM']),t(r['WEEKDAY_OPER_COLSE_HHMM']); y={q for _,q in x['열']}; z={q for _,q in x['자']}
            j='모름' if not s or not e else '열람실' if (s,e) in x['열'] else '자료실' if (s,e) in x['자'] else '열람실' if e in y else '자료실' if e in z else '없음'
            if j=='모름' or g=='순천시' or (e in y and e in z): j='없음'
            O[id(r)]=j;A[j]+=1
print('조례 맞댄 줄',len(O),A)
P=[r for r in D if (t(r['WEEKDAY_OPER_COLSE_HHMM']) or 0)>1200]
M=[r for r in P if id(r) in O or id(r) in Yok]
def g(r):
    o,y=O.get(id(r),'없음'),Yok.get(id(r))
    return '②자료실' if o=='자료실' and y is not True else '①열람실' if (o=='열람실' or y is True) and o!='자료실' else '③'
c=Counter(map(g,M)); print('모집단',len(P),'맞댄',len(M),'Y',sum(id(r) in Yok for r in P),'O',sum(id(r) in O for r in P),dict(c))
print('둘 다',Counter((O[id(r)],Yok[id(r)]) for r in P if id(r) in O and id(r) in Yok),'②',Counter(r['SIGNGU_NM'] for r in M if g(r)=='②자료실'),'22시+',sum(t(r['WEEKDAY_OPER_COLSE_HHMM'])>=1320 for r in M),'시도',Counter(r['CTPRVN_NM'] for r in M)['경기도'])
