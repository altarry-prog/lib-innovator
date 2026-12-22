"""검증원 3 (2026-12-22 12:21) — C035-15·16 을 정의_1221.md 와 원천만으로 새로 짜서 셈. 업체 칸(corpList)은 읽지 않는다."""
import csv,re,gzip,collections as C
G='/home/claude/gov-lib-data/data/'
FULL={'서울':['서울특별시'],'부산':['부산광역시'],'대구':['대구광역시'],'인천':['인천광역시'],'광주':['광주광역시'],'대전':['대전광역시'],'울산':['울산광역시'],'세종':['세종특별자치시'],'경기':['경기도'],'강원':['강원특별자치도'],'충북':['충청북도'],'충남':['충청남도'],'전북':['전북특별자치도'],'전남':['전라남도'],'경북':['경상북도'],'경남':['경상남도'],'제주':['제주특별자치도']}
# 정의 글에 없는 옛 이름. old=True 일 때만 쓴다
OLD={'강원':'강원도','전북':'전라북도','제주':'제주도'}
JG='전남광주통합특별시'
sp=lambda s:re.sub(r'\s','',s or '')
def short(n,sg):
    if n==JG:return '광주' if sg in('동구','서구','남구','북구','광산구') else '전남'
    for k,v in FULL.items():
        if n in v or n==k or n==OLD.get(k):return k
    return n
# --- 표준, 규칙 D
S=[r for r in csv.DictReader(gzip.open('/home/claude/culture-standard/data/lbrry/latest.csv.gz','rt',encoding='utf-8-sig')) if r['LBRRY_SE']=='공공도서관']
n0=len(S)
def sk(r):
    d,g=r['CTPRVN_NM'].strip(),r['SIGNGU_NM'].strip(' \u3000')
    if g.startswith('서울특별시 '):g=g[6:]
    g={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(g,g)
    if d==JG:d='광주광역시' if g in('동구','서구','남구','북구','광산구') else '전라남도'
    if d=='인천광역시':
        if g in('서해구','검단구'):g='서구'
        if g in('제물포구','영종구','중구','동구'):g='중동'
    m=re.match(r'(\S+시)\s+\S+구$',g)
    return d,(m[1] if m else g)
def dd(rows,key):
    b={}
    for i,r in enumerate(rows):
        k=key(r) or ('_',i)
        if k not in b or r['REFERENCE_DATE']>rows[b[k]]['REFERENCE_DATE']:b[k]=i
    return [rows[i] for i in sorted(b.values())]
S=dd(S,lambda r:(sk(r),sp(r['LBRRY_NM'])));n1=len(S)
def k2(r):
    m=re.match('(전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)(.*)',sp(r['LBRRY_NM']));return m and (sk(r),m[2])
S=dd(S,k2);n2=len(S)
def k3(r):
    n=sp(r['LBRRY_NM']);m=re.match(r'.*?교육청(?!소속)(.+)$',n)
    if m and m[1]!='도서관':n=m[1]
    a=r['RDNMADR'].split('(')[0].split()[-2:];return (n,tuple(a)) if a else None
S=dd(S,k3);print('규칙 D',n0,n1,n2,'→ 규칙 D 뒤',len(S))
D=list(csv.DictReader(open(G+'building/library_building.csv',encoding='utf-8-sig')))
COMMON={x+'도서관' for x in '공공 중앙 어린이 시립 군립 구립 도립 교육 영어 기적의 대표 작은 공립 청소년 시민'.split()}|{'평생학습관'}
def sidos(k,old): return FULL[k]+([JG] if k in('광주','전남') else [])+([OLD[k]] if old and k in OLD else [])
def cut(n,opts):
    for o in sorted(set(opts),key=len,reverse=True):
        if o and n.startswith(o):return n[len(o):]
    return n
def build(old):
    P=[]
    def add(sd,sg,name,i):
        raw=sp(name);full=re.sub(r'^(.{4,})\1$',r'\1',raw)
        f=sidos(sd,old) if sd in FULL else [];nog=[re.sub('(특별시|광역시)$','',x) for x in f]
        c=cut(cut(raw,f+nog+[sd]),['교육청'])
        c=cut(c,[x for x in(sg,sg[:-1] if sg[-1:] in'시군구' else '') if len(x)>=2])
        c=re.sub('^(광역시립|특별시립|시립|구립|군립|도립|립)','',c)
        a=cut(cut(full,f+nog),['교육청']);a=re.sub('광역시립|시립|구립|군립','',a)
        b=a.replace('교육도서관','도서관');t={a,b}
        if i.startswith('L205') and b.endswith('도서관') and not b.endswith('공공도서관'):t.add(b[:-3]+'공공도서관')
        P.append(dict(sd=sd,sg=sg,id=i,full=full,core=c,n={x for x in(full,c) if len(x)>=4},t={x for x in t if len(x)>=4 and x not in COMMON}))
    for r in D:add(r['시도'],r['시군구'],r['이름'],r['연결id'])
    for r in S:
        g=(r['SIGNGU_NM'].split() or [''])[0];d=short(r['CTPRVN_NM'],g)
        if d=='세종':g='세종시'
        add(d,g,r['LBRRY_NM'],'')
    return P
def works(clause):
    W=[];n=0
    for r in csv.DictReader(open(G+'g2b_culture/works.csv',encoding='utf-8-sig')):
        n+=1
        if r['rgstDt'][:10]<='2026-12-19':W.append({k:r[k] for k in('cntrctDtlInfoUrl','dminsttList','cnstwkNm','cntrctInsttNm','lngtrmCtnuDivNm','totCntrctAmt','cntrctCnclsDate')})
    con=C.defaultdict(dict)
    for r in W:
        u=r['cntrctDtlInfoUrl'];no=re.search(r'ctrtNo=([^&]*)',u)[1];o=re.search(r'ctrtChgOrd=([^&]*)',u)[1]
        con[no].setdefault(int(o or 0),r)
    B=C.defaultdict(list)
    for no,v in con.items():
        r=v[max(v)];y=v[min(v)]['cntrctCnclsDate'][:4]
        q=re.sub(r'^\[','',r['dminsttList']).split('],[')[0].split('^');dm=q[2] if len(q)>2 else ''
        nm,ci=r['cnstwkNm'],r['cntrctInsttNm']
        if any(re.search('학교|대학|교대|캠퍼스|유치원|교육대',x) for x in(nm,ci,dm)) or re.search(r'[가-힣](?:초|중|고|여중|여고)\s*(?:도서관|체육관|급식|및|,|\s)',nm) or '작은도서관' in nm:continue
        if clause and '교육지원청' in ci and '도서관' not in dm:continue
        key=(ci,nm) if r['lngtrmCtnuDivNm'].startswith(('장기','계속비')) else (no,)
        B[key].append((no,nm,ci,dm,float(r['totCntrctAmt'] or 0),int(y or 0)))
    out=[]
    for v in B.values():
        v.sort();y=min(x[5] for x in v)
        if 2016<=y<=2026:out.append((v[0][1],v[0][2],v[0][3],max(x[4] for x in v)))
    print(' 줄',n,'자른 뒤',len(W),'계약',len(con),'사업',len(out));return out
U=set()
for r in csv.DictReader(open(G+'unified/by_sigungu.csv',encoding='utf-8-sig')):
    c,g=r['시군구코드'],r['시군구']
    if re.fullmatch(r'\d{4}0',c) and re.fullmatch('[가-힣]+[시군구]',g):U.add((short(r['시도'],g),g))
BIG='리모델링|증축|대수선|개보수|개축|재건축|리뉴얼|환경개선'
def link(P,X,third,old,tie=max):
    AL={x:{k} for k in FULL for x in sidos(k,old)};AL[JG]={'광주','전남'}
    sgn=C.defaultdict(set)
    for d,g in U|{(p['sd'],p['sg']) for p in P}:
        if g and g not in AL and g not in FULL:sgn[g].add(d)
    rx=re.compile('(?<![가-힣])('+'|'.join(sorted(map(re.escape,sgn),key=len,reverse=True))+')')
    bysg=C.defaultdict(list);bysd=C.defaultdict(list)
    for p in P:bysg[p['sd'],p['sg']].append(p);bysd[p['sd']].append(p)
    uniq=C.defaultdict(set)
    for p in P[len(D):]:
        for n in p['n']-COMMON:uniq[n].add((p['sd'],p['sg']))
    fs=lambda t:[AL[a] for a in AL if a in t]
    def region(nm,ci,dm):
        for t in(dm,ci,nm):
            f=fs(t);u=set().union(*f) if f else None
            for m in rx.finditer(t):
                h=sgn[m[1]]
                if len(h)==1:
                    if u is None or h<=u:return next(iter(h)),m[1]
                elif u is not None and len(h&u)==1:return next(iter(h&u)),m[1]
        f=fs(nm+'|'+ci+'|'+dm);u=set().union(*f) if f else None
        c={}
        for n,h in uniq.items():
            if n in sp(nm):
                h={x for x in h if u is None or x[0] in u}
                if len(h)==1:c[n]=next(iter(h))
        if c:return c[max(c,key=lambda n:(len(n),n))]
    st=C.Counter();L=[]
    for x in X:
        nm,ci,dm,amt=x;w=[re.sub(r'[\s()\[\]]','',t) for t in(nm,dm,ci)];T='|'.join(w)
        g=region(nm,ci,dm);f=fs(nm+'|'+ci+'|'+dm);sd=set().union(*f) if f else set()
        cand=bysg[g] if g else (bysd[next(iter(sd))] if len(sd)==1 else [])
        ns={n for p in cand for n in p['n'] if n in T and (n not in COMMON or (g and n in w[0]))}
        hit=None;out=False
        if ns:
            l=max(map(len,ns));n=tie(n for n in ns if len(n)==l);rows=[p for p in cand if n in p['n']]
            ids={p['id'] for p in rows if p['id']}
            if len({p['core'] for p in rows})==1 and len(ids)<=1 and len({p['sg'] for p in rows})==1:
                if ids:hit=next(p for p in rows if p['id'])
                else:out=True
        if third and not hit and not out:
            c3=cand if g else [p for s in sd for p in bysd[s]] if len(f)==1 else []
            c3=[p for p in c3 if p['id'] and p['id'].startswith('L205')==('교육' in T)]
            ns={n for p in c3 for n in p['t'] if n in T}
            if ns:
                l=max(map(len,ns));n=max(n for n in ns if len(n)==l);r3=[p for p in c3 if n in p['t']]
                if len({p['id'] for p in r3})==1:hit=r3[0]
        if third and hit and '분관' in nm and '분관' not in hit['full']:hit=None
        st['대장' if hit else '대장밖' if out else '못이음']+=1
        if hit:L.append((hit['id'],nm,amt))
    print(' 잇기',dict(st));return L
def go(lab,clause,third,old=False,tie=max):
    print('##',lab);P=build(old);X=works(clause);L=link(P,X,third,old,tie)
    big=[x for x in X if x[3]>=5e8 and re.search(BIG,x[0])]
    O={r['연결id'] for r in D if r['사용승인연도'].strip() and int(r['사용승인연도'])<=1996}
    lk=[x for x in L if x[0] in O and x[2]>=5e8 and re.search(BIG,x[1])];h={x[0] for x in lk}
    f=lambda s,p:sum(i.startswith(p) for i in s)
    print(' 15: 큰 고쳐짓기',len(big),'옛관',len(O),f(O,'L206'),f(O,'L205'),'안 이어짐 지',f(O-h,'L206'),'교',f(O-h,'L205'),'합',len(O-h),'| 이어진 관',len(h),'사업',len(lk))
    N={r['연결id'] for r in D if r['사용승인연도'].strip() and 2018<=int(r['사용승인연도'])<=2025 and r['건물 고른 방법'] in('건물 이름','주용도')}
    h2={x[0] for x in L if x[0] in N and x[2]>=5e8 and re.search(BIG+'|건립|신축|조성',x[1])}
    print(' 16: 새 관',len(N),f(N,'L206'),f(N,'L205'),'큰 공사',len(h2),f(h2,'L206'),f(h2,'L205'),'아무 계약',len({x[0] for x in L}&N))
    return lk
if __name__=='__main__':
    lk=go('다판',False,True);go('가판',True,False)
    go('다판, 옛 시도 이름(강원도 등)도 앎',False,True,True);go('가판, 옛 시도 이름도',True,False,True);go('다판, 같은 길이면 앞 글자',False,True,False,min)
    # 옛 이름 가운데 어느 것이 값을 바꾸나
    ALL=dict(OLD)
    for k in ALL:
        OLD.clear();OLD[k]=ALL[k];go('다판, 옛 이름은 '+ALL[k]+' 만',False,True,True)
