#!/usr/bin/env python3
"""검증원-4 (2026-12-23 13:21) — CM-13~17, C114-10, C117-03·04 를 주장 문장과 원천만 보고 다시 센다.
쓰는 법: python3 code/검증_1223_1321_4.py [p121|cm17|cm13|c114|c117]
연구원의 스크립트·결과 글은 보지 않고 짰다."""
import csv, hashlib, io, os, re, subprocess, sys, unicodedata
from collections import Counter, defaultdict
G='/home/claude/gov-lib-data'; T='model/시험/여러-도시-묻기'
def rd(p): return list(csv.DictReader(open(p,encoding='utf-8-sig',newline='')))
def num(x):
    try: return float(x)
    except ValueError: return None

def p121_docs():
    bad='작은도서관 학교도서관 위원회 기금 장애 점자 등록 장난감 이동도서관 기증'.split()
    D={}
    for r in rd(f'{G}/data/ordinance/index.csv'):
        n=r['자치법규명']
        if r['광역']=='경기도' and r['기초'] and r['기초'][0]!='_' and '도서관' in n and not any(b in n for b in bad):
            t=open(f"{G}/data/ordinance/text/{r['경로']}.md",encoding='utf-8').read()
            if t.startswith('---'): t=t.split('\n---',1)[1]
            D.setdefault(r['기초'],{})[re.sub(r'\s','',n)]=t
    return D
def articles(t):
    """본칙 조 번호 → 글(부칙 앞까지)"""
    t=re.split(r'(?m)^#+\s*부칙',t)[0]; out=defaultdict(str); cur=None
    for ln in t.split('\n'):
        m=re.match(r'[#\s*]*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*[(（]',ln)
        if m: cur=m[1]+('의'+m[2] if m[2] else '')
        if cur: out[cur]+=ln+'\n'
    return out
def p121_answer():
    V=rd(f'{T}/답/값표_검증원.csv'); A={}
    n=lambda r,k: num(r[k])
    def cnt(i,f): A[i]=(sum(1 for r in V if f(r)),set())
    def nm(i,f):
        s={r['곳'] for r in V if f(r)}; A[i]=(len(s),s)
    def mx(i,f):
        z={r['곳']:f(r) for r in V if f(r) is not None}; m=max(z.values()); A[i]=(m,{k for k in z if z[k]==m})
    K,H,P,E,Y,S,W='권수 합산 기간 연장 예약단서 연체만큼 기다림'.split()
    has=lambda r,k:n(r,k) is not None
    cnt(1,lambda r:has(r,K)); mx(2,lambda r:n(r,K)); nm(3,lambda r:n(r,K)==5); cnt(4,lambda r:n(r,K)==7)
    cnt(5,lambda r:has(r,K) and n(r,K)>=10); nm(6,lambda r:not has(r,K)); cnt(7,lambda r:has(r,H)); nm(8,lambda r:n(r,H)==30)
    nm(9,lambda r:has(r,K) and has(r,H) and n(r,H)>=4*n(r,K)); cnt(10,lambda r:has(r,P)); nm(11,lambda r:has(r,P) and n(r,P)!=14)
    mx(12,lambda r:n(r,P)+n(r,E) if has(r,P) and has(r,E) else None); cnt(13,lambda r:n(r,E)==7)
    nm(14,lambda r:not has(r,E) and r[E]!='-'); nm(15,lambda r:r[E]=='-'); cnt(16,lambda r:r[Y]=='Y')
    nm(17,lambda r:has(r,E) and r[Y]!='Y'); cnt(18,lambda r:r[S]=='Y'); nm(19,lambda r:r[S]!='Y'); nm(20,lambda r:has(r,W)); mx(21,lambda r:n(r,W))
    cnt(22,lambda r:has(r,K) and n(r,K)>=10 and n(r,E)==7 and r[S]=='Y'); nm(23,lambda r:n(r,K)==7 and has(r,W))
    nm(24,lambda r:has(r,K) and n(r,K)>=10 and r[S]!='Y')
    z=sorted(n(r,K) for r in V if has(r,K)); m=len(z)//2; A[25]=((z[m] if len(z)%2 else (z[m-1]+z[m])/2),set())
    return A
def p121():
    V=rd(f'{T}/답/값표_검증원.csv'); print('값 표',len(V),{k:dict(Counter(r[k] for r in V)) for k in V[0] if k!='곳'})
    A=p121_answer(); J={int(r['번호']):r for r in rd(f'{T}/답/정답_1223_1221.csv')}
    sp=lambda s:{x.strip() for x in s.split(';') if x.strip()}
    print('내 답과 정답 파일이 다른 물음',[i for i in A if A[i][0]!=num(J[i]['값']) or A[i][1]!=sp(J[i]['이름'])])
    Q={int(r['번호']):r for r in rd(f'{T}/꾸러미/문항.csv')}; D=p121_docs(); print('곳',len(D),'문서',sum(map(len,D.values())))
    for w in '가나다':
        R={int(r['번호']):r for r in rd(f'{T}/답/답_{w}.csv')}; ok=0; tot=fake=miss=0
        for i,q in Q.items():
            r=R[i]; v=num(r['값'])==A[i][0]; s=sp(r['이름'])==A[i][1]; k=q['답의 꼴']
            good=v if k=='수' else s if k=='이름' else v and s; ok+=good
            if not good: print(w,i,'틀림',r,A[i])
            if q['근거']!='예': 
                if r['근거']: print(w,i,'묻지 않은 근거')
                continue
            seen=set()
            for c in filter(None,(r['근거'] or '').split(';')):
                tot+=1; g,d,a=[x.strip() for x in c.split('|')]; seen.add(g)
                t=articles(D.get(g,{}).get(re.sub(r'\s','',d),'')).get(re.sub(r'제|조|\s','',a))
                if not t or not any(x in t for x in q['낱말'].split(';')): fake+=1; print(w,i,'헛근거',c)
            miss+=len(sp(r['이름'])-seen)
        print(w,'맞음',ok,'/',len(Q),'근거',tot,'헛근거',fake,'빠짐',miss)
def cm17():
    def h(p,f=lambda rows:rows):
        rows=f(list(csv.reader(open(p,encoding='utf-8-sig',newline='')))); b=io.StringIO(newline=''); csv.writer(b,lineterminator='\r\n').writerows(rows)
        return hashlib.sha256(b.getvalue().encode()).hexdigest(),len(rows),len(rows[0])
    def f(rows):
        for r in rows:
            if r[0]=='25': r[1]='7.0'
        return rows
    fp=open(f'{T}/꾸러미/정답-지문.txt',encoding='utf-8').read()
    for p,g in((f'{T}/답/값표_검증원.csv',lambda x:x),(f'{T}/답/정답_1223_1221.csv',f)):
        x=h(p,g); print(p,x,'지문과 같음' if x[0] in fp else '다름')
C0='35e515599d896f8f1401bb7e462fb910506e0d70'
def sh(*a): return subprocess.run(['git','-c','core.quotepath=off',*a],capture_output=True,text=True,check=True).stdout
def ledger(c):
    import yaml
    L=getattr(yaml,'CSafeLoader',yaml.SafeLoader); out={}; dup=[]; n=0
    for f in sh('ls-tree','--name-only',c,'lab/claims/').split('\n'):
        if not f.endswith('.yaml'): continue
        t=sh('show',f'{c}:{f}')
        try: d=yaml.load(t,Loader=L)
        except yaml.YAMLError: d=None
        if isinstance(d,dict): d=next((v for v in d.values() if isinstance(v,list)),[])
        if d is None:  # yaml 로 못 읽으면 줄로 읽는다
            d=[]
            for m in re.finditer(r'(?ms)^\s*- id:\s*(\S+)(.*?)(?=^\s*- id:|\Z)',t):
                s=re.search(r'(?m)^\s*상태:\s*(.*)$',m[2]); d.append({'id':m[1],'상태':s[1] if s else ''})
        for r in d:
            if not isinstance(r,dict) or 'id' not in r: continue
            n+=1; k=str(r['id']).strip(); st=re.split(r'[\s(|,·—:]',str(r.get('상태') or '').strip(' "\''))[0]
            if k in out: dup.append(k)
            out[k]=st
    return out,n,dup
def cm13():
    N=rd('model/시험/처음-문장-다시-묻기/표_1223_1221.csv'); O={r['번호']:r for r in rd('model/시험/처음-문장-다시-묻기/표.csv')}
    print(len(N),len({r['번호'] for r in N}),[dict(Counter(r[k] for r in N)) for k in('상태','값','잡은_이')])
    for r in N:
        d={k:(O[r['번호']][k],r[k]) for k in O[r['번호']] if O[r['번호']][k]!=r[k]}
        if d: print(r['번호'],d,r['고친_칸'])
    L,n,_=ledger('b7cd037'); s={k for k,v in L.items() if v in('대체됨','철회')}; print('b7cd037',n,Counter(L.values()),'표와 같은 번호',s=={r['번호'] for r in N},all(L[r['번호']]==r['상태'] for r in N))
    L,n,dup=ledger(C0); print('35e5155',n,Counter(L.values()),'겹친 번호',dup)
    X={k:v for k,v in L.items() if v in('대체됨','철회','불일치')}
    E={r['번호']:r for r in rd('model/시험/거른-기록/표_1223_1221.csv')}; P={r['번호']:r['잡은_이'] for r in N}
    print(len(X),'표 번호 같음',set(X)==set(E),Counter(r['잡은_이_눈'] for r in E.values()),'108줄이 두 표에서 다른 것',[k for k in P if P[k]!=E[k]['잡은_이_눈']])
    new=set(X)-set(P); print('새 줄',{k:(X[k],E[k]['잡은_이_눈']) for k in sorted(new)})
    cs=sh('log','--first-parent','--format=%H',C0,'--','lab/claims').split(); ever={}
    for c in reversed(cs):
        for k,v in ledger(c)[0].items():
            if k in X and v=='확인': ever.setdefault(k,c[:7])
    print('커밋',len(cs),'확인이었던 줄',len(ever),Counter(E[k]['잡은_이_눈'] for k in ever)); print(sorted((E[k]['잡은_이_눈'],k,c) for k,c in ever.items()))
def c114():
    C='c2c1036218bd6cb238fbed4b1db66aca16b05b35'
    g=lambda c:subprocess.run(['git','-C',G,'rev-parse',c+':data/ordinance'],capture_output=True,text=True).stdout.strip()[:8]
    print('폴더 해시',g(C),g('HEAD'))
    NO=r'제\s*(\d+)\s*조(?:\s*의\s*(\d+))?'
    dire=re.compile(r'(?<![가-힣])[「『｢]?\s*도서관법\s*[」』｣]?\s*(시행령)?\s*[」』｣]?\s*(?:[(（][^)）]{0,40}[)）])?\s*'+NO)
    ab=re.compile(r'(?<![가-힣「])(법|영|시행령)\s*'+NO)
    q='[“”"\'‘’「」]?'
    dl=re.compile(r'도서관법\s*[」』｣]?\s*[(（]\s*이하\s*'+q+r'\s*법\s*'+q+r'\s*이?라')
    dy=re.compile(r'도서관법\s*[」』｣]?\s*시행령\s*[」』｣]?\s*[(（]\s*이하\s*'+q+r'\s*(?:영|시행령)\s*'+q+r'\s*이?라')
    rows=rd(f'{G}/data/ordinance/index.csv'); K=set(); odd=[]; near=[]; lost=Counter()
    for r in rows:
        t=open(f"{G}/data/ordinance/text/{r['경로']}.md",encoding='utf-8-sig').read()
        t=re.sub(r'\A---\n.*?\n---[^\n]*\n','',t,count=1,flags=re.S); t=re.split(r'(?m)^#+\s*부칙',t,maxsplit=1)[0]
        arts=[]
        for ln in t.split('\n'):
            m=re.match(r'[#\s]*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*[(（]([^)）]*)[)）]',ln)
            if m: arts.append([(m[1],m[2] or ''),m[3],ln[m.end():]])
            elif arts: arts[-1][2]+='\n'+ln
        cl=lambda x:re.sub(r'\s+',' ',re.sub(r'\[[^\]]*\]','',re.sub(r'<[^>]*>','',x)))
        for a in arts: a[2]=cl(a[2])
        full=' '.join(a[1]+' '+a[2] for a in arts); L,Y=bool(dl.search(full)),bool(dy.search(full))
        got=set(); drop=set()
        for no,_,b in arts:
            for m in dire.finditer(b): got.add((r['원천주소'],no,'영' if m[1] else '법',(m[2],m[3] or '')))
            for m in ab.finditer(b):
                if b[:m.start()].rstrip().endswith('같은'): continue
                k='법' if m[1]=='법' else '영'
                (got if (L if k=='법' else Y) else drop).add((r['원천주소'],no,k,(m[2],m[3] or '')))
        K|=got
        m=dl.search(full) or dy.search(full)
        if m and re.search(r'이하\s*[”’」]',m[0]): odd.append((r['기초'],r['자치법규명'],m[0],len(got)))
        # 따로 봄: 도서관법을 부르며 줄임말도 쓰는데 정하기 규칙에는 안 걸린 법규
        if drop and '도서관법' in full:
            x=re.findall(r'도서관법.{0,45}?이하.{0,20}',full)
            if x: near.append((r['광역'],r['기초'],r['자치법규명'],sorted(Counter(d[2] for d in drop).items()),x))
            for d in drop: lost[d[2]]+=1
    c=Counter(k[2] for k in K); print('법규',len(rows),len({r['원천주소'] for r in rows}),'인용',len(K),dict(c),'부르는 법규',len({k[0] for k in K}))
    print('뒤집힌 따옴표로 연 정하기',odd); print('정하기가 안 잡혔는데 법·영 제N조가 있는 법규(도서관법 부름)',dict(lost),'그 가운데 이하 꼴',len(near))
    for x in near: print('  ',x)
SD='''서울특별시 서울|부산광역시 부산|대구광역시 대구|인천광역시 인천|광주광역시 광주|대전광역시 대전|울산광역시 울산|세종특별자치시 세종|경기도 경기|강원특별자치도 강원|강원도 강원|충청북도 충북|충청남도 충남|전북특별자치도 전북|전라북도 전북|전라남도 전남|경상북도 경북|경상남도 경남|제주특별자치도 제주'''
def c117():
    C='c2c1036218bd6cb238fbed4b1db66aca16b05b35'; O='56124fd99595f7bb2491706bf463c19e0549af55'
    def rg(c,p):
        t=subprocess.run(['git','-C',G,'show',f'{c}:{p}'],capture_output=True,check=True).stdout.decode('utf-8-sig')
        return list(csv.DictReader(io.StringIO(t,newline='')))
    S=dict(x.split() for x in SD.split('|')); long=defaultdict(list)
    for a,b in S.items(): long[b].append(a)
    def fl(x):
        try: v=float(str(x).replace(',','').strip())
        except ValueError: return None
        return v if v>=10 else None
    def sg(sd,x):
        if sd=='세종': return '세종시'
        w=(x or '').split(); w=w[0] if w else ''
        m=re.match(r'(.+?시).+구$',w); return m[1] if m else w
    def strip(n,sd,g):
        n=re.sub(r'\([^()]*\)|\[[^\[\]]*\]','',unicodedata.normalize('NFKC',n or '')); n=''.join(c for c in n if c.isalnum())
        A=long.get(sd,[])+[g,'시립','구립','군립','도립']+([g[:-1]] if len(g)>=3 else [])+[sd+'시',sd+'도']; B=['시립','구립','군립','도립','립']
        while True:
            o=n
            for P,k in((A,4),(B,3)):
                for p in P:
                    if p and n.startswith(p) and len(n)-len(p)>=k: n=n[len(p):]
            if n==o: return n
    def ck(r):
        w=(r['instAddr'] or '').split()+['','']; sd=S.get(w[0],w[0][:2]); g=sg(sd,w[1]); return sd,g,strip(r['lbrryNm'],sd,g)
    def bk(r):
        sd=S.get(r['시도'],r['시도'][:2]); g=sg(sd,r['시군구']); return sd,g,strip(r['이름'],sd,g)
    a=rg(C,'data/chongram-lib/list.csv'); b=rg(O,'data/chongram-lib/list.csv'); d=rg(C,'data/building/library_building.csv')
    print('줄',len(a),len(b),len(d),Counter(r['crtrYr'] for r in a),Counter(r['crtrYr'] for r in b))
    def uniq(R,key):
        D=defaultdict(list)
        for r in R: D[key(r)].append(r)
        return {k:v[0] for k,v in D.items() if len(v)==1}
    ka,kb,kd=uniq(a,ck),uniq(b,ck),uniq(d,bk); ic=Counter(r['instId'].strip() for r in b); ib={r['instId'].strip():r for r in b}
    print('하나뿐인 열쇠',len(ka),len(kb),len(kd))
    def old(k,r):
        i=r['instId'].strip()
        if i and ic[i]==1: return fl(ib[i]['fcar'])
        if i and ic[i]>1 and 좁게: return None  # '그런 instId'를 '같은 번호'로 읽을 때
        return fl(kb[k]['fcar']) if k in kb else None
    df=lambda x,y:abs(x-y)/max(x,y)
    for 좁게 in(False,True):
        print('그런 instId = ','같은 번호' if 좁게 else '하나뿐인 번호')
        g0=Counter()
        for k,r in ka.items():
            i=r['instId'].strip(); x,y=fl(r['fcar']),old(k,r)
            g0[('번호 빔' if not i else '옛 판에 '+str(min(ic[i],2)), '가 있음' if x else '가 없음','나 있음' if y else '나 없음','열쇠 이어짐' if k in kb else '열쇠 없음')]+=1
        print('가-나 잇기',dict(g0))
        R=Counter(); n=big=0; edge=[]
        for k,r in ka.items():
            x,y=fl(r['fcar']),old(k,r)
            if x and y:
                n+=1; big+=df(x,y)>.05
            z=fl(kd[k]['연면적㎡']) if k in kd else None
            if not(x and y and z): continue
            p={'다':df(x,y),'나':df(x,z),'가':df(y,z)}; v=p.values()
            if all(t<=.01 for t in v): c='셋 다 같음'
            elif any(.01<t<=.05 for t in v): c='모호'
            elif all(t>.05 for t in v): c='셋 다 다름'
            elif sum(t<=.01 for t in v)==1: c=min(p,key=p.get)+' 홀로'
            else: c='모호'
            R[c]+=1
        print('C117-03',sum(R.values()),dict(R),'총람 칸 홀로',R['가 홀로']+R['나 홀로']); print('C117-04',n,big)
if __name__=='__main__':
    for a in sys.argv[1:] or ['p121','cm17','cm13','c114','c117']: print('##',a); globals()[a]()
