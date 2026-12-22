# 검증원 1: C049-11 을 문장만 보고 다시 계산
import pandas as pd,re,sys
sys.path.insert(0,'/home/claude/lib-innovator/code')
import importlib.util
sp=importlib.util.spec_from_file_location('v','/home/claude/lib-innovator/code/검증_1021_1.py'); v=importlib.util.module_from_spec(sp); sp.loader.exec_module(v)
D,_=v.ruleD(['공공도서관','어린이도서관']); K=D[D.sd=='경기도'].reset_index(drop=True); print('경기',len(K))
def hm(s): 
    m=re.match(r'^(\d\d):(\d\d)$',s); return int(m[1])*60+int(m[2]) if m else None
def op(o,c):
    o,c=hm(o),hm(c); return bool(o is not None and c and o<=1200<c)
K['e']=[op(a,b) for a,b in zip(K.WEEKDAY_OPER_OPEN_HHMM,K.WEEKDAY_OPER_COLSE_HHMM)]; print('20시',K.e.sum())
G=pd.read_csv('/home/claude/pub/gov-lib-data/data/gg/TBGGIBLLBR/list.csv',dtype=str,keep_default_na=False,encoding='utf-8-sig')
def n1(s):
    p=None
    while p!=s: p=s; s=re.sub(r'\([^()]*\)','',s)
    return re.sub(r'\s','',s)
def n2(s,sg):
    s=n1(s); p=None
    while p!=s:
        p=s
        for a in(sg,sg[:-1],'시립','군립'):
            if a and s.startswith(a): s=s[len(a):]; break
    return re.sub('도서관$','',s)
def link(once=False):
    L={}
    def step(f,LV):
        ks=[i for i in K.index if i not in L]; gs=[j for j in G.index if j not in set(L.values())]
        c=[(i,j) for i in ks for j in gs if K.sg[i]==G['시군구'][j] and f(i,j)]
        ci=pd.Series([a for a,b in c]).value_counts(); cj=pd.Series([b for a,b in c]).value_counts()
        for i,j in c:
            if ci[i]==1 and cj[j]==1: L[i]=j; lv[i]=LV
    lv={}
    a1=K.LBRRY_NM.map(n1); b1=G.LIBRRY_NM.map(n1)
    a2=[n2(x,s) for x,s in zip(K.LBRRY_NM,K.sg)]; b2=[n2(x,s) for x,s in zip(G.LIBRRY_NM,G['시군구'])]
    step(lambda i,j:a1[i]==b1[j],'가'); step(lambda i,j:a2[i]==b2[j] and a2[i]!='','나')
    step(lambda i,j:len(a2[i])>1 and len(b2[j])>1 and (a2[i] in b2[j] or b2[j] in a2[i]),'다')
    return L,lv
L,lv=link(); print('이음',len(L),pd.Series(lv).value_counts().to_dict())
for i in K.index:
    if i not in L: print('  못이음',K.sg[i],K.LBRRY_NM[i],K.e[i])
print([ (K.LBRRY_NM[i],G.LIBRRY_NM[j]) for i,j in L.items() if lv[i]!='가'])
SIDE='어린이|아동|유아|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|일반열람실'
T=r'(\d{1,2})\s*(?::\s*(\d{2})|시)'; R=re.compile(T+r'\s*[~\-]\s*'+T)
DAY=re.compile(r'평일|주말|공휴일|휴일|매일|연중|[월화수목금토일]요일|[월화수목금토일]\s*[~\-/ㆍ·,]\s*[월화수목금토일](?:요일|(?![가-힣]))|토일|(?<![가-힣])[토일](?=\)|\s|,|:)')
def wk(w):
    if '평일' in w or w in('매일',): return True
    if '휴일' in w or w in('주말','연중','토일','토요일','일요일','토','일'): return False
    d='월화수목금토일'; q=[c for c in w if c in d]
    if re.search(r'[~\-]',w): return d.index(q[0])<5
    return any(d.index(c)<5 for c in q)
def ranges(t):
    out=[]; ms=list(R.finditer(t)); prev=0; day=None
    for k,m in enumerate(ms):
        seg=t[prev:m.start()]
        # 요일: 앞의 가장 가까운 요일 말(앞 범위 앞쪽까지 거슬러), 이어 붙은 '평일, 주말'은 한 말로 봄
        ds=list(DAY.finditer(t[:m.start()]))
        w=True
        if ds:
            g=[ds[-1]]
            for x in reversed(ds[:-1]):
                if re.fullmatch(r'\s*(,|/|ㆍ|및|·)?\s*',t[x.end():g[0].start()]): g.insert(0,x)
                else: break
            w=any(wk(x.group()) for x in g)
        a=re.match(r'\s*\(((?:[^()]|\([^()]*\))*)\)?',t[m.end():])
        room=a.group(1) if a else seg
        s=int(m[1])*60+int(m[2] or 0); e=int(m[3])*60+int(m[4] or 0)
        out.append((w,s,e,room,bool(a))); prev=m.end()+(a.end() if a else 0)
    return out
def judge(t,side,split=r'[,/·ㆍ]'):
    r=ranges(t)
    if not r: return None
    for w,s,e,room,a in r:
        if w and s<=1200<e:
            q=[x for x in re.split(split,room) if DAY.sub('',x).strip(' :()-및')] 
            if not q or any(not re.search(side,x) for x in q): return True
    return False
G['a']=[judge(x,SIDE) for x in G.RECSROOM_OPEN_TM_INFO]; G['b']=[judge(x,'일반열람실') for x in G.RECSROOM_OPEN_TM_INFO]
G['a콤마만']=[judge(x,SIDE,',') for x in G.RECSROOM_OPEN_TM_INFO]; G['a통째']=[judge(x,SIDE,'\x00') for x in G.RECSROOM_OPEN_TM_INFO]
G['any']=[None if not ranges(x) else any(s<=1200<e for w,s,e,_,_ in ranges(x)) for x in G.RECSROOM_OPEN_TM_INFO]
# 눈으로 323줄을 읽어 정한 것: 끝이 20시를 넘는 평일 시각이 있지만 곁방뿐인 줄
eye={17,144,179,208,255,272}
G['눈']=[None if x is None else bool(x and j not in eye) for j,x in G['any'].items()]
print('못읽음',G[G.a.isna()].LIBRRY_NM.to_list()); print('눈≠규칙',[(j,G.LIBRRY_NM[j],G.RECSROOM_OPEN_TM_INFO[j]) for j in G.index if G.a[j]!=G['눈'][j] and not(G.a[j] is None)])
print('이름 넣은 글자나눔 차이',[G.LIBRRY_NM[j] for j in G.index if G.a[j]!=G['a콤마만'][j]],[G.LIBRRY_NM[j] for j in G.index if G.a[j]!=G['a통째'][j]].__len__())
for c in['a','b','눈','a콤마만','a통째']: K[c]=[G[c][L[i]] if i in L else None for i in K.index]
def show(d,t):
    r=d[d.a.notna()]; print(t,len(d),'읽음',len(r),{c:(int((r[c]==True).sum()),round((r[c]==True).mean()*100,1)) for c in['a','b','눈','a콤마만','a통째']})
E=K[K.e]; show(E,'20시 여는'); print([(K.sg[i],K.LBRRY_NM[i],lv[i],G.RECSROOM_OPEN_TM_INFO[L[i]][:70]) for i in E.index if E.a[i]==False])
B=K[K.sg=='부천시']; print('부천',len(B),B.index.isin(list(L)).sum()); show(B[B.e],'부천20')
# P041 명단
P='/home/claude/lib-innovator/lab/board/P041/'
o=pd.read_csv(P+'P041_조례_맞대기_명단_D.csv',dtype=str,keep_default_na=False,encoding='utf-8-sig'); print(o['판정'].value_counts().to_dict())
o=o[o['판정'].isin(['열람실과 같음','폐관만 열람실'])]; s1={(a,b,c) for a,b,c in zip(o['시도'],o['시군구'],o['표준_이름'])}
r=pd.read_csv(P+'P041_맞대기_명단_D.csv',dtype=str,keep_default_na=False,encoding='utf-8-sig'); r=r[r['판']=='느슨']
c=[x.split('-')[1].replace(':','')==y.split('-')[1][:4] if '-' in x and '-' in y else False for x,y in zip(r['표준_평일'],r['열람실자료_평일'])]
r=r[c]; r['시군구']=[re.sub('^경기도 ','',x) for x in r['시군구']]; s2={(a,b,c) for a,b,c in zip(r['시도'],r['시군구'],r['표준_이름'])}
k=[(a,b,c) for a,b,c in zip(K.CTPRVN_NM,K.SIGNGU_NM,K.LBRRY_NM)]
K['p1']=[x in s1 for x in k];K['p2']=[x in s2 for x in k]
print('경기 명단',sum(x[0]=='경기도' for x in s1),K.p1.sum(),sum(x[0]=='경기도' for x in s2),K.p2.sum())
show(K[K.e&(K.p1|K.p2)],'열람실 증거'); 
print(pd.crosstab(K.e, K['눈'].astype(str)))

k2={(x[1].split()[0] if x[1] else '',x[2]) for x in s2 if x[0]=='경기도'}
print('p2 안맞음',[x for x in s2 if x[0]=='경기도' and x not in set(k)][:15])
z=K[K.e&(K.p1|K.p2)]; print('증거 줄 중 못이음',z[z.a.isna()].LBRRY_NM.to_list(),'닫힘',z[z.a==False].LBRRY_NM.to_list())
print('명단별',[(c,len(K[K.e&K[c]]),K[K.e&K[c]].a.value_counts().to_dict()) for c in('p1','p2')])
r2=K[K.e]; print('이은 단계별 못이음 뺀 수',r2['눈'].isna().sum(), [K.LBRRY_NM[i] for i in r2.index if r2.a[i] is None and i in L])
# 20시에 끝나는 방(20:00 폐관)은 닫힘으로 침: 그런 관 수

def noname(t):
    r=[x for x in ranges(t) if x[0] and x[1]<=1200<x[2]]
    return not any([y for y in re.split(r'[,/·ㆍ]',DAY.sub('',x[3])) if re.search('[가-힣]',re.sub('자료실|열람실|하절기|동절기|및|법정|외','',y))] for x in r)
o=[L[i] for i in K[K.e&(K.a==True)].index]; nn=[j for j in o if noname(G.RECSROOM_OPEN_TM_INFO[j])]
z=lambda s:re.sub(r'\s','',s)
print('214 중 방 이름 없는 글',len(nn),'그중 열람실 글과 똑같음',sum(z(G.RECSROOM_OPEN_TM_INFO[j])==z(G.READROOM_OPEN_TM_INFO[j]) for j in nn)); print([(G.LIBRRY_NM[j],G.RECSROOM_OPEN_TM_INFO[j][:40],G.READROOM_OPEN_TM_INFO[j][:40]) for j in nn])
# 글자대로: 요일 말은 바로 앞 하나만(이어 붙은 '평일, 휴일'을 묶지 않음)
def near(t):
    r=ranges(t)
    if not r: return None
    for m,(w,s_,e,room,a) in zip(R.finditer(t),r):
        ds=list(DAY.finditer(t[:m.start()])); w=wk(ds[-1].group()) if ds else True
        if w and s_<=1200<e:
            q=[x for x in re.split(r'[,/·ㆍ]',room) if DAY.sub('',x).strip(' :()-및')]
            if not q or any(not re.search(SIDE,x) for x in q): return True
    return False
q=[(L[i],near(G.RECSROOM_OPEN_TM_INFO[L[i]])) for i in K[K.e].index if i in L]; print('요일 말 하나만',sum(b==True for a,b in q),[G.LIBRRY_NM[a] for a,b in q if b!=G.a[a]])
def last(t):
    o=[]
    for w,s_,e,room,a in ranges(t) or []:
        q=[x for x in re.split(r'[,/·ㆍ]',room) if DAY.sub('',x).strip(' :()-및')]
        if w and (not q or any(not re.search(SIDE,x) for x in q)): o.append(e)
    return max(o) if o else None
c=[(last(G.RECSROOM_OPEN_TM_INFO[L[i]]),hm(K.WEEKDAY_OPER_COLSE_HHMM[i])) for i in K[K.e&(K.a==True)].index]
print('214 중 자료실 끝=표준 폐관',sum(a==b for a,b in c),'자료실이 먼저 닫음',sum(a<b for a,b in c),'늦음',sum(a>b for a,b in c))
print(pd.Series([(a//60,b//60) for a,b in c if a<b]).value_counts().to_dict())
