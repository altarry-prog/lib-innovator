"""C044-08 (가) 독립 재계산(검증원). 규칙 D 는 C044-08 문장대로(2단계 시군구 포함, 3단계 예외 없음)."""
import csv,sys,importlib.util,os
from collections import defaultdict
H=os.path.dirname(os.path.abspath(__file__)); R=sys.argv[1] if len(sys.argv)>1 else '/home/claude'
sp=importlib.util.spec_from_file_location('v',H+'/검증_0621_C041-15.py'); v=importlib.util.module_from_spec(sp); sp.loader.exec_module(v)
def clean(L):
    a=v.dedup(L,lambda r:(v.key(r),v.nm(r)))
    a=v.dedup(a,lambda r:None if v.k2(r) is None else (v.key(r),v.k2(r)))
    return v.dedup(a,lambda r:v.k3(r,False))
T={r['꼴']:r for r in csv.DictReader(open(H+'/../lab/board/P044/휴관일_풀기표_v1.csv',encoding='utf-8-sig'))}
pop=defaultdict(int)
for r in csv.DictReader(open(R+'/gov-lib-data/data/population/by_sigungu_202512.csv',encoding='utf-8-sig')):
    s=r['시군구']
    if ' ' in s: continue
    if r['시도']=='인천광역시' and s in('중구','동구'): s='중구+동구'
    pop[r['시도'],s]+=int(r['총인구'])
def run(L):
    g=defaultdict(list); miss=0
    for r in L: g[v.key(r)].append(r); miss+=r['CLOSE_DAY'] not in T
    b={k:x for k,x in g.items() if len(x)>=3}
    print('관',len(L),'시군구',len(g),'3관+',len(b),'관',sum(map(len,b.values())),'풀기표에 없는 꼴',miss,'인구표에 없는 시군구',[k for k in b if k not in pop])
    for d in '월화수목금':
        h=[k for k,x in b.items() if all(d in T[r['CLOSE_DAY']]['매주 요일'] for r in x)]
        u=[k for k,x in b.items() if all(d in T[r['CLOSE_DAY']]['매주 요일']+T[r['CLOSE_DAY']]['일부 주 요일'] for r in x)]
        print(d,'(가)',len(h),sum(len(b[k]) for k in h),sum(pop[k] for k in h),'(다)',len(u),sum(len(b[k]) for k in u),sum(pop[k] for k in u))
        if d=='월': M=h
    return b,M
b,M=run(clean(v.P))
# 풀기표를 안 믿고 원문 글자로 다시 봄: 30곳 관의 휴관일 원문 갈래
from collections import Counter
print(Counter(r['CLOSE_DAY'] for k in M for r in b[k]).most_common())
print(sorted(' '.join(k) for k in M))
# 원문만 보고 매주 월요일 휴관을 따로 읽어 풀기표와 맞대기(간단 규칙: 'N월'·'째'·격주 꼴 빼고 '월'이 요일로 나옴)
import re
def mon(t):
    t=re.sub(r'\d+\s*월|격월|매월|매달|월\s*\d+회|정월','',t)
    if re.search(r'째|째주|격주|첫|마지막|\d\s*,\s*\d|주\s*월|\d주',t.replace('매주','')): return None
    return '월' in t
C=clean(v.P); diff=Counter(); amb=0
for r in C:
    a=mon(r['CLOSE_DAY'])
    if a is None: amb+=1
    elif a!=('월' in T[r['CLOSE_DAY']]['매주 요일']): diff[r['CLOSE_DAY']]+=1
print('원문 따로 읽기: 보류',amb,'어긋남',diff.most_common(20))
# (나) 같은 주 같은 요일
def wks(r,d):
    t=T[r['CLOSE_DAY']]
    if d in t['매주 요일']: return set(range(1,6))
    if d not in t['일부 주 요일']: return set()
    for p in t['일부 주 몇째 주'].split():
        a,x=p.split(':')
        if a==d:
            if x=='모름': return set(range(1,6))
            o=set()
            for y in x.split('·'): o|={4,5} if y=='L' else {int(y)}
            return o
    return set(range(1,6))
for d in '월화수목금':
    h=[k for k,x in b.items() if set.intersection(*[wks(r,d) for r in x])]
    print('(나)',d,len(h),sum(len(b[k]) for k in h),sum(pop[k] for k in h))
