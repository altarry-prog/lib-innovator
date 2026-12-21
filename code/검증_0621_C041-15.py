"""C041-15 독립 재계산(검증원). 정의: 주장 문장 + P041_정의_D판.md 1절만. 인자: 자료 저장소 폴더"""
import csv,gzip,io,re,sys
from collections import Counter,defaultdict
R=sys.argv[1] if len(sys.argv)>1 else '/home/claude'
rows=list(csv.DictReader(io.TextIOWrapper(gzip.open(R+'/culture-standard/data/lbrry/latest.csv.gz'),'utf-8-sig')))
P=[r for r in rows if r['LBRRY_SE']=='공공도서관']
def key(r):
    c=r['CTPRVN_NM'].strip(); s=r['SIGNGU_NM'].replace('\u3000','').strip()
    if s.startswith('서울특별시 '): s=s[6:].strip()
    s={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(s,s)
    if c=='전남광주통합특별시': c='광주광역시' if s in('동구','서구','남구','북구','광산구') else '전라남도'
    if c=='인천광역시':
        if s in('서해구','검단구'): s='서구'
        elif s in('제물포구','영종구','중구','동구'): s='중구+동구'
    m=re.match(r'(\S+시)\s+\S+구$',s)
    return c,(m[1] if m else s)
nm=lambda r:re.sub(r'\s','',r['LBRRY_NM'])
def dedup(L,kf,log=None):
    g=defaultdict(list); 
    for i,r in enumerate(L):
        k=kf(r); g[('solo',i) if k is None else k].append(i)
    keep=set()
    for k,ix in g.items():
        b=ix[0]
        for i in ix[1:]:
            if L[i]['REFERENCE_DATE']>L[b]['REFERENCE_DATE']: b=i
        keep.add(b)
    return [r for i,r in enumerate(L) if i in keep]
HE=('전라남도교육청','광주광역시교육청','전남광주통합특별시교육청')
def k2(r):
    for h in HE:
        if nm(r).startswith(h): return nm(r)[len(h):]
def k3(r,cond=True):
    n=nm(r); i=n.find('교육청'); q=n
    if i>=0:
        q=n[i+3:]
        if cond and (q.startswith('소속') or q in('','도서관')): q=n
    return key(r),q,tuple(r['RDNMADR'].split('(')[0].split()[-2:])
D1=dedup(P,lambda r:(key(r),nm(r))); D2=dedup(D1,k2); D3=dedup(D2,k3)
def rate(L):
    v=[]
    for r in L:
        m=re.fullmatch(r'(\d\d):(\d\d)',r['WEEKDAY_OPER_COLSE_HHMM'].strip())
        if m and m[0]!='00:00': v.append(int(m[1])*60+int(m[2]))
    n=sum(x>1200 for x in v); return n,len(v),round(100*n/len(v),1),sum(x>=1320 for x in v)
if __name__=='__main__':
    print('줄',len(rows),len(P),len(D1),len(D2),len(D3),'전체',len(rows)-len(P)+len(D3))
    print('20시 넘음/읽음/%/22시 이후: 정리 전',rate(P),'정리 뒤',rate(D3))
    # 정의의 갈림(P044 문장): 2단계에 시군구 포함, 3단계 예외 없음
    E2=dedup(D1,lambda r:(key(r),k2(r)) if k2(r) is not None else None)
    E3=dedup(E2,lambda r:k3(r,False)); print('C044-08 문장판',len(E2),len(E3),'같은 줄 남김',[id(x) for x in E3]==[id(x) for x in D3],rate(E3))
    B=[r for r in P if '부천' in r['SIGNGU_NM'] or '부천' in r['RDNMADR'] or '부천' in r['INSTT_NM']]
    BK=[r for r in D3 if r in B]
    print('부천 공공',len(B),'정리 뒤',len(BK),'같은 이름',[k for k,c in Counter(map(nm,B)).items() if c>1],'같은 주소',[k for k,c in Counter(tuple(r['RDNMADR'].split('(')[0].split()[-2:]) for r in B).items() if c>1])
    BA=[r for r in rows if '부천' in r['SIGNGU_NM']]
    print('부천 모든 종류',len(BA),Counter(r['LBRRY_SE'] for r in BA),'이름 겹침(공백 지움)',[k for k,c in Counter(map(nm,BA)).items() if c>1])
    print(sorted(nm(r) for r in B)); print('부천',rate(B),rate(BK))
    # 2단계에 시군구 열쇠를 넣느냐, 3단계에 넣느냐
    from itertools import product
    for a,b,c in product((0,1),(0,1),(0,1)):
        X=dedup(D1,lambda r:None if k2(r) is None else ((key(r) if a else 0),k2(r)))
        Y=dedup(X,lambda r:(k3(r,bool(c)) if b else k3(r,bool(c))[1:]))
        print('2단계시군구',a,'3단계시군구',b,'예외',c,len(X),len(Y),rate(Y)[:3])
    g=defaultdict(list)
    for r in D1:
        if k2(r) is not None: g[k2(r)].append(r)
    for k,v in g.items():
        if len({key(r) for r in v})>1: print('시군구가 갈리는 묶음',k,[(r['CTPRVN_NM'],r['SIGNGU_NM'],nm(r),r['WEEKDAY_OPER_COLSE_HHMM']) for r in v])
