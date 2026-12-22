"""P069아(2026-12-22 20:21) — 장서 크기를 맞춘 개관 연대와 제적 0(C069-40), 이듬해에도 0(C069-41).
정의: lab/board/P069/정의_2021_연구원_P069아.md 1~3절
**Actions 에서 돌리지 말 것**: 비공개로 옮긴 자료(국가도서관통계 결과표)의 수를 찍는다. 출력을 저장소·로그에 남기지 않는다.
쓰는 법: python3 -I <이 파일> <libsta_ref/tables 폴더>
"""
import csv, gzip, io, statistics, sys
from bisect import bisect_left
from collections import Counter
T = sys.argv[1]
SUBJ = '총류 철학 종교 사회과학 순수과학 기술과학 예술 언어 문학 역사'.split()
F = {2022: ('2022_입력데이터', '연간제적자료수_도서자료_폐기'), 2023: ('2023_원자료_분석용', '연간제적자료수_도서자료'),
     2024: ('2024_원자료_분석용', '연간제적자료수_도서자료'), 2025: ('2025_원자료_분석용', '연간제적자료_도서자료')}


def num(s):
    s = (s or '').replace(',', '').strip()
    return float(s) if s else None


def load(y):
    X = list(csv.reader(io.TextIOWrapper(gzip.open(f'{T}/{F[y][0]}.csv.gz'), encoding='utf-8-sig'))); H = X[0]
    ix = [H.index(a + b) for a in ('국내서_', '국외서_') for b in SUBJ]
    c, d, w, o = (H.index(k) for k in ('도서관코드', F[y][1], '설립주체', '개관년도'))
    n = Counter(r[c].strip() for r in X[1:]); L = {}
    for r in X[1:]:
        k = r[c].strip(); q = r[o].strip()[:4]
        if k and n[k] == 1:
            L[k] = dict(S=sum(num(r[i]) or 0 for i in ix), D=num(r[d]), W=r[w].strip(), O=int(q) if q.isdigit() and len(q) == 4 and 1900 <= int(q) <= 2025 else None)
    print(y, '줄', len(X) - 1, '쓴 관', len(L), '도서 합', int(sum(x['S'] for x in L.values())), '개관년도 모름', sum(x['O'] is None for x in L.values()))
    return L


L = {y: load(y) for y in F}
era = lambda o: 0 if o < 1990 else 1 if o < 2000 else 2 if o < 2010 else 3 if o < 2020 else 4
EN = ['~89', '90s', '00s', '10s', '20~']
z = lambda g: sum(x['D'] == 0 for x in g) / len(g) if g else float('nan')
sh = lambda g: f'{100 * z(g):.1f}%({len(g)})'


def adj(R, cuts, e, b=2):
    band = lambda x: bisect_left(cuts, x['S']); K = range(len(cuts) + 1)
    A = [x for x in R if era(x['O']) == e]; B = [x for x in R if era(x['O']) == b]
    nb = [[x for x in B if band(x) == i] for i in K]; na = [sum(band(x) == i for x in A) for i in K]
    ok = [i for i in K if nb[i]]; lost = sum(na) - sum(na[i] for i in ok)
    m = sum(na[i] * z(nb[i]) for i in ok) / sum(na[i] for i in ok); raw = z(A) - z(B); aft = z(A) - m
    return f'전 {100*raw:.1f} 뒤 {100*aft:.1f} 남은 몫 {aft/raw:.2f}' + (f' (짝 없는 띠 관 {lost})' if lost else '')


for t in (2023, 2024, 2025):
    R = [x for x in L[t].values() if x['W'] == '지자체' and x['D'] is not None and x['S'] > 0 and x['O']]
    Q = lambda n, G: statistics.quantiles([x['S'] for x in G], n=n, method='inclusive')
    q = Q(4, R); band = lambda x: bisect_left(q, x['S'])
    print(f'\n== {t} 지자체 {len(R)} 사분위 {[int(v) for v in q]}'); print('   연대', {EN[e]: sh([x for x in R if era(x['O']) == e]) for e in range(5)})
    for i in range(4): print('   띠', i + 1, {EN[e]: sh([x for x in R if era(x['O']) == e and band(x) == i]) for e in range(5)}, sh([x for x in R if band(x) == i]))
    N = [x for x in R if x['O'] < t - 1]
    for e in (4, 3):
        print('  ', EN[e], '대 00s | 사분위', adj(R, q, e), '| 십분위', adj(R, Q(10, R), e), '| 고정', adj(R, [49999, 99999, 199999], e), '| 막 연 관 뺌', sh([x for x in N if era(x['O']) == e]), adj(N, Q(4, N), e))
    print('   나이', {f'{a}~{b}': sh([x for x in R if a <= t - x['O'] <= b]) for a, b in ((0, 1), (2, 3), (4, 5), (6, 9), (10, 14), (15, 24), (25, 99))})

print('\n== 이듬해에도 0')
for t in (2022, 2023, 2024):
    a, b = L[t], L[t + 1]; ks = [k for k in a if k in b and a[k]['D'] is not None and b[k]['D'] is not None]
    g = lambda f: sh([b[k] for k in ks if f(a[k])])
    print(t, '짝', len(ks), '0→0', g(lambda x: x['D'] == 0), '0아님→0', g(lambda x: x['D'] > 0), '모두', g(lambda x: True))
    for e in (2, 3, 4):
        u = lambda x: x['W'] == '지자체' and x['O'] and era(x['O']) == e
        print('   지자체', EN[e], '0→0', g(lambda x: u(x) and x['D'] == 0), '0아님→0', g(lambda x: u(x) and x['D'] > 0))

print('\n== 정의 6절(값을 본 뒤 더한 것)')
for t in (2023, 2024, 2025):
    R = [x for x in L[t].values() if x['W'] == '지자체' and x['D'] is not None and x['O']]
    G = [x for x in R if 20000 <= x['S'] < 100000]; cut = [29999, 39999, 49999, 59999, 69999, 79999, 89999]
    A = [x for x in R if x['S'] > 0 and era(x['O']) == 4]; b2 = [x for x in R if x['S'] > 0 and era(x['O']) == 2]
    print(t, '2만~10만 안', {EN[e]: sh([x for x in G if era(x['O']) == e]) for e in (2, 3, 4)}, '1만 권씩 맞춤: 20~', adj(G, cut, 4), '| 10s', adj(G, cut, 3),
          '| 2만 미만 관: 20~', sum(x['S'] < 20000 for x in A), '/', len(A), '00s', sum(x['S'] < 20000 for x in b2), '/', len(b2))
for a, b in ((2020, 2021), (2015, 2019), (2010, 2014), (2000, 2009)):
    K = [k for k, x in L[2022].items() if x['W'] == '지자체' and x['O'] and a <= x['O'] <= b and all(k in L[y] and L[y][k]['D'] is not None for y in F)]
    print('같은 관', f'{a}~{b}년 개관', [sh([L[y][k] for k in K]) for y in F], '네 해 내리 0', sh([dict(D=sum(L[y][k]['D'] for y in F)) for k in K]))
