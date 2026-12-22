"""검증원-3 독립 계산: C046-13·14·15. 쓰는 법: python3 검증_1321_3a.py <gov-lib-data> [총람 csv] [인구 csv]"""
import csv,sys,math,io
from fractions import Fraction as Fr
from collections import Counter,defaultdict
from statistics import median
R=sys.argv[1]
lp=sys.argv[2] if len(sys.argv)>2 else R+'/data/chongram-lib/list.csv'
pp=sys.argv[3] if len(sys.argv)>3 else R+'/data/population/by_sigungu_202412.csv'
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
L=rd(lp); P=rd(pp)
old={'42':'51','45':'52'}
cd=lambda c:old.get(c[:2],c[:2])
pop=Counter(); skip=0
for r in P:
    if ' ' in r['시군구'].strip(): skip+=1; continue
    pop[cd(r['행정기관코드'])]+=int(r['총인구'])
n=Counter(cd(r['sggCd']) for r in L)
print('총람 줄',len(L),Counter(r['crtrYr'] for r in L),'인구',sum(pop.values()),'뺀 줄',skip,'시도',len(pop),len(n),set(pop)^set(n))
print('설립',Counter(r['lbrryFndnMnbdNm'] for r in L),'사서 빈칸',sum(r['lbrjCnnmCnt'].strip()=='' for r in L),'fcar 빈칸/0',sum(r['fcar'].strip()=='' for r in L),sum(r['fcar'].strip()!='' and float(r['fcar'])==0 for r in L),'전국 사서 합',float(sum(Fr(r['lbrjCnnmCnt'] or '0') for r in L)))
print('instId 빈줄',sum(r['instId'].strip()=='' for r in L),'같은 이름+주소',len(L)-len({(r['lbrryNm'],r['instAddr']) for r in L}))
A={}
for k in n:
    q=Fr(pop[k],n[k]); A[k]=math.floor((q-20000)/20000) if q>=20000 else 0
print('시도별 A',sorted(A.items()))
T=[r for r in L if r['lbrryFndnMnbdNm'] in('지자체','교육청')]
S=lambda r:Fr(r['lbrjCnnmCnt'])
def need(r,m):
    f=Fr(m)*Fr(r['fcar'] or '0')
    return 4+A[cd(r['sggCd'])]+(math.floor((f-330)/330) if f>=330 else 0)
s=sum(map(S,T))
for m in('1','0.7','0.5','0'):
    N=[need(r,m) for r in T]; ok=sum(S(r)>=x for r,x in zip(T,N))
    print('m',m,'대상',len(T),'기준',sum(N),'사서',float(s),'비율%.3f'%(100*s/sum(N)),'이상',ok,'%.2f%%'%(100*ok/len(T)),'아래',len(T)-ok)
    if m=='1':
        c=Counter()
        for r,x in zip(T,N):
            z=S(r)/x; c['100+' if z>=1 else '75' if z>=Fr(3,4) else '50' if z>=Fr(1,2) else '25' if z>=Fr(1,4) else '<25']+=1
        print(dict(c))
for g in(None,'지자체','교육청'):
    U=[r for r in T if g in(None,r['lbrryFndnMnbdNm'])]; k=sum(S(r)<4 for r in U)
    print('4 미만',g,k,len(U),'%.2f%%'%(100*k/len(U)))
C=dict(김해='4825',남양주='4136',부천='4119',성남='4113',시흥='4139',안산='4127',안양='4117',전주='5211',창원='4812',천안='4413',청주='4311',파주='4148',평택='4122',화성='4159')
if '45' in {r['sggCd'][:2] for r in L}: C['전주']='4511'
for m in('1','0'):
    v=[]
    for k,c in C.items():
        U=[r for r in T if r['sggCd'][:4]==c]
        a,b=sum(map(S,U)),sum(need(r,m) for r in U)
        v.append((float(100*a/b),k,len(U),float(a),b,Counter(r['lbrryFndnMnbdNm'] for r in U)))
        bad=[r['instAddr'][:12] for r in U if k not in r['instAddr']]
        if bad: print('주소 다름',k,bad)
    v.sort(key=lambda x:-x[0])
    print('판',m,'최고%.2f 가운데%.2f 최저%.2f'%(v[0][0],median(x[0] for x in v),v[-1][0]))
    for i,x in enumerate(v,1): print(i,x[1],'%.3f'%x[0],*x[2:5],dict(x[5]) if x[1]=='부천' else '')
