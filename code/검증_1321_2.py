#!/usr/bin/env python3
"""검증원-2 (2026-12-22 13:21): C049-15·16·17 을 주장 문장과 정의 글만 보고 다시 셈.
법규 해석도 lab/board/P062/정의_1121.md 글 규칙만 보고 스스로 짬(연구실 해석기 안 씀).
쓰는 법: python3 검증_1321_2.py <자료 저장소들이 있는 폴더> [--dump]"""
import sys,csv,gzip,re,os,collections
ROOT=sys.argv[1]; DUMP='--dump' in sys.argv
P=lambda *a: os.path.join(ROOT,*a)
rd=lambda p: list(csv.DictReader(open(p,encoding='utf-8-sig')))
STD=list(csv.DictReader(gzip.open(P('culture-standard/data/lbrry/latest.csv.gz'),'rt',encoding='utf-8-sig')))
for i,r in enumerate(STD): r['i']=i
GG=rd(P('gov-lib-data/data/gg/TBGGIBLLBR/list.csv'))
RR=rd(P('gov-lib-data/data/reading-rooms/list.csv'))
OI=rd(P('gov-lib-data/data/ordinance/index.csv'))
nosp=lambda s: re.sub(r'\s','',s)
def hm(s):
    m=re.fullmatch(r'(\d\d):?(\d\d)(?:\d\d)?',s.strip())
    if not m: return None
    t=int(m[1])*60+int(m[2])
    return None if t==0 else (1440 if t==1439 else t)
f=lambda t: None if t is None else '%02d:%02d'%divmod(t,60)
# ---------- 규칙 D
def key(r):
    sd=r['CTPRVN_NM'].strip(); g=r['SIGNGU_NM'].replace('\u3000',' ').strip()
    g=re.sub('^서울특별시 ','',g).strip()
    g={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(g,g)
    if sd=='전남광주통합특별시': sd='광주광역시' if g in('동구','서구','남구','북구','광산구') else '전라남도'
    if sd=='인천광역시':
        if g in('서해구','검단구'): g='서구'
        elif g in('제물포구','영종구','중구','동구'): g='중동'
    m=re.match(r'(\S+시)\s+\S+구$',g)
    if m: g=m[1]
    return sd,g
def keep(rows,kf):
    best={};out=[]
    for r in rows:
        k=kf(r)
        if k is None: k=('_',r['i'])
        if k not in best or r['REFERENCE_DATE']>best[k]['REFERENCE_DATE']: best[k]=r
    s={r['i'] for r in best.values()}
    return [r for r in rows if r['i'] in s]
def ruleD(rows):
    n=[len(rows)]
    rows=keep(rows,lambda r:(key(r),nosp(r['LBRRY_NM']))); n.append(len(rows))
    pre=re.compile('^(전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)')
    def k2(r):
        a=nosp(r['LBRRY_NM'])
        return (key(r),pre.sub('',a)) if pre.match(a) else None
    rows=keep(rows,k2); n.append(len(rows))
    def k3(r):
        a=nosp(r['LBRRY_NM']); m=re.match(r'.*?교육청(?!소속)',a)
        if m and a[m.end():] not in('','도서관'): a=a[m.end():]
        ad=r['RDNMADR'].split('(')[0].split()[-2:]
        return (a,tuple(ad)) if len(ad)==2 else None
    rows=keep(rows,k3); n.append(len(rows))
    return rows,n
pub,n=ruleD([r for r in STD if r['LBRRY_SE']=='공공도서관']); print('규칙D 공공',n)
both,n=ruleD([r for r in STD if r['LBRRY_SE'] in('공공도서관','어린이도서관')]); print('규칙D 공공+어린이',n)
P18={r['i']:r for r in pub}
clean=[r for r in STD if r['LBRRY_SE']!='공공도서관' or r['i'] in P18]; print('정리 뒤 표준',len(clean))
V1={i:hm(r['WEEKDAY_OPER_COLSE_HHMM']) for i,r in P18.items()}
# ---------- ② 경기
RNG=re.compile(r'(\d{1,2})\s*(?::\s*(\d{2})|시)\s*[~\-∼～]\s*(\d{1,2})\s*(?::\s*(\d{2})|시)')
DAY=re.compile(r'평일|주말|법정공휴일|공휴일|휴일|(?<![0-9가-힣])[월화수목금토일](?:요일)?(?:\s?[~\-/ㆍ·,]?\s?[월화수목금토일](?:요일)?)*(?![가-힣])')
JOIN=re.compile(r'\s*(?:[,/·ㆍ.(]|및)?\s*'); HAN=re.compile('[가-힣]')
SIDE=re.compile('어린이|아동|유아|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|일반열람실')
def groups(s):
    g=[]
    for m in DAY.finditer(s):
        if g and JOIN.fullmatch(s[g[-1][1]:m.start()]): g[-1][1]=m.end()
        else: g.append([m.start(),m.end()])
    return [s[a:b] for a,b in g]
def ggends(txt,room):
    s=re.sub(r'\s+',' ',txt); prev=0; ends=[]; found=False
    for m in RNG.finditer(s):
        found=True
        p=re.compile(r'\s*\(+([^()]*)\)?').match(s,m.end()); inside=None; empty=True; e=m.end()
        if p:
            inside=p[1]; e=p.end()
            empty=not HAN.search(re.sub('연중|동절기|하절기|동일|월','',DAY.sub('',inside)))
        if p and empty and DAY.search(inside): gr=groups(inside)[-1]; wk=any(re.search('[평월화수목금]',x) for x in groups(inside))
        else:
            a=groups(s[:m.start()]); wk=(not a) or bool(re.search('[평월화수목금]',a[-1]))
        t=inside if (p and not empty) else s[prev:m.start()]
        pcs=[x for x in re.split('[,/·ㆍ]',t) if HAN.search(DAY.sub('',x).replace('및',''))]
        main=(not pcs) or any(not SIDE.search(x) for x in pcs)
        prev=e
        if wk and (main or not room):
            v=int(m[3])*60+int(m[4] or 0); ends.append(1440 if v==1439 else v)
    return (max(ends) if ends else None),found
def nm1(s): return nosp(re.sub(r'\([^)]*\)','',s))
def nm2(a,c):
    for p in(c,c[:-1]):
        if a.startswith(p) and len(a)-len(p)>=2: a=a[len(p):];break
    a=re.sub('^(시립|군립)','',a)
    if a.endswith('도서관') and len(a)>3: a=a[:-3]
    return a
S=[(r['i'],key(r)[1],nm1(r['LBRRY_NM'])) for r in both if r['CTPRVN_NM']=='경기도']
G=[(j,r['시군구'].split()[0],nm1(r['LIBRRY_NM'])) for j,r in enumerate(GG)]
L2={}
def step(kind):
    a=[x for x in S if x[0] not in L2]; used=set(L2.values()); b=[x for x in G if x[0] not in used]
    pr=[]
    for i,c,x in a:
        for j,d,y in b:
            if c!=d: continue
            u,v=nm2(x,c),nm2(y,c)
            ok=x==y if kind==1 else u==v if kind==2 else (len(u)>=2 and len(v)>=2 and (u in v or v in u))
            if ok: pr.append((i,j))
    ci=collections.Counter(i for i,_ in pr); cj=collections.Counter(j for _,j in pr)
    for i,j in pr:
        if ci[i]==1==cj[j]: L2[i]=j
for k in(1,2,3): step(k)
print('경기 표준',len(S),'이음',len(L2),'1318 안',sum(i in P18 for i in L2))
V2={};V2y={}
for i,j in L2.items():
    if i not in P18: continue
    a=ggends(GG[j]['RECSROOM_OPEN_TM_INFO'],True)[0]; b=ggends(GG[j]['READROOM_OPEN_TM_INFO'],False)[0]
    if a: V2[i]=a
    if b: V2y[i]=b
print('② 끝 읽음',len(V2),'②열',len(V2y))
# ---------- ③ 열람실자료
U='전남광주통합특별시'
sdok=lambda a,b: a==b or (b==U and a in('전라남도','광주광역시')) or (a==U and b in('전라남도','광주광역시'))
def nr(s):
    s=nosp(re.sub(r'\([^)]*\)','',s))
    return s[:-3] if len(s)>=4 and s.endswith('도서관') else s
na=lambda s: nosp(re.sub(r'\([^)]*\)','',s))
hit=collections.defaultdict(list)
for q,r in enumerate(RR):
    w=r['lclgvNm'].split(); g={r['sggNm']}|({w[1]} if len(w)>1 else set())
    c=[x for x in clean if sdok(r['ctpvNm'],x['CTPRVN_NM']) and x['SIGNGU_NM'] in g]
    a=nr(r['pblibNm'])
    h=[x for x in c if nr(x['LBRRY_NM'])==a]
    if len(h)!=1: h=[x for x in c if na(r['pblibRoadNmAddr']) and na(x['RDNMADR'])==na(r['pblibRoadNmAddr'])]
    if len(h)!=1: h=[x for x in c if len(a)>=3 and len(nr(x['LBRRY_NM']))>=3 and (a in nr(x['LBRRY_NM']) or nr(x['LBRRY_NM']) in a)]
    if len(h)==1: hit[h[0]['i']].append(q)
L3={i:q[0] for i,q in hit.items() if len(q)==1}
V3={i:hm(RR[q]['wkdyOperEndTm'].strip()[:4]) for i,q in L3.items() if i in P18}; n3=len(V3)
V3={i:v for i,v in V3.items() if v}
print('③ 이음',len(L3),'1318 안',n3,'시각 읽음',len(V3))
# ---------- ④ 법규
BAD=re.compile('작은|장난감|기증|이동도서관|사립|위탁|제적|사람책|학교마을|청사도서관|상생|영어도서관|공용어')
SEL=[r for r in OI if not r['기초'].startswith('_') and r['기초'] and '도서관' in r['자치법규명'] and not BAD.search(r['자치법규명'])
     and r['종류'] in('조례','규칙') and not(r['광역']=='인천광역시' and r['기초'] in('중구','동구'))]
gk=lambda r:(U if r['광역'] in('전라남도','광주광역시') else r['광역'],r['기초'])
print('법규',len(SEL),'지자체',len({gk(r) for r in SEL}))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'검증_1321_2_법규.py'),encoding='utf-8').read()) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'검증_1321_2_법규.py')) else None
