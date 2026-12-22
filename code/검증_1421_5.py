"""검증원 5 (2026-12-22 14:21): C067-04·05·06, C066-04·05·06 을 정의 글과 원천만 보고 다시 셈. 관 이름별 값은 찍지 않는다."""
import csv,gzip,html,re,random,unicodedata,datetime as dt,statistics as st,math
from collections import Counter,defaultdict
import numpy as np
R='/home/claude/lib-innovator/lab/board/'
with gzip.open('/home/claude/culture-files/data/15089207/latest.csv.gz','rt',encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
print('줄',len(rows))
A=lambda s:''.join(c for c in s if c.isalnum())
low=lambda s:unicodedata.normalize('NFKC',html.unescape(s)).lower()
BR=re.compile(r'[(\[{][^()\[\]{}]*[)\]}]');BRi=re.compile(r'[(\[{]([^()\[\]{}]*)[)\]}]')
def debr(s):
    while True:
        t=BR.sub(' ',s)
        if t==s:break
        s=t
    return re.sub(r'[(\[{].*$','',s,flags=re.S)
VOL=re.compile(r'[(\[{]\s*(제?\s*\d{1,3}\s*권?|[상중하]권?)\s*[)\]}]')
SUB=re.compile(r'(?<!\d):|:(?!\d)|\s[-–—~|=]\s')
ED=re.compile(r'((전면|최신|완전|수정|증보|확대|개정)\s*)*(개정|증보|수정|확장|보급|양장|특별|리커버|초|제?\s*\d+)\s*(증보)?\s*판|양장본?|hardcover|리커버(\s*에디션)?|스페셜\s*에디션|\d+\s*주년\s*(기념)?\s*(특별)?\s*(판|에디션)|큰\s*글(자|씨)?\s*(도서|책)')
V=[re.compile(p) for p in (r'^(?:제\s*)?(\d{1,3})\s*(?:권|편|부|집|호|화)?(?=[\s.,:\-–—]|$)',
 r'(?:^|[\s.,:\-–—])(?<!전\s)(?:제\s*)?(\d{1,3})\s*(?:권|편|부|집|호|화)?$',
 r'(?:제\s*(\d{1,3})\s*(?:권|편|부|집|호|화)|vol(?:ume)?\.?\s*(\d{1,3}))(?!\d)',
 r'^([상중하])권?(?=[\s.,:\-–—]|$)',r'[\s.,:\-–—]([상중하])권?$')]
def vol(t):
    t=ED.sub(' ',t).strip()
    for p in V:
        m=p.search(t)
        if m:
            g=next(x for x in m.groups() if x); return str(int(g)) if g.isdigit() else g
def put(k,toks):
    for t in toks:
        v=vol(t)
        if v:
            if v.isdigit():
                m=re.search(r'\d+$',k)
                if m and str(int(m[0]))==v:return k
            elif k.endswith(v):return k
            return k+v
    return k
def title(s):
    e=A(low(s)) or s.strip()
    t=re.sub(r'^(\s*\[[^\]]*\])+','',low(s)); t=VOL.sub(r' \1 ',t)
    ins=BRi.findall(t); t=debr(t); tail=None; re_=False
    m=SUB.search(t)
    if m and len(A(t[:m.start()]))>=2:
        tail=t[m.end():]; t=t[:m.start()]
        if re.match(r'^\s*\d{1,3}\s*권?\s*$',tail): t=t+' '+re.search(r'\d+',tail)[0]; re_=True
    t=ED.sub(' ',t); t=re.sub(r'(\d+)\s*권',r'\1',t); k=A(t) or e
    if re_: return e,k,k,k
    a=[tail] if tail is not None else []
    return e,k,put(k,a),put(k,a+ins)
def pub(s):
    e=A(low(s)); t=re.sub('주식회사|도서출판','',debr(low(s))); t=re.sub('출판사$','',A(t))
    return e,(t or e)
cT={};cP={}
gal={r['도서관명']:r for r in csv.DictReader(open(R+'P067/관갈래.csv',encoding='utf-8-sig'))}
pubL={k for k,r in gal.items() if r['갈래']=='공공'}; print('공공관',len(pubL))
Y=[str(y) for y in range(2020,2026)]
D=defaultdict(list)
for r in rows:
    s=r['서명'] or ''
    if not s.strip() or re.match(r'^\s*\[[^\]]*취소[^\]]*\]',s):continue
    y=r['신청일자'][:4]; g=r['도서관명']
    if g not in pubL or y not in Y:continue
    p=r['출판사'] or ''
    if s not in cT:cT[s]=title(s)
    if p not in cP:cP[p]=pub(p)
    e,k,n,w=cT[s];pe,pk=cP[p]
    D[y].append((g,e+'\t'+pe,k+'\t'+pk,n+'\t'+pk,w+'\t'+pk))
def meas(pairs):
    n=len(pairs);c=Counter(b for g,b in pairs);h=Counter(b for g,b in set(pairs));B=len(c)
    v=sorted(c.values(),reverse=True);k=lambda q:-(-B//q)
    M=sum(h.values())
    return dict(n=n,B=B,M=M,g2=100*sum(x>=2 for x in h.values())/B,g5=100*sum(x>=5 for x in h.values())/B,
      t1=100*sum(v[:k(100)])/n,t10=100*sum(v[:k(10)])/n,one=100*sum(x==1 for x in v)/B,rep=100*(n-M)/n,ov=100*(M-B)/n)
print('--- C067-05')
for y in Y:
    for i,nm in ((1,'엄격'),(2,'가운데'),(3,'좁은'),(4,'넓은')):
        m=meas([(x[0],x[i]) for x in D[y]]);print(y,nm,{a:(round(b,4) if isinstance(b,float) else b) for a,b in m.items()})
print('--- C067-04')
all6=set.intersection(*[{x[0] for x in D[y]} for y in Y]);E={y:[(x[0],x[2]) for x in D[y] if x[0] in all6] for y in Y}
N=min(map(len,E.values()));print('관',len(all6),'N',N)
rng=random.Random(67)
for y in Y:
    L=E[y];T=len(L);h=[1.0]
    for i in range(3000):h.append(h[-1]*max(T-N-i,0)/(T-i))
    bk=defaultdict(Counter)
    for g,b in L:bk[b][g]+=1
    num=den=0
    for cc in bk.values():
        c=sum(cc.values());p=1-h[c];den+=p;num+=p-sum(h[c-x]-h[c] for x in cc.values())
    S=[meas(rng.sample(L,N)) for _ in range(50)];a=[s['g2'] for s in S];t=[s['t1'] for s in S]
    m=meas(L);print(y,T,'셈식 %.4f 뽑기 %.4f (%.4f~%.4f) 상위1 %.4f 맞추지않음 %.4f'%(100*num/den,np.mean(a),min(a),max(a),np.mean(t),m['g2']))
print('--- C067-06')
for y in Y:
    P=set((x[0],x[2]) for x in D[y]);gs=sorted({g for g,_ in P});ix={g:i for i,g in enumerate(gs)}
    bk=defaultdict(list)
    for g,b in P:bk[b].append(ix[g])
    mu=[v for v in bk.values() if len(v)>1];M=len(P);B=len(bk);tot=M-B
    X=[];two=Counter(tuple(sorted(v)) for v in mu if len(v)==2);n2=sum(two.values())
    pat=Counter(tuple(sorted(v)) for v in mu)
    def f(lab):
        return sum(c*(len(p)-len({lab[i] for i in p})) for p,c in pat.items()),sum(c for (i,j),c in two.items() if lab[i]==lab[j])
    lab=[gal[g]['구군'] for g in gs];a,b=f(lab)
    r=random.Random(67);q=lab[:];s1=[];s2=[]
    for _ in range(1000):
        r.shuffle(q);u,w=f(q);s1.append(100*u/tot);s2.append(100*w/n2)
    s1.sort();s2.sort()
    print(y,'관',len(gs),'M-B',tot,'안',a,'넘',tot-a,'%.3f'%(100*a/tot),'섞기 %.3f %.3f~%.3f'%(np.mean(s1),s1[24],s1[974]),'p',(sum(z>=100*a/tot-1e-12 for z in s1)+1)/1001,
      '| 두관',n2,b,'%.3f'%(100*b/n2),'섞기 %.3f %.3f~%.3f'%(np.mean(s2),s2[24],s2[974]),'p',(sum(z>=100*b/n2-1e-12 for z in s2)+1)/1001)

print('=== P066')
L41=[r['도서관명'] for r in csv.DictReader(open(R+'P066/공공41.csv',encoding='utf-8-sig'))]
cnt={g:Counter() for g in L41}
for r in rows:
    if r['도서관명'] in cnt:cnt[r['도서관명']][dt.date.fromisoformat(r['신청일자'])]+=1
print('관',len(L41),'빈 관',sum(not c for c in cnt.values()))
one=dt.timedelta(1);d_=dt.date
def days(a,b):return [a+one*i for i in range((b-a).days+1)]
def ok(g,a,b):
    c=cnt[g];return bool(c) and min(c)<a and max(c)>b and sum(c[x] for x in days(a,b))>=300
def gaps(g,Yr,mn=14,a=None,b=None):
    ds=days(d_(Yr,7,1),d_(Yr+1,6,30));c=cnt[g];k=Counter();t=Counter()
    for x in ds:
        if x.month not in(12,1):t[x.weekday()]+=1;k[x.weekday()]+=c[x]>0
    aw={w:(k[w]+.5)/(t[w]+1) for w in range(7)};out=[];run=[]
    for x in ds+[None]:
        if x and c[x]==0:run.append(x);continue
        if len(run)>=mn and math.prod(1-aw[z.weekday()] for z in run)*len(ds)<.01:out.append(run)
        run=[]
    return out
win=lambda r:any(x.month in(12,1) for x in r)
full=[g for g in L41 if all(ok(g,d_(y,1,1),d_(y,12,31)) for y in range(2021,2026))]
sea=[(g,y) for g in L41 for y in range(2021,2026) if ok(g,d_(y,7,1),d_(y+1,6,30))]
print('온전',len(full),'관철',len(sea),len({g for g,_ in sea}),'온전관 다섯철',sum(sum(s[0]==g for s in sea)==5 for g in full),'4철이상 관',sum(v>=4 for v in Counter(g for g,_ in sea).values()))
print('--- C066-04')
LD={g:[] for g in full}
for g in full:
    for y in range(2021,2026):
        m=max(x for x in cnt[g] if x.year==y);LD[g].append(m.timetuple().tm_yday-(y==2024 and m.month>2))
for i,y in enumerate(range(2021,2026)):
    v=[LD[g][i] for g in full];print(y,np.median(v),'12/16 앞',sum(x<350 for x in v))
S=[np.sign(sum(np.sign(v[j]-v[i]) for i in range(5) for j in range(i+1,5))) for v in LD.values()]
n_,p_=sum(s<0 for s in S),sum(s>0 for s in S);n=n_+p_
print('음',n_,'양',p_,'0',30-n,'p',min(1,2*sum(math.comb(n,i) for i in range(min(n_,p_)+1))/2**n))
print('--- C066-05')
G={(g,y):gaps(g,y) for g,y in sea}
for mn in (14,21,30):
    H={k:[r for r in v if len(r)>=mn] for k,v in G.items()}
    k=[sum(bool(H[g,y]) for y in range(2021,2026)) for g in full];kw=[sum(any(map(win,H[g,y])) for y in range(2021,2026)) for g in full]
    p=[sum(bool(H[g,y]) for g in full)/len(full) for y in range(2021,2026)]
    q=np.array([1.])
    for z in p:q=np.convolve(q,[1-z,z])
    print(mn,'횟수',sorted(Counter(k).items()),'겨울만',sorted(Counter(kw).items()),'p',[round(100*z,2) for z in p],'기대 늘 %.3f 거의안 %.4f 사이 %.3f'%(30*q[5],30*(q[0]+q[1]),30*sum(q[2:5])))
F=[max(G[g,y],key=len) for g in full for y in range(2021,2026) if G[g,y]];print('온전 관철',len(F),'겨울',sum(map(win,F)))
Al=[max(v,key=len) for v in G.values() if v];print('165판',len(Al),sum(map(win,Al)))
R_=[]
for g in full:
    for y in range(2021,2026):
        mm=[]
        for m in range(1,13):
            ds=days(d_(y,m,1),(d_(y+(m==12),m%12+1,1)-one));mm.append(sum(cnt[g][x] for x in ds)/len(ds))
        R_.append(mm[11]/np.median(mm[1:11]))
print('12월비 가운데 %.4f'%np.median(R_),'<.5',sum(x<.5 for x in R_),'0',sum(x==0 for x in R_),len(R_))
print('--- C066-06')
al=[(k,r) for k,v in G.items() for r in v];md=Counter(x.month for _,r in al for x in r);tm=Counter(x.month for g,y in sea for x in days(d_(y,7,1),d_(y+1,6,30)))
T=sum(md.values());print('기간',len(al),'날',T,'12·1 %.3f 10~2 %.3f'%(100*(md[12]+md[1])/T,100*sum(md[m] for m in(10,11,12,1,2))/T),'모두 %.3f'%(100*T/sum(tm.values())))
print([(m,round(100*md[m]/tm[m],3)) for m in (7,8,9,10,11,12,1,2,3,4,5,6)])
nw=[(k,r) for k,r in al if not win(r)];ww=[r for _,r in al if win(r)]
print('안걸침',len(nw),'관철',len({k for k,_ in nw}),'관',len({k[0] for k,_ in nw}),'가운데',np.median([len(r) for _,r in nw]),'시작달',sorted(Counter(r[0].month for _,r in nw).items()))
print('걸침',len(ww),sorted(Counter(r[0].month for r in ww).items()),'7/1시작',sum((r[0].month,r[0].day)==(7,1) for _,r in al),'6/30끝',sum((r[-1].month,r[-1].day)==(6,30) for _,r in al))
