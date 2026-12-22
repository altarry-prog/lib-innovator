#!/usr/bin/env python3
"""P050 다섯째 바퀴 — lab/board/P050/갈래_정의_1121.md(규칙 v5)의 정규식을 글자 그대로 옮겨 처음부터 새로 센다(앞 코드의 판정 함수를 부르지 않음).
쓰는 법: python3 code/P050_글자그대로_1121.py
글자가 있고 없음만 본다. 법적 판정이 아니다. 지자체 이름 × 판정 표는 만들지 않는다(수만 찍고, 앞 판과 다른 곳만 이름을 찍음)."""
import collections, csv, gzip, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LAB = os.environ.get('LAB_DATA') or '/home/claude'
ORD = LAB + '/gov-lib-data/data/ordinance/'; BD = os.path.join(HERE, '..', 'lab', 'board', 'P050')
DEF = open(BD + '/갈래_정의_1121.md', encoding='utf-8').read(); C = collections.Counter


def rx(s):
    assert '`' + s + '`' in DEF, '정의 파일에 없는 식: ' + s
    return re.compile(s)


NAME_OUT = rx('작은|장난감|사립|기증|위탁|이동|학교|점자|장애|사용료|수수료|대출|명예|재활용|사람책|일부개정조례')
BU = rx(r'(?m)^#{1,6}\s*부\s*칙')
JO = rx(r'(?m)^[#\s]*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*[\(（]([^)）\n]{1,50})[\)）]')
RUN = rx('명칭|위치|휴관|개관|대출|이용|열람|기능|업무|설치|직무|사무|관장')
BR = rx(r'<[^>]*>|〈[^〉]*〉|\[[^\]]*\]|〔[^〕]*〕')
R1 = rx(r'[월화수목금토일](?:요일)?\s*(?:부터|에서|~|∼|～|-|–|∽)\s*[월화수목금토일]요일(?:\s*까지)?')
R2 = rx(r'(?:토요일|일요일|토\s*[ㆍ·,]\s*일요일)(?:\s*[ㆍ·,및과와]\s*일요일)?\s*(?:을|를|은|는)?\s*제외')
R3 = rx(r'(?:토요일|일요일)[^.\n]{0,20}(?:겹|중복)')
WD = rx('[월화수목금]요일'); CK = rx(r'\d+\s*시(?!립)|\d\s*:\s*\d\d')
PER = rx(r'(?:매주|매월|매달|격주|째|번|정기\s?휴관).{0,30}?[월화수목금토일]요일')
GU = rx(r'규칙(?:으로|에서|에)\s*(?:따로|별도로)?\s*정')
JANG = rx(r'(?:시장|군수|구청장|관장|소장).{0,25}?(?:(?<![조한])정[하한할]|지정|결정|고시)|규정으로\s*(?:따로|별도로)?\s*정')
R3N = rx(r'일요일[^.\n]{0,20}(?:겹|중복)'); R1N = re.compile(R1.pattern.replace('에서|', ''))
GJ = '전남광주통합특별시'


def key(g, s): return (GJ if g in ('전라남도', '광주광역시') else g, s)


def body(p):
    t = open(ORD + 'text/' + p + '.md', encoding='utf-8').read()
    if t.startswith('---'): t = t[t.index('\n---', 3) + 4:]
    m = BU.search(t); return t[:m.start()] if m else t


def arts(t):
    h = list(JO.finditer(t))
    return [(m[3].strip(), t[m.end():h[i + 1].start() if i + 1 < len(h) else len(t)]) for i, m in enumerate(h)]


L = {'조례': collections.defaultdict(list), '규칙': collections.defaultdict(list)}
for r in csv.DictReader(open(ORD + 'index.csv', encoding='utf-8-sig')):
    n = r['자치법규명'].replace(' ', '')
    if r['기초'].startswith('_') or '도서관' not in n or NAME_OUT.search(n) or (r['광역'], r['기초']) in (('인천광역시', '중구'), ('인천광역시', '동구')): continue
    L[r['종류']][key(r['광역'], r['기초'])] += arts(body(r['경로']))
J, G = L['조례'], L['규칙']
KEYS = sorted(k for k, a in J.items() if any(RUN.search(t) for t, _ in a))


def lines(A):
    for t, b in A:
        b = BR.sub('', b)
        if '휴관' in t or '휴관' in b:
            for l in b.split('\n'): yield t, l


def yo(A, r1=R1, r3=R3):
    o = []
    for t, l in lines(A):
        s = r3.sub(' ', R2.sub(' ', r1.sub(' ', l)))
        if (WD.search(s) and (not CK.search(s) or '휴관' in s)) or ('휴관' in t and not CK.search(s) and PER.search(s)): o.append(s)
    return o


def hl(A): return [l for t, l in lines(A) if '휴관' in t or '휴관' in l]


def flags(k, **w):
    a, g = J[k], G.get(k, []); ha, hg = hl(a), hl(g)
    jang = lambda H: any('임시' not in l and JANG.search(l) for l in H)
    Y, Z = yo(a, **w), yo(g, **w); has = lambda A: any(True for _ in lines(A))
    ga = ('가' if Y else '가′' if any('별표' in l for l in ha) else '나' if any(GU.search(l) for l in ha) else '다' if jang(ha) else '라1' if has(a) else '라2')
    F = (1 if Y else 2 if Z else 3 if any('별표' in l for l in ha) else 4 if any('별표' in l for l in hg) else 5 if any(GU.search(l) for l in ha + hg)
         else 6 if jang(ha + hg) else 7 if has(a + g) else 8)
    return ga, F, bool(Y), ('규칙 없음' if k not in G else '요일 있음' if Z else '요일 없음')


def show(V, nm):
    no = [v for v in V.values() if not v[2]]; ya = [v for v in V.values() if v[2]]
    print(f'[{nm}] 분모 {len(V)} 조례 갈래', dict(sorted(C(v[0] for v in V.values()).items())))
    n = sum(v[3] == '요일 있음' for v in no); print(f'  조례에 요일 없음 {len(no)} 중 규칙에 요일 {n} ({n/len(no):.1%})', dict(sorted(C(v[0] for v in no if v[3] == "요일 있음").items())), '/ 조례 요일', len(ya), dict(C(v[3] for v in ya)))
    c = C(v[1] for v in V.values()); print('  층', {i: f'{c[i]} ({c[i]/len(V):.1%})' for i in range(1, 9)}, '경기', [C(v[1] for k, v in V.items() if k[0] == '경기도')[i] for i in range(1, 9)], '부천', V[('경기도', '부천시')])


if __name__ == '__main__':
    V = {k: flags(k) for k in KEYS}; show(V, 'v5 글자 그대로'); print('  경기 조례 갈래', dict(C(v[0] for k, v in V.items() if k[0] == '경기도')), '⑥', [k[1] for k in KEYS if V[k][1] == 6])
    for nm, w in (("'에서' 뺌", dict(r1=R1N)), ("③ 일요일만", dict(r3=R3N))):
        W = {k: flags(k, **w) for k in KEYS}; show(W, nm); print('  달라진 곳', [(k[1], V[k][:2], W[k][:2]) for k in KEYS if V[k] != W[k]])
    # 앞 판(1021)과 맞대기
    o = {(r['광역'], r['기초']): r for r in csv.DictReader(open(BD + '/P050_층_204곳_1021.csv', encoding='utf-8-sig'))}
    print('앞 판과 다른 곳', [k for k in KEYS if k not in o or o[k]['조례_갈래'].split()[0] != V[k][0] or o[k]['시행규칙'] != V[k][3] or '①②③④⑤⑥⑦⑧'.index(o[k]['층(조례+시행규칙)'][0]) + 1 != V[k][1]], '· 명단 차이', set(o) ^ set(KEYS))
    # 식 ③ 이 실제로 지우는 글(눈으로 보기)
    print('식 ③ 이 월~금 을 지운 줄', [(k[1], m[0]) for k in KEYS for A in (J[k], G.get(k, [])) for _, l in lines(A) for m in R3.finditer(R2.sub(' ', R1.sub(' ', l))) if WD.search(m[0])])
    # 월요일 전관 휴관 30곳
    M = [key(r['시도'], r['시군구']) for r in csv.DictReader(open(BD + '/P050_규칙D_월요일전관휴관_층.csv', encoding='utf-8-sig'))]
    print('\n30곳', len(M), '층', dict(sorted(C(V[k][1] if k in V else 0 for k in M).items())), '조례 갈래', dict(C(V[k][0] if k in V else '조례 없음' for k in M)),
          '조례 요일', sorted(k[1] for k in M if k in V and V[k][2]), '4층', [k[1] for k in M if k in V and V[k][1] == 4], '없음', [k[1] for k in M if k not in V],
          '월 없는 곳', [k[1] for k in M if k in V and V[k][1] < 3 and not any('월요일' in s for s in yo(J[k]) + yo(G.get(k, [])))])
    # 5절 표준데이터와 맞나(단순 식)
    from P041_중복정리_D import dedup_D
    from P044_휴관일풀기 import parse
    std = dedup_D(list(csv.DictReader(gzip.open(LAB + '/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig'))))
    pub = [r for r in std if r['LBRRY_SE'] == '공공도서관']; res = C(); sg = set(); bad = C(); bc = C(); seen = 0
    for r in pub:
        k = key(r['CTPRVN_NM'], r['SIGNGU_NM'].strip())
        if '교육' in r['OPER_INSTITUTION_NM'] + r['INSTT_NM'] or k not in V: continue
        seen += 1; nm = re.sub('^(시립|군립|구립)', '', re.sub('^' + k[1], '', re.sub(r'\s', '', r['LBRRY_NM'])))
        if nm in ('', '도서관'): continue
        D = set()
        for s in yo(J[k]) + yo(G.get(k, [])):
            d = set(re.findall('([월화수목금토일])요일', s))
            if len(d) == 1 and nm in re.sub(r'\s', '', s): D |= d
        if len(D) != 1: continue
        p = parse(r['CLOSE_DAY']); S = set(p['매주']) | set(p['일부주']) if not p['모름'] else set()
        x = '요일 없음·모름' if not S else '같음' if S == D else '들지만 더 있음' if D < S else '안 듦'
        res[x] += 1; sg.add(k)
        if k == ('경기도', '부천시'): bc[x] += 1
        if x == '안 듦': bad[k[1]] += 1
    print('\n5절: 규칙 D', len(pub), '교육청 뺀 뒤 이어진 관', seen, '· 이름표로 요일 하나가 붙은 관', sum(res.values()), '시군구', len(sg), dict(res), '안 듦', dict(bad), '부천', dict(bc))
