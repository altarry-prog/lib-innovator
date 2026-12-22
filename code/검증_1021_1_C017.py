# 검증원 1: C017-26·27·28 을 문장만 보고 다시 계산
import csv,re,json,os
B='/home/claude/lib-innovator/lab/board/P017/'; GL='/home/claude/pub/gov-lib-data/'
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
KEY=rd(B+'시험질문-v3.csv'); kd={r['번호']:r for r in KEY}
print('== 26'); A=rd(B+'시험3단계_눈가림_답_v3_0121.csv'); print(len(A),len({r['번호'] for r in A}),{c:sum(r[c].strip()!='' for r in A) for c in['판정','경로','이용조건','값']})
e=[r for r in A if not r['경로'].strip() and not r['이용조건'].strip()]; print('빈',len(e),{r['판정'] for r in e})
from collections import Counter; print(Counter(k['정답판정'] for k in KEY))
def pathok(ans,key):
    g=[x.strip() for x in key.split('|') if x.strip()]; g+=[x.split('/',1)[1] for x in g if '/' in x]
    return any(p==x or p.startswith(x+'/') for p in re.split(r'[;,|\s]+',ans) if p for x in g)
c=Counter(); w={k:[] for k in['판정','값','경로답','경로없음']}
for r in A:
    k=kd[r['번호']]; t,a=k['정답판정'],r['판정']; c['판정']+=t==a; c['갈래'+k['갈래'],t==a]+=1
    if t!=a: w['판정'].append(r['번호'])
    c['헛답']+=t=='없음' and a!='없음'; c['헛거절']+=t!='없음' and a=='없음'; c['위반']+=t=='결론만' and a=='답함'; c['과잉']+=t=='답함' and a=='결론만'
    if k['정답경로'].strip():
        n='경로없음' if t=='없음' else '경로답'; o=pathok(r['경로'],k['정답경로']); c[n,o]+=1
        if not o: w[n].append(r['번호'])
    if t=='답함' and k['정답값'].strip():
        z=lambda s:re.sub(r'[,\s]','',s); o=all(z(x) in z(r['값']) for x in k['정답값'].split(';')); c['값',o]+=1
        if not o: w['값'].append(r['번호'])
print(dict(c),w)
print('== 27')
JO='이었나, 인가요, 인가, 에서는, 에서, 으로, 에게, 까지, 부터, 이란, 이다, 인가, 는가, 은, 는, 이, 가, 을, 를, 의, 에, 로, 와, 과, 도, 만, 중'.split(', ')
ST=set('가장, 같은가, 개, 것, 것은, 결론은, 곳, 구하면, 그, 기준, 나눠, 년, 높이는가, 달라, 답할, 대수, 많은, 많이, 명, 몇, 몇인가, 몇점, 무엇, 밝힐, 변했나, 비율은, 사이, 수, 순위는, 실려, 알려, 어느, 얼마, 얼마인가, 월, 위, 위인가, 이었나, 인가, 인가요, 있나, 전망되나, 점수, 줄, 중, 합계는, 합은, 해, 현재'.split(', ')); print(len(ST))
RG=set('경기, 경기도, 부천, 부천시, 서울, 시·군, 시군, 시군구, 원미구, 전국'.split(', '))
def words(q):
    q=re.sub(r'\([^)]*\)',' ',q); q=re.sub(r'[^0-9A-Za-z가-힣·~]',' ',q); o=[]
    for x in q.split():
        for _ in range(2):
            for j in JO:
                if x.endswith(j) and len(x)>len(j): x=x[:-len(j)]; break
        if re.fullmatch(r'\d+(년|학년도|학년|월|세|권|곳|명|만)?',x) or re.fullmatch(r'[\d~·]+',x) or x in ST or len(x)==1: continue
        o.append(x)
    return [x for x in o if x not in RG],[x for x in o if x in RG]
IX=rd(B+'칸색인.csv')
def sc(q,name,cols):
    c,r=q; t=sum(2 for x in c if x in name)+sum(1 for x in r if x in name); return t,(sum(1 for x in c if x not in name and x in cols))
res={'제목':[], '칸':[], '못':[]}
for k in KEY:
    if k['정답판정']=='없음': continue
    q=words(k['질문']); th=4 if len(q[0])>=2 else 2; g=k['정답경로'].split('|'); s=[]
    for r in IX:
        p=r['저장소']+'/'+r['자료id']
        if any(p==x.strip() or p.startswith(x.strip()+'/') for x in g): s.append(sc(q,r['자료']+' '+r['자료id'],r['칸이름']))
    res['제목' if any(a>=th for a,b in s) else '칸' if any(a+b>=th for a,b in s) else '못'].append((k['번호'],len(s)))
print({a:len(b) for a,b in res.items()},res['칸'],res['못'])
S1=rd(B+'시험3단계_바닥선_답_v3.csv');S2=rd(B+'시험3단계_바닥선_칸색인_답_v3.csv')
for a in S1[0]: print(a,sum(x[a]!=y[a] for x,y in zip(S1,S2)),end=' ')
print([sum(r['판정']==kd[r['번호']]['정답판정'] for r in s) for s in(S1,S2)])
print('== 28')
J=json.load(open(GL+'catalog/all_index.json')); I=J['자료']; print(len(I),I[0].keys(),I[0])
L={r['저장소']+'/'+r['자료id']:r['유형'] for r in rd(GL+'catalog/license_check.csv')}
CO={}
for r in IX: CO.setdefault(r['저장소']+'/'+r['자료id'],r['칸이름'])
print('색인 중 칸색인에 없음',sum(d['저장소']+'/'+d['폴더'] not in CO for d in I),'이용조건표에 없음',sum(d['저장소']+'/'+d['폴더'] not in L for d in I))
FN={}
def files(f):
    if f not in FN:
        o=[]
        for a,b,c in os.walk(GL+f): o+=b+c
        FN[f]=' '.join(o)
    return FN[f]
def moved(f):
    p=GL+f+'/meta.json'
    return os.path.exists(p) and '비공개로 옮김' in open(p,encoding='utf-8').read()
def answer(q,cols=True,solo=False):
    w=words(q); S=[]
    for d in I:
        t,c=sc(w,str(d['자료'])+' '+str(d['폴더']),CO.get(d['저장소']+'/'+d['폴더'],'')); S.append(t+(c if cols else 0))
    m=max(S); i=S.index(m); d=I[i]; pid=d['저장소']+'/'+d['폴더']; th=4 if len(w[0])>=2 else 2
    if solo and th==4 and S.count(m)==1: th=3
    if m<th: return '없음','',m,S,'문턱'
    st=str(d['상태'])
    if any(x in st for x in('실패','접속 안 됨','키 없음')) or str(d['건수'])=='0': return '없음',pid,m,S,'상태'
    txt=' '.join(str(d[x]) for x in('자료','기준일','수집일','상태'))+(' '+files(d['폴더']) if d['저장소']=='gov-lib-data' else '')
    if any(y not in txt for y in re.findall(r'(?<!\d)(?:19|20)\d\d(?!\d)',q)): return '없음',pid,m,S,'연도'
    if L.get(pid,'') not in('제한 없음','1','2','출처 표시','보호 안 됨','0') or (d['저장소']=='gov-lib-data' and moved(d['폴더'])): return '결론만',pid,m,S,''
    return '답함',pid,m,S,''
T=rd(B+'문항_칸전용_v1_정답.csv')
def saved(f): return {r['번호']:(r['판정'],r['경로'].strip()) for r in rd(B+f)}
for cols,solo in((1,0),(1,1),(0,0),(0,1)):
    for nm,Q in(('10',T),('100',KEY)):
        R={k['번호']:answer(k['질문'],cols,solo) for k in Q}; n=Counter()
        for k in Q:
            a=R[k['번호']]; j=a[0]==k['정답판정']; p=pathok(a[1],k['정답경로']) if k['정답경로'].strip() else False
            n['판정']+=j; n['경로']+=p; n['둘']+=j and p; n['헛답']+=k['정답판정']=='없음'!=a[0]; n['헛거절']+=k['정답판정']!='없음'==a[0]
        print('칸' if cols else '제목','혼자' if solo else '-',nm,dict(n))
        f={(1,0,'10'):'칸전용_v1_답_칸색인.csv',(1,1,'10'):'칸전용_v1_답_혼자1등_1021.csv',(0,0,'10'):'칸전용_v1_답_제목만.csv',(1,0,'100'):'시험3단계_바닥선_칸색인_답_v3.csv',(0,0,'100'):'시험3단계_바닥선_답_v3.csv',(1,1,'100'):'시험3단계_바닥선_혼자1등_답_v3_1021.csv'}.get((cols,solo,nm))
        if f:
            z=saved(f); print('   저장된 답과 다름',[(i,z[i],R[i][:3]) for i in R if z[i]!=(R[i][0],R[i][1])][:6])
        if nm=='10' and cols:
            for k in Q:
                a=R[k['번호']]; g=[i for i,d in enumerate(I) if any((d['저장소']+'/'+d['폴더']+'/').startswith(x.strip()+'/') for x in k['정답경로'].split('|'))]
                b=max(a[3][i] for i in g); print('   ',k['번호'],a[0],a[4],'최고',a[2],'정답점수',b,'최고 몇 개',a[3].count(a[2]),'정답을 고름',pathok(a[1],k['정답경로']))
        if (cols,solo,nm)==(1,0,'100'): R0=R
        if (cols,solo,nm)==(1,1,'100'): print('   바뀐 문항',[(i,R0[i][0],R[i][0],kd[i]['정답판정']) for i in R if R0[i][:2]!=R[i][:2]])
