"""검증원-3 독립 계산: C064-04·05·06. 쓰는 법: python3 검증_1321_3b.py <gov-lib-data>"""
import csv,sys,re
import numpy as np
from collections import Counter,defaultdict
R=sys.argv[1]
rd=lambda p:list(csv.DictReader(open(R+p,encoding='utf-8-sig')))
G=rd('/data/gg/TBGGIBLLBR/list.csv'); L=[r for r in rd('/data/chongram-lib/list.csv') if r['sggCd'][:2]=='41']
# --- 잇기
n1=lambda s:re.sub(r'\s','',re.sub(r'\([^)]*\)','',s))
def n2(s,c):
    s=n1(s)
    for p in(c,re.sub('[시군]$','',c)):
        if s.startswith(p) and len(s)-len(p)>=2: s=s[len(p):]; break
    s=re.sub('^(시립|군립)','',s)
    t=re.sub('도서관$','',s)
    return t or s
def road(a):
    a=re.sub(r'\([^)]*\)',' ',a)
    a=re.sub(r'(로|길)\s*(\d+)\s*번\s*길',r'\1\2번길',a)
    m=re.search(r'([가-힣0-9·.]*(?:로|길))\s*(\d+(?:-\d+)?)(?!\s*번?길)',a)
    return (m[1],m[2]) if m else None
g=[dict(r,c=r['시군구'].split()[0],n=r['LIBRRY_NM'],ad=r['LOCPLC_ADDR']) for r in G]
l=[dict(r,c=r['instAddr'].split()[1],n=r['lbrryNm'],ad=r['instAddr']) for r in L]
for x in g+l: x['a']=n1(x['n']); x['b']=n2(x['n'],x['c']); x['r']=road(x['ad'])
fs=[lambda x,y:x['a']==y['a'],lambda x,y:x['b']==y['b'],
    lambda x,y:len(x['b'])>=2 and len(y['b'])>=2 and (x['b'] in y['b'] or y['b'] in x['b']),
    lambda x,y:x['r'] is not None and x['r']==y['r']]
pair={};used=set();st=[]
for f in fs:
    ca={i:[j for j,y in enumerate(l) if j not in used and y['c']==x['c'] and f(x,y)] for i,x in enumerate(g) if i not in pair}
    rev=Counter(j for v in ca.values() for j in v)
    new={i:v[0] for i,v in ca.items() if len(v)==1 and rev[v[0]]==1}
    pair.update(new);used|=set(new.values());st.append(len(new))
print('줄',len(g),len(l),'이음 단계',st,'합',len(pair))
chk=[(g[i]['r']==l[j]['r']) for i,j in pair.items()]; print('주소 같음',sum(chk),'/',len(chk))
print('못 이음 경기쪽',[(x['c'],x['n']) for i,x in enumerate(g) if i not in pair],'총람쪽',[(y['c'],y['n']) for j,y in enumerate(l) if j not in used])
# --- 시간 읽기 (P049 정의 2~4절)
RNG=re.compile(r'(\d{1,2})\s*(?::\s*(\d{2})|시)\s*[~\-∼～]\s*(\d{1,2})\s*(?::\s*(\d{2})|시)')
DAY=re.compile(r'평일|주말|법정공휴일|공휴일|휴일|(?<![0-9가-힣])[월화수목금토일](?:요일)?(?:\s?[~\-/ㆍ·,]?\s?[월화수목금토일](?:요일)?)*(?![가-힣])')
GAP=re.compile(r'\s*(?:[,/·ㆍ.(]|및)?\s*')
SIDE=re.compile('어린이|아동|유아|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|일반열람실')
def groups(t):
    o=[]
    for m in DAY.finditer(t):
        if o and GAP.fullmatch(t[o[-1][1]:m.start()]): o[-1]=(o[-1][0],m.end())
        else: o.append((m.start(),m.end()))
    return [t[a:b] for a,b in o]
wk=lambda s:bool(re.search('[평월화수목금]',s))
han=lambda s:bool(re.search('[가-힣]',s))
def read(t):
    t=re.sub(r'\s+',' ',t); out=[]; prev=0
    for m in RNG.finditer(t):
        p=re.compile(r'\s*\(+([^()]*)\)?').match(t,m.end())
        inner=p[1] if p else None
        empty=p is not None and not han(re.sub('연중|동절기|하절기|동일|월','',DAY.sub('',inner)))
        if empty and DAY.search(inner): d=wk(groups(inner)[-1])
        else:
            q=groups(t[:m.start()]); d=wk(q[-1]) if q else True
        room=inner if p and not empty else t[prev:m.start()]
        ps=[x for x in re.split('[,/·ㆍ]',room) if han(DAY.sub('',x).replace('및',''))]
        main=not ps or any(not SIDE.search(x) for x in ps)
        s=int(m[1])*60+int(m[2] or 0); e=int(m[3])*60+int(m[4] or 0)
        out.append((d,main,s,e)); prev=p.end() if p else m.end()
    return out
T=[];ex=Counter()
for i,j in pair.items():
    x,y=g[i],l[j]
    if y['lbrryFndnMnbdNm'] not in('지자체','교육청'): ex['사립']+=1; continue
    r=read(x['RECSROOM_OPEN_TM_INFO']); f=float(y['fcar'] or 0)
    if not r: ex['시각 모름']+=1; continue
    if f==0: ex['연면적0']+=1; continue
    e=[q[3] for q in r if q[0] and q[1]]
    k='없음' if not e else '전' if max(e)<1200 else '정각' if max(e)==1200 else '넘어'
    night=any(q[0] and q[1] and q[2]<=1200<q[3] for q in r)
    T.append(dict(c=x['c'],own=y['lbrryFndnMnbdNm'],s=float(y['lbrjCnnmCnt']),f=f,k=k,night=night,bin=int(np.searchsorted([660,1500,3000,5000],f,side='right')),n=y['lbrryNm'],j=j))
print('뺀 관',ex,'대상',len(T),Counter(t['own'] for t in T),Counter((t['own'],t['k']) for t in T))
print('밤',sum(t['night'] for t in T),'넘어와 같은 관',all((t['k']=='넘어')==t['night'] for t in T))
for nm,U in(('모두',T),('지자체',[t for t in T if t['own']=='지자체'])):
    for k in('전','정각','넘어'):
        V=[t for t in U if t['k']==k]; s=np.array([t['s'] for t in V]); q=np.percentile(s,[50,25,75])
        print(nm,k,len(V),'사서',q,'3이하',int((s<=3).sum()),'%.2f%%'%(100*(s<=3).mean()),'연면적 가운데',np.median([t['f'] for t in V]), Counter(t['own'] for t in V if t['s']<=3))
# --- 맞춘 차이
def T_(D,a,b,bins):
    n=d=0
    for z in bins:
        A=[t['s'] for t in D if t['bin']==z and t['k']==a];B=[t['s'] for t in D if t['bin']==z and t['k']==b]
        if A and B: w=len(A)+len(B); n+=w*(np.mean(A)-np.mean(B)); d+=w
    return n/d if d else np.nan
def ols(D,a):
    X=np.array([[1,t['k']==a,t['f']] for t in D],float); return np.linalg.lstsq(X,np.array([t['s'] for t in D]),rcond=None)[0][1]
def boot(D,fn,seed,cities=None):
    cs=cities or sorted({t['c'] for t in D}); by=defaultdict(list)
    for t in D: by[t['c']].append(t)
    r=np.random.default_rng(seed); v=[]
    for _ in range(2000): v.append(fn([t for q in r.integers(0,len(cs),len(cs)) for t in by[cs[q]]]))
    return np.round(np.nanpercentile(v,[2.5,97.5]),3)
def perm(D,a,b,bins,obs,seed=64,N=10000):
    r=np.random.default_rng(seed);c=0;P=[]
    for z in bins:
        W=[t for t in D if t['bin']==z]; P.append((np.array([t['s'] for t in W]),np.array([t['k']==a for t in W])))
    tot=sum(len(p[0]) for p in P)
    for _ in range(N):
        v=0
        for s,m in P:
            m=r.permutation(m); v+=len(s)*(s[m].mean()-s[~m].mean())
        c+=abs(v/tot)>=abs(obs)-1e-12
    return (c+1)/(N+1)
for nm,U in(('모두',T),('지자체',[t for t in T if t['own']=='지자체'])):
    for a,b in(('넘어','전'),('정각','전'),('넘어','정각')):
        D=[t for t in U if t['k'] in(a,b)]
        cnt={z:(sum(t['bin']==z and t['k']==a for t in D),sum(t['bin']==z and t['k']==b for t in D)) for z in range(5)}
        bins=[z for z in cnt if min(cnt[z])>=5]; E=[t for t in D if t['bin'] in bins]
        raw=np.mean([t['s'] for t in D if t['k']==a])-np.mean([t['s'] for t in D if t['k']==b])
        o=T_(D,a,b,bins); fn=lambda q:T_(q,a,b,bins)
        print('\n',nm,a,'-',b,'관',cnt,'구간',bins,'견준 관',len(E),Counter((t['own'],t['k']) for t in E),'맨 차이 %.3f'%raw,'맞춘 %.3f'%o)
        print('  범위: 짝 시군',boot(D,fn,64),'| 견준 관만 시군',boot(E,fn,64),'| 다른 씨앗',[boot(D,fn,s).tolist() for s in(1,2,3)])
        if b=='전' and a=='넘어':
            print('  순열 p',perm(D,a,b,bins,o))
            for z in bins: print('  구간',z,'연면적 가운데',[np.median([t['f'] for t in E if t['bin']==z and t['k']==k]) for k in(a,b)],'평균 차이',T_(E,a,b,[z]))
            f2=lambda q:ols(q,a); print('  직선 %.3f'%ols(E,a),boot(E,f2,64),[boot(E,f2,s).tolist() for s in(1,2)])
        if o*raw<0: print('  맨 차이와 부호 다름')
print('교육청 갈래',Counter(t['k'] for t in T if t['own']=='교육청'),'660~3000 교육청',Counter((t['k'],t['bin']) for t in T if t['own']=='교육청' and t['bin'] in(1,2)),'지자체 정각 구간',Counter(t['bin'] for t in T if t['own']=='지자체' and t['k']=='정각'))
# --- 덧셈: C064-02 꼴(넘어 vs 나머지 전부)에서 교육청 관을 나눠 빼 보기
for t in T: t['k0']=t['k']; t['k']='밤' if t['night'] else '아님'
def rep(nm,U):
    c={z:(sum(t['bin']==z and t['k']=='밤' for t in U),sum(t['bin']==z and t['k']=='아님' for t in U)) for z in range(5)}
    bs=[z for z in c if min(c[z])>=5]; print('C064-02꼴',nm,bs,'%.3f'%T_(U,'밤','아님',bs),boot(U,lambda q:T_(q,'밤','아님',bs),64))
edu=lambda t:t['own']=='교육청'
rep('모두',T); rep('정각 교육청만 뺌',[t for t in T if not(edu(t) and t['k0']=='정각')]); rep('없음 교육청만 뺌',[t for t in T if not(edu(t) and t['k0']=='없음')]); rep('지자체만',[t for t in T if not edu(t)])
