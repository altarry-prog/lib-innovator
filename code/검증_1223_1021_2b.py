"""검증원-2 (2026-12-23 10:21) C117-01·02: 이름 떼는 법을 바꿔 가며 셈이 얼마나 흔들리나. 쓰는 법: python3 code/검증_1223_1021_2b.py <총람 2023판 list.csv>"""
import importlib.util,sys,itertools,re,unicodedata
from collections import *
sp=importlib.util.spec_from_file_location('v',__file__.replace('_2b.py','_2.py'));v=importlib.util.module_from_spec(sp);sp.loader.exec_module(v)
ga,na,da=v.rd(v.GL/'chongram-lib/list.csv'),v.rd(sys.argv[1]),v.rd(v.GL/'building/library_building.csv')
FND=('시립','구립','군립','도립','립')
def nm(s,sd,sg,o):
    short,rep,minl,sdlong,emptyback=o
    s=unicodedata.normalize('NFKC',s); s=re.sub(r'\([^()]*\)','',s); s=''.join(c for c in s if c.isalnum())
    A=[k for k,x in v.LONG.items() if x==sd] if sdlong else []
    A+= [sd]; 
    if sdlong==2: A+=[sd+'시',sd+'도']
    B=[sg] if sg else []
    if short and len(sg)>2: B.append(sg[:-1])
    A.sort(key=len,reverse=True)
    def cut(s,P):
        for p in P:
            if p and s.startswith(p) and len(s)-len(p)>=minl: return s[len(p):]
        return s
    if rep==0: return cut(cut(cut(s,A),B),FND)
    if rep==1:
        while True:
            t=cut(cut(s,A),B)
            if t==s: break
            s=t
        return cut(s,FND)
    while True:
        t=cut(cut(cut(s,A),B),FND)
        if t==s: return s
        s=t
def run(o,sej):
    def kk(sd,sg,n): return (sd, sg if (sej or sd!='세종') else '', nm(n,sd,'' if sd=='세종' else sg,o))
    def ck(r):
        w=r['instAddr'].split(); sd=v.LONG.get(w[0],w[0]) if w else ''; return kk(sd,w[1] if len(w)>1 else '',r['lbrryNm'])
    def dk(r): sd=v.LONG.get(r['시도'],r['시도']); return kk(sd,r['시군구'].split()[0],r['이름'])
    def U(rows,f):
        c=Counter(map(f,rows)); return {f(r):r for r in rows if c[f(r)]==1},len(c)
    gu,gn=U(ga,ck);nu,_=U(na,ck);du,_=U(da,dk);iu,_=U(na,lambda r:r['instId'].strip()); iu.pop('',None)
    T=Counter();n=d=0
    for k,r in gu.items():
        b=iu.get(r['instId'].strip()) or nu.get(k)
        if not b: continue
        x,y=v.num(r['fcar']),v.num(b['fcar'])
        if not(x and y): continue
        n+=1; d+=v.kd(x,y)=='다'
        z=v.num(du[k]['연면적㎡']) if k in du else None
        if z:
            s=v.kd(x,y)+v.kd(x,z)+v.kd(y,z); T['모' if '모' in s else s]+=1
    return gn,len(gu),n,d,sum(T.values()),tuple(T[s] for s in('같같같','같다다','다같다','다다같','다다다','모'))
R=defaultdict(list)
for sej in (0,1):
  for o in itertools.product((0,1),(0,1,2),(0,1,2,3,4),(0,1,2),(0,)): R[run(o,sej)].append((sej,)+o[:4])
for k,x in sorted(R.items(),key=lambda t:abs(t[0][2]-1206)+abs(t[0][4]-669)): print(k,len(x),x[:3])
