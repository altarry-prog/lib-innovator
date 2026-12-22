"""검증원 6 (2026-12-22 12:21) — C045-04·05·06. 주장 문장만 보고 새로 짬. 인자: 엄격 판 42곳 json(검증_P045_1221_검증원6.py --sig 로 만듦)"""
import csv,re,sys,json
from math import comb
from collections import Counter,defaultdict
B='/home/claude/gov-lib-data/data/ordinance/'
bad='작은 장난감 사립 기증 위탁 이동 학교 점자 장애 사용료 수수료 대출 명예 재활용 사람책 일부개정조례'.split()
ws=lambda s:re.sub(r'\s','',s)
M={(r['광역'],r['기초']) for r in csv.DictReader(open('/home/claude/lib-innovator/lab/board/P023/P023_판정_엄격판_2121.csv',encoding='utf-8-sig'))}
D=defaultdict(list)
for r in csv.DictReader(open(B+'index.csv',encoding='utf-8-sig')):
    n=ws(r['자치법규명'])
    if r['종류']=='조례' and '도서관' in n and not any(b in n for b in bad) and (r['광역'],r['기초']) in M: D[r['광역'],r['기초']].append(r)
print('명단',len(M),'조례 있는 곳',len(D),'빠진 곳',M-set(D),'조례 수',sum(map(len,D.values())))
FEE=re.compile('사용료|이용료|대관료|수수료')
SIL=re.compile(r'복사|복제|인쇄|출력|프린트|팩스|제본|우편|택배|(?:회원증|대출증|이용증|열람증).{0,10}(?:재발급|재교부|발급|교부)')
FREE=re.compile(r'무료|무상|(?:복사|인쇄|출력)(?:[을를]?하기위(?:하여|한|해))?(?:도서관)?(?:의|용)?(?:시설|장비|기기|복사기)')
GON=re.compile(r'대관|시설물?등?[의을를]?(?:사용|이용)|사용허가|강당|회의실|세미나실|강의실|동아리실|문화교실|다목적실|공연장|전시실|전시장|시청각실|연습실|공간[의을]?(?:사용|이용)')
TIT=re.compile(r'대관|시설물?등?[의을]?(?:사용|이용)|사용허가')
def arts(r):
    t=open(B+'text/'+r['경로']+'.md',encoding='utf-8').read()
    fm,body=re.match(r'(?s)---\n(.*?)\n---\n(.*)',t).groups()
    body=re.split(r'(?m)^#+\s*부\s*칙',body)[0]
    out=[]
    # 조 제목이 '#' 없이 '제N조(' 줄로만 적힌 글(부산 강서구 등)도 조로 나눈다
    if not re.search(r'(?m)^#{2,6}\s*제\d+조',body): body=re.sub(r'(?m)^(제\d+조(?:의\d+)?\s*\([^)]*\))',r'##### \1\n',body); bare.append(r['자치법규명'])
    for p in re.split(r'(?m)^(?=#{2,6}\s*제\d+조)',body)[1:]:
        h,_,b=p.partition('\n'); b=re.split(r'(?m)^#{1,6}\s',b)[0]   # 다음 장·별표 제목 앞까지
        m=re.search(r'제\d+조(?:의\d+)?\s*(.*)',h); out.append((h,m[1],b))
    tit=[x for x in re.findall(r"제목: '(.*?)'\n",fm) if '별표' in x]
    return out,tit
bare=[]
clean=lambda s:re.sub(r'<[^<>]*>','',s)
res={};T={};det={}
for k,rs in D.items():
    fee=sil=gon=False; tt=[]; dd=[]
    for r in rs:
        A,bt=arts(r); tt+=[ws(t) for _,t,_ in A]
        for h,t,b in A:
            b=clean(b); 
            if '정의' in t: b='\n'.join(l for l in b.split('\n') if FEE.search(ws(l)))
            full=t+'\n'+b
            if not FEE.search(ws(full)): continue
            fee=True; dd.append((r['자치법규명'],ws(h)))
            if SIL.search(ws(full)): sil=True
            sents=[ws(x) for l in full.split('\n') for x in re.split(r'(?<=다\.)',l)]
            left='\n'.join(x for x in sents if x and not FREE.search(x))
            if FEE.search(left) and GON.search(left): gon=True
    res[k]='없음' if not fee else '둘다' if sil and gon else '공간' if gon else '실비' if sil else '못가름'
    T[k]=any(TIT.search(t) for t in tt); det[k]=dd
print('# 없는 글',bare)
c=Counter(res.values()); print('C045-04',c,'있음',206-c['없음'],'공간 있음',c['공간']+c['둘다'],round(100*(c['공간']+c['둘다'])/206,1))
no=[k for k in res if res[k] in('실비','못가름','없음')]
bc=('경기도','부천시')
print('C045-05 부천',res[bc],det[bc],[r['자치법규명'] for r in D[bc]],'대관 낱말',['대관' in ws(open(B+'text/'+r['경로']+'.md').read()) for r in D[bc]],'시설 조 제목',T[bc])
print(' 부천 조 제목',[t for r in D[bc] for _,t,_ in arts(r)[0]])
print('대관 사용료 없는 곳',len(no),'조 제목 있음',sum(T[k] for k in no),'없음',sum(not T[k] for k in no))
G=set('동구 서구 남구 북구 광산구'.split())
def nm(k):
    a,b=k
    if a=='전남광주통합특별시': a='광주광역시' if b in G else '전라남도'
    if a=='인천광역시': b='중동' if b in('중구','동구','제물포구','영종구') else '서구' if b in('서해구','검단구') else b
    return a,b
U=defaultdict(bool)
for k in res: U[nm(k)]|=res[k] in('공간','둘다')
SS={tuple(x) for x in json.load(open(sys.argv[1]))}
t=[sum(U[k]==f and (k in SS)==o for k in U) for f in(True,False) for o in(True,False)]
a,b,c_,d=t; n=sum(t); K=a+c_; N=a+b
p=lambda x:comb(K,x)*comb(n-K,N-x)/comb(n,N)
pv=sum(p(x) for x in range(max(0,N-(n-K)),min(K,N)+1) if p(x)<=p(a)*(1+1e-9))
print('C045-06 시군구',len(U),'[있음·오름,있음·안,없음·오름,없음·안]',t,round(100*a/(a+b),1),round(100*c_/(c_+d),1),'p',round(pv,3),'206 밖',SS-set(U))
if len(sys.argv)>2:
    for k in sorted(res): print(res[k],int(T[k]),*k,sep='\t')
