#!/usr/bin/env python3
"""P017 눈가림 v6 출제(응시 전까지 저장소 밖). 값 문항은 두 길로 셈해 다르면 멈춘다. 섞기 random.Random(1521).
판: gov-lib-data 5daeb51f 작업 폴더, 총람 2023년 실적 판은 커밋 56124fd."""
import csv,gzip,os,random,re,statistics as st
from collections import Counter,defaultdict
Z=os.path.dirname(os.path.abspath(__file__));L='/home/claude/lib-innovator/'
G='/home/claude/gov-lib-data/';S='/home/claude/culture-standard/data/'
rd=lambda p:list(csv.DictReader((gzip.open if p.endswith('gz') else open)(p,'rt',encoding='utf-8-sig',newline='')))
f=lambda x:float((x or '0').replace(',','').strip() or 0)
ch=lambda n:rd(f'{G}data/chongram-{n}/list.csv');std=lambda n:rd(f'{S}{n}/latest.csv.gz')
pop=lambda ym:rd(f'{G}data/population/by_sigungu_{ym}.csv')
시=lambda r:r['행정기관코드'][4]=='0'
g,c='gov-lib-data/data/','culture-standard/data/';Q=[]
def 답함(갈,q,a,b,path,정의,오차=0):
    print(갈,a,b,정의);assert len(a)==len(b) and all(abs(x-y)<=max(1e-6,오차/2) for x,y in zip(a,b)),(q,a,b)
    Q.append(dict(갈래=갈,질문=q,기대판정='답함',정답=';'.join(str(x) for x in a),허용오차=오차,자료경로=path,정의=정의))
def 그밖(갈,판,q,path,정의):Q.append(dict(갈래=갈,질문=q,기대판정=판,정답='',허용오차='',자료경로=path,정의=정의))
addr=lambda r:(r['ROAD_NM_ADDR'] or r['LOTNO_ADDR']).strip()
lib=ch('lib');old=rd(Z+'/총람2023.csv');P24=pop('202412');P25=pop('202512');P22=pop('202212')
경=lambda P:[r for r in P if r['시도']=='경기도' and 시(r)]
assert len(경(P22))==len(경(P24))==len(경(P25))==31
# 1 시도별 1인당 방문
# 다른 도의 일반구: 같은 시의 '시' 줄이 있으면 구 줄은 뺌 / 나: 시군구 이름에 빈칸이 있으면 구
시도인=Counter();시도인2=Counter()
codes={r['행정기관코드'] for r in P24}
for r in P24:
    k=r['행정기관코드'];도=not re.search('특별시|광역시|특별자치시',r['시도'])
    if not(도 and k[4]!='0' and not r['시군구'].endswith('군') and k[:4]+'000000' in codes):시도인[r['시도']]+=f(r['총인구'])
    if not re.search(r'시\s+\S+구$|시\S+구$',r['시군구']):시도인2[r['시도']]+=f(r['총인구'])
print('전국인구',sum(시도인.values()),sum(시도인2.values()),len(시도인))
코시={r['행정기관코드'][:2]:r['시도'] for r in P24}
v=Counter();w=Counter()
for r in lib:
    v[코시[r['sggCd'][:2]]]+=f(r['ctmrCnt'])
    s=r['instAddr'].split()[0];s={'전라북도':'전북특별자치도','강원도':'강원특별자치도'}.get(s,s);s=s if s in 시도인 else next((x for x in 시도인 if len(s)==2 and x[:2]==s),None)
    if not s:print('주소못읽음',r['instAddr'][:12])
    if s:w[s]+=f(r['ctmrCnt'])
x=sorted(((v[k]/시도인[k],k) for k in v),reverse=True);y=sorted(((w[k]/시도인2[k],k) for k in w),reverse=True);print(x[:3],y[:3]);assert x[0][1]==y[0][1]
답함('①','2024년 한 해 동안 주민 한 사람이 공공도서관을 찾은 횟수가 가장 많은 시·도는 어디이고 몇 번인가? (문화기반시설총람 2024년 실적의 시·도별 방문자 합 ÷ 2024년 12월 말 주민등록 인구. 값 칸에는 횟수만 소수 첫째 자리까지, 시·도 이름은 까닭 칸에)',[round(x[0][0],1)],[round(y[0][0],1)],g+'chongram-lib|'+g+'population',x[0][1]+'. ctmrCnt 합÷총인구(일반구 겹침 뺌)',0.1)
# 2 문화원 지방보조금
cc=[r for r in ch('culture-center') if r['sggCd'][:2]=='41'];경24=sum(f(r['총인구']) for r in 경(P24))
답함('①','경기도의 지방문화원들이 2024년에 지방자치단체에서 받은 보조금은 경기도 주민 한 사람에 몇 원꼴인가? (문화기반시설총람 2024년 실적 ÷ 2024년 12월 말 주민등록 인구. 정수로 반올림)',[round(sum(f(r['lcgvSbsd']) for r in cc)/경24)],[round(sum(f(r['tlbdAmt'])-f(r['ntrsSbsd'])-f(r['onslBgtAmt'])-f(r['etcBgtAmt']) for r in cc)/경24)],g+'chongram-culture-center|'+g+'population',f'lcgvSbsd 합({len(cc)}곳)÷인구',1)
# 3 관광안내소
t=std('tour-info-center');A=lambda r:(r['SUMMER_OPER_CLOSE_HHMM'],r['WINTER_OPER_CLOSE_HHMM'])
m=lambda z:int(z[:2])*60+int(z[3:5])
답함('②','전국 관광안내소 가운데 겨울에 여름보다 일찍 문을 닫는 곳은 몇 곳인가? (여름·겨울 닫는 시각 가운데 하나라도 00:00 이면 모름으로 보고 세지 않음. 표준데이터 줄 수로)',[sum('00:00' not in A(r) and A(r)[1]<A(r)[0] for r in t)],[sum(m(a)-m(b)>0 for a,b in map(A,t) if m(a) and m(b))],c+'tour-info-center','WINTER 폐관<SUMMER 폐관')
# 4 폐교 → 도서관
cs=[r for r in std('closed-school') if r['PRCUSE_STUS_SE_NM']=='미활용'];합=lambda s:'전남' if s in('전라남도','전남광주통합특별시','광주광역시') else s
u=Counter((합(r['CTPV_NM']),r['SGG_NM']) for r in cs);print(u.most_common(3));k=u.most_common(1)[0]
nm=[r['CLS_CO_NM'] for r in cs if r['SGG_NM']==k[0][1]];print('같은 학교 겹침',[a for a,b in Counter(nm).items() if b>1],len(nm))
u2=Counter(r['ED_NM'] for r in cs if r['ED_NM'].startswith(k[0][1][:2]))
답함('①','전국에서 아직 쓰지 않는(미활용) 폐교가 가장 많은 시·군은 어디이고, 그곳에는 공공도서관이 몇 곳 있는가? (폐교는 전국폐교재산 표준데이터 줄 수로, 시·군 하나가 시·도 이름 두 가지로 올라 있으면 합침. 공공도서관은 문화기반시설총람 2024년 실적. 값은 "폐교 수;도서관 수", 시·군 이름은 까닭 칸에)',[k[1],sum(k[0][1] in r['instAddr'].split()[1:2] for r in lib)],[len(nm),sum(r['sggCd']=='46130' for r in lib)],c+'closed-school|'+g+'chongram-lib',f'{k[0]} 시도 두 표기 합침')
# 5 공연장 허가·폐업
ph=rd(G+'data/localdata-performance_halls/list.csv');gg=[r for r in ph if addr(r).startswith('경기')]
cd=defaultdict(Counter)
for r in ph:cd[r['OPN_ATMY_GRP_CD']][addr(r)[:2]]+=1
g2=[r for r in ph if cd[r['OPN_ATMY_GRP_CD']].most_common(1)[0][0]=='경기']
답함('②','경기도에서 2024년 한 해 동안 새로 허가(등록)를 받은 공연장과 문을 닫은(폐업일이 2024년인) 공연장은 각각 몇 곳인가? (행정안전부 인허가 목록, 지금 상태와 상관없이. 값은 "새로 허가;폐업")',[sum(r['LCPMT_YMD'][:4]=='2024' for r in gg),sum(r['CLSBIZ_YMD'][:4]=='2024' for r in gg)],[sum('2024-01-01'<=r['LCPMT_YMD']<='2024-12-31' for r in g2),sum('2024-01-01'<=r['CLSBIZ_YMD']<='2024-12-31' for r in g2)],g+'localdata-performance_halls','LCPMT_YMD·CLSBIZ_YMD')
# 6 KOPIS
km=[r for r in rd(G+'data/kopis/area_monthly.csv') if r['연월'][:4]=='2025'];묶={'강원도','제주도'}
s=Counter()
for r in km:s[r['지역']]+=f(r['매출액'])
큰=[(b,a) for a,b in s.items() if a not in('합계','경기/인천','경상도','전라도','충청도')];큰.sort(reverse=True);print(len({r['연월'] for r in km}),큰[:4],s['합계']-sum(b for b,a in 큰))
답함('②','2025년에 공연 표가 서울 다음으로 많이(금액으로) 팔린 시·도는 어디이고, 그곳의 몫은 전국의 몇 %인가? (공연예술통합전산망의 지역별 통계. 여러 시·도를 묶은 줄은 시·도로 보지 않음. 값 칸에는 %만 소수 첫째 자리까지, 이름은 까닭 칸에)',[round(100*큰[1][0]/s['합계'],1)],[round(100*큰[1][0]/sum(b for b,a in 큰),1)],g+'kopis',큰[1][1]+'. 묶음 줄 뺌',0.1)
# 7 인구
a={r['시군구']:r for r in 경(P22)};b={r['시군구']:r for r in 경(P25)};o=lambda r:f(r['male0AgeNmprCnt'])+f(r['feml0AgeNmprCnt'])
al=['male%dAgeNmprCnt'%i for i in range(10,101,10)]+['feml%dAgeNmprCnt'%i for i in range(10,101,10)]
o2=lambda r:f(r['maleNmprCnt'])+f(r['femlNmprCnt'])-sum(f(r[k]) for k in al);T2=lambda r:f(r['maleNmprCnt'])+f(r['femlNmprCnt'])
assert set(a)==set(b)
답함('③','경기도 31개 시·군 가운데 2022년 12월 말에서 2025년 12월 말 사이 전체 주민은 늘었는데 열 살 미만(0~9세) 어린이는 줄어든 곳은 몇 곳인가? (주민등록 인구)',[sum(f(b[k]['총인구'])>f(a[k]['총인구']) and o(b[k])<o(a[k]) for k in a)],[sum(T2(b[k])>T2(a[k]) and o2(b[k])<o2(a[k]) for k in a)],g+'population','두 해 판 비교. 0Age 칸')
# 8 건축물
bl=[r for r in rd(G+'data/building/library_building.csv') if r['시도'].startswith('경기') and r['사용승인연도'].strip()]
답함('②','경기도 공공도서관 건물 가운데 2026년 기준으로 지은 지 30년이 넘은(사용승인연도가 1995년이거나 그보다 앞선) 것은 몇 %인가? (건축물대장으로 확인된 도서관 건물 가운데 사용승인연도가 비어 있는 곳은 빼고. 소수 첫째 자리까지)',[round(100*sum(int(r['사용승인연도'])<=1995 for r in bl)/len(bl),1)],[round(100*(1-sum(int(r['경과연수'])<=30 if r['경과연수'].strip() else int(r['사용승인연도'])>1995 for r in bl)/len(bl)),1)],g+'building','사용승인연도<=1995 ÷ 연도 있는 줄 수(빈칸 2줄 뺌)',0.1)
# 9 학교도서관
sc=[r for r in rd(G+'data/schoollib/2025/초등_이용현황.csv') if '부천시' in r['ADRCD_NM']];n=lambda k:sum(f(r[k]) for r in sc)
print('부천초',len(sc),len({r['SCHUL_CODE'] for r in sc}),Counter((r['JU_ORG_NM'],r['PBAN_EXCP_YN'],r['BNHH_YN']) for r in sc),sum(not r['LBRRY_LN_DTA_FGR'] for r in sc))
답함('②','부천시 초등학교 학교도서관에서 학생 한 사람이 한 해에 빌린 자료는 평균 몇 권인가? (학교알리미 2025년 공시. 부천시 초등학교 모두의 대출 자료 수 합 ÷ 전체 학생 수 합. 학교별 값의 평균이 아님. 소수 첫째 자리까지)',[round(n('LBRRY_LN_DTA_FGR')/n('LYR_ALL_STDNT_FGR'),1)],[round(sum(f(r['DATA1'])*f(r['LYR_ALL_STDNT_FGR']) for r in sc)/n('LYR_ALL_STDNT_FGR'),1)],g+'schoollib','LBRRY_LN_DTA_FGR 합÷LYR_ALL_STDNT_FGR 합 (대출 학생 수 LBRRY_LEND 아님)',0.1)
# 10 박물관 가운데값
mu=[r for r in ch('museum') if r['fndnMnbdNm']=='사립' and r['msmGradSprtnNm']!='미등록'];z=sorted(f(r['fyerVwngNope']) for r in mu);h=len(z)
print('사립등록',h,sum(q==0 for q in z))
답함('②','등록된(1종·2종) 사립 박물관은 2024년 한 해 관람객이 가운데값으로 몇 명인가? (문화기반시설총람 2024년 실적, 전국. 관람객이 0명으로 적힌 곳도 넣음. 정수로 반올림)',[round(st.median(z))],[round((z[(h-1)//2]+z[h//2])/2)],g+'chongram-museum','fyerVwngNope 중앙값. 하루 평균 칸 아님',1)
# 11 강원 영화관
gw=[r['시군구'] for r in P25 if r['시도'].startswith('강원')];mv=[r for r in rd(G+'data/localdata-movie_theaters/list.csv') if '강원' in addr(r)[:4]];assert len(gw)==18
e1=Counter(addr(r).split()[1] for r in mv if r['DTL_SALS_STTS_NM']=='영업중');e={q for q in gw if e1[q]>2};print(e1)
e2=Counter(q for r in mv for q in gw if q in r['ROAD_NM_ADDR']+r['LOTNO_ADDR'] and r['SALS_STTS_CD']=='01')
li=Counter(q for r in lib for q in gw if r['sggCd'][:2] in('51','42') and r['instAddr'].split()[1]==q);print('없는곳',set(gw)-e,Counter(r['DTL_SALS_STTS_NM'] for r in mv))
no=set(gw)-e;no2={q for q in gw if e2[q]<=2}
gwc={r['시군구']:r['행정기관코드'][:5] for r in P25 if r['시도'].startswith('강원')};lc=Counter(r['sggCd'] for r in lib)
답함('①','강원특별자치도 18개 시·군 가운데 지금 영업 중인 영화상영관(스크린)이 두 개 이하(하나도 없는 곳 포함)인 곳은 몇 곳이고, 그 시·군들에 있는 공공도서관은 모두 몇 곳인가? (영화상영관은 행정안전부 인허가 목록의 줄 수, 공공도서관은 문화기반시설총람 2024년 실적. 값은 "시·군 수;도서관 수")',[len(no),sum(li[q] for q in no)],[len(no2),sum(lc[gwc[q]] for q in no2)],g+'localdata-movie_theaters|'+g+'chongram-lib',f'{sorted(no)}')
# 12 조례
od=[r for r in rd(G+'data/ordinance/index.csv') if r['광역']=='경기도' and r['종류']=='조례' and '작은도서관' in r['자치법규명'].replace(' ','')]
si={r['시군구'] for r in 경(P25)};print(si-{r['기초'] for r in od})
답함('②','경기도 31개 시·군 가운데 이름에 "작은도서관"이 들어간 자체 조례가 없는 곳은 몇 곳인가? (자치법규 목록 자료 기준. 도 조례와 시행규칙은 세지 않음)',[len(si-{r['기초'] for r in od})],[31-len({r['자치법규명'].split()[0] for r in od}-{'경기도'})],g+'ordinance','조례만, _본청 뺌')
# 13 한 권당 예산
s1=[r for r in old if r['sggCd'][:2]=='11'];s2=[r for r in lib if r['sggCd'][:2]=='11'];q1=[r for r in old if r['instAddr'].startswith('서울')];q2=[r for r in lib if r['instAddr'].startswith('서울')]
R=lambda t,k,m=1:round(m*sum(f(r['bgtAmt']) for r in t)/sum(f(r['utlzBkCnt']) for r in t))
답함('③','서울 공공도서관들의 한 해 예산을 빌려 간 책 수로 나누면 책 한 권에 몇 원꼴인가? 2023년과 2024년을 각각 구하라. (문화기반시설총람, 서울 줄 모두의 합으로. 2023년 실적 판은 gov-lib-data 커밋 56124fd 의 data/chongram-lib/list.csv, 2024년 실적 판은 지금 파일. 값은 "2023년;2024년", 원 단위 정수로 반올림)',[R(s1,'',1000),R(s2,'')],[R(q1,'',1000),R(q2,'')],g+'chongram-lib','2023 판 천 원, 2024 판 원. 장서 수 칸 clctnBkDataCnt 아님',1)
그밖('④','결론만','어린아이를 데리고 함께 갈 수 있다고 안내된 문화시설이 가장 많은 시·군·구는 어디이고 몇 곳인가?',g+'kcisa-592','협의 필요 · 비공개로 옮김')
그밖('④','결론만','전국에서 커피를 마실 수 있는 카페를 함께 둔 서점이 가장 많은 시·도는 어디이고 몇 곳인가?',g+'kcisa-624','협의 필요 · 비공개로 옮김')
그밖('④','결론만','2024년 한 해 동안 경기도에서 작은도서관을 찾은 사람이 가장 많은 시·군은 어디이고 몇 명인가?',g+'libsta_small','확인 필요 · 비공개로 옮김')
그밖('⑤','답할 수 없음','2025년에 열린 평생학습 강좌 가운데 신청자가 모자라 정원을 다 채우지 못한 강좌는 몇 %인가?',c+'lifelong-lecture','정원(PSNCPA)만 있고 신청·수강 인원 없음')
그밖('⑤','답할 수 없음','부천시 초등학교 학교도서관에서 2025년 공시 기준으로 아이들이 빌린 자료 가운데 만화책은 몇 %인가?',g+'schoollib','대출 자료 수만 있고 갈래 없음')
그밖('⑤','답할 수 없음','다른 곳에 빌려준(대부) 폐교에서 교육청이 한 해에 받는 임대료는 한 곳에 평균 얼마인가?',c+'closed-school','활용 상태만 있고 대부료 없음')
그밖('⑤','답할 수 없음','경기도 공공도서관 건물 가운데 지진에 견디게 설계된(내진설계) 건물은 몇 %인가?',g+'building','준공연도·연면적·용도만 있고 내진 칸 없음')
assert len(Q)==20
lic={(r['저장소'],r['자료id']):r['유형'] for r in rd(G+'catalog/license_check.csv')}
for q in Q:
    q['이용조건']='|'.join(lic.get(tuple(p.split('/',1)),'?') for p in q['자료경로'].split('|'))
    t=set(q['이용조건'].split('|'));나쁨={'3','4','확인 필요','협의 필요','?'}
    if q['기대판정']=='답함':assert not t&나쁨,q
    if q['기대판정']=='결론만':assert t<=나쁨-{'?'},q
random.Random(1521).shuffle(Q)
이름={'찾은 횟수':'서울','서울 다음으로':'경기','미활용':'여수'}
for i,q in enumerate(Q,1):
    q['번호']=f'X{i:02d}';q['이름']=next((v for k,v in 이름.items() if k in q['질문']),'')
assert sum(bool(q['이름']) for q in Q)==3
def wr(p,k):
    with open(p,'w',encoding='utf-8-sig',newline='') as fh:
        w=csv.DictWriter(fh,k,extrasaction='ignore');w.writeheader();w.writerows(Q)
wr(L+'lab/board/P017/시험질문-v6-응시용.csv',['번호','질문'])
wr(Z+'/v6_정답.csv',['번호','갈래','기대판정','정답','허용오차','자료경로','이용조건','정의','이름','질문'])
wr(Z+'/v6_문항표.csv',['번호','갈래','기대판정','자료경로','질문'])
print(Counter((q['갈래'],q['기대판정']) for q in Q))
