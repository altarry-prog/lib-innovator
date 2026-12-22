# 주의(2026-12-22): 이 코드는 총람 옛 판(커밋 56124fd, 금액 천원)에 맞춰 짰다.
# 지금 판은 금액이 원 단위라 그대로 돌리면 1,000배 틀린다 — 옛 판으로 고정해 돌릴 것
"""검증원 5 (2026-12-22 10:21): C046-07·08·09, C036-10·11 을 주장 문장만 보고 다시 계산."""
import csv, math, re, collections
import numpy as np
R='/home/claude/pub/gov-lib-data/data/'
rd=lambda p:list(csv.DictReader(open(R+p,encoding='utf-8-sig')))
L=rd('chongram-lib/list.csv'); P=rd('population/by_sigungu_202312.csv'); P25=rd('population/by_sigungu_202512.csv')
f=lambda x:float(x) if x not in('',None) else 0.0
print('줄',len(L),'고유 instId',len({r['instId'] for r in L}),'빈칸',{k:sum(r[k]=='' for r in L) for k in('fcar','lbrjCnnmCnt','sggCd','bgtAmt','lbctCt','empCnnmCnt','utlzBkCnt','ctmrCnt')})
print(collections.Counter(r['lbrryFndnMnbdNm'] for r in L))
M={'42':'51','45':'52'}
pop=collections.Counter(); n=collections.Counter()
for r in P:
    if ' ' in r['시군구'].strip(): continue
    c=r['행정기관코드'][:2]; pop[M.get(c,c)]+=f(r['총인구'])
for r in L: n[r['sggCd'][:2]]+=1
print('총인구',sum(pop.values()),'시도',len(pop),'코드차',set(pop)^set(n))
print({k:(n[k],round(pop[k]/n[k])) for k in sorted(n)})
G=[r for r in L if r['lbrryFndnMnbdNm'] in('지자체','교육청')]
def A(p): return math.floor((p-20000)/20000) if p>=20000 else 0
def B(a): return math.floor((a-330)/330) if a>=330 else 0
def base(r,area=True,cnt=n,mode='sum',small=False):
    c=r['sggCd'][:2]; a=A(pop[c]/cnt[c]); b=B(f(r['fcar'])) if area else 0
    if small and '작은도서관' in r['lbrryNm']: return 1
    return 4+(a+b if mode=='sum' else max(a,b))
S=lambda r:f(r['lbrjCnnmCnt'])
def show(rows,t,**k):
    q=np.array([S(r)/base(r,**k)*100 for r in rows]); m=sum(S(r)>=base(r,**k) for r in rows)
    print(t,len(rows),np.round(np.percentile(q,[25,50,75]),3),m,round(m/len(rows)*100,2))
fd={'국공립':G,'지자체':[r for r in G if r['lbrryFndnMnbdNm']=='지자체'],'교육청':[r for r in G if r['lbrryFndnMnbdNm']=='교육청']}
print('면적0',sum(f(r['fcar'])==0 for r in G),'면적330미만',sum(f(r['fcar'])<330 for r in G))
print('== C046-07')
for a in(True,False):
    for t,x in fd.items(): show(x,('연면적 ' if a else '면적0 ')+t,area=a)
print('합/합',sum(map(S,G))/sum(base(r) for r in G)*100, 'A 분포',collections.Counter(A(pop[r['sggCd'][:2]]/n[r['sggCd'][:2]]) for r in G))
ed=[0,660,1500,3000,5000,1e12]; bins=[[r for r in G if ed[i]<=f(r['fcar'])<ed[i+1]] for i in range(5)]
print('== C046-08')
for a in(True,False):
    for i,x in enumerate(bins): show(x,f'{a} {ed[i]}~',area=a)
print('== C046-09')
for t,x in list(fd.items())+[(str(ed[i]),b) for i,b in enumerate(bins)]:
    m=sum(S(r)<4 for r in x); print(t,len(x),m,round(m/len(x)*100,2),'중앙값',np.median([S(r) for r in x]))
print('0인 관',sum(S(r)==0 for r in G)); g2=[r for r in G if '작은도서관' not in r['lbrryNm']]; print('작은 뺌',len(g2),sum(S(r)<4 for r in g2))
print('작은도서관 이름 사서수',sorted(S(r) for r in G if '작은도서관' in r['lbrryNm']),'3<s<4',sum(3<S(r)<4 for r in G))
print('== 식 읽기 민감도')
child=lambda r:bool(re.search('어린이|작은도서관|장애인|점자|병영',r['lbrryNm']))
n2=collections.Counter(r['sggCd'][:2] for r in L if not child(r)); n3=collections.Counter(r['sggCd'][:2] for r in G)
print('이름으로 뺀 줄',sum(map(child,L)))
for t,k in {'비고1대로 어린이·작은 등 이름 뺀 관 수':dict(cnt=n2),'국공립만 관 수':dict(cnt=n3),'두 몫 중 큰 쪽만':dict(mode='max'),'작은도서관 3관 기준 1':dict(small=True)}.items():
    for a in(True,False): show(G,f'{t} area={a}',area=a,**k)
low=sum(base(r,cnt=n2)>base(r) for r in G); print('비고1 관 수로 기준이 커지는 관',low)
print('비고1: A 바뀐 시도',{c:(A(pop[c]/n[c]),A(pop[c]/n2[c])) for c in n if A(pop[c]/n[c])!=A(pop[c]/n2[c])})

print('== C036')
name={}
for r in P+P25: name.setdefault(r['행정기관코드'][:5],(r['시도'],r['시군구'].strip()))
def city(c):
    if c not in name: return None
    s,g=name[c]; g0=g.split(' ')[0] if g else ''
    if re.search('특별시|광역시|세종|제주',s) or not g0.endswith('시'): return None
    return (s[:2],g0)
C=collections.defaultdict(list); un=[]
for r in L:
    c=r['sggCd'][:5]
    if c not in name: un.append(c)
    k=city(c)
    if k: C[k].append(r)
print('못 붙은 코드',collections.Counter(un)); 
cp=collections.Counter()
for r in P:
    if ' ' in r['시군구'].strip(): continue
    k=city(r['행정기관코드'][:5])
    if k: cp[k]+=f(r['총인구'])
bc=[k for k in C if k[1]=='부천시'][0]; print('부천',len(C[bc]),cp[bc],'일반시',len(C))
grp=[k for k in C if .7*len(C[bc])<=len(C[k])<=1.3*len(C[bc])]; print(sorted((k[1],len(C[k])) for k in grp))
print('경계',sorted((k[1],len(v)) for k,v in C.items() if len(v) in(11,12,24,25)))
s=lambda k,c,h:sum(f(r[c]) for r in C[k] if h(r))
sets=[lambda r:True,lambda r:r['lbrryFndnMnbdNm']!='교육청',lambda r:r['lbrryFndnMnbdNm']=='지자체']
ind={'예산':lambda k,h:s(k,'utlzBkCnt',h)/s(k,'bgtAmt',h),'사서':lambda k,h:s(k,'utlzBkCnt',h)/s(k,'lbrjCnnmCnt',h),
'면적방문':lambda k,h:s(k,'ctmrCnt',h)/s(k,'fcar',h),'1인당':lambda k,h:s(k,'utlzBkCnt',h)/cp[k],
'인건비뺀':lambda k,h:s(k,'utlzBkCnt',h)/(s(k,'bgtAmt',h)-s(k,'lbctCt',h)),'직원':lambda k,h:s(k,'utlzBkCnt',h)/s(k,'empCnnmCnt',h)}
for t,g in ind.items():
    o=[]
    for h in sets:
        v={k:g(k,h) for k in grp}; r=1+sum(x>v[bc] for x in v.values()); near=sorted((x/v[bc]-1)*100 for k,x in v.items() if k!=bc); up=min([x for x in near if x>0],default=None); dn=max([x for x in near if x<=0],default=None); o.append((r,(r-1)*10,'위이웃%',up and round(up,1),'아래이웃%',dn and round(dn,1)))
    print(t,len(grp),o)
print('== C036 이웃 민감도: 비교군에서 한 시씩 뺄 때 / 행 폭')
def pos(g,h,grp):
    v={k:g(k,h) for k in grp}; r=1+sum(x>v[bc] for x in v.values()); return round((r-1)/(len(grp)-1)*100,1)
for lo,hi in((.7,1.3),(.6,1.4),(.75,1.25),(.8,1.2)):
    gg=[k for k in C if lo*18<=len(C[k])<=hi*18]; print(lo,hi,len(gg),{t:[pos(g,h,gg) for h in sets] for t,g in ind.items()})
lab=lambda p:'위' if p<100/3 else('가' if p<=200/3 else '아래')
for t,g in ind.items(): print('하나 빼기',t,[dict(collections.Counter(lab(pos(g,h,[k for k in grp if k!=d])) for d in grp if d!=bc)) for h in sets])
print('== 겹친 줄·끝자리')
ct=collections.Counter(r['instId'] for r in L); d=[r for r in L if ct[r['instId']]>1]
print('겹친 id',sum(v>1 for v in ct.values()),'빈 id',ct.get('',0),'같은 id 의 이름·값까지 같은 묶음',sum(len({(r['lbrryNm'],r['fcar'],r['utlzBkCnt']) for r in L if r['instId']==i})==1 for i,v in ct.items() if v>1),'비교군에 든 겹친 줄',sum(city(r['sggCd'][:5]) in grp for r in d))
print('이름+시군구+면적 겹침',sum(v-1 for v in collections.Counter((r['sggCd'],r['lbrryNm'],r['fcar']) for r in L).values()))
v=[ind['인건비뺀'](k,sets[2]) for k in grp]; b=ind['인건비뺀'](bc,sets[2]); print('인건비 뺀·지자체만, 부천 바로 아래 시와 차이%',max((x/b-1)*100 for x in v if x<b))
print('면적0 2관 사서>=기준',[S(r)>=base(r) for r in G if f(r['fcar'])==0])
