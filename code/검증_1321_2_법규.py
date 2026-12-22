# 검증_1321_2.py 가 불러 쓰는 뒷부분: 법규 해석(P062 정의_1121 글만 보고 짬) + 네 벌 세기
SIDE4=re.compile('어린이|아동|유아|영유아|모자|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|장애|노약자|점자|초등')
T=r'(?:(\d{1,2})\s*:\s*(\d{2})|(오전|오후)?\s*(\d{1,2})\s*시(?!간)(?:\s*(\d{1,2})\s*분)?)'
R4=re.compile(T+r'\s*(?:(?:[~∼～〜–―\-]|부터|에서)\s*)+'+T)
ROOM=re.compile(r'(?:(?:초등이하|자료|도서|일반|자유|종합|어린이|유아|아동|청소년|디지털|전자|기타)\s+)*[가-힣]*?실(?!시|제|비|내|정|적|업|천|습|질|험|무|효)(\s*(?:이외|제외|외))?')
D1=r'(?:[월화수목금토일](?:요일)?)'
DAY4=re.compile(r'평일|주중|매일|주말|법정공휴일|공휴일|휴관일|휴일|(?<![0-9가-힣])'+D1+r'(?:\s*(?:부터|[~∼～\-/ㆍ·‧․,.])\s*'+D1+r')*(?=까지|은|는|에|의|$|[^가-힣])')
MON=re.compile(r'\d{1,2}\s*월(?:\s*\d{1,2}\s*일)?(?:\s*(?:부터|[~∼～\-,ㆍ·/])\s*(?:다음\s*해|다음해|익년)?\s*\d{1,2}\s*월(?:\s*\d{1,2}\s*일)?)*')
SEA=re.compile(r'하절기|동절기|방학|시험\s*기간|'+MON.pattern)
LIB=re.compile(r'작은도서관|[가-힣]*도서관|[가-힣]*분관')
W='월화수목금토일'
def tm(g):
    if g[0]: return int(g[0])*60+int(g[1])
    h=int(g[3]); 
    if g[2]=='오후' and h<12: h+=12
    return h*60+int(g[4] or 0)
def rc(n):
    if re.search('(이외|제외|외)$',n.strip()): return 'O'
    n=nosp(n)
    if SIDE4.search(n): return 'S'
    if re.search('자료실|자료열람실|도서열람실|대출실',n): return 'R'
    if re.search('열람실|학습실|독서실|공부방|스터디',n): return 'Y'
    return 'O'
def dayok(ws):
    for w in ws:
        if w in('평일','주중','매일'): return True
        if w in('주말','법정공휴일','공휴일','휴관일','휴일'): continue
        s=w.replace('요일','').replace('부터','~')
        ds=[(m[0],m.start()) for m in re.finditer('['+W+']',s)]; got=set()
        for k,(c,p) in enumerate(ds):
            got.add(W.index(c))
            if k and re.search('[~∼～-]',s[ds[k-1][1]:p]):
                x=W.index(ds[k-1][0])
                while x!=W.index(c): got.add(x); x=(x+1)%7
        if got&{1,2,3}: return True
    return False
def seaok(ws):
    ok=False
    for w in ws:
        if w=='하절기': ok=True
        elif re.match(r'\d',w):
            ms=[(int(m[1]),m.start()) for m in re.finditer(r'(\d{1,2})\s*월',w)]; got=set()
            for k,(c,p) in enumerate(ms):
                got.add(c)
                if k and re.search('부터|[~∼～-]',w[ms[k-1][1]:p]) and c<=12:
                    x=ms[k-1][0]
                    while x!=c and x<=12: got.add(x); x=x%12+1
            if 7 in got: ok=True
    return ok
def look(t,title=False):
    rm=[m[0] for m in ROOM.finditer(t)]; d=[m[0] for m in DAY4.finditer(t)]
    if title: d=[x for x in d if x!='휴관일']
    return rm,d,[m[0] for m in SEA.finditer(t)]
def parse(txt):
    if txt.startswith('---'): txt=txt.split('\n---',1)[1]
    m=re.search(r'^#+\s*부\s*칙',txt,re.M)
    if m: txt=txt[:m.start()]
    txt=re.sub(r'<[^<>]*>|〈[^〈〉]*〉','',txt)
    txt=re.sub(r'자\s+료\s*실|자\s*료\s+실','자료실',txt); txt=re.sub(r'열\s+람\s*실|열\s*람\s+실','열람실',txt)
    txt=re.sub(r'평\s+일(?!요일)','평일',txt)  # 첫 셈(60곳 289관) 뒤 고침: '평     일' 빈칸
    out=[]; ctx={}; first=False
    for ln in txt.split('\n'):
        if re.match(r'#{1,6}\s',ln): ctx={}; first=False; continue
        s=ln.strip()
        if not s: continue
        s=re.sub(r'^제\d+조(의\d+)?\s*\([^)]*\)\s*','',s); s=re.sub(r'\*\*','',s)
        if re.match('[①-⑳]',s): L=1;s=s[1:]
        elif re.match(r'\d{1,2}(의\d+)?\.(?!\d)',s): L=2; s=re.sub(r'^\d{1,2}(의\d+)?\.','',s)
        elif re.match(r'[가-하]\.',s): L=3; s=s[2:]
        elif re.match(r'(\d{1,2}|[가-하])\)',s): L=4; s=s.split(')',1)[1]
        else: L=5
        if L<5: first=True
        elif not first: L=0
        old=ctx.get(L) if L in(0,5) else None
        for k in [k for k in ctx if k>=L]: del ctx[k]
        up=[None,None,None]
        for k in sorted(ctx):
            for a in range(3):
                if ctx[k][a]: up[a]=ctx[k][a]
        if old: up=[old[a] or up[a] for a in range(3)]
        ms=[]
        for m in R4.finditer(s):
            a,b=tm(m.groups()[:5]),tm(m.groups()[5:])
            ms.append((m,a,b))
        cut=re.split(r'다만|단\s*,',s)[0]
        if not ms:
            r,d,e=look(cut,True); cur=[r or None,d or None,e or None]
            ctx[L]=[cur[a] or (old[a] if old else None) for a in range(3)]; continue
        prev=0; cr,cd,ce=up; n=0; firstroom=None
        for m,a,b in ms:
            gap=s[prev:m.start()]; r,d,e=look(gap); lib=[x[0] for x in LIB.finditer(gap)]
            drop = n>0 and not(r or d or e or lib)
            if r: cr=r; cd,ce=up[1],up[2]
            elif lib: cr=None if '작은도서관' in lib else up[0]
            if r and firstroom is None: firstroom=r[:1]
            if d: cd=d
            if e: ce=e
            prev=m.end(); xd,xe=cd,ce
            q=re.compile(r'\s*(?:까지)?\s*\(([^()]*)\)').match(s,m.end())
            if q:
                _,pd,pe=look(q[1]); rest=SEA.sub('',DAY4.sub('',q[1]))
                if (pd or pe) and not re.search('[가-힣0-9]',rest):
                    xd=pd or xd; xe=pe or xe; prev=q.end()
            n+=1
            if drop: continue
            if not(300<=a<=780 and 720<=b<=1440 and b>a) : continue
            if xd and not dayok(xd): continue
            if xe and not seaok(xe): continue
            for z in {rc(x) for x in(cr or [])}: out.append((z,a,1440 if b==1439 else b))
        if ms[0][0].start()>=len(cut): firstroom=look(cut)[0] or None
        ctx[L]=[firstroom or (old[0] if old else None),old[1] if old else None,old[2] if old else None]
    return out
R=collections.defaultdict(set);Y=collections.defaultdict(set); src=collections.defaultdict(list)
for r in SEL:
    p=P('gov-lib-data/data/ordinance/text',r['경로']+'.md')
    for z,a,b in parse(open(p,encoding='utf-8').read()):
        if z=='R': R[gk(r)].add((a,b))
        if z=='Y': Y[gk(r)].add((a,b))
        if z in 'RY': src[gk(r)].append((r['경로'],z,f(a),f(b)))
bo=set(R)&set(Y); df={g for g in bo if not R[g]&Y[g]}
dc={g for g in df if not {b for _,b in R[g]}&{b for _,b in Y[g]}}
print('법규 두 방',len(bo),'서로 다름',len(df),'닫는 시각도 다름',len(dc))
Re={g:{b for _,b in R[g]} for g in dc}; Ye={g:{b for _,b in Y[g]} for g in dc}
L4={}
for i,r in P18.items():
    sd=r['CTPRVN_NM']; g=(U if sd in('전라남도','광주광역시') else sd,r['SIGNGU_NM'])
    if g in dc and '교육' not in r['OPER_INSTITUTION_NM'] and V1[i]: L4[i]=g
print('④ 이음',len(set(L4.values())),'곳',len(L4),'관 | 열람실쪽',sum(V1[i] in Ye[g] for i,g in L4.items()),'자료실쪽',sum(V1[i] in Re[g] for i,g in L4.items()))
# ---------- 세기
A=[i for i in P18 if V1[i]]; ks=lambda x: len({key(P18[i]) for i in x}); pct=lambda a,b:'%d/%d=%.1f%%'%(a,b,100*a/b)
def same(i):
    v={V1[i]}|({V2[i]} if i in V2 else set())|({V3[i]} if i in V3 else set())
    return len(v)==1 and (i not in L4 or V1[i] in Re[L4[i]]|Ye[L4[i]])
Q=collections.defaultdict(list)
for i in A:
    t=(i in V2,i in V3,i in L4)
    if sum(t)>=2: Q[t].append(i)
print('== C049-15'); al=[i for q in Q.values() for i in q]
print('셋 이상',pct(sum(map(same,al)),len(al)),'시군',ks(al))
for t,q in Q.items(): print(' ②③④',t,pct(sum(map(same,q)),len(q)))
N=Q[(True,True,True)]
print(' 넷',len(N),'시군',ks(N),'같음 중 ④열',sum(same(i) and V1[i] in Ye[L4[i]] for i in N),'④자',sum(same(i) and V1[i] in Re[L4[i]] for i in N))
print('== C049-16'); X=[i for i in A if i in V2 and i in V3]; print(len(X),'시군',ks(X))
c=collections.defaultdict(list)
for i in X:
    a,b,d=V1[i],V2[i],V3[i]; c['셋 같음' if a==b==d else '①=②' if a==b else '①=③' if a==d else '②=③' if b==d else '다 다름'].append(i)
for k,q in c.items(): print(' ',k,pct(len(q),len(X)),'시군',ks(q))
print('  ①=③만: ①-② 분',sorted(collections.Counter(V1[i]-V2[i] for i in c['①=③']).items()))
print('== C049-17'); Z=[i for i in X if i in V2y]
print(len(Z),'시군',ks(Z),'③=②열',pct(sum(V3[i]==V2y[i] for i in Z),len(Z)),'③=②자',pct(sum(V3[i]==V2[i] for i in Z),len(Z)))
D=[i for i in Z if V2[i]!=V2y[i]]
for nm,V in(('①',V1),('③',V3)): print(' 두 방 다른',len(D),'시군',ks(D),nm,'열',sum(V[i]==V2y[i] for i in D),'자',sum(V[i]==V2[i] for i in D),'아님',sum(V[i] not in(V2y[i],V2[i]) for i in D))
print(' 41관: ②=④자',pct(sum(V2[i] in Re[L4[i]] for i in N),len(N)),'②>max④자',sum(V2[i]>max(Re[L4[i]]) for i in N),'③=④열',pct(sum(V3[i] in Ye[L4[i]] for i in N),len(N)))
if DUMP:
    for g in sorted(bo): print(g,g in dc,sorted((f(a),f(b)) for a,b in R[g]),sorted((f(a),f(b)) for a,b in Y[g]))
print('== 곁값'); r59=[i for i in P18 if P18[i]['WEEKDAY_OPER_COLSE_HHMM']=='23:59']
print('④ 이은 관 중 표준 23:59',sum(i in L4 for i in r59),'| 넷 이상 표본',sum(i in al for i in r59),'| 104관',sum(i in X for i in r59))
for nm,q in(('넷 41',N),('①=③만 39',c['①=③']),('두 방 다른 52',D),('셋 이상 215',al),('86',Z)):
    k=collections.Counter(key(P18[i]) for i in q).most_common(3); print(nm,'많은 세 시군 몫',[x for _,x in k],pct(sum(x for _,x in k),len(q)))
print('41관 중 많은 한 시군 빼면 모두 같음',[pct(sum(same(i) for i in q),len(q)) for q in [[i for i in N if key(P18[i])!=collections.Counter(key(P18[j]) for j in N).most_common(1)[0][0]]]])
print('두 방이 같은 34관: ③=②열',sum(V3[i]==V2y[i] for i in Z if i not in D))
print('23:59 표준 중 법규 열람실 끝 24:00 인 곳',sum(i in L4 and 1440 in Ye[L4[i]] for i in r59))
print('41관 시군마다 (관, 같음) 이름 없이',sorted([(sum(key(P18[i])==k for i in N),sum(key(P18[i])==k and same(i) for i in N)) for k in {key(P18[i]) for i in N}],reverse=True))
