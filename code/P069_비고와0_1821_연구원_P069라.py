"""P069라(2026-12-22 18:21) — 비고 칸(C069-30), 제적 0 은 누구인가(C069-31), 안 버림/안 적음(C069-32).
정의: lab/board/P069/정의_1821_연구원_P069라.md
**Actions 금지**: 비공개로 옮긴 자료(국가도서관통계 도서관별)의 수를 찍는다. 출력을 저장소·로그에 남기지 않는다.
쓰는 법: python3 -I <이 파일> <libsta 폴더> <총람 2023 실적 csv> <총람 2024 실적 csv> [결과표 폴더(libsta_ref/tables)]
"""
import csv, glob, gzip, io, os, re, statistics, sys
from collections import Counter, defaultdict
D, C23, C24 = sys.argv[1:4]; REF = sys.argv[4] if len(sys.argv) > 4 else None
Y = (2022, 2023, 2024, 2025); P = '소장자료_연간 증가 및 제적 자료 수_'
NOTE = {2024: P + '비고', 2025: P + '연간증가및제적자료수_비고'}
SIDO = dict(zip('서울 부산 대구 인천 광주 대전 울산 세종 경기 충북 충남 전남 경북 경남 제주 강원 전북'.split(), '11 26 27 28 29 30 31 36 41 43 44 46 47 48 50 51 52'.split()))
WIDE = re.compile(r'이관|관리\s*전환|이첩|이송|재배치|양여|전출|인계|이전|이동')


def num(s):
    s = (s or '').replace(',', '').strip()
    return float(s) if s else None


def filled(t):
    t = (t or '').strip()
    return bool(t) and not re.match(r'^[\s\-.·0]*$', t) and not re.match(r'^(없음|해당\s*없음|무)$', t)


def load(y):
    c = lambda a: P + (a if y < 2025 else a.replace('자료수_', '자료_'))
    raw = defaultdict(list); files = set(); lines = 0
    for f in sorted(glob.glob(f'{D}/{y}/*.csv')):
        b = os.path.basename(f)[:-4]; files.add(b)
        for r in csv.DictReader(open(f, encoding='utf-8-sig')):
            lines += 1
            S = (num(r['소장자료_도서자료수_국내서_합계']) or 0) + (num(r['소장자료_도서자료수_국외서_합계']) or 0)
            A = sum(num(r[c('연간증가자료수_도서자료_' + x)]) or 0 for x in ('구입', '기증'))
            raw[r['libCode'].strip()].append((S, num(r[c('연간제적자료수_도서자료')]), A,
                any((num(r[c('연간제적자료수_' + x)]) or 0) > 0 for x in ('비도서', '연속간행물', '전자자료')), r[NOTE[y]].strip() if y in NOTE else '', b))
    out = {}
    for k, v in raw.items():
        if len({x[:3] for x in v}) > 1: continue
        out[k] = dict(S=v[0][0], D=v[0][1], A=v[0][2], O=any(x[3] for x in v), N=' / '.join(sorted({x[4] for x in v if filled(x[4])})), F={x[5] for x in v})
    print(y, '줄', lines, '번호', len(raw), '남은 관', len(out), 'D 빈칸', sum(x['D'] is None for x in out.values()))
    return out, files


T = {y: load(y) for y in Y}; L = {y: T[y][0] for y in Y}
pc = lambda f, ks: '%d/%d=%.1f%%' % (sum(map(f, ks)), len(ks), 100 * sum(map(f, ks)) / len(ks)) if ks else '0'
ok = lambda k, t: k in L[t] and k in L[t - 1] and L[t - 1][k]['S'] > 0 and L[t][k]['S'] > 0 and L[t][k]['D'] is not None
over = lambda k, t: L[t][k]['D'] * 100 > 7 * L[t - 1][k]['S']

print('\n== C069-30 비고')
for t in (2024, 2025):
    X = L[t]; ks = list(X); q = [k for k in ks if X[k]['N']]; b = [k for k in ks if ok(k, t) and over(k, t)]; rest = [k for k in ks if ok(k, t) and not over(k, t)]
    print(t, '채움', pc(lambda k: bool(X[k]['N']), ks), '| 이관 좁게', pc(lambda k: '이관' in X[k]['N'], q), '넓게', pc(lambda k: bool(WIDE.search(X[k]['N'])), q))
    print('   7% 넘게 뺀 관의 채움', pc(lambda k: bool(X[k]['N']), b), '그 밖', pc(lambda k: bool(X[k]['N']), rest), '| 제적·폐기 낱말', pc(lambda k: bool(re.search('제적|폐기|불용', X[k]['N'])), q), '전자', pc(lambda k: bool(re.search('전자|e-?book|이북|오디오', X[k]['N'], re.I)), q))
    if '--글' in sys.argv:
        for k in q: print('     ', '*' if k in b else ' ', X[k]['N'][:160].replace('\n', ' '))

if REF and not REF.startswith('--'):
    print('\n== 알려진 값: 같은 기관이 낸 결과표와 맞대기')
    for t, cd, cn in ((2024, '연간제적자료수_도서자료', '연간 증가 및 제적 자료 수_비고'), (2025, '연간제적자료_도서자료', '연간증가및제적자료수_비고')):
        rows = list(csv.reader(io.TextIOWrapper(gzip.open(f'{REF}/{t}_원자료_분석용.csv.gz'), encoding='utf-8-sig')))
        h = next(i for i, r in enumerate(rows[:12]) if any(cn in x for x in r)); i_d = next(i for i, x in enumerate(rows[h]) if cd in x); i_n = next(i for i, x in enumerate(rows[h]) if cn in x)
        body = [r for r in rows[h + 1:] if len(r) > i_n and re.match(r'^[\d,.]+$', r[i_d].strip())]
        print(t, '머리줄', h, '결과표 줄', len(body), '제적 합', sum(num(r[i_d]) for r in body), '| 사본', len(L[t]), sum(x['D'] or 0 for x in L[t].values()), '| 비고 채움 결과표', sum(filled(r[i_n]) for r in body), '이관', sum('이관' in r[i_n] for r in body), '사본', sum(bool(x['N']) for x in L[t].values()))

print('\n== C069-31 제적 0')
Z = lambda t: (lambda k: L[t][k]['D'] == 0)
for t in Y: print(t, '0', pc(Z(t), [k for k in L[t] if L[t][k]['D'] is not None]))
four = [k for k in L[2022] if all(k in L[t] and L[t][k]['D'] is not None for t in Y)]; e = 1
for t in Y: e *= sum(map(Z(t), four)) / len(four)
print('내리 0', pc(lambda k: all(Z(t)(k) for t in Y), four), '우연 %.2f%%' % (100 * e))


def quart(ks, t):
    q = statistics.quantiles([L[t - 1][k]['S'] for k in ks], n=4, method='inclusive')
    return {k: sum(L[t - 1][k]['S'] > x for x in q) for k in ks}


own = defaultdict(set)
for t, p in ((2023, C23), (2024, C24)):
    R = [(int(float(r['clctnBkDataCnt'] or 0)), {'42': '51', '45': '52'}.get(r['sggCd'][:2], r['sggCd'][:2]), r['lbrryFndnMnbdNm']) for r in csv.DictReader(open(p, encoding='utf-8-sig'))]
    a = Counter(x[0] for x in R); by = defaultdict(list)
    for k, x in L[t].items(): by[int(x['S'])].append(k)
    for v, s, w in R:
        if v >= 1000 and a[v] == 1 and len(by[v]) == 1 and s in {SIDO.get(f[:2]) for f in L[t][by[v][0]]['F']}: own[by[v][0]].add(w)
W = {k: min(v) for k, v in own.items() if len(v) == 1}


def age(k, t):
    F = L[t][k]['F']
    for i in (0, 1):
        if t - i - 1 < 2022: return None
        if k not in L[t - i - 1]: return i if F & T[t - i - 1][1] else None
    return 2


for t in Y[1:]:
    ks = [k for k in L[t] if ok(k, t)]; Q = quart(ks, t); al = [k for k in L[t] if L[t][k]['D'] is not None]; z = [k for k in al if Z(t)(k)]
    print(t, '크기 묶음', [pc(Z(t), [k for k in ks if Q[k] == i]) for i in range(4)])
    print('    주체', {w: pc(Z(t), [k for k in al if W.get(k) == w]) for w in ('지자체', '교육청')}, '| 새 관의 0', pc(Z(t), [k for k in al if age(k, t) == 0]), '| 0 가운데 새 관(0·1해째)', pc(lambda k: age(k, t) in (0, 1), z))

print('\n== C069-32 안 버림/안 적음')
for t in Y[1:]:
    ks = [k for k in L[t] if ok(k, t)]; Q = quart(ks, t); gap = lambda k: L[t - 1][k]['S'] + L[t][k]['A'] - L[t][k]['D'] - L[t][k]['S']
    for nm, g in (('0', [k for k in ks if Z(t)(k)]), ('적음', [k for k in ks if not Z(t)(k)])):
        print(t, nm, '딱 맞음', pc(lambda k: gap(k) == 0, g), '더 사라짐', pc(lambda k: gap(k) * 100 > L[t - 1][k]['S'], g), '다른 제적', pc(lambda k: L[t][k]['O'], g), [pc(lambda k: L[t][k]['O'], [k for k in g if Q[k] == i]) for i in range(4)])

if REF and not REF.startswith('--'):
    print('\n== 6절 곁 확인: 결과표(전국, 설립주체·개관년도 칸이 있음)')
    prev = {}
    for t in (2023, 2024, 2025):
        rows = list(csv.reader(io.TextIOWrapper(gzip.open(f'{REF}/{t}_원자료_분석용.csv.gz'), encoding='utf-8-sig'))); H = rows[0]
        j = lambda s: next(i for i, x in enumerate(H) if s in x)
        d, w, y0 = j('연간제적자료수_도서자료' if t < 2025 else '연간제적자료_도서자료'), H.index('설립주체'), H.index('개관년도')
        body = rows[1:]; z = lambda r: num(r[d]) == 0; new = lambda r: r[y0].strip()[:4] in (str(t), str(t - 1))
        print(t, '0', pc(z, body), {k: pc(z, [r for r in body if r[w] == k]) for k in sorted({r[w] for r in body})}, '| 그 해·앞 해 개관', pc(z, [r for r in body if new(r)]), '그 해 개관', pc(z, [r for r in body if r[y0].strip()[:4] == str(t)]), '| 0 가운데 몫', pc(new, [r for r in body if z(r)]))
        if t > 2023:
            n = j('증가 및 제적 자료 수_비고' if t < 2025 else '증가및제적자료수_비고'); q = [r for r in body if filled(r[n])]
            print('   비고 채움', pc(lambda r: filled(r[n]), body), '이관', pc(lambda r: '이관' in r[n], q), '넓게', pc(lambda r: bool(WIDE.search(r[n])), q), '제적말', pc(lambda r: bool(re.search('제적|폐기|불용', r[n])), q))
    R = list(csv.reader(io.TextIOWrapper(gzip.open(f'{REF}/2023_전년_대비_증감_사유.csv.gz'), encoding='utf-8-sig')))[1:]
    for a in ('3.1 ', '3.6 '):
        X = defaultdict(str)
        for r in R:
            if r[2].strip().startswith(a): X[r[0]] += ' ' + r[3]
        print('증감 사유 2023년 실적', a, '적은 관', len(X), {k: sum(bool(re.search(k, v)) for v in X.values()) for k in ('이관', '제적|폐기|불용', '심의|운영위')})
