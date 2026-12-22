"""검증원-4 (2026-12-23 04:21) C088-12·13·15 — 주장 문장과 원천만 보고 새로 짠 것."""
import csv, re, sys, collections
O = '/home/claude/gov-lib-data/data/ordinance/'
L = '/home/claude/lib-innovator/'
EX = re.compile('작은|장난감|사립|기증|위탁|이동|학교|점자|장애|사용료|수수료|대출|명예|재활용|사람책|일부개정조례')
HEAD = re.compile(r'(?m)^[#\s]*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*[\(（]([^)）\n]{1,50})[\)）]')
BU = re.compile(r'(?m)^#{1,6}\s*부\s*칙')
BR = re.compile(r'<[^>]*>|〈[^〉]*〉|\[[^\]]*\]|〔[^〕]*〕')
TIT = re.compile('명칭|위치|휴관|개관|대출|이용|열람|기능|업무|설치|직무|사무|관장')
S = [re.compile(x) for x in (
 r'[월화수목금토일](?:요일)?\s*(?:부터|에서|~|∼|～|-|–|∽)\s*[월화수목금토일]요일(?:\s*까지)?',
 r'(?:토요일|일요일|토\s*[ㆍ·,]\s*일요일)(?:\s*[ㆍ·,및과와]\s*일요일)?\s*(?:을|를|은|는)?\s*제외',
 r'(?:토요일|일요일)[^.\n]{0,20}(?:겹|중복)')]
TIME = re.compile(r'\d+\s*시(?!립)|\d\s*:\s*\d\d')
def key(a, b):
    return ('전남광주통합특별시' if a in ('전라남도', '광주광역시') else a, b)
def load():
    docs = collections.defaultdict(list)
    for r in csv.DictReader(open(O+'index.csv', encoding='utf-8-sig')):
        g = r['기초']; n = re.sub(r'\s', '', r['자치법규명'])
        if g.startswith('_') or '도서관' not in n or EX.search(n) or r['종류'] not in ('조례', '규칙'): continue
        k = key(r['광역'], g)
        if k in (('인천광역시', '중구'), ('인천광역시', '동구')): continue
        t = open(O+'text/'+r['경로']+('' if r['경로'].endswith('.md') else '.md'), encoding='utf-8').read()
        t = re.sub(r'\A---\n.*?\n---\n', '', t, flags=re.S)
        m = BU.search(t); t = t[:m.start()] if m else t
        h = list(HEAD.finditer(t)); arts = []
        for i, x in enumerate(h):
            arts.append((x[1]+('의'+x[2] if x[2] else ''), x[3], t[x.end():h[i+1].start() if i+1 < len(h) else len(t)]))
        docs[k].append((r['종류'], r['자치법규명'], arts))
    keep = {k for k, v in docs.items() if any(z == '조례' and any(TIT.search(a[1]) for a in ar) for z, _, ar in v)}
    return {k: docs[k] for k in keep}
def rest(D):
    for k in sorted(D):
        for z, n, ar in D[k]:
            for no, ti, bo in ar:
                b = BR.sub('', bo)
                if '휴관' in ti or '휴관' in b: yield k, z, n, no, ti, b
def cand(D):
    c = collections.defaultdict(list)
    for k, z, n, no, ti, b in rest(D):
        for l in b.split('\n'):
            for s in S: l = s.sub(' ', l)
            d = re.findall('([월화수목금토일])요일', l)
            if d and (not TIME.search(l) or '휴관' in l): c[k] .append((set(d), n, no, ti, l.strip()))
    return {k: v for k, v in c.items() if len(set().union(*[x[0] for x in v])) >= 2}
# C088-13: 후보 66곳 글을 검증원-4 가 읽고 '맞음'으로 고른 곳(연구원 판정표를 보기 전에 고름)
OK = {(a, g) for a, s in {
 '강원특별자치도': '동해시 인제군 춘천시 태백시',
 '경기도': '고양시 과천시 광주시 구리시 군포시 김포시 동두천시 부천시 시흥시 안성시 안양시 양주시 여주시 의정부시 이천시 포천시',
 '경상남도': '창원시', '경상북도': '영주시 칠곡군', '대구광역시': '달서구 서구 중구', '대전광역시': '대덕구 동구 서구 유성구',
 '서울특별시': '강동구 강서구 광진구 금천구 도봉구 서초구 중랑구', '인천광역시': '남동구 제물포구',
 '전남광주통합특별시': '여수시', '전북특별자치도': '군산시', '충청남도': '보령시 태안군', '충청북도': '옥천군 제천시'}.items() for g in s.split()}
if __name__ == '__main__':
    D = load(); print('204?', len(D))
    p = '출품/시연/휴관일-나눔/채점/조문짚기/표본.csv'
    s20 = {key(r['시도'], r['시군구']) for r in csv.DictReader(open(L+p, encoding='utf-8-sig'))}
    print('표본', len(s20), '204 안', len(s20 & set(D)), '남음', len(set(D)-s20))
    for k in sorted(D):
        for z, n, ar in D[k]:
            for no, ti, bo in ar:
                for l in bo.split('\n'):
                    if ('휴관' in ti or '휴관' in l) and re.search('중복되지|겹치지', l):
                        print('C12', '표본20' if k in s20 else '', k, n, no, ti, '|', l.strip())
    C = cand(D); print('후보', len(C))
    m30 = [key(r['시도'], r['시군구']) for r in csv.DictReader(open(L+'lab/board/P050/P050_규칙D_월요일전관휴관_층.csv', encoding='utf-8-sig'))]
    print('30곳', len(m30), '204에', sum(k in D for k in m30), '밖', [k for k in m30 if k not in D], '후보와', [k for k in m30 if k in C])
    print('읽고 고른 곳', len(OK), '후보 안', len(OK & set(C)), '뺀 곳', len(set(C)-OK), '30곳과 겹침', [k for k in m30 if k in OK])
    T = {key(r['시도'], r['시군구']) for r in csv.DictReader(open(L+'lab/board/P088/P088_보기조문_판정_0321.csv', encoding='utf-8-sig')) if r['꼴'] == '다' and r['판정'] == '맞음'}
    print('판정표와 다른 곳', T ^ OK)
    G16 = [('강원특별자치도', '홍천군'), ('울산광역시', '남구')]  # 30곳의 휴관 조를 읽어 '달리할 수 있다'가 있는 곳
    print('30곳 가운데 달리할 수 있다', [k for k in G16 if k in m30])
    if '-v' in sys.argv:
        for k in sorted(C):
            print('\n###', k, '30곳' if k in m30 else '')
            for d, n, no, ti, l in C[k]: print(' -', n[-22:], no, ti, '|', l[:420])
