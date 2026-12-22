"""P073 공개 소장 목록의 장서 나이. 정의: lab/board/P073/정의_1621_가.md
쓰는 법: python3 code/P073_장서나이_1621_가.py [자료 저장소들이 있는 폴더, 기본 /home/claude]
원천은 모두 공개(culture-files '제한 없음', 총람 공공누리 1유형)."""
import csv, gzip, json, re, statistics as st, sys
from collections import Counter, defaultdict
B = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'
# 목록: (번호, 관 칸 또는 None, {목록 속 이름: (시군구 코드, 총람 이름)})
L = [
 ('15091295', '관리도서관', {k+'도서관': ('51760', '평창군립'+k+'도서관') for k in ('대화', '봉평', '진부', '대관령')}),
 ('15004487', '소장처', {'가오도서관': ('30110', '대전광역시 동구 가오도서관')}),
 ('15048957', None, ('48220', '통영시립충무도서관')),
 ('15048958', None, ('48220', '꿈이랑도서관')),
 ('15048959', None, ('48220', '통영시립도서관')),
 ('15048960', None, ('48220', '통영시립욕지도서관')),
 ('15050454', '도서관명', {k: ('47170', k) for k in ('안동시립웅부도서관', '안동시립중앙도서관', '안동시립어린이도서관')}),
 ('15053055', '도서관명', {'서산시립도서관': ('44210', '서산시립도서관')}),
 ('15061579', '소장도서관', {'이천어울림도서관': ('27200', '이천 어울림 도서관'), '대명어울림도서관': ('27200', '대명어울림도서관')}),
 ('15077187', None, ('30170', '월평도서관')),
 ('15086772', '분관', {k: ('44810', k) for k in ('삽교공공도서관', '예산군립도서관')}),
 ('15088655', '도서관명', {k: ('26500', k) for k in ('수영구도서관', '망미도서관', '수영구어린이도서관')}),
 ('15104073', None, ('48270', '밀양시립도서관')),
 ('15104074', None, ('48270', '밀양시립영어도서관')),
 ('15108839', None, ('29200', '운남어린이도서관')),
 ('15108841', None, ('29200', '이야기꽃도서관')),
 ('15108868', None, ('29200', '장덕도서관')),
 ('15108875', None, ('29200', '첨단도서관')),
 ('15112366', None, ('11230', '용두어린이영어도서관')),
 ('15112422', None, ('11470', '영어특성화도서관')),
 ('15116828', '소장처', {'장유도서관': ('48250', '장유도서관')}),
 ('3059716', None, ('30170', '둔산도서관')),
 ('3059726', None, ('30170', '서구어린이도서관')),
 ('3062732', None, ('44790', '정산도서관')),
]
CITY = [('15113594', '41480', '파주'), ('3080743', None, '안양')]
OUT = re.compile('폐기|제적|분실|전자책|DVD|비도서')
KID = re.compile('어린이|아동|유아')

def read(i):
    m = json.load(open(f'{B}/culture-files/data/{i}/meta.json', encoding='utf-8-sig'))
    R = list(csv.DictReader(gzip.open(f'{B}/culture-files/data/{i}/latest.csv.gz', 'rt', encoding='utf-8-sig')))
    assert len(R) == m['건수'], (i, len(R), m['건수'])
    assert m['이용조건'] == '제한 없음', i
    return R, m

def year(s):
    s = (s or '').strip()
    m = re.search(r'실은\s*(\d{4})(?!\d)', s)
    if m: return int(m[1])
    for x in re.findall(r'(?<!\d)\d{4}(?!\d)', s):
        if 1500 <= int(x) <= 2099: return int(x)
    m = re.search(r'단기\s*(4\d{3})(?!\d)', s)
    if m: return int(m[1]) - 2333
    if re.fullmatch(r'\d{8}', s) and 1500 <= int(s[:4]) <= 2099: return int(s[:4])
    return None

def ages(V, base):
    a = [max(0, base - y) for y in V if y is not None and y <= base + 1]
    n = len(a)
    p = lambda f: round(100 * sum(map(f, a)) / n, 1)
    return dict(n=n, med=st.median_low(a), y5=p(lambda x: x <= 5), o10=p(lambda x: x > 10), o20=p(lambda x: x > 20),
                bad=round(100 * (len(V) - n) / len(V), 2))

C = list(csv.DictReader(open(f'{B}/gov-lib-data/data/chongram-lib/list.csv', encoding='utf-8-sig')))
H = defaultdict(list)
for r in C: H[r['sggCd'], r['lbrryNm']].append(int(r['clctnBkDataCnt']))
print('총람', len(C), '| 목록(관으로 잼)', len(L))
res = []
for i, col, mp in L:
    R, m = read(i)
    ks = list(R[0])
    yc = [c for c in ks if re.search('발행년|발행연|출판년|출판연', c)][0]
    reg = '등록번호' if '등록번호' in ks else None
    st_c = [c for c in ks if re.match('자료실|서가$|배가상태$|자료상태$', c)]
    kid_c = [c for c in ks if re.match('자료실', c)]
    dt = [c for c in ks if re.match(r'데이터\s*기준일', c)]
    G = defaultdict(list)
    for r in R:
        if col is None: G[mp].append(r)
        elif r[col] in mp: G[mp[r[col]]].append(r)
    allY = Counter(year(r[yc]) for r in R)
    new = max(y for y, n in allY.items() if y and y <= 2026 and n >= 10)
    if dt:
        d = Counter(r[dt[0]] for r in R).most_common(1)[0][0]
        base = 2026 if d == '46356' else int(d[:4])
    else: base = new
    for key, g in G.items():
        assert len(H[key]) == 1, key
        if reg:
            seen, u = set(), []
            for r in g:
                if r[reg] and r[reg] in seen: continue
                seen.add(r[reg]); u.append(r)
            g = u
        f = [r for r in g if not any(OUT.search(r[c] or '') for c in st_c)]
        h = H[key][0]; q0, q = len(g) / h, len(f) / h
        k = '전체' if .8 <= q <= 1.2 else '일부' if q < .8 else '더 큼'
        o = dict(i=i, name=key[1], h=h, raw=len(g), flt=len(f), q0=q0, q=q, k=k, base=base, new=new, meta=m['기준일'][:4], hasdt=bool(dt))
        if k == '전체':
            o.update(ages([year(r[yc]) for r in f], base)); o['rawage'] = ages([year(r[yc]) for r in g], base)
            o['a24'] = ages([year(r[yc]) for r in f], new)
            if kid_c:
                a = [year(r[yc]) for r in f if KID.search(r[kid_c[0]] or '')]; b = [year(r[yc]) for r in f if not KID.search(r[kid_c[0]] or '')]
                if min(len(a), len(b)) >= 1000: o['kid'], o['oth'] = ages(a, base), ages(b, base)
            pa = [r for r in f if not any('파' in (r[c] or '') and '손' in (r[c] or '') for c in st_c)]
            if len(pa) < len(f): o['nopa'] = (round(len(pa)/h, 2), ages([year(r[yc]) for r in pa], base))
        res.append(o)
for o in res:
    print(o['k'], o['i'], o['name'], '총람', o['h'], '그대로', o['raw'], f"{o['q0']:.3f}", '걸러냄', o['flt'], f"{o['q']:.3f}", '기준해', o['base'], '파일날짜' if o['hasdt'] else '-', '가장새발행', o['new'], 'meta', o['meta'])
    if o['k'] == '전체':
        print('     ', {x: o[x] for x in ('n', 'med', 'y5', 'o10', 'o20', 'bad')}, '| 그대로판', o['rawage'], '| 기준해=가장새발행', o['a24'])
        for x in ('kid', 'oth', 'nopa'):
            if x in o: print('        ', x, o[x])
print(Counter(o['k'] for o in res), '그대로판', Counter('전체' if .8 <= o['q0'] <= 1.2 else '일부' if o['q0'] < .8 else '더 큼' for o in res), '관', len(res))
F = [o for o in res if o['k'] == '전체']
def rng(v): return min(v), st.median(v), max(v)
print('비', [round(x, 3) for x in rng([o['q'] for o in F])])
for x in ('med', 'y5', 'o10', 'o20', 'bad'):
    print(x, rng([o[x] for o in F]), '그대로판', rng([o['rawage'][x] for o in F]), '새발행판', rng([o['a24'][x] for o in F]))
N = [o for o in F if .9 <= o['q'] <= 1.1]
print('좁힌 판(0.9~1.1)', len(N), {x: rng([o[x] for o in N]) for x in ('med', 'y5', 'o10', 'o20')})
for nm, G in (('전체로 본 관', F), ('좁힌 판', N)):
    print(nm, len(G), '10년 넘음>50%', sum(o['o10'] > 50 for o in G), '20년 넘음>=20%', sum(o['o20'] >= 20 for o in G), '<5%', sum(o['o20'] < 5 for o in G))
print('목록 수', len({o['i'] for o in F}), '시군구 수', len({k[0] for i, c, m in L for k in (m.values() if c else [m]) if k[1] in {o['name'] for o in F}}), '권', sum(o['flt'] for o in F), '비 0.9~1.1 관', len(N))
K = [o for o in F if 'kid' in o]
print('어린이/그 밖 관', len(K), 'med', rng([o['kid']['med'] for o in K]), rng([o['oth']['med'] for o in K]), 'o10', rng([o['kid']['o10'] for o in K]), rng([o['oth']['o10'] for o in K]), 'o20', rng([o['kid']['o20'] for o in K]), rng([o['oth']['o20'] for o in K]), '어린이가 더 젊은 관', sum(o['kid']['o20'] < o['oth']['o20'] for o in K), sum(o['kid']['o10'] < o['oth']['o10'] for o in K))
for i, code, nm in CITY:
    R, _ = read(i)
    S = [int(r['clctnBkDataCnt']) for r in C if r['lbrryFndnMnbdNm'] == '지자체' and (r['sggCd'] == code if code else r['sggCd'].startswith('4117'))]
    yc = [c for c in R[0] if re.search('발행연|출판연', c)][0]
    print(nm, len(R), '총람 합', sum(S), len(S), round(len(R) / sum(S), 3), Counter(year(r[yc]) for r in R).most_common(4))
