# -*- coding: utf-8 -*-
"""P028 첫 단계(2026-12-21 22시) — 도서관 관련 법률 개정안을 골라 '지자체·도서관에 새로 요구하는 일' 유형으로 나눈다.

쓰는 법: python3 code/P028_개정안_유형.py <gov-lib-data 경로> <출력 csv> [P023 명단 csv]
원천: gov-lib-data data/assembly/culture_bills.csv · summaries.csv (열린국회정보 오픈API, 수집 2026-12-20,
      이용조건: 출처 표시 — "출처: 국회사무처 열린국회정보"). 발의자 이름은 원천에서 이미 빠져 있다.

고르는 규칙: 법률안 이름이 '도서관법 ' · '작은도서관 진흥법 ' · '독서문화진흥법 ' 으로 시작하는 것(일부·전부개정).
  뺀 것: 국회도서관법·학교도서관진흥법·대학도서관진흥법(지자체 공공도서관이 대상 아님), 점자법(도서관법 아님).
유형: 요약(제안이유·주요내용)에서 아래 순서로 처음 맞는 하나. 정치적 평가·찬반은 하지 않는다.
  0 요약 없음
  1 전부개정(여러 갈래)            — 이름에 '전부개정'
  2 국가기관만(지자체 요구 없음)    — 국립중앙도서관·납본·국립장애인도서관·해외·한국자료실 이고, 지방자치단체·시ㆍ도·지역도서관·광역·모든 도서관 이 없음
  3 기증 모집 허용                  — 기부금품
  4 이용 제한·자료 심의             — 성범죄
  5 시민 참여·공론장                — 공론장|시민 참여|시민들이 직접 참여
  6 감염병·안전 계획               — 감염병|방역
  7 디지털 독서                     — 디지털 독서
  8 작은도서관 등록·지원            — 작은도서관
  9 용어·체계 정비                  — 보호감호|알기 쉽|한글화|한자어|통합특별시|특별자치시장|50만 이상|초ㆍ중등교육법|전문도서관과 특수도서관|명칭을 변경
 11 독서동아리·독서토론 지원        — 독서동아리|독서토론   (10보다 먼저 본다)
 10 장애인·지식정보 취약계층 서비스  — 장애인|취약계층|독서소외
 12 설립·재정(국비·우선 설립·사전평가·직영) — 설립|건립|운영비|사전평가|특화도서관|직접 운영
 13 기타
"""
import csv, re, sys
from collections import Counter

B = sys.argv[1].rstrip('/') + '/data/assembly/'
OUT = sys.argv[2]
P023 = sys.argv[3] if len(sys.argv) > 3 else None

PICK = re.compile(r'^(도서관법|작은도서관 진흥법|독서문화진흥법) ')
LOCAL = re.compile(r'지방자치단체|시ㆍ도|지역도서관|광역|모든 도서관')
RULES = [
    (1, '전부개정(여러 갈래)', lambda n, s: '전부개정' in n),
    (2, '국가기관만(지자체 요구 없음)', lambda n, s: re.search(r'국립중앙도서관|납본|국립장애인도서관|해외|한국자료실', s) and not LOCAL.search(s)),
    (3, '기증 모집 허용', lambda n, s: '기부금품' in s),
    (4, '이용 제한·자료 심의', lambda n, s: '성범죄' in s),
    (5, '시민 참여·공론장', lambda n, s: re.search(r'공론장|시민 참여|시민들이 직접 참여', s)),
    (6, '감염병·안전 계획', lambda n, s: re.search(r'감염병|방역', s)),
    (7, '디지털 독서', lambda n, s: re.search(r'디지털\s?독서', s)),
    (8, '작은도서관 등록·지원', lambda n, s: '작은도서관' in s or '작은도서관' in n),
    (9, '용어·체계 정비', lambda n, s: re.search(r'보호감호|알기 쉽|한글화|한자어|통합특별시|특별자치시장|50만 이상|초ㆍ중등교육법|전문도서관과 특수도서관|명칭을 변경', s)),
    (11, '독서동아리·독서토론 지원', lambda n, s: re.search(r'독서동아리|독서토론', s)),
    (10, '장애인·지식정보 취약계층 서비스', lambda n, s: re.search(r'장애인|취약계층|독서소외', s)),
    (12, '설립·재정(국비·우선 설립·사전평가·직영)', lambda n, s: re.search(r'설립|건립|운영비|사전평가|특화도서관|직접 운영', s)),
]
# 지자체·공립도서관에 새 일을 요구(또는 허용)하는 유형
LOCAL_TYPES = {3, 4, 5, 8, 10, 11, 12}


def classify(name, summ):
    if not summ.strip():
        return 0, '요약 없음'
    for no, lab, f in RULES:
        if f(name, summ):
            return no, lab
    return 13, '기타'


def main():
    bills = list(csv.DictReader(open(B + 'culture_bills.csv', encoding='utf-8-sig')))
    summ = {r['BILL_NO']: r['SUMMARY'] for r in csv.DictReader(open(B + 'summaries.csv', encoding='utf-8-sig'))}
    sel = sorted([b for b in bills if PICK.search(b['BILL_NAME'])], key=lambda b: (b['PROPOSE_DT'], b['BILL_NO']))
    rows = []
    for b in sel:
        no, lab = classify(b['BILL_NAME'], summ.get(b['BILL_NO'], ''))
        rows.append({'의안번호': b['BILL_NO'], '대': b['AGE'], '제안일': b['PROPOSE_DT'], '법률안 이름': b['BILL_NAME'],
                     '처리 결과': b['PROC_RESULT'] or '계류(처리 결과 칸 빈칸)', '유형 번호': no, '유형': lab,
                     '지자체 요구 유형': 'Y' if no in LOCAL_TYPES else '', '원천 주소': b['DETAIL_LINK']})
    print('고른 개정안', len(rows), '기간', rows[0]['제안일'], '~', rows[-1]['제안일'])
    print('법별', Counter(re.match(r'\S+( 진흥법)?', r['법률안 이름']).group(0) for r in rows))
    print('대별', Counter(r['대'] for r in rows))
    print('처리', Counter(r['처리 결과'] for r in rows))
    c = Counter((r['유형 번호'], r['유형']) for r in rows)
    for k in sorted(c):
        print(k, c[k])
    print('지자체 요구 유형 합', sum(r['지자체 요구 유형'] == 'Y' for r in rows))
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
        f.write('# 출처: 국회사무처 열린국회정보, \'국회 문화 분야 의원발의 법률안(20~22대)\' (https://open.assembly.go.kr), gov-lib-data data/assembly 수집 2026-12-20. 유형은 lib-innovator 가 요약을 규칙으로 나눈 것.\n')
    if P023:
        match(P023)


def match(p023_list):
    """조례 쪽 맞대기. 분모 206곳 = lab/board/P023/P023_판정_엄격판_2121.csv (C023-06).
    장애인 엄격: P023 명단(code/P023_엄격판_2221.py)의 '장애인서비스조' — 도서관 조례 조 제목에 장애·취약계층·소외(감면·사용료 조 빼고).
    장애인 넓은: 그 시군구의 도서관 조례 본문에 '장애인' 다음 15자 안에 열람·자료·서비스·편의·대체·독서 가 오는 곳(부칙 뺌).
    독서동아리 도서관 조례: C023-08(확인) 32곳을 그대로 인용(다시 세지 않음).
    독서동아리 넓힘: 그 시군구의 이름에 '도서관' 또는 '독서'가 든 모든 조례(규칙 빼고) 본문에 '독서동아리' 또는 '독서 동아리'(…실·방 빼고).
    """
    import os
    here = os.path.dirname(os.path.abspath(p023_list))
    den = [(r['광역'], r['기초']) for r in csv.DictReader(open(os.path.join(here, 'P023_판정_엄격판_2121.csv'), encoding='utf-8'))]
    lst = list(csv.DictReader(open(p023_list, encoding='utf-8')))
    strict = sorted({(r['광역'], r['기초']) for r in lst if r['유형'] == '장애인서비스조'} & set(den))
    O = B.replace('/assembly/', '/ordinance/')
    idx = list(csv.DictReader(open(O + 'index.csv', encoding='utf-8-sig')))
    EX = re.compile('작은|장난감|사립|기증|위탁|이동|학교|점자|장애|사용료|수수료|대출|명예|재활용|사람책|일부개정조례')
    lib, read = {k: [] for k in den}, {k: [] for k in den}
    for r in idx:
        k = (r['광역'], r['기초'])
        if k not in lib or r['종류'] != '조례':
            continue
        nm = r['자치법규명'].replace(' ', '')
        t = open(O + 'text/' + r['경로'] + '.md', encoding='utf-8').read()
        t = re.split(r'(?m)^#{1,6}\s*부\s*칙', t)[0]
        if '도서관' in nm and not EX.search(nm):
            lib[k].append(t)
        if '도서관' in nm or '독서' in nm:
            read[k].append((r['자치법규명'], t))
    wide = sorted(k for k in den if any(re.search(r'장애인.{0,15}(열람|자료|서비스|편의|대체|독서)', t) for t in lib[k]))
    club = sorted(k for k in den if any(re.search(r'독서\s?동아리(?!\s?(실|방))', t) for _, t in read[k]))
    print('분모', len(den))
    print('장애인 엄격', len(strict), strict)
    print('장애인 넓은', len(wide), '경기', sum(k[0] == '경기도' for k in wide), '부천', ('경기도', '부천시') in wide)
    print('독서동아리(도서관+독서 조례)', len(club), '경기', sum(k[0] == '경기도' for k in club), '부천', ('경기도', '부천시') in club)
    print('부천 독서 조례:', [n for n, _ in read[('경기도', '부천시')]])


if __name__ == '__main__':
    main()
