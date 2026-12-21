# -*- coding: utf-8 -*-
"""P023 연구원(2026-12-22 08시) — 행정구역 개편으로 겹친 곳을 뺀 분모로 P023 주장 다시 세기.

쓰는 법: python3 code/P023_204판_0821.py <gov-lib-data 경로> <출력 폴더>
원천: gov-lib-data data/ordinance/index.csv · text/ (국가법령정보센터 자치법규, 2026-12-21 수집, 공공저작물·변환본 MIT)
      catalog/schoolinfo_sgg.json (지금 시군구 이름 대조용)

계산 전에 정한 규칙(개편 정리)
  R1 광역 이름: index 의 '전라남도'·'광주광역시' 는 '전남광주통합특별시' 로 바꾼다(같은 군의 조례가 두 이름으로 갈라져 있음).
     열쇠 = (바꾼 광역, 기초). 같은 열쇠의 조례는 합쳐 읽는다.
  R2 없어진 구: 인천광역시 중구·동구의 조례는 뺀다(2026-07-01 제물포구·영종구가 대신함). 새 구의 조례만 센다.
     서해구는 옛 서구 조례가 이름만 바뀐 것(옛 서구 줄이 없음), 검단구는 새 구라 겹치지 않는다.
  그 밖의 분모·조 나누기·부칙 빼기는 code/P023_엄격판_2221.py 그대로.
낱말 규칙은 각 주장 문장의 것(C023-07~09·12·13·15~17·19·20·21)을 그대로 옮김. 한글 낱말은 공백무시판(sq)과 붙여쓴판(raw).
"""
import csv, json, re, sys, os, io, contextlib
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT, OUT = sys.argv[1].rstrip('/'), sys.argv[2]
sys.argv = [sys.argv[0], ROOT, OUT]
import P023_엄격판_2221 as M
O = ROOT + '/data/ordinance/'
GJ = '전남광주통합특별시'
GONE = {('인천광역시', '중구'), ('인천광역시', '동구')}
KO = re.compile(r'전자책|전자도서|디지털(?:자료|도서관|콘텐츠)|온라인(?:회원|서비스|대출|열람)')
EN = re.compile(r'(?<![A-Za-z])e-?books?(?![A-Za-z])', re.I)
CLUB = re.compile(r'독서동아리(?!실|방)')
GIVE = re.compile(r'(?:개인|기관|단체|주민|신청자).{0,40}기증할\s*수\s*있다|무상으로\s*기증할\s*수\s*있다')
NOTG = re.compile(r'누구나|하고자|하려는|도서관에\s*(?:자료를\s*)?기증')
WIDE_DIS = re.compile(r'장애인.{0,15}(?:열람|자료|서비스|편의|대체|독서)', re.S)


def load(merge):
    rows = list(csv.DictReader(open(O + 'index.csv', encoding='utf-8-sig')))
    run, wide = defaultdict(list), defaultdict(list)
    for r in rows:
        if r['기초'].startswith('_') or r['종류'] != '조례':
            continue
        k = (r['광역'], r['기초'])
        if merge:
            if k in GONE:
                continue
            if k[0] in ('전라남도', '광주광역시'):
                k = (GJ, k[1])
        nm = r['자치법규명'].replace(' ', '')
        if '도서관' not in nm and '독서' not in nm:
            continue
        t = M.strip_front(open(O + 'text/' + r['경로'] + '.md', encoding='utf-8').read())
        wide[k].append(t)
        if '도서관' in nm and not M.NAME_OUT.search(nm):
            run[k].append((r['자치법규명'], M.split_articles(t)))
    den = {k: v for k, v in run.items() if any(M.RUN.search(ti) for _, a in v for _, ti, _ in a)}
    return den, wide


def count(den, wide):
    S = {}
    arts = {k: [(n, no, ti, bd) for n, a in v for no, ti, bd in a] for k, v in den.items()}
    def title(pat, neg=None):
        return {k for k, a in arts.items() if any(re.search(pat, ti) and not (neg and re.search(neg, ti)) for _, _, ti, _ in a)}
    def body(pat, sq):
        return {k for k, a in arts.items() if any(pat.search(re.sub(r'\s+', '', ti + ' ' + bd) if sq else ti + ' ' + bd) for _, _, ti, bd in a)}
    S['06 분모'] = set(den)
    S['06 시 단위'] = {k for k in den if k[1].endswith('시')}
    S['07·15 자원봉사 조'] = title('봉사')
    S['08·15 독서동아리(공백무시)'] = body(CLUB, True)
    S['15 독서동아리(붙여쓴)'] = body(CLUB, False)
    S['09 상호대차·책이음·책바다'] = body(re.compile('상호대차|책이음|책바다'), True)
    S['09·15 상호대차(공백무시)'] = body(re.compile('상호대차'), True)
    S['15 상호대차(붙여쓴)'] = body(re.compile('상호대차'), False)
    S['12 어린이·청소년 공간 조'] = title('어린이|청소년|유아|아동')
    S['13 이용자 참여 조'] = {k for k, a in arts.items() if any(M.RULES['이용자참여'][1].search(ti) for _, _, ti, _ in a)}
    S['16 장애·취약계층 조'] = title('장애|취약계층|소외', '감면|사용료|수수료|면제')
    S['16 장애인 본문 넓은판'] = body(WIDE_DIS, False)
    S['17 독서동아리 범위 B(공백무시)'] = {k for k in den if any(CLUB.search(re.sub(r'\s+', '', t)) for t in wide[k])}
    S['17 독서동아리 범위 B(붙여쓴)'] = {k for k in den if any(CLUB.search(t) for t in wide[k])}
    S['19 디지털 조 제목'] = title('전자|디지털|정보화|온라인|멀티미디어', '복사|인쇄')
    en = {k for k, a in arts.items() if any(EN.search(ti + ' ' + bd) for _, _, ti, bd in a)}
    S['19 디지털 본문(공백무시)'] = body(KO, True) | en
    S['19 디지털 본문(붙여쓴)'] = body(KO, False) | en
    give, recv, rg, rgall = set(), set(), set(), set()
    for k, a in arts.items():
        for _, _, ti, bd in a:
            if not re.search('기증|기부', ti):
                continue
            b = re.sub(r'\s+', ' ', bd)
            first = re.split(r'다\.|②', b)[0] + '다.'
            if GIVE.search(first) and not NOTG.search(first):
                give.add(k); continue
            recv.add(k)
            if re.search(r'재\s?기증', b): rg.add(k)
            if re.search(r'재\s?기증|다시\s?기증', b): rgall.add(k)
    S['20 기증·기부 조'] = give | recv
    S['20 받는 조'], S['20 주는 조'], S['20 둘 다'], S['20 주는 것만'] = recv, give, give & recv, give - recv
    S['21 재기증'], S['21 재기증∪다시기증'] = rg, rgall
    return S


def norm(s):
    return {(GJ if a in ('전라남도', '광주광역시') else a, b) for a, b in s}


def main():
    old, new = count(*load(False)), count(*load(True))
    n0, n1 = len(old['06 분모']), len(new['06 분모'])
    bk = ('경기도', '부천시')
    out = []
    for k in old:
        a, b = old[k], new[k]
        gg = lambda s: sum(x[0] == '경기도' for x in s)
        lost, add = sorted(norm(a) - b), sorted(b - norm(a))
        out.append([k, len(a), f'{len(a)/n0:.1%}', len(b), f'{len(b)/n1:.1%}', gg(a), gg(b), int(bk in a), int(bk in b),
                    ' '.join('/'.join(x) for x in lost), ' '.join('/'.join(x) for x in add)])
        print(out[-1])
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'P023_204판_0821.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['주장·항목', '옛 값(206곳)', '옛 비율', '새 값(개편 정리)', '새 비율', '옛 경기', '새 경기', '옛 부천', '새 부천', '빠진 곳', '더해진 곳'])
        w.writerows(out)
    # 다른 개편 겹침 훑기: 분모 열쇠가 지금 시군구 목록에 있나
    # 광역까지 맞춰 봄. 학교알리미 목록의 시도 코드(앞 2자리)에 index 광역 이름을 붙이고, '수원시 장안구' 꼴은 앞 낱말(시)만 쓴다.
    CODE = {'11': '서울특별시', '26': '부산광역시', '27': '대구광역시', '28': '인천광역시', '30': '대전광역시', '31': '울산광역시',
            '36': '세종특별자치시', '41': '경기도', '43': '충청북도', '44': '충청남도', '47': '경상북도', '48': '경상남도',
            '50': '제주특별자치도', '51': '강원특별자치도', '52': '전북특별자치도'}
    j = json.load(open(ROOT + '/catalog/schoolinfo_sgg.json', encoding='utf-8'))['시도']
    now = {(CODE.get(c, GJ), n.split()[0]) for c, d in j.items() for n in d.values()}
    print('목록의 시도 코드:', sorted(j), '/ 시군구', len(now))
    rows = list(csv.DictReader(open(O + 'index.csv', encoding='utf-8-sig')))
    allk = {(r['광역'], r['기초']) for r in rows if not r['기초'].startswith('_')}
    print('지금 시군구 목록에 없는 index 시군구:', sorted(k for k in norm(allk) if k not in now))
    print('새 분모 가운데 목록에 없는 곳:', sorted(k for k in new['06 분모'] if k not in now))
    for q in ('중구', '동구', '제물포구', '영종구'):
        print('인천', q, [i for i in old if ('인천광역시', q) in old[i]])
    split = defaultdict(set)
    for a, b in allk: split[(GJ if a in ('전라남도', '광주광역시') else a, b)].add(a)
    print('두 광역 이름으로 갈라진 시군구:', sorted(k[1] for k, v in split.items() if len(v) > 1))
    print('분모에서 갈라져 두 번 센 곳:', n0 - len(norm(old['06 분모'])))


if __name__ == '__main__':
    main()
