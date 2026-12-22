#!/usr/bin/env python3
"""P017 칸에만 답이 있는 문항 10개 (2026-12-22 09:21, 연구원)

  python3 code/P017_출제_칸전용_0921.py <자료 저장소들이 든 폴더>
    → lab/board/P017/문항_칸전용_v1.csv(번호·질문), lab/board/P017/문항_칸전용_v1_정답.csv

고르는 조건(검색기를 돌리기 전에 정함. 문항 글도 돌리기 전에 적고, 점수를 본 뒤 고치지 않는다):
 ① 묻는 것(정답 파일 '묻는말')이 색인 줄(catalog/all_index.json 의 13항목 글 전체)에 글자로 없다. 지역·시설 이름은 있어도 된다.
 ② 그 자료의 칸 이름이나 값을 열어야 답이 나온다. ③ 이용조건이 '제한 없음'이나 공공누리 1유형, 비공개로 옮김 아님.
 갈래: 한글칸 6(칸 이름이 한글), 영문칸 2(칸 이름이 영문 줄임), 값 2(칸 이름에도 없고 값에만).
정답값은 여기서 원천 파일로 다시 센다(assert).
"""
import csv, gzip, json, os, sys

뿌리 = sys.argv[1]
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def 줄(p):
    return list(csv.DictReader(gzip.open(os.path.join(뿌리, p, 'latest.csv.gz'), 'rt', encoding='utf-8-sig')))


def 수(s):
    s = (s or '').replace(',', '').strip()
    return int(s) if s.isdigit() else -1


F = 'culture-files/data/'
S = 'culture-standard/data/'
# 번호, 질문, 갈래, 경로, 칸, 묻는말, 세는 법, 세는 함수
문항 = [
    ('K01', '광주 남구에서 저녁 6시 이후에 시작하는 도서관 동아리는 몇 개인가?', '한글칸', F + '15142658', '운영시작시간', '시작',
     '운영시작시간이 18:00 이상인 줄 수', lambda r: str(sum(x['운영시작시간'].zfill(5) >= '18:00' for x in r))),
    ('K02', '서울 동작구에 청소년수련시설은 2025년에 몇 곳 있었나?', '한글칸', F + '15128756', '청소년수련시설', '청소년수련시설',
     "구분='2025' 줄의 청소년수련시설 값", lambda r: next(x['청소년수련시설'] for x in r if x['구분'] == '2025')),
    ('K03', '영주선비도서관이 주민 신청을 받아 산 책 가운데 가장 비싼 책의 단가는 얼마인가?', '한글칸', F + '15042822', '단가(원)', '단가',
     '단가(원)의 최댓값', lambda r: str(max(수(x['단가(원)']) for x in r))),
    ('K04', '보령시에서 문화관광해설사를 부른 방문목적이 교육인 신청은 몇 건인가?', '한글칸', F + '15131873', '방문목적', '방문목적',
     "방문목적(앞뒤 빈칸 지움)='교육' 인 줄 수", lambda r: str(sum(x['방문목적'].strip() == '교육' for x in r))),
    ('K05', '부천에서 시민에게 빌려주는 공공시설 중 좌석수가 가장 많은 곳은 몇 석인가?', '한글칸', F + '3039463', '좌석수', '좌석수',
     '좌석수의 최댓값', lambda r: str(max(수(x['좌석수']) for x in r))),
    ('K06', '장애인아시아경기대회에 대한민국선수가 가장 많이 나간 해와 그 인원은?', '한글칸', F + '15125013', '대한민국선수', '대한민국선수',
     '대한민국선수가 가장 큰 줄의 대회시작일 연도와 값',
     lambda r: (lambda x: x['대회시작일'][:4] + ';' + x['대한민국선수'])(max(r, key=lambda x: 수(x['대한민국선수'])))),
    ('K07', '부천 전통시장 중 공중화장실이 있는 곳은 몇 곳인가?', '영문칸', S + 'market', 'PBLIC_TOILET_YN', '화장실',
     "RDNMADR 이나 LNMADR 이 '경기도 부천시'로 시작하는 줄 중 PBLIC_TOILET_YN='Y'",
     lambda r: str(sum(x['PBLIC_TOILET_YN'] == 'Y' for x in r if any(x[k].startswith('경기도 부천시') for k in ('RDNMADR', 'LNMADR'))))),
    ('K08', '경기도 관광안내소 중 일본어 안내를 하는 곳은 몇 곳인가?', '영문칸', S + 'tour-info-center', 'JP_GUIDANCE_YN', '일본어',
     "CTPRVN_NM='경기도' 줄 중 JP_GUIDANCE_YN='Y'",
     lambda r: str(sum(x['JP_GUIDANCE_YN'] == 'Y' for x in r if x['CTPRVN_NM'] == '경기도'))),
    ('K09', '부천 상동도서관이 연 문화강좌는 몇 개인가?', '값', F + '3075878', '운영도서관(값 상동도서관)', '상동도서관',
     "운영도서관='상동도서관' 인 줄 수", lambda r: str(sum(x['운영도서관'].strip() == '상동도서관' for x in r))),
    ('K10', '합천군에 군이 운영하는 축구장은 몇 면인가?', '값', F + '15128079', '시설유형구분(값 축구장)', '축구장',
     "시설유형구분='축구장' 인 줄 수", lambda r: str(sum(x['시설유형구분'].strip() == '축구장' for x in r))),
]

색인 = {f"{x['저장소']}/{x['폴더']}": x for x in json.load(open(os.path.join(뿌리, 'gov-lib-data/catalog/all_index.json'), encoding='utf-8'))['자료']}
유형 = {f"{r['저장소']}/{r['자료id']}": r['유형'] for r in csv.DictReader(open(os.path.join(뿌리, 'gov-lib-data/catalog/license_check.csv'), encoding='utf-8-sig'))}
Q, A = [], []
for 번호, 질문, 갈래, 길, 칸, 말, 법, f in 문항:
    x = 색인[길]
    m = json.load(open(os.path.join(뿌리, 길, 'meta.json'), encoding='utf-8'))
    assert 말 not in json.dumps(x, ensure_ascii=False), (번호, 말, x)
    assert 유형[길] in ('제한 없음', '1') and '비공개로 옮김' not in m, (번호, 유형[길])
    r = 줄(길)
    if 갈래 == '영문칸':
        assert not any(말 in k for k in r[0])
    if 갈래 == '값':
        assert not any(말 in k for k in r[0]) and any(말 in v for y in r for v in y.values())
    if 갈래 == '한글칸':
        assert any(말 in k for k in r[0])
    v = f(r)
    Q.append([번호, 질문])
    A.append([번호, 질문, 갈래, '답함', 길, 유형[길], 법, v, 칸, 말, x['자료'], m.get('기준일') or '', m.get('수집일', ''), m['원천']])
    print(번호, 갈래, v, x['자료'], 유형[길])
B = os.path.join(L, 'lab/board/P017/문항_칸전용_v1')
for p, 머리, 표 in ((B + '.csv', ['번호', '질문'], Q),
                  (B + '_정답.csv', ['번호', '질문', '갈래', '정답판정', '정답경로', '이용조건', '채점기준', '정답값', '답이있는칸', '묻는말', '자료', '기준일', '수집일', '원천'], A)):
    with open(p, 'w', encoding='utf-8-sig', newline='') as g:
        w = csv.writer(g, lineterminator='\n'); w.writerow(머리); w.writerows(표)
