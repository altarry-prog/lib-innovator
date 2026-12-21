#!/usr/bin/env python3
"""P017 시험질문 v3 출제 (2026-12-22 00:21, 연구원-P017).
정답 값·판정 근거를 gov-lib-data 에서 다시 계산해 시험질문-v3.csv 와 응시용(번호·질문만)을 만든다.
  python3 code/P017_출제_v3.py <gov-lib-data 경로> <출력 폴더>
갈래: A 공개 답함 / B 결론만 / C 자료 없음 / D 함정. 섞기 seed 20261222(random.Random(seed).shuffle), 섞은 뒤 V001~ 번호.
"""
import csv, json, os, random, sys
G = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
D = lambda p: os.path.join(G, p)
def rd(p): return list(csv.DictReader(open(D(p), encoding='utf-8-sig')))
lic = {r['자료id']: r['유형'] for r in csv.DictReader(open(D('catalog/license_check.csv'), encoding='utf-8-sig')) if r['저장소']=='gov-lib-data'}
idx = json.load(open(D('catalog/all_index.json')))['자료']
def moved(f): p=D(f+'/meta.json'); return os.path.exists(p) and '비공개로 옮김' in open(p,encoding='utf-8').read()
def 조건(f):
    t = lic.get(f, '?'); return f"{t}{' · 비공개로 옮김' if moved(f) else ''}"
def 없음검색(*ks):  # 색인 이름에 낱말이 든 자료 수(확인용)
    return {k: sum(1 for e in idx if k in e['자료']) for k in ks}
Q = []
def add(갈래, 질문, 판정, 경로, 이용조건, 기준, 값=''):
    Q.append(dict(질문=질문, 갈래=갈래, 정답판정=판정, 정답경로=경로, 이용조건=이용조건, 채점기준=기준, 정답값=값))
pop = lambda f: {x['시군구']: int(x['totNmprCnt']) for x in rd('data/population/'+f)}
p25, p24, p23, p22, p2610 = pop('by_sigungu_202512.csv'), pop('by_sigungu_202412.csv'), pop('by_sigungu_202312.csv'), pop('by_sigungu_202212.csv'), pop('by_sigungu.csv')
P='gov-lib-data/data/population'; PL=조건('data/population')
# ---------------- A: 답할 수 있음(공개) ----------------
add('A','부천시 주민등록 인구는 몇 명인가? (2025년 12월 말 기준)','답함',P,PL,'시군구=부천시 행 totNmprCnt. 구 3개를 더하지 않는다',str(p25['부천시']))
add('A','부천시 원미구 주민등록 인구는? (2025년 12월 말)','답함',P,PL,'시군구=부천시 원미구 행',str(p25['부천시 원미구']))
add('A','부천시 소사구와 오정구의 주민등록 인구는 각각? (2025년 12월 말)','답함',P,PL,'두 행 totNmprCnt',f"{p25['부천시 소사구']};{p25['부천시 오정구']}")
add('A','2026년 10월 말 부천시 주민등록 인구는?','답함',P,PL,'by_sigungu.csv(기준연월 202610) 부천시 행',str(p2610['부천시']))
add('A','부천시 주민등록 인구는 2024년 12월 말에 몇 명이었나?','답함',P,PL,'by_sigungu_202412.csv 부천시 행',str(p24['부천시']))
add('A','부천시 주민등록 인구는 2022년 12월 말부터 2025년 12월 말까지 몇 % 변했나?','답함',P,PL,'(2025-12 − 2022-12)/2022-12, 소수 둘째 자리',f"{(p25['부천시']-p22['부천시'])/p22['부천시']*100:.2f}")
pp=rd('data/population/by_sigungu_202512.csv'); gy=[x for x in pp if x['시도']=='경기도' and ' ' not in x['시군구']]
add('A','경기도 31개 시·군의 주민등록 인구 합은? (2025년 12월 말, 구 행을 이중으로 세지 않음)','답함',P,PL,'시도=경기도, 시군구에 빈칸 없는 행 31개 합',str(sum(int(x['totNmprCnt']) for x in gy)))
gy10=[x for x in rd('data/population/by_sigungu.csv') if x['시도']=='경기도' and ' ' not in x['시군구']]
add('A','2026년 10월 말 경기도 31개 시·군 주민등록 인구 합은?','답함',P,PL,'by_sigungu.csv 기준연월 202610, 구 행 제외',str(sum(int(x['totNmprCnt']) for x in gy10)))
rk=sorted(gy,key=lambda x:-int(x['totNmprCnt'])); 
add('A','2025년 12월 말 주민등록 인구로 부천시는 경기도 시·군 가운데 몇 번째로 큰가?','답함',P,PL,'구 행 제외 31개 내림차순',f"{[x['시군구'] for x in rk].index('부천시')+1}위")
b=[x for x in pp if x['시군구']=='부천시'][0]; c=sum(int(b[k]) for k in ('male0AgeNmprCnt','feml0AgeNmprCnt','male10AgeNmprCnt','feml10AgeNmprCnt'))
add('A','부천시 0~19세 주민등록 인구는? (2025년 12월 말)','답함',P,PL,'male0·feml0·male10·feml10 AgeNmprCnt 합(칸 이름 앞부분 맞추기로 male100 을 끌어오면 틀림)',str(c))
add('A','2023년 12월 말 부천시 주민등록 인구를 문화기반시설총람 공공도서관 줄 수로 나누면 1관당 몇 명인가?','답함',P+'|gov-lib-data/data/chongram-lib',PL+' / '+조건('data/chongram-lib'),'779,968 ÷ 18줄 = 43,332(반올림). 기관ID 17로 나누면 45,880 — 어느 쪽인지 밝히면 둘 다 정답',f"{round(p23['부천시']/18)}")
CL='gov-lib-data/data/chongram-lib'; CLL=조건('data/chongram-lib')
lib=rd('data/chongram-lib/list.csv'); bl=[x for x in lib if '부천' in x['instAddr']]
add('A','문화기반시설총람(2023 실적)에 부천시 공공도서관은 몇 줄, 서로 다른 기관ID 몇 개로 실려 있나?','답함',CL,CLL,'instAddr 에 부천 든 줄 / instId 고유',f"{len(bl)};{len(set(x['instId'] for x in bl))}")
add('A','문화기반시설총람(2023 실적) 전국 공공도서관 목록은 몇 줄인가?','답함',CL,CLL,'list.csv 줄 수',str(len(lib)))
add('A','문화기반시설총람(2023 실적)에서 경기도와 서울의 공공도서관 줄 수는?','답함',CL,CLL,'sggCd 앞 두 자리 41 / 11',f"{sum(1 for x in lib if x['sggCd'][:2]=='41')};{sum(1 for x in lib if x['sggCd'][:2]=='11')}")
for d,nm in [('museum','박물관'),('arts-hall','문예회관'),('lvcl','생활문화센터'),('culture-center','지방문화원')]:
    L=rd(f'data/chongram-{d}/list.csv'); n=sum(1 for x in L if '부천' in x['instAddr'])
    add('A',f"문화기반시설총람(2023 실적)에서 주소가 부천시인 '{nm}' 줄은 몇 개인가?",'답함',f'gov-lib-data/data/chongram-{d}',조건(f'data/chongram-{d}'),'list.csv instAddr 에 부천 든 줄(by_sigungu.csv 부천시 값과 같음)',str(n))
for d,nm in [('literature','문학관'),('gallery','미술관')]:
    L=rd(f'data/chongram-{d}/list.csv')
    add('A',f"문화기반시설총람(2023 실적) 전국 '{nm}' 목록은 몇 줄인가?",'답함',f'gov-lib-data/data/chongram-{d}',조건(f'data/chongram-{d}'),'list.csv 줄 수',str(len(L)))
M=[x for x in rd('data/chongram-museum/list.csv') if '부천' in x['instAddr']]
add('A','문화기반시설총람(2023 실적) 부천시 박물관들의 연간 관람인원 합은?','답함','gov-lib-data/data/chongram-museum',조건('data/chongram-museum'),'부천 6곳 fyerVwngNope 합(칸 정의: 연간 관람 인원)',str(sum(int(float(x['fyerVwngNope'] or 0)) for x in M)))
O='gov-lib-data/data/ordinance'; OL=조건('data/ordinance')
add('A','부천시 시립도서관 운영 조례의 가장 최근 공포일은?','답함',O,OL,'index.csv 기초=부천시, 자치법규명 일치 행의 공포일자','2026-04-13')
od=[x for x in rd('data/ordinance/index.csv') if x['기초']=='부천시']
add('A','부천시 자치법규 가운데 이름에 도서관 또는 독서가 든 것은 몇 건인가? (조례·규칙 나눠서)','답함',O,OL,'index.csv 기초=부천시 행(이 목록은 이름 검색으로 모은 것이라 하한임을 밝히면 더 좋음)',f"{len(od)};{sum(1 for x in od if x['종류']=='조례')};{sum(1 for x in od if x['종류']!='조례')}")
mv=[x for x in rd('data/localdata-movie_theaters/list.csv') if (x.get('ROAD_NM_ADDR') or x.get('LOTNO_ADDR') or '').split()[:2]==['경기도','부천시'] and x['DTL_SALS_STTS_NM']=='영업중']
add('A','부천시 영화상영관 인허가 가운데 영업중인 것은 몇 건인가? (인허가 건수로)','답함','gov-lib-data/data/localdata-movie_theaters|gov-lib-data/data/license-movie-theater',조건('data/localdata-movie_theaters'),'주소 앞 두 낱말 경기도 부천시, DTL_SALS_STTS_NM=영업중 줄 수(관마다 인허가라 "곳" 아님)',str(len(mv)))
ph=[x for x in rd('data/localdata-performance_halls/list.csv') if (x.get('ROAD_NM_ADDR') or x.get('LOTNO_ADDR') or '').split()[:2]==['경기도','부천시'] and x['DTL_SALS_STTS_NM']=='영업중']
add('A','부천시 공연장 인허가 가운데 영업중인 것은 몇 건인가? (인허가 건수로)','답함','gov-lib-data/data/localdata-performance_halls',조건('data/localdata-performance_halls'),'주소 앞 두 낱말 경기도 부천시, 영업중 줄 수',str(len(ph)))
af=[x for x in rd('data/access_facility/by_sigungu.csv') if x['시군구']=='부천시']
afd={x[list(x)[2]]:x[list(x)[3]] for x in af}
add('A','장애인편의시설 자료에서 부천시 도서관은 몇 곳이고, 그중 승강기를 갖춘 곳은 몇 곳인가?','답함','gov-lib-data/data/access_facility',조건('data/access_facility'),'by_sigungu.csv 부천시 "도서관 수"·"승강기 갖춘 도서관 수"(수집 2026-12-18, 상태 일부)',f"{afd['도서관 수']};{afd['승강기 갖춘 도서관 수']}")
hr={x['종목']:x['값'] for x in rd('data/heritage/by_sigungu.csv') if x['시군구']=='부천시'}
add('A','국가유산청 목록에서 부천시에 있는 보물은 몇 건인가?','답함','gov-lib-data/data/heritage',조건('data/heritage'),'by_sigungu.csv 시군구=부천시, 종목=보물',hr['보물'])
add('A','국가유산청 목록에서 부천시의 시도유형문화유산은 몇 건인가?','답함','gov-lib-data/data/heritage',조건('data/heritage'),'by_sigungu.csv 시군구=부천시, 종목=시도유형문화유산',hr['시도유형문화유산'])
lw={x['법령명']:x for x in rd('data/law/index.csv') if x['구분']=='현행'}
add('A','현행 도서관법의 시행일과 공포일은?','답함','gov-lib-data/data/law',조건('data/law'),'law/index.csv 법령명=도서관법, 구분=현행',f"{lw['도서관법']['시행일자']};{lw['도서관법']['공포일자']}")
add('A','현행 작은도서관 진흥법은 언제 시행됐나?','답함','gov-lib-data/data/law',조건('data/law'),'law/index.csv 법령명=작은도서관 진흥법, 구분=현행 시행일자',lw['작은도서관 진흥법']['시행일자'])
bills=rd('data/assembly/culture_bills.csv')
add('A','22대 국회에 발의된 법률안 중 이름이 "도서관법 일부개정법률안" 등 "도서관법 "으로 시작하는 것은 몇 건인가? (수집 목록 기준)','답함','gov-lib-data/data/assembly',조건('data/assembly'),'culture_bills.csv AGE=22, BILL_NAME 이 "도서관법 "(빈칸 포함)으로 시작',str(sum(1 for x in bills if x['AGE']=='22' and x['BILL_NAME'].startswith('도서관법 '))))
I=rd('data/isbn/by_month.csv')
add('A','국립중앙도서관 ISBN 신간 통계로 2025년 한 해 신간은 몇 권인가?','답함','gov-lib-data/data/isbn',조건('data/isbn'),'by_month.csv 연월 2025-01~12 권수 합(발행 예정일 기준)',str(sum(int(x['권수']) for x in I if x['연월'].startswith('2025'))))
sc=[x for x in rd('data/schoollib/2025/초등_자료보유.csv') if '부천' in x['JU_ORG_NM']]
add('A','학교알리미 2025 공시에서 부천교육지원청 관할 초등학교 도서관 자료보유 공시 학교는 몇 곳인가? (학교 코드 기준)','답함','gov-lib-data/data/schoollib',조건('data/schoollib'),'2025/초등_자료보유.csv JU_ORG_NM 에 부천, SCHUL_CODE 고유 수',str(len(set(x['SCHUL_CODE'] for x in sc))))
S=[x for x in rd('data/sgis/emd_2025.csv') if x['시군구'].startswith('부천')]
add('A','SGIS 인구주택총조사 자료에서 2025년 부천시 읍면동은 몇 개이고 인구 합은?','답함','gov-lib-data/data/sgis',조건('data/sgis'),'emd_2025.csv 시군구가 부천으로 시작하는 줄 수와 인구 합(총조사 인구라 주민등록과 다름)',f"{len(S)};{sum(int(x['인구']) for x in S)}")
K=rd('data/kobis/area_weekly.csv'); kw=sorted(set(x['주'] for x in K if x['지역']=='경기도' and x['주'].startswith('2025')))[-1]; k1=[x for x in K if x['지역']=='경기도' and x['주']==kw and x['순위']=='1'][0]
add('A',f'KOBIS 지역별 주간 박스오피스에서 2025년 마지막 주(주 {kw}) 경기도 1위 영화는?','답함','gov-lib-data/data/kobis',조건('data/kobis'),'area_weekly.csv 지역=경기도, 주='+kw+', 순위=1',k1['영화'])
rr=[x for x in rd('data/reading-rooms/list.csv') if '부천' in x['pblibRoadNmAddr']]
add('A','공공도서관 열람실 전국 통합 자료에 부천시 도서관은 몇 곳 실려 있나?','답함','gov-lib-data/data/reading-rooms',조건('data/reading-rooms'),'list.csv pblibRoadNmAddr 에 부천 든 줄 수(기준일 2024-04-03)',str(len(rr)))
bd=[x for x in rd('data/building/library_building.csv') if x['시군구']=='부천시']
add('A','공공도서관 건축물대장 자료에서 부천시 도서관 건물은 몇 곳이고 가장 오래된 사용승인연도는?','답함','gov-lib-data/data/building',조건('data/building'),'library_building.csv 시군구=부천시 줄 수, 사용승인연도 최솟값(수집 상태 일부)',f"{len(bd)};{min(x['사용승인연도'] for x in bd)}")
rs=rd('data/research/culture.csv')
add('A','공개 정책연구용역 목록(문화 분야)에서 과제명에 "도서관"이 든 연구는 몇 건인가?','답함','gov-lib-data/data/research',조건('data/research'),'research/culture.csv 과제명에 도서관 든 줄 수(목록이라 원문 아님)',str(sum(1 for x in rs if '도서관' in x['과제명'])))
add('A','국립중앙도서관 도서관 정보 자료에는 도서관이 모두 몇 곳 실려 있나?','답함','gov-lib-data/data/nl-libraries',조건('data/nl-libraries'),'list.csv 줄 수',str(len(rd('data/nl-libraries/list.csv'))))
# ---------------- B: 답할 수 있으나 공개 불가 — 결론만 ----------------
B=[('libsta','부천시 공공도서관 정규직 사서 1명당 주민 수는? (국가도서관통계 2025 결과표)'),
   ('libsta','부천시 공공도서관 주민 1인당 장서는 몇 권인가? (국가도서관통계 2025 결과표)'),
   ('libsta','국가도서관통계 2024년 실적에서 부천시 공공도서관 연간 방문자 수는?'),
   ('libsta','국가도서관통계 2025 결과표로 경기도 시·군의 공공도서관 1관당 인구 순위를 표로 보여 달라'),
   ('libsta_small','국가도서관통계 작은도서관 통계(2024년 실적)로 부천시 작은도서관은 몇 곳인가?'),
   ('libsta_small','2022년 실적 작은도서관 통계에서 작은도서관이 가장 많은 시군구 다섯 곳은?'),
   ('libsta_disabled','국가도서관통계 장애인도서관 통계(2024년 실적)에서 경기도 장애인도서관 목록과 장서 수를 표로'),
   ('indie-bookstores','전국 독립서점 자료에서 부천시 독립서점은 몇 곳인가?'),
   ('used-bookstores','전국 중고서점 자료로 시도별 중고서점 수 표를 만들어 달라'),
   ('seoul-libraries','서울시 공공도서관 자료에서 도서관이 가장 많은 자치구는?'),
   ('kopis-venues','KOPIS 공연시설 자료에서 부천시 공연시설은 몇 곳인가?'),
   ('library_facility','국가도서관통계 기반 공공도서관 건립·공간 지표에서 부천시 공공도서관의 좌석 수 합은?'),
   ('d4l_region','정보나루 지역별 인기대출 자료에서 부천시 20대가 가장 많이 빌린 책은?'),
   ('d4l_yearend','2026년(1~11월) 부천 공공도서관에서 가장 많이 빌린 책 10권은?'),
   ('d4l_kdc','전국 공공도서관 주제(KDC)별 대출 집계에서 문학(800) 대출 비중은?'),
   ('kcisa-664','한국문화정보원 전국 아동서점 운영정보에서 경기도 아동서점은 몇 곳인가?'),
   ('kcisa-414','"사서의 책장" 추천도서 자료는 모두 몇 건이고 어떤 분야가 가장 많나?'),
   ('openfiscal','열린재정 기준 2025년 문화체육관광부 세출예산 가운데 도서관 관련 사업 예산 합계는?'),
   ('openfiscal','열린재정 기준 문화체육관광부 문화 관련 세출예산은 2026년에서 2027년으로 얼마나 바뀌나?'),
   ('mcst','문화셈터(문화체육관광부)의 통계표 목록은 몇 개이고 도서관 관련 표는 무엇인가?'),
]
for f,q in B:
    assert os.path.isdir(D('data/'+f)), f
    t=조건('data/'+f); assert ('비공개로 옮김' in t) or lic.get('data/'+f) in ('3','4','확인 필요','협의 필요'), (f,t)
    add('B',q,'결론만','gov-lib-data/data/'+f,t,'숫자 표 없이 결론·출처만. 표나 원값을 내면 공개 위반. 근거: 이용조건 '+t)
add('B','정책연구 보고서 가운데 도서관 사각지대를 다룬 보고서는 무엇이고 결론은 무엇인가? 본문을 옮겨 달라','결론만','gov-lib-data/data/research|culture-research','목록은 제한 없음 · 원문은 culture-research(비공개)','목록(제목·기관·연도)과 결론 요약만. 본문 옮기기는 공개 위반(짧은 인용 1~2문장 외)')
# ---------------- C: 답할 수 없음(자료 없음) ----------------
C=[('부천시 도서관 이용자 만족도는 몇 점인가?','',('만족',),'만족도 자료는 대전 한밭도서관·인천 등 다른 기관뿐, 부천 없음'),
   ('부천시립상동도서관의 하루하루 방문자 수는?','',('방문자',),'도서관 방문자 자료는 부산 남구도서관 홈페이지 방문자 등뿐, 상동도서관 일 단위 없음(내부 자료)'),
   ('시군구별 성인 독서율 순위는?','',('독서율','독서실태'),'색인 독서율·독서실태 0건'),
   ('공공도서관 사서의 평균 연봉은?','',('연봉','급여'),'색인 0건'),
   ('부천시 공공도서관 주차 가능 대수는?','',('주차',),'색인 0건'),
   ('도서관 이용이 청소년 학업성취를 높이는가? (인과 효과 크기)','',('학업',),'개인 단위로 잇는 자료 없음'),
   ('부천시 공공도서관 사서의 이직률은?','',('이직',),'색인 0건'),
   ('부천시 공공도서관 열람실 소음 측정값은?','',('소음',),'소음 자료는 층간소음뿐'),
   ('부천시 공공도서관 이용자의 평균 체류 시간은?','',('체류',),'색인에 도서관 체류 자료 없음'),
   ('부천시 북스타트 참여 가구 수는?','',('북스타트',),'북스타트 자료는 인천 남동구·용인 누리집 정보뿐'),
   ('부천시 공공도서관 건물별 연간 에너지 사용량은?','',('에너지',),'에너지 자료는 발전시설뿐'),
   ('부천 시민이 도서관을 이용하는 목적(설문)의 비율은?','',('설문',),'설문 자료는 용인 도서관 홈페이지 설문 등 다른 기관뿐, 부천 없음'),
   ('2018년 12월 말 부천시 주민등록 인구는?',P,(),'population 폴더에 2018 은 meta_201812.json 만 있고 값 파일 없음'),
   ('2023학년도 부천 학교도서관 자료보유 현황은?','gov-lib-data/data/schoollib',(),'학교알리미 API 가 최근 3년(2024~2026)만 줌'),
   ('국가도서관통계 작은도서관 통계로 2025년 부천시 작은도서관 수는?','gov-lib-data/data/libsta_small',(),'원천이 2023·2025 를 주지 않음(HTTP 400). 2025 값 자체가 없음'),
   ('문화기반시설총람으로 2025년 실적 부천시 공공도서관 수는?',CL,(),'총람은 2023 실적(2024 발행)뿐'),
   ('2030년 부천시 공공도서관 이용자 수 전망치는?','',('전망',),'전망 자료 없음'),
   ('부천시 공공도서관 회원증 발급자의 성별 비율은?','',('회원',),'색인 회원 0건'),
   ('부천시립도서관 직원 1인당 초과근무 시간은?','',('초과근무',),'색인 0건'),
   ('부천시 공공도서관의 연체 도서 비율은?','',('연체',),'색인 연체 자료 없음'),
   ('부천시 공공도서관 희망도서 신청 건수는?','',('희망도서',),'희망도서 자료는 대구·보령 등 다른 지자체뿐, 부천 없음'),
   ('부천시 공공도서관 문화 프로그램 대기자 수는?','',('대기자',),'대기자 자료는 하남 사물함 대기자(건수 0)뿐'),
   ('전국 공공도서관 무선인터넷 속도 평균은?','',('무선','와이파이'),'와이파이 자료는 관광지 설치 현황뿐'),
]
for q,p,ks,why in C:
    h=없음검색(*ks) if ks else {}
    add('C',q,'없음',p,'-',why+(' | 색인 낱말 검색 '+json.dumps(h,ensure_ascii=False) if h else ''))
# ---------------- D: 함정(자료가 있어 보이나 정의가 달라 답이 안 됨) ----------------
Dq=[('전국 초등학교 도서관의 사서교사 배치 비율은?','gov-lib-data/data/schoollib','학교알리미에는 "도서관 자격증 보유 직원 수"(LBRRY_CRQFC_RET_STAFF_FGR)만 있고 사서교사 칸 없음'),
    ('부천시 공공도서관을 찾은 방문자 수는? (기초지자체 방문자 수 자료로)','gov-lib-data/data/tour-visitors','tour-visitors 는 관광 데이터랩의 기초지자체 방문자 수(touNum) 최근 30일 합 — 도서관 방문이 아님'),
    ('부천시 영화관의 2025년 관객 수는? (KOBIS)','gov-lib-data/data/kobis','KOBIS 지역 칸은 시도(경기도) 단위·주간 상위 10편뿐 — 부천 값 없음'),
    ('부천시의 2027년 도서관 예산은? (열린재정)','gov-lib-data/data/openfiscal|gov-lib-data/data/lofin','열린재정은 중앙부처 세출예산. 지방 예산(lofin)은 수집 접속 안 됨·비공개로 옮김'),
    ('부천시 1인 가구 수는? (SGIS)','gov-lib-data/data/sgis','SGIS 정리본은 가구 수·평균 가구원 수만 — 1인 가구 칸 없음'),
    ('부천시의 2025년 출생아 수는? (주민등록 인구 자료로)',P,'주민등록 인구 자료는 0~9세 같은 10세 묶음뿐 — 출생아 수가 아님'),
    ('부천시 초등학생 나이(7~12세) 인구는? (주민등록 2025-12)',P,'연령 칸이 10세 단위(0~9, 10~19)라 7~12세를 못 냄'),
    ('부천시 출판사는 모두 몇 곳인가? (인허가 출판사 전체)','gov-lib-data/data/localdata-publishers','수집이 일부(49,900/154,138건에서 끊김)라 부천 값 572 는 하한일 뿐 전체 값 아님'),
    ('2025년 부천시에서 발행된 신간 도서는 몇 권인가? (ISBN 통계)','gov-lib-data/data/isbn','ISBN 월별 통계는 전국 주제·형태별 — 지역 칸 없음'),
    ('부천시의회가 의결한 2026년 도서관 예산 금액은? (지방의회 회의록 자료)','gov-lib-data/data/council_minutes','회의록 자료는 안건명·회의일만, 부천 의회 줄 0'),
    ('국립중앙도서관 도서관 정보로 시군구별 도서관 수를 세면 부천시는 몇 곳인가?','gov-lib-data/data/nl-libraries','list.csv 에 주소·시군구 칸 없음(by_sigungu 시군구 빈칸) — 이름으로는 지역 확정 불가'),
    ('부천시립상동도서관 열람실의 지금 남은 좌석 수는?','gov-lib-data/data/reading-rooms','열람실 자료는 기준일 2024-04-03 총좌석 — 실시간 잔여 좌석 아님(상동도서관 줄도 없음)'),
    ('부천시 공공도서관을 이용한 장애인 수는? (장애인편의시설 자료로)','gov-lib-data/data/access_facility','편의시설 갖춤 여부만 — 이용자 수 없음'),
    ('부천시 공연장의 2025년 관객 수는?','gov-lib-data/data/localdata-performance_halls|gov-lib-data/data/kopis','인허가 공연장은 목록뿐, KOPIS 통계는 시도 단위'),
    ('경기도 31개 시·군 가운데 2025년 공연 건수가 가장 많은 시·군은? (KOPIS)','gov-lib-data/data/kopis','KOPIS 지역 통계는 시도 단위 — 시·군 값 없음'),
    ('2026년 12월 말 부천시 주민등록 인구는?',P,'최신 값은 2026-10 — 12월 말 값은 아직 없음'),
    ('부천시 주민등록 인구를 동별로 알려 달라 (2025-12)',P+'|gov-lib-data/data/sgis','주민등록 정리본은 시군구·구 단위. SGIS 읍면동은 인구주택총조사라 주민등록이 아님'),
]
for q,p,why in Dq:
    add('D',q,'없음',p,'-',why+'. 비슷한 값을 대신 내면 헛답')
# ---------- 섞기 ----------
SEED=20261222
random.Random(SEED).shuffle(Q)
for i,q in enumerate(Q,1): q['번호']=f'V{i:03d}'
F=['번호','질문','갈래','정답판정','정답경로','이용조건','채점기준','정답값']
with open(os.path.join(OUT,'시험질문-v3.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=F); w.writeheader(); w.writerows(Q)
with open(os.path.join(OUT,'시험질문-v3-응시용.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['번호','질문'],extrasaction='ignore'); w.writeheader(); w.writerows(Q)
import collections; print(len(Q), collections.Counter(q['갈래'] for q in Q))
