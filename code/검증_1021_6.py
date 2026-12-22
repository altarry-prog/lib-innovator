# 검증원 6 (2026-12-22 10:21) — C050-08·09, C041-16, C028-09·10, C023-25 를 주장 문장만 보고 다시 계산
import re, sys, collections
import pandas as pd
R='/home/claude/pub/gov-lib-data/data/'
C=collections.Counter
ix=pd.read_csv(R+'ordinance/index.csv',dtype=str,encoding='utf-8-sig').fillna('')
ix['광']=ix['광역'].replace({'전라남도':'전남광주통합특별시','광주광역시':'전남광주통합특별시'})
ix['키']=list(zip(ix['광'],ix['기초']))
ix['이름']=ix['자치법규명'].str.replace(r'\s','',regex=True)
옛={('인천광역시','중구'),('인천광역시','동구')}
BU=re.compile(r'^[ \t]*#*[ \t]*부[ \t]*칙',re.M)
cache={}
def raw(p):
    if p not in cache:
        t=open(R+'ordinance/text/'+p+'.md',encoding='utf-8').read()
        cache[p]=re.sub(r'\A\ufeff?---\n.*?\n---[ \t]*\n','',t,count=1,flags=re.S)
    return cache[p]
def body(p):
    t=raw(p); m=BU.search(t); return t[:m.start()] if m else t
JO=re.compile(r'^[ \t]*#*[ \t]*제\s*\d+\s*조(?:의\s*\d+)?\s*\(([^)\n]*)\)',re.M)
def jos(t):
    ms=list(JO.finditer(t))
    return [(m[1],t[m.end():(ms[i+1].start() if i+1<len(ms) else len(t))]) for i,m in enumerate(ms)]
EX='작은 장난감 사립 기증 위탁 이동 학교 점자 장애 사용료 수수료 대출 명예 재활용 사람책 일부개정조례'.split()
base=ix[~ix['기초'].str.startswith('_')&(ix['기초']!='')&ix['이름'].str.contains('도서관')&~ix['이름'].str.contains('|'.join(EX))&~ix['키'].isin(옛)]
TT=re.compile('명칭|위치|휴관|개관|대출|이용|열람|기능|업무|설치|직무|사무|관장')
jr=base[base['종류']=='조례']; gu=base[base['종류']=='규칙']
D=collections.defaultdict(list); G=collections.defaultdict(list)
for k,p in zip(jr['키'],jr['경로']): D[k]+=jos(body(p))
for k,p in zip(gu['키'],gu['경로']): G[k]+=jos(body(p))
P=sorted(k for k,v in D.items() if any(TT.search(t) for t,_ in v))
BR=re.compile(r'<[^<>]*>|〈[^〈〉]*〉|\[[^\[\]]*\]|〔[^〔〕]*〕')
def rng(e): return re.compile(r'[월화수목금토일](요일)?\s*(부터|'+e+r'~|∼|～|-|–|∽)\s*[월화수목금토일]요일(\s*까지)?')
R1,R1x=rng('에서|'),rng('')
R2=re.compile(r'(토(요일)?\s*[·ㆍ・,]?\s*(및\s*)?)?[토일]요일\s*(은|을|는)?\s*제외(한다|하고|한)?')
R3=re.compile(r'일요일[^\n]{0,20}?(겹치|겹친|겹칠|중복)')
TM=re.compile(r'\d{1,2}\s*시(?!간|행|설|립)|\d{1,2}\s*:\s*\d{2}')
WK=re.compile('[월화수목금]요일'); PER=re.compile(r'(매주|매월|매달|격주|째|번|정기\s*휴관)[^\n]{0,30}?[월화수목금토일]요일')
def hj(J):
    for t,b in J:
        b=BR.sub('',b)
        if '휴관' in t or '휴관' in b:
            for l in b.split('\n'):
                if l.strip(): yield t,l
            if '휴관' in t: yield t,t   # 제목 자체도 한 줄로
def yo(J,r1=R1):
    for t,l in hj(J):
        s=R3.sub('',R2.sub('',r1.sub('',l)))
        if WK.search(s) and (not TM.search(s) or '휴관' in s): return l
        if '휴관' in t and not TM.search(s) and PER.search(s): return l
def hl(J): return [l for t,l in hj(J) if '휴관' in l or '휴관' in t]
GJ=re.compile(r'규칙(으로|에서|에)\s*(따로|별도로)?\s*정')
def jang(l):
    if '임시' in l: return False
    if re.search(r'규정으로\s*(따로|별도로)?\s*정',l): return True
    s=re.sub('조정할|한정하','□□□',l)
    return bool(re.search(r'(시장|군수|구청장|관장|소장).{0,25}?(정하|정한|정할|지정|결정|고시)',s))
def any_h(J): return any('휴관' in t or '휴관' in BR.sub('',b) for t,b in J)
def gal(k):
    J=D[k];h=hl(J)
    if yo(J): return '가'
    if any('별표' in l for l in h): return '가′'
    if any(GJ.search(l) for l in h): return '나'
    if any(jang(l) for l in h): return '다'
    return '라1' if any_h(J) else '라2'
def c050(show):
    print('표본',len(P),'경기',sum(k[0]=='경기도' for k in P))
    g={k:gal(k) for k in P}; print('조례 갈래',C(g.values()))
    ny={k:yo(G.get(k,[])) for k in P}; nx={k:yo(G.get(k,[]),R1x) for k in P}
    rest=[k for k in P if g[k]!='가']
    print('C050-08 규칙에 요일',sum(bool(ny[k]) for k in rest),'/',len(rest),C(g[k] for k in rest if ny[k]))
    ga=[k for k in P if g[k]=='가']; print(' 가 가운데 규칙 요일',sum(bool(ny[k]) for k in ga),'규칙없음',sum(k not in G for k in ga),'규칙有',sum(k in G for k in ga))
    print(' 에서 뺌',sum(bool(nx[k]) for k in rest),[(k,g[k],nx[k][:120]) for k in P if bool(nx[k])!=bool(ny[k])],'부천',g[('경기도','부천시')],bool(ny[('경기도','부천시')]))
    def f(k):
        d,q=D[k],G.get(k,[]); a,b=hl(d),hl(q)
        if g[k]=='가': return 1
        if ny[k]: return 2
        if any('별표' in l for l in a): return 3
        if any('별표' in l for l in b): return 4
        if any(GJ.search(l) for l in a+b): return 5
        if any(jang(l) for l in a+b): return 6
        return 7 if any_h(d+q) else 8
    F={k:f(k) for k in P}
    print('C050-09',sorted(C(F.values()).items()),'경기',sorted(C(v for k,v in F.items() if k[0]=='경기도').items()),[k for k in P if F[k]==6],'부천',F[('경기도','부천시')])
    if show:
        for n in (3,4,5,6,7,8):
            for k in P:
                if F[k]==n: print(n,k,[l.strip()[:110] for l in hl(D[k]+G.get(k,[]))][:6])
    return F
def c041():
    ex='작은 장난감 기증 이동도서관 사립 위탁 제적 사람책 학교마을 청사도서관 상생 영어도서관 공용어'.split()
    for nm in ('자치법규명','이름'):
        a=ix[~ix['기초'].str.startswith('_')&(ix['기초']!='')&ix[nm].str.contains('도서관')&~ix[nm].str.contains('|'.join(ex))]
        b=a[~a['키'].isin(옛)]; print('C041-16',nm,len(a),len(b),b['키'].nunique())
    T=r'(?:(?:(오전|오후)\s*)?(\d{1,2})\s*:\s*(\d{2})|(오전|오후)\s*(\d{1,2})\s*시(?:\s*(\d{1,2})\s*분)?)'
    RG=re.compile(T+r'(?=.{0,12}?(?:~|∼|～|-|부터)\s*'+T+')')
    def mn(g):
        a,h,m,a2,h2,m2=g
        if h is None: a,h,m=a2,h2,m2 or 0
        h,m=int(h),int(m)
        if a=='오후' and h<12: h+=12
        return h*60+m
    def first(l):
        for m in RG.finditer(l):
            s,e=mn(m.groups()[:6]),mn(m.groups()[6:])
            if e>s: return s,e
    X=collections.defaultdict(lambda:{'R':set(),'Y':set(),'any':False,'kR':set(),'kind':set(),'bp':False,'bh':False})
    for k,p,kd in zip(b['키'],b['경로'],b['종류']):
        t=body(p); x=X[k]
        h=open(R+'ordinance/text/'+p+'.md',encoding='utf-8').read(); h=h[:len(h)-len(raw(p))]
        q=re.compile(r'(이용|운영|개관)\s*시간')
        if '별표' in t and q.search(t): x['bp']=True            # 머리(---) 뺀 본문
        if '별표' in h+t and q.search(h+t): x['bh']=True        # 파일 첫 줄부터(머리 포함)
        for l in t.split('\n'):
            r=first(l)
            if not r: continue
            x['any']=True
            s=re.sub(r'^[\s\-*#]*(?:[①-⑳]|\d+\.|[가-하]\.|\(?\d+\))?\s*','',l)
            if l.lstrip().startswith('|') or re.match('토요일|일요일|주말|공휴일',s): continue
            A,B='자료실' in l,'열람실' in l
            if A==B: continue
            x['R' if A else 'Y'].add(r); x['kind'].add(kd)
    def cl(x):
        if x['R'] and x['Y']: return '같은' if x['R']&x['Y'] else '따로'
        if x['R']: return '자료실만'
        if x['Y']: return '열람실만'
        return '시각있음' if x['any'] else '없음'
    c={k:cl(x) for k,x in X.items()}; print(C(c.values()))
    print(' 없음 중 별표: 머리 뺌',sum(X[k]['bp'] for k in c if c[k]=='없음'),'머리 포함',sum(X[k]['bh'] for k in c if c[k]=='없음'))
    s=[k for k in c if c[k]=='따로']; print(' 종류',C(tuple(sorted(X[k]['kind'])) for k in s))
    print(' 끝<=18:00',sum(max(e for _,e in X[k]['R'])<=1080 for k in s),[(k,max(e for _,e in X[k]['R'])/60) for k in s if max(e for _,e in X[k]['R'])>1080])
def c028():
    A=pd.read_csv(R+'assembly/culture_bills.csv',dtype=str,encoding='utf-8-sig').fillna('')
    S=pd.read_csv(R+'assembly/summaries.csv',dtype=str,encoding='utf-8-sig').fillna('')
    print('줄',len(A),'BILL_NO 겹침',A.BILL_NO.duplicated().sum(),S.BILL_NO.duplicated().sum())
    A=A[A.PROPOSE_DT<='2026-12-20'].copy(); A['S']=A.BILL_NO.map(dict(zip(S.BILL_NO,S.SUMMARY))).fillna('')
    has=A.S.str.strip()!=''; L=A.BILL_NAME.str.contains(r'^(?:도서관법|작은도서관 진흥법|독서문화진흥법) ')
    print('C028-10',len(A),sorted(set(A.AGE)),'요약',has.sum(),'세법',L.sum(),'세법 요약',(L&has).sum())
    n=A.BILL_NAME.str.contains('도서관'); ga=A[~L&n]; na=A[~L&~n&A.S.str.contains('도서관')]
    law=lambda s:C(s.str.replace(r' (일부|전부)개정.*','',regex=True))
    print(' 가',len(ga),law(ga.BILL_NAME)); print(' 나',len(na),law(na.BILL_NAME)); print(na[na.PROC_RESULT==''][['BILL_NO','AGE']].values.tolist())
    print(' 판정',C(A['판정']),C(A[A['판정']=='문체위'].COMMITTEE)); o=A[A['판정']=='이름']; e=A[A.COMMITTEE=='교육위원회']
    print(' 교육위',len(e),C(e['판정']),'학교도서관',e.BILL_NAME.str.contains('학교도서관진흥법').sum(),'대학도서관',e.BILL_NAME.str.contains('대학도서관진흥법').sum(),'이름쪽 문체위',o.COMMITTEE.str.contains('문화체육').sum())
    print(' 학교도서관 안의 위원회',C(ga[ga.BILL_NAME.str.contains('학교도서관')].COMMITTEE))
    N=r'(?:지방자치단체(?:의 장)?|시ㆍ도지사|시ㆍ도|시장ㆍ군수ㆍ구청장|대도시 시장|교육감|(?<!국립중앙)(?<!국립장애인)도서관)'
    E=r' [^.]{0,200}?도록 ?(?:하|함|명시|통일|규정)'
    n1=re.compile(N+'(?:이|가|은|는|으로 하여금|로 하여금)'+E); n2=re.compile(N+'(?:별로|에서|에게)'+E); st=re.compile(r'(?:^|\. )이에,? |주요\s?내용 가\. ')
    a=[];w=[];z=[]
    for no,s in zip(A[L&has].BILL_NO,A[L&has].S):
        s=re.sub(r'\s+',' ',s); m=st.search(s)
        if not m: z.append(no)
        else: s=s[m.start():]
        if n1.search(s): a.append(no)
        elif n2.search(s): w.append(no)
    print('C028-09 안걸림',sorted(z),'좁은',len(a),sorted(a),'더함',sorted(w))
    J='2102222·2103020·2103707·2105253·2109931·2113417·2114438·2117328·2117629·2119335·2120117·2201659·2205784·2217373'.split('·')
    print(' 좁은판 명단 같음',sorted(a)==J)
def c023():
    s=ix[(ix['종류']=='조례')&ix['이름'].str.contains('도서관|독서')&ix['키'].isin(P)]
    q=re.compile('독서동아리(?!실|방)'); a=set();b=set()
    for k,p in zip(s['키'],s['경로']):
        t=raw(p); m=re.search(r'^## 부칙',t,re.M); t=t[:m.start()] if m else t
        if q.search(re.sub(r'\s','',t)): a.add(k)
        if q.search(t): b.add(k)
    kg=lambda v:sum(k[0]=='경기도' for k in v)
    print('C023-25 공백지움',len(a),kg(a),'원문',len(b),kg(b),'차이',sorted(k[1] for k in a-b),b-a,'부천',('경기도','부천시') in a,'영광',[k for k in a if k[1]=='영광군'])
    y=s[s['기초']=='영광군'];print(y[['광역','자치법규명']].values.tolist())
    b1=''.join(raw(p) for p in s[s['기초']=='부천시']['경로']);print(' 부천 독서모임',b1.count('독서모임'))
def c023_206():   # 앞 판(206곳: 광역 이름 안 합침, 인천 옛 두 구 넣음) 84·74 확인
    b=ix[~ix['기초'].str.startswith('_')&ix['이름'].str.contains('도서관')&~ix['이름'].str.contains('|'.join(EX))&(ix['종류']=='조례')]
    old=lambda d:list(zip(d['광역'],d['기초']))
    U={k for k,p in zip(old(b),b['경로']) if any(TT.search(t) for t,_ in jos(body(p)))}
    s=ix[(ix['종류']=='조례')&ix['이름'].str.contains('도서관|독서')]; q=re.compile('독서동아리(?!실|방)'); a=set(); c=set()
    for k,p in zip(old(s),s['경로']):
        if k in U:
            if q.search(re.sub(r'\s','',body(p))): a.add(k)
            if q.search(body(p)): c.add(k)
    print(' 206곳 판',len(U),len(a),len(c))
if __name__=='__main__':
    c050('-v' in sys.argv)
    keep=R3; R3=re.compile(r'(토요일\s*(및|과|와|·|ㆍ|,)?\s*)?'+keep.pattern)
    print('--- ③을 넓게: 일요일 앞의 "토요일 및"까지 지우는 읽기'); c050(False); R3=keep; print('---')
    c041(); c028(); c023(); c023_206()
