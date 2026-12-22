#!/usr/bin/env python3
"""검증원 1 (2026-12-22 14:21) — C023-33~36 독립 재계산. 정의 글과 주장만 보고 새로 짬.
쓰는 법: python3 code/검증_1421_1.py [gov-lib-data 경로] [--글]"""
import csv, re, sys, collections
from pathlib import Path
args=[a for a in sys.argv[1:] if not a.startswith('--')]
SHOW='--글' in sys.argv
D=Path(args[0] if args else '/home/claude/gov-lib-data')/'data/ordinance'
BAD='작은 장난감 사립 기증 위탁 이동 학교 점자 장애 사용료 수수료 대출 명예 재활용 사람책 일부개정조례'.split()
TITLE='명칭 위치 휴관 개관 대출 이용 열람 기능 업무 설치 직무 사무 관장'.split()
P=re.compile(r'폐기|제적(?!\s*(?:위원|인원|과반))'); B=re.compile(r'자료|장서|도서(?!관)')
N=re.compile(r'(?:100|１００|일?백)\s*분의\s*(\d+(?:\.\d+)?|[일이삼사오육칠팔구십]+)|(\d+(?:\.\d+)?)\s*(?:퍼센트|프로|%|％)')
H=re.compile(r'초과|넘|이내|이하|범위|한도|미만|까지')
ART=re.compile(r'^[#\s*]*(제\s*\d+\s*조(?:\s*의\s*\d+)?)\s*\(([^)]*)\)',re.M)
O1=[r'(?:초과(?!하지|되지|할\s*수\s*없)|넘(?!지|을\s*수\s*없)).{0,30}(?:수\s*있|가능)',
    r'그러하지\s*(?:아니|않)|적용하지\s*(?:아니|않)|예외|제외|포함하지\s*(?:아니|않)|경우\s*외에는']
O2=O1+[r'그러지\s*아니|그렇지\s*않|않을\s*수\s*있|그\s*이상으로',r'준용하여.{0,30}수\s*있']
OVER1=re.compile('|'.join(O1)); OVER=re.compile('|'.join(O2)); SIM=re.compile('심의|의결|자문|승인|위원회')
LAW=re.compile(r'(?:(?<![가-힣])(?:법|영)|도서관법|시행령)(?![가-힣])[^.]{0,40}?(?:따른|따르|따라|준용|정하는)')
FREE=re.compile(r'(?:폐기|제적).{0,80}(?:무상|무료).{0,20}(?:배부|제공|양여|분양|기증|배포|교부|양도|나누)')
NEW=re.compile('수집|구입|수입|입수|증가|신규|확충'); OWN=re.compile(r'장서|소장|보유|자료|도서(?!관)')
YEAR=re.compile(r'연간|년간|매년|매\s*년|해마다|당해(?!\s*도서관)|해당\s*연도|해당\s*년도|그\s*해|1년|회계연도|연도')
KOR={'오':'5','칠':'7','삼':'3','십':'10','오십':'50'}
def articles(path):
    t=path.read_text(encoding='utf-8')
    t=re.sub(r'\A\ufeff?---\n.*?\n---\n','',t,flags=re.S)
    m=re.search(r'^##\s*부칙',t,re.M)
    if m:t=t[:m.start()]
    ms=list(ART.finditer(t))
    for i,m in enumerate(ms):
        b=t[m.end():ms[i+1].start() if i+1<len(ms) else len(t)]
        b=re.sub(r'<[^>]*>','',b); b=re.sub(r'\[[^\]]*\]','',b)
        yield re.sub(r'\s','',m[1]),m[2],re.sub(r'\s+',' ',b).strip()
def sents(b): return [s for s in re.split(r'(?<=다\.)|(?=[①-⑳])',b) if s.strip()]
def lims(s):
    return [m for m in N.finditer(s) if H.search(s[m.end():m.end()+40])] if P.search(s) else []
def val(m):
    v=m[1] or m[2]; return KOR.get(v,v)
rows=[r for r in csv.DictReader(open(D/'index.csv',encoding='utf-8-sig')) if not r['기초'].startswith('_')]
def key(r):
    g=r['광역']; return ('전남광주통합특별시' if g in('전라남도','광주광역시') else g, r['기초'])
sel=[r for r in rows if '도서관' in (n:=r['자치법규명'].replace(' ','')) and not any(b in n for b in BAD) and r['종류'] in('조례','규칙')]
arts={r['경로']:list(articles(D/'text'/(r['경로']+'.md'))) for r in sel}
den={key(r) for r in sel if r['종류']=='조례' and any(any(w in t for w in TITLE) for _,t,_ in arts[r['경로']])}
old={('인천광역시','중구'),('인천광역시','동구')}
print('분모',len(den),'→',len(den-old)); den-=old
gg=lambda s:sum(k[0]=='경기도' for k in s)
print('경기',gg(den))
disc=collections.defaultdict(list)
for r in sel:
    if key(r) in den:
        for no,t,b in arts[r['경로']]:
            x=t+' '+b
            if P.search(x) and B.search(x): disc[key(r)].append((r['종류'],r['경로'],no,t,b))
print('폐기 조 있는 곳',len(disc))
lim=collections.defaultdict(list)
for k,l in disc.items():
    for a in l:
        ss=sents(a[4])
        if any(lims(s) for s in ss): lim[k].append((a,ss))
c=collections.Counter(); kind=collections.Counter()
for k,l in lim.items():
    c[tuple(sorted({val(m) for _,ss in l for s in ss for m in lims(s)}))]+=1
    kind[tuple(sorted({a[0] for a,_ in l}))]+=1
print('한도',len(lim),'경기',gg(lim),dict(c),dict(kind),'한도 조',sum(map(len,lim.values())))
def over(ss,rx,fromfirst=True,ho=True):
    i0=next(i for i,s in enumerate(ss) if lims(s)) if fromfirst else 0
    out=[]
    for i in range(i0,len(ss)):
        if rx.search(ss[i]):
            s=ss[i]
            if ho and re.search(r'각\s*호',s):
                j=i+1
                while j<len(ss) and not re.match(r'\s*[①-⑳]',ss[j]): s+=' '+ss[j]; j+=1
            out.append((ss[i],s))
    return out
def cls(rx,**kw):
    A,Bb,C=set(),set(),set()
    for k,l in lim.items():
        o=[y for _,ss in l for y in over(ss,rx,**kw)]
        (A if any(SIM.search(y[1]) for y in o) else Bb if o else C).add(k)
    return A,Bb,C
f=lambda t:' / '.join(f'{len(x)}(경기 {gg(x)})' for x in t)
base=cls(OVER); print('[고친 식] 심의/예외만/없음',f(base),'부천',[('경기도','부천시') in x for x in base])
print('[첫 식 2절]',f(cls(OVER1,fromfirst=False,ho=False)))
print('고친 식, 첫 한도 문장부터 안 자름',f(cls(OVER,fromfirst=False)))
print('고친 식, 각 호 안 이음',f(cls(OVER,ho=False)))
# '한도 문장 다음부터' 로 읽으면
nar=set(); nar2=set()
for k,l in lim.items():
    for _,ss in l:
        for s,e in over(ss,OVER):
            if SIM.search(e) and '초과하여' in e: nar.add(k)
            if SIM.search(s) and '초과하여' in s: nar2.add(k)
print('초과하여: 이은 글',len(nar),'문장만',len(nar2))
law=set()
law2=set(); L=[]
for k in den-set(lim):
    for a in disc.get(k,[]):
        for s in sents(a[4]):
            if (P.search(s) or P.search(a[3])) and LAW.search(s):
                if '범위' in s: law.add(k)
                else: L.append((k,a,s)); law2.add(k)
law2-=law
print('한도 없음',len(den)-len(lim),'범위 법에',len(law),'경기',gg(law),'범위 빼면 더',len(law2),'경기',gg(law2))
free=collections.defaultdict(set)
for k,l in disc.items():
    for a in l:
        if any(FREE.search(s) for s in sents(a[4])): free[k].add(a[0])
print('나눠 줌',len(free),'경기',gg(free),dict(collections.Counter(tuple(sorted(v)) for v in free.values())),'부천',('경기도','부천시') in free)
bas=collections.defaultdict(set); yr=set()
for k,l in lim.items():
    for _,ss in l:
        for s in ss:
            hit=lims(s)
            if not hit: continue
            if YEAR.search(s): yr.add(k)
            allN=list(N.finditer(s))
            for m in hit:
                st=max([x.end() for x in allN if x.end()<=m.start()]+[m.start()-40,0]); g=s[st:m.start()]
                bas[k].add((val(m),'들인' if NEW.search(g) else '장서' if OWN.search(g) else '안적음'))
bb={}
for k,v in bas.items():
    bb[k]={x for x in v if x[1]!='안적음' or not any(y[0]==x[0] and y[1]!='안적음' for y in v)}
print('기준',collections.Counter(tuple(sorted(v)) for v in bb.values()))
print('한 해 말 없음',len(set(lim)-yr),'경기',gg(set(lim)-yr))
if SHOW:
    for nm,S in zip(('심의','예외만','없음'),base):
        print('=====',nm)
        for k in sorted(S):
            print('##',*k)
            for a,ss in lim[k]:
                o=over(ss,OVER); i0=next(i for i,s in enumerate(ss) if lims(s))
                print('  ',a[0],a[2],a[3],'|', ' ‖ '.join(('★' if any(s==x[0] for x in o) else '')+s for s in ss[(i0 if nm!='없음' else 0):]))
    print('===== 범위 뺀 것')
    for k,a,s in sorted(L):
        if k in law2: print('##',*k,a[0],a[2],a[3],'|',s)
    print('===== 범위'); 
    for k in sorted(law):
        for a in disc[k]:
            for s in sents(a[4]):
                if (P.search(s) or P.search(a[3])) and LAW.search(s) and '범위' in s: print('##',*k,a[3],'|',s[:260])
    print('===== 한 해 없음')
    for k in sorted(set(lim)-yr): print(k,[s for _,ss in lim[k] for s in ss if lims(s)])
