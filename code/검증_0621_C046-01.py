"""C046-01 독립 재계산(검증원)."""
import csv,sys
from collections import Counter,defaultdict
R=(sys.argv[1] if len(sys.argv)>1 else '/home/claude')+'/gov-lib-data/data/'
L=list(csv.DictReader(open(R+'chongram-lib/list.csv',encoding='utf-8-sig')))
f=lambda c:{'42':'51','45':'52'}.get(c[:2],c[:2])
pop=defaultdict(int)
for r in csv.DictReader(open(R+'population/by_sigungu_202312.csv',encoding='utf-8-sig')):
    if ' ' not in r['시군구']: pop[f(r['행정기관코드'])]+=int(r['총인구'])
n=Counter(f(r['sggCd']) for r in L)
G=[r for r in L if r['lbrryFndnMnbdNm'] in('지자체','교육청')]
def need(r,area=None,b=True):
    c=f(r['sggCd']); a=float(r['fcar'] or 0) if area is None else area
    A=max(0,(pop[c]-20000*n[c])//(20000*n[c]))
    return 4+A+(int((a-330)//330) if b and a>=330 else 0)
def show(X):
    q=[(float(r['lbrjCnnmCnt'] or 0),need(r)) for r in X]; s=sum(a for a,_ in q); t=sum(b for _,b in q)
    print(len(X),t,s,round(100*s/t,1),[sum(lo<=a/b<hi for a,b in q) for lo,hi in((1,9e9),(.75,1),(.5,.75),(.25,.5),(-1,.25))])
if __name__=='__main__':
    print('줄',len(L),Counter(r['lbrryFndnMnbdNm'] for r in L),'인구',sum(pop.values()),'시도 짝',set(n)==set(pop),Counter(r['crtrYr'] for r in L))
    show(G)
    q=[(float(r['lbrjCnnmCnt'] or 0),need(r,b=False)) for r in G]
    print('면적 몫 0:',sum(b for _,b in q),'기준 이상',sum(a>=b for a,b in q),'미만',sum(a<b for a,b in q))
    print('fcar 0 인 관',sum(float(r['fcar'] or 0)==0 for r in G),'현원 빈칸',sum(not r['lbrjCnnmCnt'] for r in G))
    print('시도별 공공도서관당 인구',{c:round(pop[c]/n[c]) for c in sorted(n)})
    for w in('지자체','교육청'): show([r for r in G if r['lbrryFndnMnbdNm']==w])
    show([r for r in G if r['sggCd'].startswith('4119')])
    # 비고 1: '공공도서관당 인구'의 관 수에서 어린이·작은도서관을 빼야 하는지 갈림 — 이름으로만 본 민감도
    m=Counter(f(r['sggCd']) for r in L if '작은' not in r['lbrryNm'] and '어린이' not in r['lbrryNm'])
    print('이름에 작은·어린이 든 관',len(L)-sum(m.values())); n=m; show(G)
