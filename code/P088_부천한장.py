#!/usr/bin/env python3
"""P088 — 부천시 휴관일 나눔 한 장의 숫자(2026-12-23 06:21). 출품/시연/휴관일-나눔/한장-보기/부천시.md
쓰는 법: python3 code/P088_부천한장.py <latest.csv.gz 경로>
관 = 전국도서관표준데이터 LBRRY_SE '공공도서관', RDNMADR 둘째 낱말 '부천시'. 좌표는 화면에 찍지 않는다.
쉬는 날 = CLOSE_DAY 글에서 요일 글자(월~일)를 읽은 것(공휴일 말고). 시행규칙 제4조의 관별 요일(아래 RULE)과 맞대어 본다.
두 잣대: ① 가장 가까운 관을 이은 쌍 가운데 같은 평일에 쉬는 쌍 ② 관마다 쉬는 평일에 여는 가장 가까운 관까지 거리의 최댓값(평균)
"""
import csv, gzip, io, itertools, math, re, sys
WD = '월화수목금'
RULE = {'월': '원미 심곡 북부 꿈빛 책마루 역곡 별빛마루 수주', '금': '상동 한울빛 꿈여울 송내 오정', '일월': '도당 동화', '토': '역곡밝은'}
RULE = {n: set(d) for d, v in RULE.items() for n in v.split()}
short = lambda s: re.sub(r'^부천시립|^부천시|도서관$', '', s.replace(' ', ''))


def hav(a, b):
    p, q = math.radians(a[0]), math.radians(b[0])
    h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


R = [r for r in csv.DictReader(io.TextIOWrapper(gzip.open(sys.argv[1]), encoding='utf-8-sig'))
     if r['LBRRY_SE'] == '공공도서관' and (r['RDNMADR'].split() + ['', ''])[1] == '부천시']
R.sort(key=lambda r: r['LBRRY_NM'])
N = [short(r['LBRRY_NM']) for r in R]; n = len(R)
P = [(float(r['LATITUDE']), float(r['LONGITUDE'])) for r in R]
D = [[hav(a, b) for b in P] for a in P]
OFF = [set(re.findall('[월화수목금토일]', r['CLOSE_DAY'].split('국가지정공휴일')[0])) for r in R]  # '일요일제외'를 일요일 휴관으로 읽지 않게 공휴일 글은 자른다
NEAR = [min((j for j in range(n) if j != i), key=lambda j: (D[i][j], j)) for i in range(n)]
E = sorted({tuple(sorted((i, NEAR[i]))) for i in range(n)})
print('관', n)
for i, r in enumerate(R):
    print(N[i], '|', r['OPER_INSTITUTION_NM'], '|', r['CLOSE_DAY'], '|', ''.join(sorted(OFF[i], key='월화수목금토일'.index)),
          '| 규칙', ''.join(sorted(RULE.get(N[i], '?'), key='월화수목금토일?'.index)), 'O' if RULE.get(N[i]) == OFF[i] else 'X',
          f'| {N[NEAR[i]]} {D[i][NEAR[i]]:.2f} |', r['REFERENCE_DATE'])
print('규칙에 있고 자료에 없는 관', set(RULE) - set(N))


def val(A):
    pairs = [(N[i], N[j]) for i, j in E if A[i] & A[j] & set(WD)]
    g = {}
    for i in range(n):
        for d in A[i] & set(WD):
            j = min((j for j in range(n) if d not in A[j]), key=lambda j: D[i][j], default=None)
            g[N[i], d] = (D[i][j], N[j]) if j is not None else (float('inf'), None)
    v = [x[0] for x in g.values()]; w = max(g, key=lambda k: g[k][0])
    return pairs, max(v), sum(v) / len(v), (w, g[w][1]), {d: sum(d not in a for a in A) for d in '월화수목금토일'}, g


def show(t, A):
    p, m, a, w, op, _ = val(A)
    print(f'{t}: 쌍 {len(E)}중 {len(p)} {p} | 최댓값 {m:.4f} 평균 {a:.4f} {w} | 여는 관 {op}')


mv = [i for i in range(n) if len(OFF[i] & set(WD)) == 1]
def put(ch, B=None):
    A = [set(x) for x in (B or OFF)]
    for i, d in ch: A[i] = (A[i] - set(WD)) | {d}
    return A
print('옮길 수 있는 관', len(mv)); show('지금', OFF)
print({k: (round(v[0], 2), v[1]) for k, v in val(OFF)[5].items()})
show('모두 월요일이었다면', put([(i, '월') for i in mv]))
sw = lambda i: '금' if '월' in OFF[i] else '월'
for k in (1, 2, 3):   # 월·금만 놓고 모든 짝
    C = [[(i, sw(i)) for i in c] for c in itertools.combinations(mv, k)]
    V = [(val(put(c)), c) for c in C]
    for t, key in (('최댓값 먼저', lambda x: (round(x[0][1], 6), round(x[0][2], 6))), ('쌍 먼저', lambda x: (len(x[0][0]), round(x[0][1], 6), round(x[0][2], 6)))):
        b = sorted(V, key=key)[:3]
        for x in b: print(k, t, [(N[i], d) for i, d in x[1]], '쌍', len(x[0][0]), f'최 {x[0][1]:.4f} 평 {x[0][2]:.4f}')
    print(k, '0쌍이 되는 짝', [[(N[i], d) for i, d in c] + [round(v[1], 2), round(v[2], 2)] for v, c in V if not v[0]][:12])
# 도구의 차례로 고르기: 쌍이 가장 많이 줄어드는 것
A = OFF
for t in range(5):
    c = [(len(val(put([(i, sw(i))], A))[0]), N[i], i) for i in mv if A[i] & set(WD) == OFF[i] & set(WD)]
    b = min(c)
    if b[0] >= len(val(A)[0]): break
    A = put([(b[2], sw(b[2]))], A); show(f'차례로 {t+1} {b[1]}→{sw(b[2])} (같은 수: {[x[1] for x in c if x[0]==b[0]]})', A)
floor = [D[i][NEAR[i]] for i in mv]
print('가장 가까운 관까지 최댓값(옮길 수 있는 관, 바닥)', max(floor), N[mv[floor.index(max(floor))]])
keep = [i for i in mv if '일' not in OFF[i]]   # 일·월 이어 쉬는 도당·동화를 건드리지 않을 때
for k in (1, 2, 3, 4):
    V = [(val(put([(i, sw(i)) for i in c])), c) for c in itertools.combinations(keep, k)]
    for t, key in (('최댓값', lambda x: (round(x[0][1], 6), round(x[0][2], 6))), ('쌍', lambda x: (len(x[0][0]), round(x[0][1], 6), round(x[0][2], 6)))):
        for v, c in sorted(V, key=key)[:2]: print('일월 관 빼고', k, t, [N[i] for i in c], '쌍', len(v[0]), f'최 {v[1]:.4f} 평 {v[2]:.4f}')
I = N.index
for d in '화수목': show(f'도당·역곡을 {d}로', put([(I('도당'), d), (I('역곡'), d)]))
one = [(N[i], d) for i in mv for d in WD if d not in OFF[i] and not val(put([(i, d)]))[0]]
print('한 관만 옮겨 0쌍(모든 평일)', one)
show('민감도: 한울빛이 월요일이라면(바깥 안내 글 하나)', put([(I('한울빛'), '월')]))
show('  그때 도당·역곡을 금으로', put([(I('한울빛'), '월'), (I('도당'), '금'), (I('역곡'), '금')]))
