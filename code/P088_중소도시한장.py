#!/usr/bin/env python3
"""P088 — 넷째 한 장: 군이나 인구 30만 미만 시에서 고르고 두 잣대를 센다(2026-12-23 08:21). 출품/시연/휴관일-나눔/한장-보기/
쓰는 법: python3 code/P088_중소도시한장.py <culture-standard/data/lbrry/latest.csv.gz> <gov-lib-data 폴더> [시도 시군구]
시군구를 안 주면 고르는 규칙대로 명단만 낸다(두 잣대는 세지 않는다). 주면 그곳의 표와 두 잣대를 낸다. 좌표는 찍지 않는다.
고르는 규칙(명단을 보기 전에 적음): ① 표준데이터 LBRRY_SE '공공도서관', 도로명주소 둘째 낱말이 군이거나 인구 30만 미만인 시
② 5관 이상이고 모든 관(교육청 포함)이 매주 쉬는 평일이 똑같이 한 요일(몇 주만 쉼·연중무휴·빈칸이 하나라도 있으면 뺌)
③ gov-lib-data 자치법규에 도서관 조례 본문이 있음 ④ 관이 가장 많은 곳, 같으면 인구가 적은 곳."""
import csv, glob, gzip, io, itertools, math, re, sys
WD = '월화수목금'
def hav(a, b):
    p, q = math.radians(a[0]), math.radians(b[0])
    h = math.sin((q-p)/2)**2 + math.cos(p)*math.cos(q)*math.sin(math.radians(b[1]-a[1])/2)**2
    return 2*6371*math.asin(math.sqrt(h))
def off(s):
    """(매주 쉬는 요일, 몇 주만 쉬는 글이 있나)"""
    s = re.sub(r'(법정|국가지정)?\s*공휴일.*', '', s)
    part = bool(re.search(r'첫째|둘째|셋째|넷째|다섯째|마지막|격주|\d\s*주|[1-5]째', s))
    return set(re.findall('[월화수목금토일]', re.sub('요일|매주|휴관일|휴관', '', s))), part
R = [r for r in csv.DictReader(io.TextIOWrapper(gzip.open(sys.argv[1]), encoding='utf-8-sig')) if r['LBRRY_SE'] == '공공도서관']
G = {}
for r in R:
    t = r['RDNMADR'].split() + ['', '']
    G.setdefault((t[0], t[1]), []).append(r)
lib = sys.argv[2]
if len(sys.argv) < 5:
    POP = {}
    for r in csv.DictReader(open(lib+'/data/population/by_sigungu.csv', encoding='utf-8-sig')):
        POP[r['시도'], r['시군구']] = r
    big = 0
    for (a, b), rs in sorted(G.items(), key=lambda x: -len(x[1])):
        if len(rs) < 5 or b[-1:] not in '시군' : continue
        O = [off(r['CLOSE_DAY']) for r in rs]
        w = [frozenset(o & set(WD)) for o, _ in O]
        if len(set(w)) == 1 and len(w[0]) == 1 and not any(p for _, p in O):
            doc = [f.split('/')[-1] for f in glob.glob(f'{lib}/data/ordinance/text/{a}/{b}/조례/*도서관*.md')]
            print(a, b, len(rs), ''.join(w[0]), POP.get((a, b)), doc)
    sys.exit()
R = sorted(G[sys.argv[3], sys.argv[4]], key=lambda r: r['LBRRY_NM'])
n = len(R); N = [r['LBRRY_NM'] for r in R]
P = [(float(r['LATITUDE']), float(r['LONGITUDE'])) for r in R]
D = [[hav(a, b) for b in P] for a in P]
OFF = [off(r['CLOSE_DAY'])[0] for r in R]
NEAR = [min((j for j in range(n) if j != i), key=lambda j: (D[i][j], j)) for i in range(n)]
E = sorted({tuple(sorted((i, NEAR[i]))) for i in range(n)})
for i, r in enumerate(R):
    print(N[i], '|', r['OPER_INSTITUTION_NM'], '|', r['CLOSE_DAY'], '|', r['RDNMADR'], '| 가장 가까운', N[NEAR[i]], round(D[i][NEAR[i]], 2), '|', r['REFERENCE_DATE'])
def val(A):
    p = [(N[i], N[j]) for i, j in E if A[i] & A[j] & set(WD)]
    v = [min(((D[i][j], N[i], N[j]) for j in range(n) if d not in A[j]), default=(math.inf, N[i], '-')) for i in range(n) for d in A[i] & set(WD)]
    return len(p), round(max(v)[0], 4), round(sum(x[0] for x in v)/len(v), 4), max(v)[1:], p
def mv(S, d='금'): return [(OFF[i]-set(WD)) | {d} if i in S else OFF[i] for i in range(n)]
print('쌍', len(E), [(N[i], N[j], round(D[i][j], 2)) for i, j in E]); print('지금', val(OFF))
print('가장 가까운 관까지 거리의 최댓값(더 줄일 수 없는 끝)', round(max(D[i][NEAR[i]] for i in range(n)), 4))
print('여는 관', {d: sum(d not in a for a in OFF) for d in '월화수목금토일'})
for k in range(1, n//2+1):
    T = [(val(mv(S)), S) for S in itertools.combinations(range(n), k)]
    a = sorted(T, key=lambda x: (x[0][1], x[0][2]))[:4]; b = sorted(T, key=lambda x: (x[0][0], x[0][2]))[:4]
    print(f'== {k}관 옮김. 거리 먼저'); [print('  ', v[:4], [N[i] for i in S]) for v, S in a]
    print('   쌍 먼저'); [print('  ', v[:4], [N[i] for i in S]) for v, S in b]
# 쉬운 방법: 겹친 쌍이 가장 많이 걸린 관부터(같으면 이름 차례) 금요일로, 줄지 않으면 건너뜀
S, seen = (), set()
while True:
    c = [(-sum(N[i] in q for q in val(mv(S))[4]), N[i], i) for i in range(n) if i not in seen]
    c = [x for x in c if x[0] < 0]
    if not c: break
    i = min(c)[2]; seen.add(i)
    if val(mv(S+(i,)))[0] < val(mv(S))[0]: S += (i,); print('쉬운 방법', [N[x] for x in S], val(mv(S))[:4])
