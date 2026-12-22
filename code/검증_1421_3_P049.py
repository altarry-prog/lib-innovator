# 검증원 3 — C049-18 을 정의 글만 보고 따로 계산. python3 code/검증_1421_3_P049.py <자료 저장소들이 있는 폴더> [법규끝.json]
import csv, gzip, io, sys, re, json, importlib
from collections import Counter, defaultdict
sys.path.insert(0, __file__.rsplit('/', 1)[0]); V = importlib.import_module('검증_1421_3_시각')
H = sys.argv[1]
S = list(csv.DictReader(io.TextIOWrapper(gzip.open(H+'/culture-standard/data/lbrry/latest.csv.gz'), 'utf-8-sig', newline='')))
G = list(csv.DictReader(open(H+'/gov-lib-data/data/gg/TBGGIBLLBR/list.csv', encoding='utf-8-sig', newline='')))
Y = list(csv.DictReader(open(H+'/gov-lib-data/data/reading-rooms/list.csv', encoding='utf-8-sig', newline='')))
sq = lambda s: re.sub(r'\s', '', s)
def key(r):
    c, g = r['CTPRVN_NM'], r['SIGNGU_NM'].replace('\u3000', ' ').strip()
    if c == '전남광주통합특별시': c = '광주광역시' if g in ('동구', '서구', '남구', '북구', '광산구') else '전라남도'
    g = re.sub('^서울특별시 ', '', g); g = {'깅화군': '강화군', '하양읍': '경산시', '없음': ''}.get(g, g)
    if c == '인천광역시': g = '서구' if g in ('서해구', '검단구') else '중동' if g in ('제물포구', '영종구', '중구', '동구') else g
    m = re.fullmatch(r'(\S+시) \S+구', g)
    return c, m[1] if m else g
def dedupe(kinds):
    X = [(i, r) for i, r in enumerate(S) if r['LBRRY_SE'] in kinds]; n = [len(X)]
    ED = re.compile('^(전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)')
    def k1(r): return key(r), sq(r['LBRRY_NM'])
    def k2(r): return (key(r), ED.sub('', sq(r['LBRRY_NM']))) if ED.match(r['LBRRY_NM']) else None
    def k3(r):
        a = sq(r['LBRRY_NM']); m = re.match('.*?교육청(?!소속)', a); b = a[m.end():] if m else a
        if b in ('', '도서관'): b = a
        t = r['RDNMADR'].split('(')[0].split()[-2:]
        return (b, tuple(t)) if len(t) == 2 else None
    for f in (k1, k2, k3):
        best = {}; keep = []
        for i, r in X:
            k = f(r)
            if k is None: keep.append((i, r)); continue
            if k not in best or r['REFERENCE_DATE'] > best[k][1]['REFERENCE_DATE']: best[k] = (i, r)
        X = sorted(keep + list(best.values()), key=lambda t: t[0]); n.append(len(X))
    return X, n
def tm(s):
    m = re.fullmatch(r'(\d\d):?(\d\d)(\d\d)?', s.strip())
    if not m: return None
    v = int(m[1])*60+int(m[2]); return None if v == 0 else 1440 if v == 1439 else v
P, n = dedupe(['공공도서관']); print('규칙 D', n); pub = {i for i, r in P}
Q, n = dedupe(['공공도서관', '어린이도서관']); print('두 종류', n)
Q = [(i, r) for i, r in Q if r['CTPRVN_NM'] == '경기도']
L = [(key(r)[1], r['LBRRY_NM'], i) for i, r in Q]; K = [(r['시군구'].split()[0], r['LIBRRY_NM'], r) for r in G]
def sub(a, b): x, y = V.n2(a[1], a[0]), V.n2(b[1], b[0]); return min(len(x), len(y)) >= 2 and (x in y or y in x)
p, c = V.link(L, K, [lambda a, b: V.n1(a[1]) == V.n1(b[1]), lambda a, b: V.n2(a[1], a[0]) == V.n2(b[1], b[0]), sub]); print('경기 표준', len(L), '이음', c, sum(c))
f24 = lambda v: 1440 if v == 1439 else v
two = {}
for a, b in p.items():
    e = V.recs(K[b][2]['RECSROOM_OPEN_TM_INFO'])
    if L[a][2] in pub and e not in (None, ''): two[L[a][2]] = (f24(e), f24(V.readroom(K[b][2]['READROOM_OPEN_TM_INFO'])))
print('①② 이어지고 읽음(공공)', len(two))
C = [(i, r) for i, r in enumerate(S) if r['LBRRY_SE'] != '공공도서관' or i in pub]; print('후보', len(C))
def nm(s):
    s = sq(re.sub(r'\([^)]*\)', '', s)); return s[:-3] if len(s) >= 4 and s.endswith('도서관') else s
ad = lambda s: sq(re.sub(r'\([^)]*\)', '', s))
hit = defaultdict(list)
for y in Y:
    sd = {y['ctpvNm']} | ({'전남광주통합특별시'} if y['ctpvNm'] in ('전라남도', '광주광역시') else set()); gg = {y['sggNm']} | set(y['lclgvNm'].split()[1:2])
    cand = [(i, r) for i, r in C if r['CTPRVN_NM'] in sd and r['SIGNGU_NM'] in gg]; a = nm(y['pblibNm'])
    for f in (lambda r: nm(r['LBRRY_NM']) == a, lambda r: ad(r['RDNMADR']) == ad(y['pblibRoadNmAddr']) != '', lambda r: min(len(a), len(nm(r['LBRRY_NM']))) >= 3 and (a in nm(r['LBRRY_NM']) or nm(r['LBRRY_NM']) in a)):
        h = [i for i, r in cand if f(r)]
        if len(h) == 1: hit[h[0]].append(y); break
three = {i: tm(v[0]['wkdyOperEndTm'][:4]) for i, v in hit.items() if len(v) == 1}; print('①③', len(three), '공공', sum(i in pub for i in three))
one = {i: tm(r['WEEKDAY_OPER_COLSE_HHMM']) for i, r in P}
A = [i for i in two if three.get(i) and one[i]]; city = {i: key(S[i])[1] for i in A}; print('①②③', len(A), '시군', len(set(city.values())))
E = [i for i in A if two[i][1]]; pc = lambda a, b: f'{a}/{b} {a/b*100:.2f}%'
print('열람실 끝 읽음', len(E), len({city[i] for i in E}), '③=②열', pc(sum(three[i] == two[i][1] for i in E), len(E)), '③=②', pc(sum(three[i] == two[i][0] for i in E), len(E)))
W = [i for i in E if two[i][0] != two[i][1]]; w = lambda v, i: '열' if v == two[i][1] else '자' if v == two[i][0] else '둘다아님'
print('두 방 다름', len(W), len({city[i] for i in W}), '③', Counter(w(three[i], i) for i in W), '①', Counter(w(one[i], i) for i in W))
print('법규 볼 시군', sorted({S[i]['SIGNGU_NM'] for i in A if '교육' not in S[i]['OPER_INSTITUTION_NM']}))
if len(sys.argv) > 2:
    O = json.load(open(sys.argv[2]))  # {시군: {"R": [끝분], "Y": [끝분]}}
    F = [i for i in A if '교육' not in S[i]['OPER_INSTITUTION_NM'] and S[i]['SIGNGU_NM'] in O]; o = lambda i: O[S[i]['SIGNGU_NM']]
    print('넷', len(F), len({city[i] for i in F}), '②∈자', pc(sum(two[i][0] in o(i)['R'] for i in F), len(F)), '②>자 최대', sum(two[i][0] > max(o(i)['R']) for i in F), '③∈열', pc(sum(three[i] in o(i)['Y'] for i in F), len(F)))
    print('넷 가운데 ③=②', sum(three[i] == two[i][0] for i in F), '②열 읽음', sum(two[i][1] is not None for i in F), '③=②열', sum(three[i] == two[i][1] for i in F if two[i][1]))
