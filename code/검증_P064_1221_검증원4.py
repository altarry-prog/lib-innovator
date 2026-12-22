"""검증원 4 (2026-12-22 12:21) — C064-01~03 을 주장 문장과 정의 글만 보고 처음부터 다시 셈. 연구원 코드는 쓰지 않음."""
import csv, re, statistics as st
from collections import Counter, defaultdict
import numpy as np
G='/home/claude/gov-lib-data/data/'
rd=lambda p:list(csv.DictReader(open(G+p,encoding='utf-8-sig')))
gg=rd('gg/TBGGIBLLBR/list.csv'); al=rd('chongram-lib/list.csv')
ch=[r for r in al if r['sggCd'].startswith('41')]
print('줄',len(gg),len(al),len(ch),Counter(r['crtrYr'] for r in al),'전국 정규 사서',sum(float(r['lbrjCnnmCnt'] or 0) for r in al))
n1=lambda s:re.sub(r'\s','',re.sub(r'\([^)]*\)','',s))
def n2(s,c):
    s=n1(s)
    for p in (c,c[:-1]):
        if s.startswith(p) and len(s)-len(p)>=2: s=s[len(p):];break
    s=re.sub(r'^(시립|군립)','',s)
    t=re.sub(r'도서관$','',s)
    return t or s
def road(a):
    a=re.sub(r'\([^)]*\)','',a)
    m=re.search(r'([가-힣A-Za-z0-9·.]+(?:로|길))\s*(\d+번?길)?\s*(\d+(?:-\d+)?)',a)
    return (m[1]+(m[2] or ''),m[3]) if m else None
A=[dict(r=r,c=r['시군구'].split()[0],nm=r['LIBRRY_NM'],ad=r['LOCPLC_ADDR']) for r in gg]
B=[dict(r=r,c=r['instAddr'].split()[1],nm=r['lbrryNm'],ad=r['instAddr']) for r in ch]
for x in A+B: x['1']=n1(x['nm']);x['2']=n2(x['nm'],x['c']);x['rd']=road(x['ad'])
con=lambda a,b:min(len(a['2']),len(b['2']))>=2 and (a['2'] in b['2'] or b['2'] in a['2'])
rules=[lambda a,b:a['1']==b['1'],lambda a,b:a['2']==b['2'],con,lambda a,b:a['rd'] and a['rd']==b['rd']]
pairs=[];ua=set(range(len(A)));ub=set(range(len(B)));steps=[]
for k,f in enumerate(rules):
    ca=defaultdict(list);cb=defaultdict(list)
    for i in ua:
        for j in ub:
            if A[i]['c']==B[j]['c'] and f(A[i],B[j]): ca[i].append(j);cb[j].append(i)
    new=[(i,v[0]) for i,v in ca.items() if len(v)==1 and len(cb[v[0]])==1]
    steps.append(len(new))
    for i,j in new: ua.discard(i);ub.discard(j);pairs.append((i,j,k))
print('이음',steps,len(pairs),'남음',[(A[i]['c'],A[i]['nm'],A[i]['rd']) for i in ua],[(B[j]['c'],B[j]['nm'],B[j]['rd']) for j in ub])
# --- 시간 읽기
RNG=re.compile(r'(\d{1,2})\s*(?::\s*(\d{2})|시)\s*[~\-∼～]\s*(\d{1,2})\s*(?::\s*(\d{2})|시)')
DAY=re.compile(r'평일|주말|법정공휴일|공휴일|휴일|(?<![0-9가-힣])[월화수목금토일](?:요일)?(?:\s?[~\-/ㆍ·,]?\s?[월화수목금토일](?:요일)?)*(?![가-힣])')
GAP=re.compile(r'\s*(?:[,/·ㆍ.(]|및)?\s*'); H=re.compile('[가-힣]')
SIDE='어린이|아동|유아|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|일반열람실'
def empty(p): return not H.search(re.sub('연중|동절기|하절기|동일|월','',DAY.sub('',p)))
def groups(t):
    g=[]
    for m in DAY.finditer(t):
        if g and GAP.fullmatch(t[g[-1][1]:m.start()]): g[-1][1]=m.end()
        else: g.append([m.start(),m.end()])
    return [t[a:b] for a,b in g]
def read(t,side):
    t=re.sub(r'\s+',' ',t);out=[];prev=0
    for m in RNG.finditer(t):
        p=re.compile(r'\s*\(+([^()]*)\)?').match(t,m.end())
        e=p is None or empty(p[1])
        if p and e and DAY.search(p[1]): g=groups(p[1])
        else: g=groups(t[:m.start()])
        wk=(not g) or bool(re.search('[평월화수목금]',g[-1]))
        room=t[prev:m.start()] if e else p[1]
        prev=p.end() if p else m.end()
        fr=[x for x in re.split('[,/·ㆍ]',room) if H.search(DAY.sub('',x).replace('및',''))]
        main=(not fr) or any(not re.search(side,x) for x in fr)
        out.append((int(m[1])*60+int(m[2] or 0),int(m[3])*60+int(m[4] or 0),wk,main))
    return out
R=[];drop=Counter()
for i,j,k in pairs:
    a,b=A[i]['r'],B[j]['r']
    if b['lbrryFndnMnbdNm'] not in('지자체','교육청'): drop['설립']+=1;continue
    v=read(a['RECSROOM_OPEN_TM_INFO'],SIDE)
    if not v: drop['시각']+=1;continue
    if float(b['fcar'] or 0)==0: drop['면적']+=1;continue
    nt=lambda v:any(w and m and s<=1200<e for s,e,w,m in v)
    ends=[e for s,e,w,m in v if w and m]
    R.append((A[i]['c'],nt(v),nt(read(a['RECSROOM_OPEN_TM_INFO'],'일반열람실')),float(b['lbrjCnnmCnt']),float(b['fcar']),b['lbrryFndnMnbdNm'],max(ends,default=None)))
print('뺌',drop,'대상',len(R),Counter(r[5] for r in R))
N=[r for r in R if r[1]];X=[r for r in R if not r[1]];N2=[r for r in R if r[2]]
f=lambda L:(sum(r[3]<=3 for r in L),len(L),round(100*sum(r[3]<=3 for r in L)/len(L),1))
print('밤',len(N),len(X),'가운데',st.median(r[3] for r in N),st.median(r[3] for r in X),'3이하',f(N),'0명',sum(r[3]==0 for r in N),'나판',f(N2))
big=[r for r in R if r[4]>=3000];print('3000+',len(big),sum(r[1] for r in big),'정각20',sum(r[6]==1200 for r in X))
bn=lambda x:int(np.searchsorted([660,1500,3000,5000],x,side='right'))
def T(n,s,b,use=None):
    num=den=0;u=[]
    for k in range(5):
        q=b==k;a=q&n;c=q&~n
        if use is None and min(a.sum(),c.sum())<5: continue
        if use is not None and (k not in use or not a.sum() or not c.sum()): continue
        u.append(k);w=q.sum();num+=w*(s[a].mean()-s[c].mean());den+=w
    return num/den,int(den),u
for lab,L in(('지+교',R),('지자체',[r for r in R if r[5]=='지자체'])):
    n=np.array([r[1] for r in L]);s=np.array([r[3] for r in L]);b=np.array([bn(r[4]) for r in L]);c=np.array([r[0] for r in L]);ar=np.array([r[4] for r in L])
    t,d,u=T(n,s,b)
    g=np.random.default_rng(64);cs=sorted(set(c));ix={k:np.where(c==k)[0] for k in cs};bs=[]
    for _ in range(2000):
        q=np.concatenate([ix[cs[z]] for z in g.integers(0,len(cs),len(cs))]);bs.append(T(n[q],s[q],b[q],u)[0])
    g=np.random.default_rng(64);pm=[]
    for _ in range(10000):
        m=n.copy()
        for k in u: q=np.where(b==k)[0];m[q]=g.permutation(m[q])
        pm.append(T(m,s,b,u)[0])
    print(lab,'앞',round(s[n].mean()-s[~n].mean(),3),'맞춤',round(t,3),d,u,'범위',np.percentile(bs,[2.5,97.5]).round(2),'p',(sum(abs(np.array(pm))>=abs(t)-1e-12)+1)/10001,
     '구간',[(int((b==k)[n].sum()),int((b==k)[~n].sum())) for k in range(5)],'면적',[(np.median(ar[(b==k)&n]),np.median(ar[(b==k)&~n])) for k in u])
    big=[]   # 순열 p 가 섞는 차례에 얼마나 흔들리나: 다른 씨앗 5개
    for sd in range(1,6):
        g=np.random.default_rng(sd);h=0
        for _ in range(10000):
            m=n.copy()
            for k in u: q=np.where(b==k)[0];m[q]=g.permutation(m[q])
            h+=abs(T(m,s,b,u)[0])>=abs(t)-1e-12
        big.append(round((h+1)/10001,4))
    print('  다른 씨앗 p',big)
ed=[r for r in R if r[5]=='교육청'];print('교육청',len(ed),st.median(r[3] for r in ed),'밤아님',sum(not r[1] for r in ed))
ok=same=one=0
for i,j,k in pairs:
    a,b=A[i]['r'],B[j]['r']
    try: x=float(a['DMSTC_BOOK_DATA_CNT'])+float(a['FRN_BOOK_DATA_CNT']);y=float(b['clctnBkDataCnt'])
    except ValueError: continue
    ok+=1;same+=x==y;one+=abs(x-y)<=.01*y
print('장서',ok,same,one,round(100*same/ok,1),round(100*one/ok,1),'개관',max(a['OPENHL_DE'] for a in gg))
