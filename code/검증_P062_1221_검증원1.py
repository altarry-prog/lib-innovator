"""검증원1 — C062-04·05·06 처음부터 다시 계산. 정의_1121.md·정의_1221.md·P041_정의_D판.md 1절만 보고 새로 짠 해석기.
쓰는 법: python3 검증_P062_1221_검증원1.py <저장소 폴더> [보기]"""
import sys,csv,gzip,re,collections,math,statistics
R=sys.argv[1]; SHOW=len(sys.argv)>2; O=R+'/gov-lib-data/data/ordinance/'
BAD=re.compile('작은|장난감|기증|이동도서관|사립|위탁|제적|사람책|학교마을|청사도서관|상생|영어도서관|공용어')
sido=lambda s:'전남광주통합특별시' if s in('전라남도','광주광역시') else s
law=[x for x in csv.DictReader(open(O+'index.csv',encoding='utf-8-sig')) if '도서관' in x['자치법규명'] and not x['기초'].startswith('_') and not BAD.search(x['자치법규명']) and x['종류'] in('조례','규칙') and not(x['광역']=='인천광역시' and x['기초'] in('중구','동구'))]
key=lambda x:(sido(x['광역']),x['기초'])
def body(x):
    t=open(O+'text/'+x['경로']+'.md',encoding='utf-8').read()
    if t.startswith('---'): t=t.split('\n---',1)[1]
    t=re.split(r'\n#+[^\n]*부\s*칙',t)[0]
    return re.sub(r'<[^<>\n]*>|〈[^〈〉\n]*〉','',t)
TM=r'(?:(?<!\d)\d{1,2}\s*[:：]\s*\d{2}(?!\d)|(?:오전|오후)?\s*(?<!\d)\d{1,2}\s*시(?!\s*간)(?:\s*\d{1,2}\s*분)?)'
TM='(?:오전|오후)?\\s*'+TM
RG=re.compile(f'({TM})\\s*(?:\\([^()]*\\))?\\s*(?:[~∼～〜–\\-―]|부터|에서)+\\s*({TM})')
def mins(s):
    m=re.search(r'(\d+)\s*(?:[:：]\s*(\d+)|시(?:\s*(\d+)\s*분)?)',s); h=int(m[1]); q=int(m[2] or m[3] or 0)
    if '오후' in s and h<12: h+=12
    return h*60+q
SIDE=re.compile('어린이|아동|유아|영유아|모자|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|장애|노약자|점자|초등')
def cls(r):
    r=re.sub(r'\s','',r)
    if SIDE.search(r): return 'S'
    if re.search('자료실|자료열람실|도서열람실|대출실',r): return 'R'
    if re.search('열람실|학습실|독서실|공부방|스터디',r): return 'Y'
    return 'O'
PRE='초등이하|자료|도서|일반|자유|종합|어린이|유아|아동|청소년|디지털|전자|기타'
RM=re.compile(rf'((?:(?:{PRE})\s+)*(?:[가-힣]*자\s+료\s*실|[가-힣]*열\s+람\s*실|[가-힣]*실|[가-힣]*공부방|[가-힣]*스터디룸?|북?카페))(?=[^가-힣]|은|는|의|을|과|와|이|및|등|도|에|으|외|제|로|$)')
def rooms(s):
    out=[]
    for m in RM.finditer(s):
        w=re.sub(r'\s','',m[1])
        if w in('실','휴실','사실') : continue
        out.append('O' if re.match(r'\s*(외|이외|제외)',s[m.end():]) else cls(m[1]))
    return frozenset(out) or None
W='월화수목금토일'
def days(s,head=False):
    d=set()
    s2=re.sub(r'\d+\s*월|매월|요일별','',s)
    if '평일' in re.sub(r'\s','',s2) : d|=set('화수목')
    if '주말' in s2: d|=set('토일')
    if '공휴일' in s2: d.add('공')
    if not head and '휴관일' in s2: d.add('공')
    for m in re.finditer(r'(?<![가-힣])([월화수목금토일])(?:요일)?\s*(?:[~∼～〜–\-―]|부터|에서|내지)\s*(?:매주\s*)?([월화수목금토일])(?:요일)?(?![가-힣]*\d)',s2):
        a,b=W.index(m[1]),W.index(m[2]); d|=set(W[a:b+1]) if a<=b else set(W[a:]+W[:b+1])
    for m in re.finditer(r'([월화수목금토일](?:\s*[ㆍ·,․・‧/]\s*[월화수목금토일])*)\s*요일',s2): d|=set(re.findall('[월화수목금토일]',m[1]))
    for m in re.finditer(r'(?<![가-힣])([월화수목금토일](?:\s*[ㆍ·,․・‧/]\s*[월화수목금토일])+)(?![가-힣])',s2): d|=set(re.findall('[월화수목금토일]',m[1]))
    return frozenset(d) or None
def seas(s):
    f=set()
    if re.search(r'하\s*절\s*기|하계|여름',s): f.add(7)
    if re.search(r'동\s*절\s*기|동계|겨울',s): f.add(1)
    if re.search('방학|시험기간',s): f.add(99)
    t=s
    for m in re.finditer(r'(\d+)\s*월?(?:\s*\d+일)?\s*(?:[~∼～〜–\-―]|부터|에서)\s*(?:다음\s*해|다음해|익년|이듬해)?\s*(\d+)\s*월',s):
        a,b=int(m[1]),int(m[2]); 
        if 1<=a<=12 and 1<=b<=12: f|=set(range(a,b+1)) if a<=b else set(range(a,13))|set(range(1,b+1))
    for m in re.finditer(r'(\d+)\s*월',s):
        if 1<=int(m[1])<=12: f.add(int(m[1]))
    return frozenset(f) or None
LB=re.compile('도서관|분관')
def head(l):
    if re.match(r'\s*[①-⑳]',l): return 1
    if re.match(r'\s*\d+\s*\.(?!\s*\d+\s*\.)',l): return 2
    if re.match(r'\s*[가-하]\s*\.',l): return 3
    if re.match(r'\s*(\d+|[가-하])\s*\)',l): return 4
    return 5
def parse(t):
    out=[]  # (방갈래, 요일, 철, 시작, 끝, 줄)
    for art in re.split(r'\n(?=#+ )',t):
        ctx={}; seen=False
        for l in art.split('\n'):
            if not l.strip() or re.match(r'#+ ',l): continue
            if re.fullmatch(r'[\s|\-+:─━]*',l): continue
            h=head(l)
            if h<5: seen=True
            elif not seen: h=0
            prev=ctx.get(h)
            for k in[k for k in ctx if k>=h]: del ctx[k]
            inh=[None]*3
            for k in sorted(ctx):
                for i in range(3):
                    if ctx[k][i]: inh[i]=ctx[k][i]
            if h in(0,5) and prev:
                for i in range(3):
                    if prev[i]: inh[i]=prev[i]
            rg=[m for m in RG.finditer(l) if 300<=mins(m[1])<=780 and 720<=mins(m[2])<=1440 and mins(m[2])>mins(m[1])]
            cut=re.search(r'다만|단\s*,',l); pre=l[:cut.start()] if cut else l
            if not rg:
                own=[rooms(pre),days(pre,True),seas(pre)]
                ctx[h]=[own[i] or (prev[i] if h in(0,5) and prev else None) for i in range(3)]; continue
            cr,cd,cs=inh; pos=0; first=None
            for n,m in enumerate(rg):
                s=l[pos:m.start()]; r,d,e=rooms(s),days(s),seas(s); lib=LB.search(s)
                pos=m.end()
                if n and not(r or d or e or lib): continue
                if r:
                    cr=r; cd,cs=inh[1],inh[2]
                    if first is None: first=r
                elif '작은도서관' in s: cr=None
                elif lib: cr=inh[0]
                cd=d or cd; cs=e or cs; ud,us=cd,cs
                q=re.match(r'\s*(?:까지)?\s*\(([^()]*)\)',l[pos:])
                if q and not re.search(TM,q[1]) and not rooms(q[1]) and not re.search(r'다만|단\s*,',q[1]):
                    a,b=days(q[1]),seas(q[1])
                    if a or b: ud,us=a or ud,b or us; pos+=q.end()
                for c in(cr or ()): out.append((c,ud,us,mins(m[1]),mins(m[2]),l.strip()))
            if cut and rg[0].start()>cut.start(): first=rooms(pre)
            ctx[h]=[first or (prev[0] if h in(0,5) and prev else None),None,None]
    return out
wk=lambda d:not d or bool(d&set('화수목'))
su=lambda s:not s or 7 in s
RR=collections.defaultdict(set);YY=collections.defaultdict(set);dt=collections.defaultdict(list);BD=collections.defaultdict(list);nl=0;src={}
for x in law:
    t=body(x);k=key(x);BD[k].append(t)
    g=[o for o in parse(t) if o[0] in'RY' and wk(o[1]) and su(o[2])]
    if g: nl+=1; dt[k].append(x['시행일자'])
    for o in g: (RR if o[0]=='R' else YY)[k].add((o[3],o[4])); src.setdefault(k,[]).append((o[0],'%d:%02d-%d:%02d'%(*divmod(o[3],60),*divmod(o[4],60)),o[5][:110]))
both=[k for k in BD if RR[k] and YY[k]]; dif=[k for k in both if not RR[k]&YY[k]]
en=lambda s:{e for _,e in s}
print('법규',len(law),'곳',len(BD),'뽑은 법규',nl,'다름',len(dif),'닫는 시각도',sum(not en(RR[k])&en(YY[k]) for k in dif),'같음',len(both)-len(dif),'R만',sum(bool(RR[k]) and not YY[k] for k in BD),'Y만',sum(bool(YY[k]) and not RR[k] for k in BD))
if SHOW:
    for k in sorted(BD):
        if k in src: print(k,'다름' if k in dif else '그외'); [print('   ',*s) for s in dict.fromkeys(src[k])]
        elif any(re.search(r'자\s*료\s*실|열\s*람\s*실|학습실',t) and RG.search(t) for t in BD[k]): print(k,'못뽑음')
# 표준 + 규칙 D
S=[r for r in csv.DictReader(gzip.open(R+'/culture-standard/data/lbrry/latest.csv.gz','rt',encoding='utf-8-sig')) if r['LBRRY_SE']=='공공도서관']; n0=len(S)
def sk(r):
    c=r['CTPRVN_NM'].strip(); g=r['SIGNGU_NM'].replace('\u3000',' ').strip(); g=re.sub('^서울특별시 ','',g)
    g={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(g,g)
    if c=='전남광주통합특별시': c='광주광역시' if g in('동구','서구','남구','북구','광산구') else '전라남도'
    if c=='인천광역시': g={'서해구':'서구','검단구':'서구','제물포구':'중','영종구':'중','중구':'중','동구':'중'}.get(g,g)
    p=g.split()
    return c,(p[0] if len(p)>1 and p[0].endswith('시') else g)
nmz=lambda r:re.sub(r'\s','',r['LBRRY_NM'])
def dd(S,f):
    b={}
    for i,r in enumerate(S):
        k=f(r) or ('_',i)
        if k not in b or r['REFERENCE_DATE']>S[b[k]]['REFERENCE_DATE']: b[k]=i
    return [S[i] for i in sorted(b.values())]
EP=re.compile('^(전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)')
S=dd(S,lambda r:(sk(r),nmz(r))); n1=len(S)
S=dd(S,lambda r:(sk(r),EP.sub('',nmz(r))) if EP.match(nmz(r)) else None); n2=len(S)
def k3(r):
    a=nmz(r); m=re.match('^.*?교육청(?!소속)',a)
    if m and a[m.end():] not in('','도서관'): a=a[m.end():]
    ad=tuple(r['RDNMADR'].split('(')[0].split()[-2:])
    return (sk(r),a,ad) if ad else None
S=dd(S,k3); print('규칙 D',n0,n1,n2,len(S))
C=collections.defaultdict(list); unk=0
for r in S:
    k=(sido(r['CTPRVN_NM']),r['SIGNGU_NM'])
    if k in dif and '교육' not in r['OPER_INSTITUTION_NM']:
        v=r['WEEKDAY_OPER_COLSE_HHMM'].strip()
        if v in('','00:00'): unk+=1
        else: C[k].append(int(v[:2])*60+int(v[3:]))
K=sorted(C); n=len(K); N=sum(map(len,C.values())); ER={k:en(RR[k]) for k in K}; EY={k:en(YY[k]) for k in K}
none=[(k,v) for k in K for v in C[k] if v not in ER[k]|EY[k]]
print('C062-04 곳',n,'관',N,'모름',unk,'열람',sum(v in EY[k] for k in K for v in C[k]),'자료',sum(v in ER[k] for k in K for v in C[k]),'둘다',sum(v in ER[k]&EY[k] for k in K for v in C[k]),'없음',len(none))
for nm_,E in(('열람실',EY),('자료실',ER)):
    m=[[sum(v in E[b] for v in C[a]) for b in K] for a in K]; T=sum(map(sum,m)); ra=[sum(x)/n for x in m]; cb=[sum(m[a][b] for a in range(n))/n for b in range(n)]; g=T/n/n
    sd=math.sqrt(sum((m[a][b]-ra[a]-cb[b]+g)**2 for a in range(n) for b in range(n))/(n-1))/N; ob=sum(m[a][a] for a in range(n))/N; mu=T/n/N
    print(' ',nm_,T,n*N,f'평균 {mu:.4f} sd {sd:.4f} 실제 {ob:.4f} 차 {ob-mu:.4f} z {(ob-mu)/sd:.2f} 제자리뺌 {(T-ob*N)/(n-1)/N:.4f}')
def seat(k,v):
    r,y=ER[k],EY[k]
    return '더이름' if v<min(r) else '자료틈' if v<max(r) else '두방사이' if v<min(y) else '열람틈' if v<max(y) else '더늦음'
print('C062-05',collections.Counter(seat(*q) for q in none),'겹침 구간(R최대>=Y최소)',sum(max(ER[k])>=min(EY[k]) for k,_ in none),'10분 안',sum(min(abs(v-e) for e in ER[k]|EY[k])<=10 for k,v in none))
AT=re.compile(r'(?:오전|오후)?\s*(?<!\d)\d{1,2}\s*:\s*\d{2}(?!\d)|(?:오전|오후)?\s*(?<!\d)\d{1,2}\s*시(?!\s*간)(?:\s*\d{1,2}\s*분)?')
al={k:{mins(m[0]) for t in BD[k] for m in AT.finditer(t)} for k in K}
z=sum(v not in al[k] for k,v in none); print(' 본문에 없음',z,z/len(none))
c=collections.Counter(k for k,_ in none); mc=[q for _,q in c.most_common()]
print('C062-06 곳',len(c),'큰 순',mc,'다섯',sum(mc[:5]),'모두 없음인 곳',sum(c[k]==len(C[k]) for k in c),sum(c[k] for k in c if c[k]==len(C[k])))
D={k:max(dt[k]) for k in K}; md=sorted(D.values())[n//2]; sh={k:c[k]/len(C[k]) for k in K}; a=[sh[k] for k in K if D[k]<md]; b=[sh[k] for k in K if D[k]>=md]
s=statistics.stdev(sh.values())*math.sqrt(1/len(a)+1/len(b)); f=statistics.mean
print(' 가운데',md,len(a),len(b),f(a),f(b),f(a)-f(b),(f(a)-f(b))/s,'더이름 최다 곳',collections.Counter(k for k,v in none if seat(k,v)=='더이름').most_common(1)[0][1])
