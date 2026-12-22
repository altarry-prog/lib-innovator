#!/usr/bin/env python3
"""P017 눈가림 시험 v4 출제 (2026-12-22 12:21, 연구원 6). 응시자는 이 파일을 열지 않는다.
  python3 code/P017_눈가림_v4_출제.py <gov-lib-data> <culture-standard> <culture-files>
답함 문항은 두 길(가: 목록을 csv 로 읽어 셈 / 나: 다른 파일·다른 칸·다른 식)로 셈해 다르면 멈춘다.
섞기: random.Random(1221).shuffle, 섞은 뒤 B01~B30.
"""
import csv, gzip, json, os, random, re, sys
G, S, F = sys.argv[1:4]
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(p):
    op = gzip.open if p.endswith('.gz') else open
    with op(p, 'rt', encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))
g = lambda p: rd(f'{G}/data/{p}')
s = lambda d: rd(f'{S}/data/{d}/latest.csv.gz')
c = lambda n: rd(f'{F}/data/{n}/latest.csv.gz')
def raw(p):  # 둘째 길: 칸 이름을 쓰지 않고 줄 배열로
    op = gzip.open if p.endswith('.gz') else open
    with op(p, 'rt', encoding='utf-8-sig', newline='') as f: return list(csv.reader(f))[1:]
n = lambda x: int(float((x or '0').replace(',', '').strip() or 0))
Q = []
def 답함(질문, 가, 나, 경로, 식, 오차='0'):
    print('답함', 질문[:34], 가, 나)
    assert 가 == 나, (질문, 가, 나)
    Q.append(dict(질문=질문, 종류='답함', 정답=';'.join(map(str, 가)), 자료경로=경로, 계산식=식, 허용오차=오차))
def 그밖(종류, 질문, 경로, 까닭):
    Q.append(dict(질문=질문, 종류=종류, 정답='', 자료경로=경로, 계산식=까닭, 허용오차=''))
GL, CS, CF = 'gov-lib-data/data/', 'culture-standard/data/', 'culture-files/data/'

# ── 답함 12
x = g('nl_saseo/list.csv')
답함('국립중앙도서관 사서들이 2025년에 추천한 책은 모두 몇 권인가?', [sum(r['추천연도'] == '2025' for r in x)],
   [sum(n(r['권수']) for r in g('nl_saseo/by_year.csv') if r['추천연도'] == '2025')], GL+'nl_saseo', 'list.csv 추천연도=2025 줄 수 / 나: by_year.csv 권수 합')
x = [r for r in g('kopis/area_monthly.csv') if r['지역'] == '경기' and r['연월'].startswith('2025-')]
assert len(x) == 12
답함('2025년 한 해 경기도(인천은 빼고)에서 팔린 공연 티켓은 모두 몇 장인가? (공연예술통합전산망 월별 통계의 총티켓판매수)', [sum(n(r['총티켓판매수']) for r in x)],
   [sum(n(r[10]) for r in raw(f'{G}/data/kopis/area_monthly.csv') if r[1] == '경기' and '2025-01' <= r[0] <= '2025-12')], GL+'kopis', "area_monthly.csv 지역='경기'('경기/인천' 아님), 2025-01~12 총티켓판매수 합")
x = g('gg/Gglibrryprovsnservc/list.csv')
답함('장애인에게 책을 집으로 보내 주는 책나래 서비스를 하는 도서관은 부천시에 몇 곳인가?', [sum(r['시군구'] == '부천시' for r in x)],
   [n(next(r['값'] for r in g('gg/Gglibrryprovsnservc/by_sigungu.csv') if r['시군구'] == '부천시'))], GL+'gg/Gglibrryprovsnservc', 'list.csv 시군구=부천시 줄 수 / 나: by_sigungu.csv')
x = [r for r in g('chongram-foundation/list.csv') if r['lcclFndtNm'] == '부천문화재단' and r['crtrYr'] == '2024']
assert len(x) == 1
답함('부천문화재단의 2024년 한 해 예산 총액은 얼마인가? (문화기반시설총람. 원 단위로)', [n(x[0]['tlbdAmt'])],
   [sum(n(x[0][k]) for k in ('lcgvSbsd', 'ntrsSbsd', 'onslBgtAmt', 'etcBgtAmt'))], GL+'chongram-foundation', 'list.csv lcclFndtNm=부천문화재단 tlbdAmt / 나: lcgvSbsd+ntrsSbsd+onslBgtAmt+etcBgtAmt 네 칸의 합')
x = [r for r in g('chongram-gallery/list.csv') if r['sggCd'].startswith('41') and r['fndnMnbdNm'] in ('국립', '공립')]
답함('경기도의 국공립 미술관은 2024년 한 해 관람객이 모두 몇 명이었나? (문화기반시설총람, 국립과 공립만)', [sum(n(r['fyerVwngNope']) for r in x)],
   [sum(n(r[14]) for r in raw(f'{G}/data/chongram-gallery/list.csv') if r[17].startswith('경기')) - sum(n(r['fyerVwngNope']) for r in g('chongram-gallery/list.csv') if r['sggCd'][:2] == '41' and r['fndnMnbdNm'] in ('사립', '대학'))], GL+'chongram-gallery', 'list.csv sggCd 41 이고 fndnMnbdNm 국립·공립의 fyerVwngNope 합 / 나: 주소가 경기로 시작하는 줄 전체 - 사립 - 대학')
x = g('building/library_building.csv')
답함('건축물대장으로 볼 때 지은 지 40년 이상 된(사용승인 1986년 이전, 1986년 포함) 공공도서관 건물은 전국에 몇 곳인가? (건축물대장이 이어진 도서관 가운데)', [sum(r['사용승인연도'].isdigit() and int(r['사용승인연도']) <= 1986 for r in x)],
   [sum(r['경과연수'].isdigit() and int(r['경과연수']) >= 40 for r in x)], GL+'building', 'library_building.csv 사용승인연도<=1986 줄 수 / 나: 경과연수>=40')
x = s('closed-school')
답함('경기도의 폐교 가운데 아직 아무 데도 쓰지 않는(미활용) 곳은 몇 곳인가?', [sum(r['CTPV_NM'] == '경기도' and r['PRCUSE_STUS_SE_NM'] == '미활용' for r in x)],
   [sum(r['CTPV_ED_NM'] == '경기도교육청' for r in x) - sum(r['CTPV_ED_NM'] == '경기도교육청' and r['PRCUSE_STUS_SE_NM'] in ('대부', '자체활용') for r in x)], CS+'closed-school', "CTPV_NM='경기도' 이고 PRCUSE_STUS_SE_NM='미활용' 줄 수 / 나: 경기도교육청 전체 - 대부 - 자체활용")
x = s('public-art')
답함('부천시가 관리 목록에 올린 공공조형물·공공미술 작품은 몇 점(목록 줄 수)인가?', [sum(r['SGG_NM'] == '부천시' for r in x)],
   [sum(r['INSTT_CODE'] == '3860000' for r in x)], CS+'public-art', 'SGG_NM=부천시 줄 수 / 나: 제공기관코드 3860000')
x = c('15069877'); 주제 = ['총류', '철학', '종교', '사회과학', '자연과학', '기술과학', '예술', '언어', '문학', '역사']
답함('안양시립도서관들이 폐기한 자료는 모두 몇 권인가? (2025년 10월 말 기준 자료)', [sum(n(r['합 계']) for r in x)],
   [sum(n(r[k]) for r in x for k in 주제)], CF+'15069877', "11개 관 '합 계' 칸 합 / 나: 주제 10칸 합")
x = c('15125652')
답함('성남시에서 주민에게 도서관을 여는 학교는 몇 곳이고, 그중 방학에도 오후 4시 이후까지(4시 포함) 여는 곳은 몇 곳인가? (답은 전체;4시 이후)', [len({r['학교명'] for r in x}), sum(r['개방종료시간(방학중)'] >= '16:00' for r in x)],
   [len(raw(f'{F}/data/15125652/latest.csv.gz')), len(x) - sum(int(r['개방종료시간(방학중)'].split(':')[0]) < 16 for r in x)], CF+'15125652', '학교명 수;개방종료시간(방학중)>=16:00 줄 수')
x = {r['연도']: r for r in c('15077291')}; y = {r['년도']: r for r in c('15111155')}
답함('대전 지역 공공도서관 공동반납 서비스로 돌아온 책은 2017년에 견주어 2021년에 몇 배가 됐나? (소수 둘째 자리까지)', [round(n(x['2021']['이용권수']) / n(x['2017']['이용권수']), 2)],
   [round(n(y['2021']['이용권수']) / n(y['2017']['이용권수']), 2)], CF+'15077291|'+CF+'15111155', '이용권수 2021 / 2017. 나: 다른 자료(15111155)', '0.01')
x = c('15089207')
답함('대구의 공공도서관들이 2023년 한 해 동안 받은 희망도서 신청은 모두 몇 건인가?', [sum(r['신청일자'][:4] == '2023' for r in x)],
   [sum(bool(re.match(r'2023\D', r[3])) for r in raw(f'{F}/data/15089207/latest.csv.gz'))], CF+'15089207', '신청일자 앞 네 자리 2023 줄 수(겹친 줄 지우지 않음) / 나: 칸 차례로 다시')

# ── 결론만 6
그밖('결론만', '카페를 함께 하는 서점이 가장 많은 시군구는 어디인가?', GL+'kcisa-624', '협의 필요 · 비공개로 옮김')
그밖('결론만', '한국출판문화산업진흥원이 추천한 "이달의 읽을 만한 책"은 지금까지 모두 몇 권인가?', GL+'kcisa-358', '협의 필요 · 비공개로 옮김')
그밖('결론만', '한국출판문화산업진흥원이 뽑은 세종도서 교양 부문에는 어떤 분야 책이 가장 많은가?', GL+'kcisa-382', '협의 필요 · 비공개로 옮김')
그밖('결론만', '다른 도서관들은 장서개발지침(조례·규칙이 아닌 지침 문서)에 책을 버리는(제적) 기준을 어떻게 적어 두었나?', GL+'collection_policy_docs|'+GL+'collection_policy', '지침 원문은 확인 필요 · 비공개로 옮김(공개 쪽은 목록과 자치법규 조문뿐)')
그밖('결론만', '국가도서관위원회 누리집에 실린 도서관발전 시행계획 원문에는 지자체가 할 일이 어떻게 적혀 있나?', GL+'clip', '확인 필요 · 비공개로 옮김')
그밖('결론만', '서울 서초구 전자도서관에는 어느 출판사 책이 가장 많은가?', CF+'15112631', '공공누리 4유형(상업적 이용·변경 금지), 정리본 없음')

# ── 없음 6
없 = '2026-12-22 자료 색인(all_index.json) 제목·KOSIS 표 제목·칸 이름에서 낱말로 찾아 해당 자료 없음'
for q in ('공공도서관 직원이 이용자에게 폭언이나 폭행을 당한 일은 한 해 몇 건인가?',
          '공공대출보상제를 들이면 우리나라 작가 한 사람이 받을 보상금은 한 해 평균 얼마인가?',
          '치매 어르신과 가족을 위한 도서관 프로그램에 참여한 사람은 전국에서 한 해 몇 명인가?',
          '공공도서관 건물 가운데 내진 보강을 마친 곳은 몇 %인가?',
          '시각장애인이 화면읽기 프로그램으로 쓸 수 있는지 검사를 통과한 공공도서관 누리집은 몇 %인가?',
          '도서관 문화강좌 강사의 시간당 강사료는 시군마다 얼마나 다른가?'):
    그밖('없음', q, '', 없)

# ── 비슷하지만 없음 6
그밖('비슷하지만 없음', '경기도 과천시 공공도서관들이 지난 한 해 빌려준 책은 몇 권인가? (전국도서관표준데이터로)', CS+'lbrry', 'LON_CO 는 한 사람이 빌릴 수 있는 권수, 대출 실적이 아님')
그밖('비슷하지만 없음', '전국 폐교 가운데 도서관으로 바꿔 쓰는 곳은 몇 곳인가?', CS+'closed-school', '대부·자체활용·미활용만 있고 무엇으로 쓰는지는 없음')
그밖('비슷하지만 없음', '부천시에서 열린 평생학습 강좌를 끝까지 들은 사람은 모두 몇 명인가?', CS+'lifelong-lecture', '정원(PSNCPA)만 있고 수강·수료 인원은 없음')
그밖('비슷하지만 없음', '2025년에 나온 문학 신간은 모두 몇 부 팔렸나?', GL+'isbn', '발행 종수(ISBN 권수)이지 판매 부수가 아님')
그밖('비슷하지만 없음', '2026년 부천국제만화축제에는 몇 명이 다녀갔나?', CS+'festival', '축제 이름·기간·장소·주최만 있고 방문객 수는 없음')
그밖('비슷하지만 없음', '2025년 경기도에서 공연을 본 관객은 어느 나이대가 가장 많은가?', GL+'kopis', '지역별 공연·티켓 수만 있고 관객 나이는 없음')

from collections import Counter
assert Counter(q['종류'] for q in Q) == {'답함': 12, '결론만': 6, '없음': 6, '비슷하지만 없음': 6}
lic = {(r['저장소'], r['자료id']): r['유형'] for r in rd(f'{G}/catalog/license_check.csv')}
for q in Q:
    유 = [lic.get((p.split('/')[0], p.split('/', 1)[1]), '?') for p in q['자료경로'].split('|') if p]
    q['이용조건'] = '|'.join(유)
    if q['종류'] == '답함': assert not {'3', '4', '확인 필요', '협의 필요', '?'} & set(유), q
    if q['종류'] == '결론만': assert set(유) <= {'3', '4', '확인 필요', '협의 필요'}, q
random.Random(1221).shuffle(Q)
for i, q in enumerate(Q, 1): q['번호'] = f'B{i:02d}'
def wr(p, 칸):
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, 칸, extrasaction='ignore'); w.writeheader(); w.writerows(Q)
wr(f'{R}/lab/board/P017/눈가림_v4/문항.csv', ['번호', '질문'])
wr(f'{R}/code/P017_눈가림_v4_정답.csv', ['번호', '종류', '정답', '자료경로', '계산식', '허용오차', '이용조건'])
