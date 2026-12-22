# 검증원 2 독립 재계산: C049-12·13·14, C041-13 의 규칙 D 부분 (2026-12-22 11:21). 연구원 코드를 보지 않고 새로 짬.
import csv,gzip,re,io,sys
from collections import Counter,defaultdict
G='/home/claude/'; B=G+'lib-innovator/lab/board/'
def rd(p):
    f=gzip.open(p,'rt',encoding='utf-8-sig',newline='') if p.endswith('gz') else open(p,encoding='utf-8-sig',newline='')
    return list(csv.DictReader(f))
def sig(r):
    sd=r['CTPRVN_NM'].strip(); sg=r['SIGNGU_NM'].replace('\u3000',' ').strip()
    if sg.startswith('서울특별시 '): sg=sg[6:].strip()
    sg={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(sg,sg)
    if sd=='전남광주통합특별시': sd='광주광역시' if sg in('동구','서구','남구','북구','광산구') else '전라남도'
    if sd=='인천광역시':
        if sg in('서해구','검단구','서구'): sg='서구'
        elif sg in('제물포구','영종구','중구','동구'): sg='중동'
    m=re.match(r'^(\S+시)\s+\S+구$',sg)
    if m: sg=m.group(1)
    return sd,sg
def keep(rows,key):
    g={}
    for i,r in enumerate(rows):
        k=key(r)
        if k is None: k=('_',i)
        if k not in g or r['REFERENCE_DATE']>g[k]['REFERENCE_DATE']: g[k]=r
    s={id(r) for r in g.values()}
    return [r for r in rows if id(r) in s]
nm=lambda r:re.sub(r'\s','',r['LBRRY_NM'])
def k2(r):
    for p in('전라남도교육청','광주광역시교육청','전남광주통합특별시교육청'):
        if nm(r).startswith(p): return sig(r),nm(r)[len(p):]
def k3(r):
    n=nm(r); i=n.find('교육청')
    if i>=0:
        t=n[i+3:]
        if not t.startswith('소속') and t not in('','도서관'): n=t
    a=r['RDNMADR'].split('(')[0].split()
    if len(a)<2: return None
    return n,tuple(a[-2:])
def ruleD(rows,log=None):
    c=[len(rows)]
    for k in(lambda r:(sig(r),nm(r)),k2,k3):
        rows=keep(rows,k); c.append(len(rows))
    print('규칙D',c); return rows
STD=rd(G+'culture-standard/data/lbrry/latest.csv.gz')
def hm(s):
    m=re.fullmatch(r'(\d{1,2}):(\d{2})',s.strip())
    if not m: return None
    v=int(m[1])*60+int(m[2]); return v
def cl(r):
    v=hm(r['WEEKDAY_OPER_COLSE_HHMM']); return None if v in(None,0) else v
def op(r): return hm(r['WEEKDAY_OPER_OPEN_HHMM'])
def open20(r):
    o,c=op(r),cl(r); return o is not None and c is not None and o<=1200<c
c24=lambda v:1440 if v==1439 else v
if __name__=='__main__':
    print(len(STD)); pub=ruleD([r for r in STD if r['LBRRY_SE']=='공공도서관'])
    rows=ruleD([r for r in STD if r['LBRRY_SE'] in('공공도서관','어린이도서관')])
    gg=[r for r in rows if r['CTPRVN_NM'].strip()=='경기도']
    GG=rd(G+'gov-lib-data/data/gg/TBGGIBLLBR/list.csv')
    print('경기',len(gg),'20시',sum(map(open20,gg)),'경기자료',len(GG))
    n1=lambda s:re.sub(r'\s','',re.sub(r'\([^)]*\)','',s))
    def n2(s,sg):
        s=n1(s)
        for p in(sg,re.sub('[시군]$','',sg)):
            if p and s.startswith(p) and len(s)-len(p)>=2: s=s[len(p):];break
        s=re.sub('^(시립|군립)','',s)
        if s.endswith('도서관') and len(s)>3: s=s[:-3]
        return s
    A=[dict(r=r,sg=sig(r)[1].split()[0],n=r['LBRRY_NM']) for r in gg]
    Z=[dict(r=r,sg=r['시군구'].split()[0],n=r['LIBRRY_NM']) for r in GG]
    for x in A+Z: x['a']=n1(x['n']);x['b']=n2(x['n'],x['sg']);x['m']=None
    tests=[lambda a,z:a['a']==z['a'],lambda a,z:a['b']==z['b'],
      lambda a,z:min(len(a['b']),len(z['b']))>=2 and (a['b'] in z['b'] or z['b'] in a['b'])]
    for t in tests:
        a_=[a for a in A if not a['m']]; z_=[z for z in Z if not z['m']]
        ca=defaultdict(list); cz=defaultdict(list)
        for i,a in enumerate(a_):
            for j,z in enumerate(z_):
                if a['sg']==z['sg'] and t(a,z): ca[i].append(j); cz[j].append(i)
        for i,js in ca.items():
            if len(js)==1 and len(cz[js[0]])==1: a_[i]['m']=z_[js[0]]; z_[js[0]]['m']=a_[i]
        print('이은 누적',sum(1 for a in A if a['m']))
    RNG=re.compile(r'(\d{1,2})\s*(?::\s*(\d{2})|시)\s*[~\-∼～]\s*(\d{1,2})\s*(?::\s*(\d{2})|시)')
    DAY=re.compile(r'평일|주말|법정공휴일|공휴일|휴일|(?<![0-9가-힣])[월화수목금토일](?:요일)?(?:\s?[~\-/ㆍ·,]?\s?[월화수목금토일](?:요일)?)*(?![가-힣])')
    LNK=re.compile(r'\s*(?:[,/·ㆍ.(]|및)?\s*')
    SIDE='어린이|아동|유아|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|일반열람실'
    def parse(t,side=SIDE):
        t=re.sub(r'\s+',' ',t); days=[]
        def groups(s):
            g=[]
            for m in DAY.finditer(s):
                if g and LNK.fullmatch(s[g[-1][1]:m.start()]): g[-1]=(g[-1][0],m.end(),g[-1][2]+m.group())
                else: g.append((m.start(),m.end(),m.group()))
            return g
        out=[];pe=0
        for m in RNG.finditer(t):
            s=int(m[1])*60+int(m[2] or 0); e=int(m[3])*60+int(m[4] or 0)
            p=re.compile(r'\s*\(+([^()]*)\)?').match(t,m.end())
            inn=p[1] if p else None
            emp= p is not None and not re.search('[가-힣]',re.sub('연중|동절기|하절기|동일|월','',DAY.sub('',inn)))
            pg=groups(inn) if emp else []
            if pg: d=pg[-1][2]
            else:
                q=groups(t[:m.start()]); d=q[-1][2] if q else '평일'
            wk=bool(re.search('[평월화수목금]',d))
            room=inn if p and not emp else t[pe:m.start()]
            fr=[x for x in re.split('[,/·ㆍ]',room) if re.search('[가-힣]',DAY.sub('',x).replace('및',''))]
            main=not fr or any(not re.search(side,x) for x in fr)
            out.append((wk,main,s,e)); pe=p.end() if p else m.end()
        return out
    T=[a for a in A if open20(a['r'])]; L=[a for a in T if a['m']]
    print('이음',sum(1 for a in A if a['m']),'20시',len(T),'이어진',len(L))
    for a in L:
        x=a['m']['r']; a['rg']=parse(x['RECSROOM_OPEN_TM_INFO']); a['c']=c24(cl(a['r']))
        a['o']=any(w and m and s<=1200<e for w,m,s,e in a['rg'])
        a['ow']=any(w and m and s<=1200<e for w,m,s,e in parse(x['RECSROOM_OPEN_TM_INFO'],'일반열람실'))
        E=[c24(e) for w,m,s,e in a['rg'] if w and m]; a['e']=max(E) if E else None
        F=[c24(e) for w,m,s,e in parse(x['READROOM_OPEN_TM_INFO']) if w]; a['f']=max(F) if F else None
    n=len(L);k=sum(a['o'] for a in L)
    print('시각읽음',sum(bool(a['rg']) for a in L),'① ',k,k/n,k/len(T),'넓은',sum(a['ow'] for a in L)); 
    bc=[a for a in A if a['sg']=='부천시']; print('부천',len(bc),sum(1 for a in bc if a['m']),sum(open20(a['r']) for a in bc),sum(a.get('o',0) for a in bc))
    J=rd(B+'P041/P041_조례_맞대기_명단_D.csv'); Y=rd(B+'P041/P041_맞대기_명단_D.csv')
    fst=lambda s:re.sub('^경기도 ','',s).split()[0]
    h=lambda s:s[:2]+':'+s[2:4]
    key=lambda r,sg:(sg,r['LBRRY_NM'],r['WEEKDAY_OPER_OPEN_HHMM']+'-'+r['WEEKDAY_OPER_COLSE_HHMM'])
    ye=lambda r:h(r['열람실자료_평일'].split('-')[1])==r['표준_평일'].split('-')[1]
    S={(fst(r['시군구']),r['표준_이름'],r['표준_평일']) for r in J if r['시도']=='경기도' and r['판정'] in('열람실과 같음','폐관만 열람실')}
    S|={(fst(r['시군구']),r['표준_이름'],r['표준_평일']) for r in Y if r['시도']=='경기도' and r['판']=='느슨' and ye(r)}
    H=[a for a in T if key(a['r'],a['sg']) in S]; HL=[a for a in H if a['m']]
    print('②',len(H),len(HL),sum(a['o'] for a in HL),sum(a['o'] for a in HL)/len(HL))
    O=[a for a in L if a['o']]
    print('13:',len(O),Counter('이름' if a['e']<a['c'] else '같음' if a['e']==a['c'] else '늦음' for a in O),
      Counter((a['e']/60,a['c']/60) for a in O if a['e']<a['c']), '끝없음',sum(a['e'] is None for a in L))
    # 14
    def cat(a):
        e,f,c=a['e'],a['f'],a['c']
        if f is None: return '열람실없음-'+('같음' if e==c else '다름')
        return {(1,1):'둘다',(1,0):'자료실만',(0,1):'열람실만',(0,0):'둘다아님'}[(e==c,f==c)]
    print('전체',Counter(map(cat,L)),sum(a['e']==a['c'] for a in L),n)
    C9='화성 성남 부천 남양주 안산 평택 안양 파주 시흥'.split()
    pubids=None
    # 공공도서관만 넣고 지운 판(본 C049-05)과 함께 넣은 판 둘 다 본다
    dpub={id(r) for r in pub}
    P=[a for a in T if a['r']['LBRRY_SE']=='공공도서관' and a['sg'][:-1] in C9]
    print('9개시',len(P),'공공만 지운 판',sum(open20(r) and r['CTPRVN_NM']=='경기도' and sig(r)[1][:-1] in C9 for r in pub), '교집합',sum(id(a['r']) in dpub for a in P))
    def ev(a):
        c=a['sg']; k=key(a['r'],'')[1:]
        for cm in(0,):
            j=[r for r in J if r['시군구'].startswith(c) and (r['표준_이름'],r['표준_평일'])==k]
            y=[r for r in Y if r['판']=='느슨' and r['표준_종류']=='공공도서관' and c in r['시군구'] and (r['표준_이름'],r['표준_평일'])==k]
        if len(j)>1 or len(y)>1: return 'X'
        yy=any(r['판정'] in('열람실과 같음','폐관만 열람실') for r in j) or any(map(ye,y))
        rr=any(r['판정'] in('자료실과 같음','폐관만 자료실') for r in j)
        return 'X' if yy and rr else 'Y' if yy else 'R' if rr else 'N'
    for a in P:a['ev']=ev(a)
    print(Counter(a['ev'] for a in P)); Q=[a for a in P if a['ev']=='Y'];QL=[a for a in Q if a['m']]
    print(len(Q),len(QL),sum(a['o'] for a in QL),sum(a['o'] for a in QL)/len(QL),Counter(map(cat,QL)),sum(a['e']==a['c'] for a in QL))
