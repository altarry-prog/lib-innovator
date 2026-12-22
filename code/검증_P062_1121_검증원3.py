# 검증원 3 독립 계산: C062-01·02·03 (정의_1121.md 의 글만 보고 새로 짬)
import csv,re,random,gzip,sys,json,statistics as st
from collections import Counter,defaultdict
B='/home/claude/'
O=B+'gov-lib-data/data/ordinance/'
SKIP=re.compile('작은|장난감|기증|이동도서관|사립|위탁|제적|사람책|학교마을|청사도서관|상생|영어도서관|공용어')
MERGE={'전라남도':'전남광주통합특별시','광주광역시':'전남광주통합특별시'}
def laws():
    out=[]
    for d in csv.DictReader(open(O+'index.csv',encoding='utf-8-sig')):
        if d['기초'].startswith('_') or '도서관' not in d['자치법규명'] or SKIP.search(d['자치법규명']): continue
        if d['광역']=='인천광역시' and d['기초'] in('중구','동구'): continue
        d['k']=(MERGE.get(d['광역'],d['광역']),d['기초']); out.append(d)
    return out
def body(d):
    t=open(O+'text/'+d['경로']+'.md',encoding='utf-8').read()
    if t.startswith('---'): t=t[t.index('\n---',3)+4:]
    m=re.search(r'(?m)^#+[^\n]*부\s*칙',t)
    if m: t=t[:m.start()]
    return re.sub(r'<[^<>]*>|〈[^〉]*〉','',t)
NUM=r'(?:(?<!\d)(\d{1,2})\s*:\s*(\d{2})(?!\d)|(?:(오전|오후)\s*)?(?<!\d)(\d{1,2})\s*시(?!간)(?:\s*(\d{1,2})\s*분)?)'
RNG=re.compile(NUM+r'\s*(?:(?:[~∼～〜–―-]|부터|에서)\s*)+'+NUM)
def tm(g):
    if g[0]: return int(g[0])*60+int(g[1])
    h=int(g[3]); 
    if g[2]=='오후' and h<12: h+=12
    return h*60+int(g[4] or 0)
def ranges(s):
    p=0;out=[]
    while True:
        m=RNG.search(s,p)
        if not m: return out
        g=m.groups(); a,b=tm(g[:5]),tm(g[5:])
        if 300<=a<=780 and 720<=b<=1440 and b>a: out.append((m.start(),m.end(),a,b))
        p=m.end()
SIDE=re.compile('어린이|초등|아동|유아|영유아|모자|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|장애|노약자|점자')
ROOM=re.compile(r'(?:(?:초등이하|자료|도서|일반|자유|종합|어린이|유아|아동|청소년|디지털|전자|기타)\s+)*[가-힣A-Za-z]+?실')
def kind(n):
    n=re.sub(r'\s','',n)
    if SIDE.search(n): return 'S'
    if re.search('자료실|자료열람실|도서열람실|대출실',n): return 'R'
    if re.search('열람실|학습실|독서실|공부방|스터디',n): return 'Y'
    return 'O'
JOIN=re.compile(r'^(?:[\s,ㆍ·・‧、/()\[\]:]|및|와|과|또는|등)*$')
def groups(s):
    gs=[];last=None
    for m in ROOM.finditer(s):
        k=kind(m.group())
        if re.match(r'\s*(외|이외|제외)(?![가-힣]*국)',s[m.end():]): k='O'
        if gs and JOIN.match(s[last:m.start()]): gs[-1].append(k)
        else: gs.append([k])
        last=m.end()
    return gs
W='월화수목금토일'
SEQ=re.compile(r'(?<![\d가-힣])['+W+r'](?:요일)?(?:\s*(?:[~∼～〜–―-]|부터|[,ㆍ·・‧、/]|및|과|와)\s*['+W+r'](?:요일)?)+(?![가-힣])|['+W+r'](?:요일)(?:\s*(?:[~∼～〜–―-]|부터)\s*['+W+r'](?:요일)?)?|(?<![\d가-힣])['+W+r'](?:\s*[,ㆍ·・‧、/]\s*['+W+r'])*요일')
def days(s,head=False):
    d=set()
    for m in re.finditer('평일|주말|공휴일|휴관일|휴무일|국경일',s):
        if head and m.group()=='휴관일': continue
        if re.match(r'[^,~)]{0,6}제외',s[m.end():]): continue
        d.add(m.group())
    for m in SEQ.finditer(s):
        if re.match(r'\s*(은|는|을)?\s*제외',s[m.end():]): continue
        x=re.sub(r'요일|\s','',m.group())
        x=x.replace('부터','~')
        x=re.sub('[∼～〜–―-]','~',x)
        for a in re.finditer(r'(['+W+r'])~(['+W+r'])',x):
            i,j=W.index(a[1]),W.index(a[2])
            if j<i: j+=7
            d|={W[q%7] for q in range(i,j+1)}
        d|={c for c in x if c in W}
    return d
def season(s):
    d=set()
    for w in ('하절기','동절기','방학','시험기간'):
        if w in s: d.add(w)
    rest=s
    for m in re.finditer(r'(\d{1,2})\s*월(?:\s*\d{1,2}\s*일|\s*말일?)?\s*(?:[~∼～〜–―-]|부터)\s*[^\d~]{0,8}(\d{1,2})\s*월',s):
        i,j=int(m[1]),int(m[2])
        if j<i: j+=12
        d|={(q-1)%12+1 for q in range(i,j+1)}
    for m in re.finditer(r'(\d{1,2})\s*월',s): d.add(int(m[1]))
    return d
okd=lambda d: not d or bool(d&{'평일','화','수','목'})
oks=lambda d: not d or '하절기' in d or 7 in d
def lvl(s):
    if re.match('[①-⑳]',s): return 1
    if re.match(r'\d{1,2}(?:의\d+)?\.(?!\d)',s): return 2
    if re.match(r'[가-하]\.',s): return 3
    if re.match(r'(\d{1,2}|[가-하])\)',s): return 4
    return 5
def norm(s):
    s=s.replace('：',':')
    for w in ('자료실','열람실','학습실','독서실','대출실','평일'):
        s=re.sub(r'\s+'.join(w) if 0 else r'\s*'.join(w),w,s)
    return s
def extract(t,title=False):
    res=[] # (kinds tuple,a,b,weekday&summer)
    for art in re.split(r'(?m)^(?=#####\s)',t):
        ctx={};seen=False
        for i,ln in enumerate(art.split('\n')):
            s=norm(ln.strip())
            if not s: continue
            if s.startswith('#'):
                if title and i==0: 
                    g=groups(s)
                    if g: ctx[-1]=dict(r=g[-1],d=set(),s=set())
                continue
            L=lvl(s)
            if L<5: seen=True
            elif not seen: L=0
            for q in [q for q in ctx if q>L or (q==L and L not in(0,5))]: del ctx[q]
            def par(f):
                for q in sorted(ctx,reverse=True):
                    if ctx[q][f]: return ctx[q][f]
                return None
            P=(par('r'),par('d') or set(),par('s') or set())
            R=ranges(s)
            cut=re.split(r'다만|단\s*,',s)[0]
            if not R:
                g=groups(cut); n=dict(r=g[-1] if g else None,d=days(cut,True),s=season(cut))
            else:
                cr,cd,cs=P; pe=0
                for z,(a,b,x,y) in enumerate(R):
                    seg=s[pe:a]
                    g=groups(seg);d=days(seg);ss=season(seg);lib=re.search('도서관|분관',seg)
                    post=re.match(r'\s*[(\[]([^)\]]*)[)\]]',s[b:]); pd=ps=None; ne=b
                    if post:
                        c=post[1]; 
                        left=re.sub(r'평일|주말|공휴일|휴관일|하절기|동절기|방학|시험기간|요일|부터|까지|다음\s*해|다음\s*연도|익년|및|중|\d+\s*[월일]|말일?|['+W+r']|[\s,ㆍ·・‧~∼～〜–―-]','',c)
                        if not left and (days(c) or season(c)): pd,ps=days(c),season(c); ne=b+post.end()
                    if z and not(g or d or ss or lib or pd or ps): pe=ne; continue
                    if g: cr=g[-1]; cd,cs=P[1],P[2]
                    elif lib: cr=P[0]
                    rr=cr
                    if not g and re.search(r'작은\s*도서관',seg): rr=None
                    if d: cd=d
                    if ss: cs=ss
                    ud,us=(pd or cd),(ps or cs)
                    res.append((tuple(rr or ()),x,y,okd(ud) and oks(us)))
                    pe=ne
                g=groups(s[:R[0][0]] if s[:R[0][0]]==cut[:R[0][0]] else cut)
                n=dict(r=g[-1] if g and 0 else (g[0] if g else None),d=set(),s=set())
            if L in(0,5) and L in ctx:
                for f in 'rds':
                    if n[f]: ctx[L][f]=n[f]
            else: ctx[L]=n
    return res
def RY(d,**k):
    r,y,c,none=set(),set(),set(),set()
    e=extract(body(d),**k)
    for ks,a,b,ok in e:
        if not ok: continue
        if 'R' in ks: r.add((a,b))
        if 'Y' in ks: y.add((a,b))
        if 'S' in ks: c.add((a,b))
        if not ks: none.add((a,b))
    return r,y,c,none,bool(e)
T=False
def E(*x): return {q*60 for q in x}
# H = 눈으로 적은 표본 30건의 (자료실 쪽, 열람실 쪽) 평일·하절기 닫는 시, 0=없음. 코드 결과를 보기 전에 적음
H=[(18,22),(18,22),(22,22),(18,22),(18,22),(0,21),(0,23),(18,22),(0,22),(18,22),(18,22),(21,22),(18,23),(18,23),(18,22),(18,22),(18,0),(18,22),(18,23),(18,22),(18,21),(22,22),(18,22),(20,20),(18,22),(18,22),(18,22),(18,24),(20,22),(18,22)]
Ls=laws(); by={d['경로']:d for d in Ls}
vv=Counter()
for i,(p,(hr,hy)) in enumerate(zip(random.Random(620).sample(sorted(d['경로'] for d in Ls if any(RY(d)[:2])),30),H),1):
    r,y,*_=RY(by[p]); er={b for a,b in r}; ey={b for a,b in y}
    v='다름' if hr and hy and hr!=hy else '같음' if hr and hy else '한방'
    vv[v]+=1
    if er!=(E(hr) if hr else set()) or ey!=(E(hy) if hy else set()): print('어긋남',i,hr,hy,r,y)
print('손',vv)
G=defaultdict(lambda:[set(),set(),set(),set(),False]); src=defaultdict(set); bodyk=defaultdict(list); kd=defaultdict(set)
for d in Ls:
    x=RY(d,title=T); g=G[d['k']]
    for j in range(4): g[j]|=x[j]
    g[4]|=x[4]; bodyk[d['k']].append(body(d))
    if x[0] or x[1]: src[d['k']].add(d['종류'])
c=Counter();D={};O2=Counter()
for k,g in G.items():
    r,y,s,n,any_=g
    if r and y:
        if r&y: c['같음있음']+=1
        else:
            c['다름']+=1; D[k]=g
            if not {b for a,b in r}&{b for a,b in y}: c['닫는시각도다름']+=1
    elif r: c['R만']+=1
    elif y: c['Y만']+=1
    else:
        c['모름']+=1
        if s: c['모름:곁방']+=1
        elif any_: c['모름:방없는시각']+=1
        else:
            c['모름:시각없음']+=1
            if any('별표' in b and re.search(r'(이용|운영|개관|열람)\s*시간',b) for b in bodyk[k]): c['시각없음:별표']+=1
print(len(G),c,Counter(tuple(sorted(src[k])) for k in D))
h=lambda m:m/60
df=[min(b for a,b in g[1])-max(b for a,b in g[0]) for g in D.values()]
print(Counter(map(h,df)),st.median(df)/60, 'R<=18',sum(max(b for a,b in g[0])<=1080 for g in D.values()),'Y>20',sum(min(b for a,b in g[1])>1200 for g in D.values()))
# --- 표준, 규칙 D
rows=[r for r in csv.DictReader(gzip.open(B+'culture-standard/data/lbrry/latest.csv.gz','rt',encoding='utf-8-sig')) if r['LBRRY_SE']=='공공도서관']
def sk(r):
    a,b=r['CTPRVN_NM'].strip(),r['SIGNGU_NM'].replace('\u3000',' ').strip()
    b=re.sub('^서울특별시 ','',b); b={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(b,b)
    if a=='전남광주통합특별시': a='광주광역시' if b in('동구','서구','남구','북구','광산구') else '전라남도'
    if a=='인천광역시': b={'서해구':'서구','검단구':'서구','제물포구':'중','영종구':'중','중구':'중','동구':'중'}.get(b,b)
    m=re.match(r'(\S+시)\s+\S+구$',b)
    return a,(m[1] if m else b)
def dd(rows,key):
    best={};out=[]
    for i,r in enumerate(rows):
        k=key(r) or ('#',i)
        if k not in best or r['REFERENCE_DATE']>best[k][1]['REFERENCE_DATE']: best[k]=(i,r)
    return [r for i,r in sorted(best.values(),key=lambda z:z[0])]
nm=lambda r:re.sub(r'\s','',r['LBRRY_NM'])
n=[len(rows)]
rows=dd(rows,lambda r:(sk(r),nm(r))); n.append(len(rows))
P3=re.compile('^(전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)')
rows=dd(rows,lambda r:(sk(r),P3.sub('',nm(r))) if P3.match(nm(r)) else None); n.append(len(rows))
def k3(r):
    x=nm(r); m=re.match(r'^.*?교육청(?!소속)',x)
    if m and x[m.end():] not in('','도서관'): x=x[m.end():]
    a=r['RDNMADR'].split('(')[0].split()[-2:]
    return (x,tuple(a)) if len(a)==2 else None
rows=dd(rows,k3); n.append(len(rows)); print(n)
libs=defaultdict(list);unk=0
for r in rows:
    k=(MERGE.get(r['CTPRVN_NM'],r['CTPRVN_NM']),r['SIGNGU_NM'])
    if '교육' in r['OPER_INSTITUTION_NM'] or k not in D: continue
    m=re.match(r'(\d\d?):(\d\d)$',r['WEEKDAY_OPER_COLSE_HHMM'].strip()); t=int(m[1])*60+int(m[2]) if m else 0
    if not t: unk+=1; continue
    libs[k].append(t)
def cls(t,g):
    if t in {b for a,b in g[1]}: return 'Y'
    if t in {b for a,b in g[0]}: return 'R'
    return 'N'
al=Counter();lt=Counter();mode=Counter()
for k,v in libs.items():
    q=Counter(cls(t,D[k]) for t in v); al+=q; lt+=Counter(cls(t,D[k]) for t in v if t>1200)
    mc=q.most_common(); mode['동률' if len(mc)>1 and mc[0][1]==mc[1][1] else mc[0][0]]+=1
N=sum(al.values()); print(len(libs),N,'모름',unk,al,{k:round(v/N*100,1) for k,v in al.items()},mode); print('20시넘음',sum(lt.values()),lt)
ks=sorted(libs)
for sd in (1,62,620):
    R=random.Random(sd);o=[]
    for _ in range(1000):
        q=ks[:];R.shuffle(q); o.append(sum(cls(t,D[b])=='Y' for a,b in zip(ks,q) for t in libs[a])/N*100)
    o.sort();print('섞기',sd,round(st.median(o),1),round(o[25],1),round(o[974],1))
