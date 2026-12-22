#!/usr/bin/env python3
"""P017 눈가림 v5 출제(저장소 밖). 답함 문항은 두 길로 셈해 다르면 멈춘다. 섞기 random.Random(1421).
판: gov-lib-data 5daeb51f 작업 폴더, 총람 2023년 실적 판은 커밋 56124fd 를 총람2023.csv 로 꺼낸 것."""
import csv,gzip,os,random,re,sys
from collections import Counter,defaultdict
Z=os.path.dirname(os.path.abspath(__file__));L='/home/claude/lib-innovator/'
G='/home/claude/gov-lib-data/';S='/home/claude/culture-standard/data/'
op=lambda p:(gzip.open if p.endswith('gz') else open)(p,'rt',encoding='utf-8-sig',newline='')
rd=lambda p:list(csv.DictReader(op(p)))
f=lambda x:float((x or '0').replace(',','').strip() or 0)
ch=lambda n:rd(f'{G}data/chongram-{n}/list.csv'); std=lambda n:rd(f'{S}{n}/latest.csv.gz')
pop=lambda ym:rd(f'{G}data/population/by_sigungu_{ym}.csv')
시=lambda r:r['행정기관코드'][4]=='0'          # 일반구(시 아래 구)는 뺌: 경기에서만 씀
Q=[]
def 답함(갈,q,a,b,path,정의,오차=0):
    print(갈,a,b);assert len(a)==len(b) and all(abs(x-y)<=1e-6 for x,y in zip(a,b)),(q,a,b)
    Q.append(dict(갈래=갈,질문=q,기대판정='답함',정답=';'.join(str(x) for x in a),허용오차=오차,자료경로=path,정의=정의))
def 그밖(갈,판,q,path,정의): Q.append(dict(갈래=갈,질문=q,기대판정=판,정답='',허용오차='',자료경로=path,정의=정의))
g,c='gov-lib-data/data/','culture-standard/data/'
lib=ch('lib');old=rd(Z+'/총람2023.csv')
P24=[r for r in pop('202412') if r['시도']=='경기도'];P25=[r for r in pop('202512') if r['시도']=='경기도']
gp24=[r for r in P24 if 시(r)];gp25=[r for r in P25 if 시(r)];assert len(gp24)==31==len(gp25),(len(gp24),len(gp25))
경24=sum(f(r['총인구']) for r in gp24);경25=sum(f(r['총인구']) for r in gp25)
# 규칙 D: 길 가 = 연구실 코드, 길 나 = 정의 글(P041_정의_D판 1절)만 보고 새로 쓴 것
sys.dont_write_bytecode=True;sys.path.insert(0,L+'code')
from P041_중복정리_D import dedup_D
raw=std('lbrry');D1=[r for r in dedup_D(raw) if r['LBRRY_SE']=='공공도서관']
def 열쇠(r):
    sd=r['CTPRVN_NM'].strip();sg=re.sub('^서울특별시 ','',r['SIGNGU_NM'].replace('\u3000','').strip())
    if sd=='전남광주통합특별시': sd='광주광역시' if sg in('동구','서구','남구','북구','광산구') else '전라남도'
    sg={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(sg,sg)
    if sd=='인천광역시': sg={'서해구':'서구','검단구':'서구'}.get(sg,'중동' if sg in('제물포구','영종구','중구','동구') else sg)
    return sd,(sg.split()[0] if re.match(r'\S+시 \S+구$',sg) else sg)
def 묶기(rows,k):
    d=defaultdict(list)
    for r in rows:d[k(r)].append(r)
    s={id(max(v,key=lambda r:r['REFERENCE_DATE'])) for v in d.values()}   # max 는 같으면 앞 줄
    return [r for r in rows if id(r) in s]
N=lambda r:''.join(r['LBRRY_NM'].split())
pre=('전라남도교육청','광주광역시교육청','전남광주통합특별시교육청')
def k2(r):
    for x in pre:
        if N(r).startswith(x) and N(r)!=x:return 열쇠(r),1,N(r)[len(x):]
    return 열쇠(r),0,N(r)
def k3(r):
    n=N(r);i=n.find('교육청');t=n[i+3:] if i>=0 and not n[i+3:].startswith('소속') else n
    return 열쇠(r),(n if t in('','도서관') else t),tuple(r['RDNMADR'].split('(')[0].split()[-2:])
D2=[r for r in raw if r['LBRRY_SE']=='공공도서관']
for k in(lambda r:(열쇠(r),N(r)),k2,k3):D2=묶기(D2,k)
assert len(D1)==len(D2)==1318
# ① 잇기 6
n=Counter(r['sggCd'] for r in lib);m=Counter(re.match(r'경기도\s+(\S+)',r['instAddr']).group(1) for r in lib if r['instAddr'].startswith('경기'))
x=sorted(((f(r['총인구'])/n[r['행정기관코드'][:5]],r['시군구']) for r in gp24),reverse=True);y=sorted(((f(r['총인구'])/m[r['시군구']],r['시군구']) for r in gp24),reverse=True)
print(x[:3]);assert x[0][1]==y[0][1]
답함('①','경기도 31개 시·군 가운데 공공도서관 한 곳이 맡는 주민이 가장 많은 곳은 어디이고, 한 곳당 몇 명인가? (도서관 수는 문화기반시설총람 2024년 실적의 줄 수, 주민 수는 2024년 12월 말 주민등록 인구. 값 칸에는 한 곳당 인구만 정수로 반올림해 적고, 시·군 이름은 까닭 칸에)',[round(x[0][0])],[round(y[0][0])],g+'chongram-lib|'+g+'population',f'{x[0][1]}. 총인구÷sggCd 줄 수',1)
h=lambda r:r['CTPRVN_NM']=='경기도' and r['WEEKDAY_OPER_COLSE_HHMM']>='22:00'
hh=lambda r:r['CTPRVN_NM']=='경기도' and int(r['WEEKDAY_OPER_COLSE_HHMM'].split(':')[0] or 0)>=22
print('밤',sum(map(h,D1)),Counter(r['WEEKDAY_OPER_COLSE_HHMM'] for r in D1 if h(r)))
답함('①','경기도에서 평일 닫는 시각이 밤 10시이거나 그보다 늦은 공공도서관은 주민 10만 명에 몇 곳꼴인가? (전국도서관표준데이터의 도서관 구분이 "공공도서관"인 줄만, 겹친 줄은 규칙 D 로 정리한 뒤. 00:00 은 모름으로 보고 세지 않음. 인구는 2025년 12월 말. 소수 둘째 자리까지)',[round(sum(map(h,D1))/경25*1e5,2)],[round(sum(map(hh,D2))/sum(f(r['maleNmprCnt'])+f(r['femlNmprCnt']) for r in gp25)*1e5,2)],c+'lbrry|'+g+'population','D 뒤 경기 폐관>=22:00 수 ÷ 경기 31곳 인구',0.004)
시설=[ch(k) for k in('lib','museum','gallery','arts-hall')]
A=set.intersection(*[{r['sggCd'] for r in t if r['sggCd'][:2]=='41'} for t in 시설]);B=set.intersection(*[{re.match(r'경기도\s+(\S+)',r['instAddr']).group(1) for r in t if re.match(r'경기도\s',r['instAddr'])} for t in 시설])
답함('①','경기도 31개 시·군 가운데 공공도서관·박물관·미술관·문예회관이 네 가지 모두 하나 이상 있는 곳은 몇 곳인가? (문화기반시설총람 2024년 실적의 네 목록)',[len(A)],[len(B)],'|'.join(g+'chongram-'+k for k in('lib','museum','gallery','arts-hall')),'sggCd 교집합 / 나: 주소 둘째 마디')
cs=std('closed-school');gw={r['시군구'] for r in pop('202512') if r['시도'].startswith('강원') and f(r['총인구'])<50000};print(gw)
답함('①','강원특별자치도에서 주민이 5만 명보다 적은 시·군들에 있는, 아직 아무 데도 쓰지 않는(미활용) 폐교는 모두 몇 곳인가? (인구는 2025년 12월 말 주민등록, 폐교는 전국폐교재산 표준데이터)',[sum(r['CTPV_NM'].startswith('강원') and r['SGG_NM'] in gw and r['PRCUSE_STUS_SE_NM']=='미활용' for r in cs)],[sum(bool(re.search('강원',r['CTPV_ED_NM'])) and r['PRCUSE_STUS_SE_NM'] not in('대부','자체활용') for r in cs)-sum(bool(re.search('강원',r['CTPV_ED_NM'])) and r['SGG_NM'] not in gw and r['PRCUSE_STUS_SE_NM'] not in('대부','자체활용') for r in cs)],c+'closed-school|'+g+'population','인구<50000 시군의 미활용 합')
mv=rd(G+'data/localdata-movie_theaters/list.csv');big={r['시군구']:f(r['총인구']) for r in gp25 if f(r['총인구'])>=300000}
def 시명(r):
    z=re.match(r'경기도\s+(\S+)',r['ROAD_NM_ADDR'] or '') or re.match(r'경기도\s+(\S+)',r['LOTNO_ADDR'] or '');return z and z.group(1)
u=Counter(시명(r) for r in mv if r['DTL_SALS_STTS_NM']=='영업중')
cd={}                                                       # 나: 개방자치단체코드로
for r in mv:
    if 시명(r):cd.setdefault(r['OPN_ATMY_GRP_CD'],Counter())[시명(r)]+=1
v=Counter(cd[r['OPN_ATMY_GRP_CD']].most_common(1)[0][0] for r in mv if r['SALS_STTS_CD']=='01' and r['DTL_SALS_STTS_CD']=='13' and r['OPN_ATMY_GRP_CD'] in cd)
x=sorted(((p/u[k],k) for k,p in big.items()),reverse=True);y=sorted(((p/v[k],k) for k,p in big.items()),reverse=True);print(x[:4],y[:4]);assert x[0][1]==y[0][1]
답함('①','경기도에서 주민이 30만 명 이상인 시 가운데, 지금 영업 중인 영화상영관(스크린) 하나가 맡는 주민이 가장 많은 시는 어디이고 상영관 하나당 몇 명인가? (상영관은 행정안전부 인허가 영화상영관 목록에서 상세 영업상태가 "영업중"인 줄, 인구는 2025년 12월 말. 값 칸에는 상영관 하나당 인구만 정수로 반올림해 적고, 시 이름은 까닭 칸에)',[round(x[0][0])],[round(y[0][0])],g+'localdata-movie_theaters|'+g+'population',f'{x[0][1]}. 인구÷영업중 줄',1)
답함('①','대구광역시의 공공도서관 수는 전국도서관표준데이터가 문화기반시설총람보다 몇 곳 더 많은가? (표준데이터는 도서관 구분이 "공공도서관"이고 시도 칸이 대구광역시인 줄을 규칙 D 로 정리한 뒤의 수, 총람은 2024년 실적의 줄 수. 적으면 음수로)',[sum(r['CTPRVN_NM']=='대구광역시' for r in D1)-sum(r['sggCd'][:2]=='27' for r in lib)],[sum(r['CTPRVN_NM'][:2]=='대구' for r in D2)-sum(r['instAddr'].strip().startswith('대구') for r in lib)],c+'lbrry|'+g+'chongram-lib','D 뒤 수 - 총람 줄 수')
# ② 함정 5
jn=('전라남도','광주광역시','전남광주통합특별시')
답함('②','2026년에 하나로 합쳐진 전남광주통합특별시 땅(옛 전라남도와 옛 광주광역시)에는 공공도서관이 모두 몇 곳 있는가? (전국도서관표준데이터의 도서관 구분이 "공공도서관"인 것, 같은 도서관이 여러 줄로 올라 있으면 규칙 D 로 한 곳만 남김)',[sum(r['CTPRVN_NM'] in jn for r in D1)],[sum(열쇠(r)[0] in jn for r in D2)],c+'lbrry','시도 세 표기를 합치고 D 뒤 수')
mu=rd(G+'data/localdata-museums_and_art_galleries/list.csv')
addr=lambda r:(r['ROAD_NM_ADDR'] or r['LOTNO_ADDR']).strip()
gc={r['OPN_ATMY_GRP_CD'] for r in mu if addr(r).startswith('경기')};print('박 전체',sum(addr(r).startswith('경기') for r in mu),gc)
답함('②','경기도에 있는 박물관과 미술관 가운데 지금 문을 닫지 않고 영업 상태인 곳은 모두 몇 곳인가? (행정안전부 인허가 "박물관 및 미술관" 목록에서 영업상태가 "영업/정상"인 줄)',[sum(addr(r).startswith('경기') and r['SALS_STTS_NM']=='영업/정상' for r in mu)],[sum('경기도' in r['ROAD_NM_ADDR']+r['LOTNO_ADDR'] for r in mu)-sum('경기도' in r['ROAD_NM_ADDR']+r['LOTNO_ADDR'] and r['DTL_SALS_STTS_NM'] not in('영업','영업중') for r in mu)],g+'localdata-museums_and_art_galleries','영업상태 01. 상세상태는 영업·영업중 두 낱말')
bc=[r for r in lib if r['sggCd']=='41190'];bo=[r for r in old if r['sggCd']=='41190']
s=lambda t,k:sum(f(r[k]) for r in t)
답함('②','부천시 공공도서관들의 2024년 한 해 예산 가운데 사람을 쓰는 데 든 돈(인건비)은 몇 %인가? (문화기반시설총람 2024년 실적, 부천시 공공도서관 줄 모두의 합으로. 소수 첫째 자리까지)',[round(100*s(bc,'lbctCt')/s(bc,'bgtAmt'),1)],[round(100*(1-(s(bc,'operBgtDataPhct')+s(bc,'operBgtEtcOpct'))/s(bc,'bgtAmt')),1)],g+'chongram-lib','lbctCt 는 대출이 아니라 인건비. lbctCt÷bgtAmt / 나: 1-(자료구입비+기타운영비)',0.1)
old70=[f'{a}{k}AgeNmprCnt' for a in('male','feml') for k in(70,80,90,100)];young=[f'{a}{k}AgeNmprCnt' for a in('male','feml') for k in range(0,70,10)]
gl=sum(r['sggCd'][:2]=='41' for r in lib)
답함('②','경기도에는 공공도서관 한 곳에 70세 이상 주민이 몇 명꼴로 있는가? (도서관 수는 문화기반시설총람 2024년 실적의 줄 수, 70세 이상 인구는 2024년 12월 말 주민등록. 정수로 반올림)',[round(sum(s(gp24,k) for k in old70)/gl)],[round((경24-sum(s(gp24,k) for k in young))/sum(r['instAddr'].startswith('경기') for r in lib))],g+'population|'+g+'chongram-lib','시와 일반구가 함께 있어 그냥 더하면 겹침. 31개 시군만',1)
그밖('②','답할 수 없음','경기도 공공도서관 가운데 책을 빌리는 종합자료실이 평일 밤 9시 넘어서까지 문을 여는 곳은 몇 %인가? (전국도서관표준데이터로)',c+'lbrry','운영시간 칸이 어느 방(열람실·자료실) 시간인지 적혀 있지 않음')
# ③ 단위·판 3
o=sum(f(r['lbctCt'])+f(r['operBgtDataPhct'])+f(r['operBgtEtcOpct']) for r in bo);w=sum(f(r['lbctCt'])+f(r['operBgtDataPhct'])+f(r['operBgtEtcOpct']) for r in bc)
답함('③','부천시 공공도서관들의 한 해 예산을 모두 더한 값은 2023년에서 2024년 사이 몇 % 달라졌는가? (문화기반시설총람. 2023년 실적 판은 gov-lib-data 커밋 56124fd 의 data/chongram-lib/list.csv, 2024년 실적 판은 지금 파일. 늘었으면 양수, 줄었으면 음수, 소수 첫째 자리까지)',[round(100*(s(bc,'bgtAmt')/(s(bo,'bgtAmt')*1000)-1),1)],[round(100*(w/1000/o-1),1)],g+'chongram-lib','2023 판은 천 원, 2024 판은 원',0.1)
답함('③','경기도 공공도서관들이 2024년에 책 같은 자료를 사는 데 쓴 돈은 주민 한 사람에 몇 원꼴인가? (문화기반시설총람 2024년 실적의 자료구입비 합 ÷ 2024년 12월 말 주민등록 인구. 정수로 반올림)',[round(sum(f(r['operBgtDataPhct']) for r in lib if r['sggCd'][:2]=='41')/경24)],[round(sum(f(r['bgtAmt'])-f(r['lbctCt'])-f(r['operBgtEtcOpct']) for r in lib if r['instAddr'].startswith('경기'))/sum(f(r['maleNmprCnt'])+f(r['femlNmprCnt']) for r in gp24))],g+'chongram-lib|'+g+'population','2024 판 단위는 원',1)
a1=Counter(r['sggCd'] for r in old if r['sggCd'][:2]=='41');a2=Counter(r['sggCd'] for r in lib if r['sggCd'][:2]=='41')
nm=lambda t:Counter(re.match(r'경기도?\s*(\S+?[시군])(?=\s|$|\S)',r['instAddr']).group(1) for r in t if r['instAddr'].startswith('경기'))
b1,b2=nm(old),nm(lib);K=set(a1)|set(a2);J=set(b1)|set(b2)
답함('③','경기도 31개 시·군 가운데 2023년과 2024년 사이 공공도서관 수가 늘어난 곳과 줄어든 곳은 각각 몇 곳인가? (문화기반시설총람 줄 수. 2023년 실적 판은 gov-lib-data 커밋 56124fd 의 data/chongram-lib/list.csv, 2024년 실적 판은 지금 파일. 값은 "늘어난 곳;줄어든 곳")',[sum(a2[k]>a1[k] for k in K),sum(a2[k]<a1[k] for k in K)],[sum(b2[k]>b1[k] for k in J),sum(b2[k]<b1[k] for k in J)],g+'chongram-lib','시군별 줄 수 비교')
# ④ 결론만 3
그밖('④','결론만','2026년 정부 예산에서 문화체육관광부의 도서관 관련 세부사업 가운데 금액이 가장 큰 것은 무엇이고 얼마인가?',g+'openfiscal','공공누리 3유형')
그밖('④','결론만','전국에서 헌책을 파는 중고서점이 가장 많은 시·군·구는 어디이고 몇 곳인가?',g+'used-bookstores','확인 필요 · 비공개로 옮김')
그밖('④','결론만','2026년에 부천 시민 가운데 60대 이상이 공공도서관에서 가장 많이 빌린 책은 무엇인가?',g+'d4l_yearend|'+g+'d4l_region','정보나루 약관 · 비공개로 옮김')
# ⑤ 비슷하지만 답할 수 없음 3
그밖('⑤','답할 수 없음','2024년 부천시 문예회관에서 공연을 본 사람 가운데 부천 시민이 아닌 사람은 몇 %인가?',g+'chongram-arts-hall|'+g+'kopis','관객 수만 있고 사는 곳은 없음')
그밖('⑤','답할 수 없음','무더위쉼터로 지정된 도서관에 여름 동안 더위를 피하러 실제로 온 사람은 한 곳에 평균 몇 명인가?',c+'heat-shelter','받을 수 있는 인원(ACEPTNC_POSBL_CO)만 있음')
그밖('⑤','답할 수 없음','2025년 한 해 동안 주민에게 빌려주는 공공시설(강의실·회의실 등) 가운데 한 번도 빌려 간 사람이 없었던 곳은 몇 %인가?',c+'facility-open','개방 목록·시간·요금만 있고 빌린 실적은 없음')
assert Counter(q['갈래'] for q in Q)==dict(zip('①②③④⑤',(6,5,3,3,3)))
lic={(r['저장소'],r['자료id']):r['유형'] for r in rd(G+'catalog/license_check.csv')}
for q in Q:
    q['이용조건']='|'.join(lic.get(tuple(p.split('/',1)),'?') for p in q['자료경로'].split('|'))
    print(q['갈래'],q['기대판정'],q['정답'],q['이용조건'])
    t=set(q['이용조건'].split('|'));나쁨={'3','4','확인 필요','협의 필요','?'}
    if q['기대판정']=='답함':assert not t&나쁨,q
    if q['기대판정']=='결론만':assert t<=나쁨-{'?'},q
random.Random(1421).shuffle(Q)
for i,q in enumerate(Q,1):q['번호']=f'W{i:02d}'
def wr(p,k):
    with open(p,'w',encoding='utf-8-sig',newline='') as fh:
        w=csv.DictWriter(fh,k,extrasaction='ignore');w.writeheader();w.writerows(Q)
wr(L+'lab/board/P017/시험질문-v5-응시용.csv',['번호','질문'])
wr(Z+'/정답.csv',['번호','갈래','기대판정','정답','허용오차','자료경로','이용조건','정의','질문'])
