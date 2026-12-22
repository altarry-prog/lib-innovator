# 검증원 4 독립 재계산: C050-10·C050-11 (주장 문장의 정의만 보고 새로 씀)
import csv,re,os,sys
from collections import defaultdict,Counter
G='/home/claude/gov-lib-data/data/ordinance/'
BAD='작은|장난감|사립|기증|위탁|이동|학교|점자|장애|사용료|수수료|대출|명예|재활용|사람책|일부개정조례'
DEN='명칭|위치|휴관|개관|대출|이용|열람|기능|업무|설치|직무|사무|관장'
HEAD=re.compile(r'(?m)^[#\s]*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*[\(（]([^)）\n]{1,50})[\)）]')
BU=re.compile(r'(?m)^#{1,6}\s*부\s*칙')
TAG=re.compile(r'<[^>]*>|〈[^〉]*〉|\[[^\]]*\]|〔[^〕]*〕')
R1=r'[월화수목금토일](?:요일)?\s*(?:부터|에서|~|∼|～|-|–|∽)\s*[월화수목금토일]요일(?:\s*까지)?'
R1b=R1.replace('에서|','')
R2=r'(?:토요일|일요일|토\s*[ㆍ·,]\s*일요일)(?:\s*[ㆍ·,및과와]\s*일요일)?\s*(?:을|를|은|는)?\s*제외'
R3=r'(?:토요일|일요일)[^.\n]{0,20}(?:겹|중복)'
R3b=r'일요일[^.\n]{0,20}(?:겹|중복)'
TIME=re.compile(r'\d+\s*시(?!립)|\d\s*:\s*\d\d')
NA=re.compile(r'[월화수목금]요일')
DA=re.compile(r'(?:매주|매월|매달|격주|째|번|정기\s?휴관).{0,30}?[월화수목금토일]요일')
def key(m,g):
    return ('전남광주통합특별시' if m in('전라남도','광주광역시') else m, g)
def arts(path):
    t=open(G+'text/'+path+'.md',encoding='utf-8').read()
    t=re.sub(r'\A\ufeff?---\n.*?\n---[ \t]*(?:\n|\Z)','',t,flags=re.S)
    m=BU.search(t)
    if m: t=t[:m.start()]
    hs=list(HEAD.finditer(t))
    return [(h[3],t[h.end():(hs[i+1].start() if i+1<len(hs) else len(t))]) for i,h in enumerate(hs)]
def load():
    D={'조례':defaultdict(list),'규칙':defaultdict(list)}
    n=Counter()
    for r in csv.DictReader(open(G+'index.csv',encoding='utf-8-sig')):
        nm=re.sub(r'\s','',r['자치법규명'])
        if r['기초'].startswith('_') or not r['기초'] or '도서관' not in nm or re.search(BAD,nm): continue
        if r['광역']=='인천광역시' and r['기초'] in('중구','동구'): continue
        if r['종류'] not in D: continue
        n[r['종류']]+=1
        D[r['종류']][key(r['광역'],r['기초'])]+=arts(r['경로'])
    return D,n
def hyu(A):
    for t,b in A:
        b=TAG.sub('',b)
        if '휴관' in t or '휴관' in b: yield t,b
def written(A,r1=R1,r3=R3):
    out=[]
    for t,b in hyu(A):
        for l in b.split('\n'):
            for r in(r1,R2,r3): l=re.sub(r,' ',l)
            tm=TIME.search(l)
            if (NA.search(l) and (not tm or '휴관' in l)) or ('휴관' in t and not tm and DA.search(l)): out.append(l)
    return out
def hlines(A):
    return [l for t,b in hyu(A) for l in b.split('\n') if '휴관' in l or '휴관' in t]
L5=re.compile(r'규칙(?:으로|에서|에)\s*(?:따로|별도로)?\s*정')
L6=re.compile(r'(?:시장|군수|구청장|관장|소장).{0,25}?(?:(?<![조한])정[하한할]|지정|결정|고시)|규정으로\s*(?:따로|별도로)?\s*정')
def layer(o,g):
    if written(o): return 1
    if written(g): return 2
    a,b=hlines(o),hlines(g)
    if any('별표' in l for l in a): return 3
    if any('별표' in l for l in b): return 4
    if any(L5.search(l) for l in a+b): return 5
    if any(L6.search(l) for l in a+b if '임시' not in l): return 6
    if list(hyu(o)) or list(hyu(g)): return 7
    return 8
if __name__=='__main__':
    D,n=load(); O,R=D['조례'],D['규칙']
    K=[k for k in O if any(re.search(DEN,t) for t,_ in O[k])]
    print('조례·규칙 수',n,'열쇠',len(O),'분모',len(K),'경기',sum(k[0]=='경기도' for k in K))
    for lab,a,b in(('본',R1,R3),('① 에서 뺌',R1b,R3),('③ 좁힘',R1,R3b),('둘 다',R1b,R3b)):
        o={k for k in K if written(O[k],a,b)}; g={k for k in K if k in R and written(R[k],a,b)}
        print(lab,'조례',len(o),'없음',len(K)-len(o),'규칙에만',len(g-o),'둘다',len(o&g),'조례44중 규칙있고없음',len([k for k in o-g if k in R]),'규칙 자료없음',len([k for k in o if k not in R]))
        if lab=='본': g0=g-o;o0=o
        else: print('  더해짐',sorted(g-o-g0),'빠짐',sorted(g0-(g-o)),'조례 차이',o^o0)
    B=('경기도','부천시'); print('부천 조례 휴관',any('휴관' in t+b for t,b in O[B]),'층',layer(O[B],R[B]),written(R[B]))
    La={k:layer(O[k],R.get(k,[])) for k in K}
    print('층',sorted(Counter(La.values()).items()),'경기',sorted(Counter(v for k,v in La.items() if k[0]=='경기도').items()))
    c=[key(r['시도'],r['시군구']) for r in csv.DictReader(open('/home/claude/lib-innovator/lab/board/P050/P050_규칙D_월요일전관휴관_층.csv',encoding='utf-8-sig'))]
    print('30곳',len(c),len(set(c)),Counter(La.get(k,'없음') for k in c),[k for k in c if k not in La])
    bad=[k for k in c if La.get(k) in(1,2) and not any('월요일' in l for l in written(O[k] if La[k]==1 else R[k]))]
    print('월요일 없는 곳',bad)
