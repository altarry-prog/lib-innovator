# 검증원 2: C041-13, C041-17
import sys,re,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import importlib
globals().update({k:v for k,v in vars(importlib.import_module('검증_P049_1121_검증원2')).items() if not k.startswith('__')})
from collections import Counter,defaultdict
pub=ruleD([r for r in STD if r['LBRRY_SE']=='공공도서관']); ids={id(r) for r in pub}
S=[r for r in STD if r['LBRRY_SE']!='공공도서관' or id(r) in ids]; print('전체',len(S))
RR=rd(G+'gov-lib-data/data/reading-rooms/list.csv'); print(len(RR))
u=lambda s:'전남광주통합특별시' if s in('전라남도','광주광역시') else s
np=lambda s:re.sub(r'\s','',re.sub(r'\([^)]*\)','',s))
def nn(s):
    s=np(s)
    return s[:-3] if len(s)>=4 and s.endswith('도서관') else s
def cand(x):
    lc=x['lclgvNm'].split(); sg={x['sggNm']}|({lc[1]} if len(lc)>1 else set())
    return [r for r in S if (r['CTPRVN_NM']==x['ctpvNm'] or r['CTPRVN_NM']=='전남광주통합특별시'==u(x['ctpvNm'])) and r['SIGNGU_NM'] in sg]
p1=p2=0; M=[]; how=Counter()
for x in RR:
    C=cand(x)
    e=[r for r in S if r['CTPRVN_NM']==x['ctpvNm'] and r['SIGNGU_NM']==x['sggNm'] and r['LBRRY_NM']==x['pblibNm']]
    p1+=len(e)==1
    a=[r for r in C if nn(r['LBRRY_NM'])==nn(x['pblibNm'])]; p2+=len(a)==1; w='가'
    if len(a)!=1: a=[r for r in C if np(x['pblibRoadNmAddr']) and np(r['RDNMADR'])==np(x['pblibRoadNmAddr'])]; w='나'
    if len(a)!=1:
        q=nn(x['pblibNm']); a=[r for r in C if min(len(q),len(nn(r['LBRRY_NM'])))>=3 and (q in nn(r['LBRRY_NM']) or nn(r['LBRRY_NM']) in q)]; w='다'
    if len(a)==1: M.append((x,a[0],w)); how[w]+=1
cc=Counter(id(r) for x,r,w in M); print('겹침',sum(v>1 for v in cc.values())); M=[m for m in M if cc[id(m[1])]==1]
print('판1',p1,'판2',p2,'판3',len(M),how,Counter(r['LBRRY_SE'] for x,r,w in M))
def t6(s):
    s=s.strip()
    if not re.fullmatch(r'\d{6}',s) or s[:4]=='0000': return None
    return int(s[:2])*60+int(s[2:4])
j=Counter(); fc=0; late=Counter()
for x,r,w in M:
    o,c,a,b=op(r) or None,cl(r),t6(x['wkdyOperBgngTm']),t6(x['wkdyOperEndTm'])
    if None in(o,c,a,b): j['모름']+=1
    elif (o,c)==(a,b): j['같음']+=1
    elif o>=a and c<=b: j['짧음']+=1
    elif o<=a and c>=b: j['김']+=1
    else: j['엇갈림']+=1
    fc+= c is not None and c==b
    if r['LBRRY_SE']=='공공도서관' and c and c>1200: late['같음' if c==b else '20시뒤' if b and b>1200 else '20시까지' if b else '?']+=1
print(j,j['같음']/len(M),'폐관같음',fc,'늦음',sum(late.values()),late)
# 명단 대조
Y=rd(B+'P041/P041_맞대기_명단_D.csv'); A={(x['pblibNm'],r['LBRRY_NM'],r['WEEKDAY_OPER_OPEN_HHMM']+'-'+r['WEEKDAY_OPER_COLSE_HHMM']) for x,r,w in M}
print('명단',len(Y),len(A^{(y['열람실자료_이름'],y['표준_이름'],y['표준_평일']) for y in Y}))
# C041-17 : 조례에서 직접
IX=rd(G+'gov-lib-data/data/ordinance/index.csv')
BAD='작은 장난감 기증 이동도서관 사립 위탁 제적 사람책 학교마을 청사도서관 상생 영어도서관 공용어'.split()
I=[r for r in IX if not r['기초'].startswith('_') and '도서관' in r['자치법규명'] and not any(b in r['자치법규명'] for b in BAD) and not(r['광역']=='인천광역시' and r['기초'] in('중구','동구'))]
print('법규',len(I),Counter(r['종류'] for r in I))
T=r'(?:(오전|오후)\s*(\d{1,2})\s*시(?:\s*(\d{1,2})\s*분)?|(\d{1,2})\s*:\s*(\d{2}))'
RG=re.compile(T+r'.{0,12}?(?:[~∼～\-]|부터)\s*'+T)
def tv(g):
    if g[0]: h_=int(g[1]); h_+=12*(g[0]=='오후' and h_<12); return h_*60+int(g[2] or 0)
    return int(g[3])*60+int(g[4])
R=defaultdict(set);YY=defaultdict(set);reg=set()
for r in I:
    k=(u(r['광역']),r['기초']); reg.add(k)
    for l in open(G+'gov-lib-data/data/ordinance/text/'+r['경로']+'.md',encoding='utf-8'):
        if re.match(r'#+\s*부\s*칙',l): break
        l=l.strip()
        if l.startswith('|') or re.match(r'[^0-9A-Za-z가-힣]*(?:\d+\s*[.)]|[가-하]\s*[.)])?\s*(토요일|일요일|주말|공휴일)',l): continue
        a,b='자료실' in l,'열람실' in l
        if a==b: continue
        m=RG.search(l)
        if m:
            s,e=tv(m.groups()[:5]),tv(m.groups()[5:])
            if e>s:(R if a else YY)[k].add((s,e))
sep=[k for k in reg if R[k] and YY[k] and not R[k]&YY[k]]
print('지자체',len(reg),'따로',len(sep),'자료실만',sum(bool(R[k]) and not YY[k] for k in reg),'열람실만',sum(bool(YY[k]) and not R[k] for k in reg),'같은',sum(bool(R[k]&YY[k]) for k in reg))
V=rd(B+'P041/P041_조례_시각_지자체_1021.csv'); print(V[0])
W=[r for r in pub if '교육' not in r['OPER_INSTITUTION_NM'] and (u(r['CTPRVN_NM']),r['SIGNGU_NM']) in set(sep)]
rk=lambda r:(u(r['CTPRVN_NM']),r['SIGNGU_NM'])
print(len({rk(r) for r in W}),len(W),set(sep)-{rk(r) for r in W})
c=Counter();n=y=q=0;L=Counter();kj=Counter()
for r in W:
    k=rk(r);o,f=op(r) or None,cl(r); ry={e for s,e in YY[k]};rr={e for s,e in R[k]}
    g='모름' if None in(o,f) else 'Y' if (o,f) in YY[k] else 'R' if (o,f) in R[k] else 'Y끝' if f in ry else 'R끝' if f in rr else '아님'
    c[g]+=1
    if g=='모름':continue
    y+=f in ry;q+=f in rr
    if f>1200: L['n']+=1;L['y']+=f in ry;L['r']+=f in rr; kj[k]+=f in rr
print(c,'열람실끝',y,'자료실끝',q,L,+kj)
