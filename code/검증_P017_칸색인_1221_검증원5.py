"""검증원 5: C017-23(칸 색인을 원천에서 새로 만듦)·C017-25(낱말 바닥선을 문장 규칙대로 새로 짬)."""
import json,csv,gzip,re,os,collections
H='/home/claude/'; Q=H+'lib-innovator/lab/board/P017/'
IN=re.compile('시각|시간|요일|일시|휴관|휴무|휴장|휴업일|쉬는날|HHMM|TIME|RSTDE',re.I)
OUT=re.compile(r'(등록|수정|생성|작성|갱신|변경|배포|입력|수집|추출|처리|저장)\s*(일시|시간|시각)|created|modified|update|regist|reg_|collect|timestamp|재생|소요|총.*시간|시간수|시수|기준시간|단위시간|고용기간|상영시간|러닝|runtime|playtime|시간비율|시간\((분|초|시|시간)\)|시간_?(분|초)$|요금|금액|사용료|이용료|대관료|수강료|인원|횟수|건수|비율|비중|면적|주소|시간외|시간강사|시간제',re.I)
def head(p):
    o=gzip.open if p.endswith('.gz') else open
    with o(p,'rt',encoding='utf-8-sig',errors='replace',newline='') as f:
        try: return [c.strip() for c in next(csv.reader(f))]
        except StopIteration: return []
def cols(x):
    r=H+x['저장소']+'/'; d=x['폴더']; b=r+d
    if not os.path.isdir(b) and os.path.isdir(r+'data/'+d): b=r+'data/'+d; d='data/'+d
    c=[];src=''
    if os.path.isdir(b):
        for n in('latest.csv.gz','list.csv'):
            if os.path.isfile(b+'/'+n): c=[h for h in head(b+'/'+n) if h]; src=n; break
        if not src:
            for w,ds,fs in os.walk(b):
                ds[:]=sorted(q for q in ds if not os.path.isfile(w+'/'+q+'/meta.json'))
                for f in sorted(fs):
                    if f!='by_sigungu.csv' and f.endswith(('.csv','.csv.gz')):
                        c+=[h for h in head(w+'/'+f) if h and h not in c]; src='다른 csv'
        if not c and os.path.isfile(b+'/meta.json'):
            m=json.load(open(b+'/meta.json',encoding='utf-8-sig'))
            for k in('남긴 칸','남긴칸'):
                if isinstance(m,dict) and m.get(k):
                    c=[str(v) for v in m[k]] if not isinstance(m[k],str) else re.split(r'\s*,\s*',m[k]); src='meta'; break
    return d,c,src,b
D=json.load(open(H+'gov-lib-data/catalog/all_index.json'))['자료']; R=[]
for x in D: R.append((x,)+cols(x))
sp=lambda s:re.sub(r'\s','',s)
def tc(c): return [k for k in c if IN.search(sp(k)) and not OUT.search(sp(k))]
def stat(R,t=''):
    kn=[r for r in R if r[2]]; T=[r for r in kn if tc(r[2])]; N=[r for r in T if not IN.search(sp(r[0]['자료']))]
    print(t,len(R),'앎',len(kn),'모름',len(R)-len(kn),'시각',len(T),'제목에 없음',len(N)); return kn,T
kn,T=stat(R,'지금 색인'); print(collections.Counter(r[3] for r in kn))
print('넣음만',len([r for r in kn if any(IN.search(sp(k)) for k in r[2])]),len([r for r in kn if any(IN.search(sp(k)) for k in r[2]) and not IN.search(sp(r[0]['자료']))]))
bad=[r for r in kn if any('\ufffd' in k for k in r[2])]; print('깨짐',len(bad),[r[1] for r in bad]); 
stat([r for r in R if r not in bad],'깨짐 뺌')
L=list(csv.DictReader(open(Q+'칸색인.csv',encoding='utf-8-sig'))); lk={(l['저장소'],l['자료id'].removeprefix('data/')):l for l in L}
mk={(r[0]['저장소'],r[1].removeprefix('data/')):r for r in R}
print('명단',len(L),len(lk),'명단에만',[k for k in lk if k not in mk],'지금만',[k for k in mk if k not in lk])
print('명단 셈',sum(l['칸이름']!='' for l in L),sum(l['시각칸']!='' for l in L),sum(l['시각칸']!='' and l['제목에시각낱말']=='0' for l in L))
df=[(k,lk[k]['칸출처'],lk[k]['시각칸'],mk[k][3],tc(mk[k][2])) for k in lk if k in mk and (bool(lk[k]['시각칸'])!=bool(tc(mk[k][2])) or bool(lk[k]['칸이름'])!=bool(mk[k][2]))]
print('판정이 다른 자료',len(df),df[:8])
R0=[r for r in R if (r[0]['저장소'],r[1].removeprefix('data/')) in lk]; stat(R0,'명단에 있는 자료만')

# C017-25
def bracket(md,h): return [w.strip() for l in open(Q+'바닥선_낱말목록.md') if l.startswith(h) for w in l.split(':',1)[1].split(',')]
STOP=set(bracket(0,'- 버리는'));JO=bracket(0,'- 떼는');REG=set(bracket(0,'- 지역'))
def words(q):
    q=re.sub(r'\([^)]*\)',' ',q); q=re.sub(r"[^0-9A-Za-z가-힣·~\s]",' ',q); o=[]
    for w in q.split():
        for _ in range(2):
            for j in JO:
                if w.endswith(j):
                    if len(w)>len(j): w=w[:-len(j)]
                    break
        if len(w)<2 or w in STOP or re.fullmatch(r'\d+(년|학년도|학년|월|세|권|곳|명|만)?',w) or w in o: continue
        o.append(w)
    return o
lic={(l['저장소'],l['자료id'].removeprefix('data/')):l for l in csv.DictReader(open(H+'gov-lib-data/catalog/license_check.csv',encoding='utf-8-sig'))}
Z=[]
order=[(l['저장소'],l['자료id'].removeprefix('data/')) for l in L]
for r in R0: Z.append((r,r[0]['자료']+' '+r[0]['폴더'],'|'.join(r[2])))
K=list(csv.DictReader(open(Q+'문항_칸전용_v1_정답.csv',encoding='utf-8-sig')))
for col,fn in((0,'제목만'),(1,'칸색인')):
    A={a['번호']:a for a in csv.DictReader(open(Q+f'칸전용_v1_답_{fn}.csv',encoding='utf-8-sig'))}; ok=pk=0;fo=fp=0;same=0;V=[]
    for q in K:
        w=words(q['질문']); c=[k for k in w if k not in REG]; g=[k for k in w if k in REG]; best=(-1,None);tie=0
        for r,t,h in Z:
            s=2*sum(k in t for k in c)+sum(k in t for k in g)+(sum(k in h and k not in t for k in c) if col else 0)
            if s>best[0]: best=(s,r);tie=1
            elif s==best[0]: tie+=1
        s,r=best; v,p='없음',''
        if s>=(4 if len(c)>=2 else 2):
            x=r[0]; p=x['저장소']+'/'+r[1]; txt=' '.join(str(x[k]) for k in('자료','기준일','수집일','상태'))
            if x['저장소']=='gov-lib-data': txt+=' '.join(f for _,_,fs in os.walk(r[4]) for f in fs)
            l=lic.get((x['저장소'],r[1].removeprefix('data/')),{}); ty=l.get('유형','')
            if re.search('실패|접속 안 됨|키 없음',str(x['상태'])) or str(x['건수'])=='0': v='없음'
            elif any(y not in txt for y in re.findall(r'(?<!\d)(?:19|20)\d\d(?!\d)',q['질문'])): v='없음'
            elif ty not in('제한 없음','1','2','출처 표시','보호 안 됨','0') or '비공개로 옮김' in str(l): v='결론만'
            else: v='답함'
        a=A[q['번호']]; V.append((q['번호'],v,p,s,tie,ty if p else ''))
        same+=(v,p)==(a['판정'],a['경로']) and str(s)==a['점수']
        path=lambda z:bool(z) and (z==q['정답경로'] or z.startswith(q['정답경로']+'/'))
        ok+=v==q['정답판정'];pk+=path(p);fo+=a['판정']==q['정답판정'];fp+=path(a['경로'])
    print('C017-25',fn,'새 계산 판정',ok,'경로',pk,'| 답 파일 채점',fo,fp,'| 답·점수 같은 문항',same); print(V)
