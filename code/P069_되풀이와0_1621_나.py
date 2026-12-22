"""P069나(2026-12-22 16:21) — 제적 7% 넘음의 되풀이, 제적 0 가르기, 주체 견주기. 정의: lab/board/P069/정의_1621_나.md
**GitHub Actions 에서 돌리지 말 것**: 비공개로 옮긴 자료(국가도서관통계 도서관별)의 수를 찍는다. 출력도 저장소에 넣지 않는다.
쓰는 법: python3 -I code/P069_되풀이와0_1621_나.py <libsta 폴더(2022~2025)> <총람 2023 실적 csv> <총람 2024 실적 csv>
"""
import csv, glob, os, sys, collections, statistics
D, C23, C24 = sys.argv[1:4]
Y = (2022, 2023, 2024, 2025)
P = '소장자료_연간 증가 및 제적 자료 수_'
SIDO = {'서울': '11', '부산': '26', '대구': '27', '인천': '28', '광주': '29', '대전': '30', '울산': '31', '세종': '36', '경기': '41', '충북': '43', '충남': '44', '전남': '46', '경북': '47', '경남': '48', '제주': '50', '강원': '51', '전북': '52'}
OLDSIDO = {'42': '51', '45': '52'}


def n(s):
    s = (s or '').strip().replace(',', '')
    try: return float(s)
    except ValueError: return None


def g(r, a):
    k = P + a
    if k not in r: k = P + a.replace('자료수_', '자료_')
    return n(r[k])   # 칸이 없으면 멈춘다


def load(y):
    m = collections.defaultdict(list); files = set()
    for f in sorted(glob.glob(f'{D}/{y}/*.csv')):
        b = os.path.basename(f)[:-4]; files.add(b)
        for r in csv.DictReader(open(f, encoding='utf-8-sig')):
            m[r['libCode'].strip()].append(dict(
                S=(n(r['소장자료_도서자료수_국내서_합계']) or 0) + (n(r['소장자료_도서자료수_국외서_합계']) or 0),
                D=g(r, '연간제적자료수_도서자료'),
                A=(g(r, '연간증가자료수_도서자료_구입') or 0) + (g(r, '연간증가자료수_도서자료_기증') or 0),
                o=[g(r, '연간제적자료수_' + x) or 0 for x in ('비도서', '연속간행물', '전자자료')],
                note=(r.get(P + '비고') or r.get(P + '연간증가및제적자료수_비고') or '').strip(), f=b))
    out = {}; bad = 0
    for k, v in m.items():
        if len({(x['S'], x['D'], x['A']) for x in v}) == 1: out[k] = dict(v[0], fs={x['f'] for x in v})
        else: bad += 1
    print(y, '줄', sum(map(len, m.values())), '번호', len(m), '뺀 번호', bad, '제적 빈칸', sum(x['D'] is None for x in out.values()), '제적 0', sum(x['D'] == 0 for x in out.values()))
    return out, files


T = {y: load(y) for y in Y}; L = {y: T[y][0] for y in Y}; FL = {y: T[y][1] for y in Y}
pc = lambda a, b: f'{a}/{b}={100 * a / b:.1f}%' if b else f'{a}/0'
ok = lambda k, t: k in L[t - 1] and k in L[t] and L[t - 1][k]['S'] > 0 and L[t][k]['S'] > 0 and L[t][k]['D'] is not None
def fit(k, t):
    a, b = L[t - 1][k], L[t][k]; return abs(b['S'] - a['S'] - b['A'] + b['D']) * 100 <= a['S']


def over(k, t, th=7, fix=False):
    return L[t][k]['D'] * 100 > th * (L[2022][k]['S'] if fix else L[t - 1][k]['S'])


print('\n== 재현: 제적>7%', {t: pc(sum(over(k, t) for k in L[t] if ok(k, t)), sum(ok(k, t) for k in L[t])) for t in Y[1:]})
print('\n== 1. 되풀이')
def rep(ks, a, b, **kw):
    f = [k for k in ks if over(k, a, **kw)]; p2 = sum(over(k, b, **kw) for k in ks) / len(ks); r = sum(over(k, b, **kw) for k in f)
    nf = len(ks) - len(f); q = sum(over(k, b, **kw) for k in ks if not over(k, a, **kw))
    return f'관 {len(ks)} P1 {pc(len(f), len(ks))} P2 {100 * p2:.1f}% R {pc(r, len(f))} 배수 {r / len(f) / p2:.2f} | 앞 해 안 넘은 관의 뒤 해 {pc(q, nf)}'
for a, b in ((2023, 2024), (2024, 2025), (2023, 2025)):
    ks = [k for k in L[b] if ok(k, a) and ok(k, b)]
    print(a, b, rep(ks, a, b))
    for th in (5, 10): print('   문턱', th, rep(ks, a, b, th=th))
    print('   장부 1% 안', rep([k for k in ks if fit(k, a) and fit(k, b)], a, b))
    print('   분모 2022 고정', rep([k for k in ks if L[2022].get(k, {}).get('S', 0) > 0], a, b, fix=True))
ks = [k for k in L[2025] if all(ok(k, t) for t in Y[1:])]
c = collections.Counter(sum(over(k, t) for t in Y[1:]) for k in ks); e = 1
for t in Y[1:]: e *= sum(over(k, t) for k in ks) / len(ks)
print('세 해', len(ks), '넘은 해 수', {i: pc(c[i], len(ks)) for i in range(4)}, '세 번 우연 %.2f%%' % (100 * e), '실제/우연 %.1f' % (c[3] / len(ks) / e))
tot = sum(c[i] * i for i in c); print('  넘음 관·해 가운데 두 번 넘게 넘은 관 몫', pc(c[2] * 2 + c[3] * 3, tot))

print('\n== 2. 제적 0')
kz = [k for k in L[2022] if all(k in L[t] and L[t][k]['D'] is not None for t in Y)]
z = collections.Counter(sum(L[t][k]['D'] == 0 for t in Y) for k in kz); e = 1
for t in Y: e *= sum(L[t][k]['D'] == 0 for k in kz) / len(kz)
print('네 해 있는 관', len(kz), '0 인 해 수', {i: pc(z[i], len(kz)) for i in range(5)}, '내리 0 우연 %.2f%%' % (100 * e))
for t in Y[:-1]:
    k0 = [k for k in kz if L[t][k]['D'] == 0]; k1 = [k for k in kz if L[t][k]['D'] > 0]
    print('  ', t, '0 → 이듬해 0', pc(sum(L[t + 1][k]['D'] == 0 for k in k0), len(k0)), '| 0 아님 → 이듬해 0', pc(sum(L[t + 1][k]['D'] == 0 for k in k1), len(k1)))
always0 = {k for k in kz if all(L[t][k]['D'] == 0 for t in Y)}


def age(k, t):
    """0 = t 년에 처음 나옴, 1 = 앞 해에 처음 나옴, 2 = 그보다 먼저, None = 모름"""
    f = L[t][k]['fs']
    for i in (0, 1):
        p = t - i - 1
        if p < 2022: return None
        if k not in L[p]:
            return i if f & FL[p] else None
    return 2


def quart(ks, t):
    q = statistics.quantiles([L[t - 1][k]['S'] for k in ks], n=4, method='inclusive')
    return {k: sum(L[t - 1][k]['S'] > x for x in q) for k in ks}, q


def ch(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))
who = collections.defaultdict(set)
for t, p in ((2023, C23), (2024, C24)):
    rows = [(int(float(r['clctnBkDataCnt'] or 0)), OLDSIDO.get(r['sggCd'][:2], r['sggCd'][:2]), r['lbrryFndnMnbdNm']) for r in ch(p)]
    cc = collections.Counter(v for v, *_ in rows); cl = collections.Counter(int(x['S']) for x in L[t].values()); bv = {int(x['S']): k for k, x in L[t].items()}; m = 0; x = 0
    for v, s, w in rows:
        if v >= 1000 and cc[v] == 1 and cl[v] == 1:
            sd = {SIDO.get(f[:2]) for f in L[t][bv[v]]['fs']}
            if s in sd: who[bv[v]].add(w); m += 1
            else: x += 1
    print('총람', t, len(rows), '줄 → 이음', m, '시도가 달라 안 이음', x)
W = {k: next(iter(v)) for k, v in who.items() if len(v) == 1}; print('주체 붙은 번호', len(W), '어긋난 번호', sum(len(v) > 1 for v in who.values()), collections.Counter(W.values()))
for t in Y[1:]:
    ks = [k for k in L[t] if L[t][k]['D'] is not None]; is0 = lambda k: L[t][k]['D'] == 0
    print(t, '0 몫 전체', pc(sum(map(is0, ks)), len(ks)))
    for a in (0, 1, 2, None):
        q = [k for k in ks if age(k, t) == a]; print('   해째', a, pc(sum(map(is0, q)), len(q)), '| 0 인 관 가운데 몫', pc(sum(map(is0, q)), sum(map(is0, ks))))
    kk = [k for k in ks if ok(k, t)]; Q, cut = quart(kk, t)
    print('   크기묶음', [pc(sum(is0(k) for k in kk if Q[k] == i), sum(Q[k] == i for k in kk)) for i in range(4)])
    for w in ('지자체', '교육청', '사립'):
        q = [k for k in ks if W.get(k) == w]; print('   ', w, pc(sum(map(is0, q)), len(q)))
    q = [k for k in ks if k not in W]; print('    주체 모름', pc(sum(map(is0, q)), len(q)))
    for nm, grp in (('0', [k for k in kk if is0(k)]), ('0 내리', [k for k in kk if k in always0]), ('0 이번만(네 해 관)', [k for k in kk if is0(k) and k in set(kz) and k not in always0]), ('0 아님', [k for k in kk if not is0(k)])):
        gap = {k: L[t - 1][k]['S'] + L[t][k]['A'] - L[t][k]['D'] - L[t][k]['S'] for k in grp}; N = len(grp)
        print('   장부', nm, '딱 맞음', pc(sum(v == 0 for v in gap.values()), N), '1% 넘게 사라짐', pc(sum(gap[k] * 100 > L[t - 1][k]['S'] for k in grp), N), '1% 넘게 남음', pc(sum(-gap[k] * 100 > L[t - 1][k]['S'] for k in grp), N),
              '| 다른 제적 칸 값 있음', pc(sum(any(L[t][k]['o']) for k in grp), N), '| 비고 글', pc(sum(bool(L[t][k]['note']) for k in grp), N))
print('내리 0 크기(2025 묶음)', collections.Counter(Q[k] for k in always0 if k in Q), '주체', collections.Counter(W.get(k) for k in always0))
sg = collections.Counter(L[2025][k]['f'] for k in always0); print('내리 0 이 든 시군구 파일', len(sg), '셋 넘게 든 곳의 관 몫', pc(sum(v for v in sg.values() if v >= 3), len(always0)))

print('\n== 3. 주체 × 크기')
for t in Y[1:]:
    ks = [k for k in L[t] if ok(k, t) and W.get(k) in ('지자체', '교육청')]; Q, cut = quart(ks, t)
    print(t, len(ks), '경계', [int(x) for x in cut])
    for nm, fn in (('넘음', lambda k: over(k, t)), ('제적 0', lambda k: L[t][k]['D'] == 0)):
        G = {(w, i): [k for k in ks if W[k] == w and Q[k] == i] for w in ('지자체', '교육청') for i in range(4)}
        rt = {x: (sum(map(fn, v)) / len(v) if v else 0) for x, v in G.items()}
        for w in ('지자체', '교육청'): print('  ', nm, w, '전체', pc(sum(sum(map(fn, G[w, i])) for i in range(4)), sum(len(G[w, i]) for i in range(4))), [pc(sum(map(fn, G[w, i])), len(G[w, i])) for i in range(4)])
        ne = sum(len(G['교육청', i]) for i in range(4)); print('     지자체를 교육청 크기로 맞춘 몫 %.1f%%' % (100 * sum(rt['지자체', i] * len(G['교육청', i]) for i in range(4)) / ne))

print('\n== 8. 값을 본 뒤 더한 것')
for a, b in ((2023, 2024), (2024, 2025)):
    ks = [k for k in L[b] if ok(k, a) and ok(k, b) and W.get(k) in ('지자체', '교육청')]; Q, _ = quart(ks, b)
    cell = collections.defaultdict(list)
    for k in ks: cell[W[k], Q[k]].append(over(k, b))
    f = [k for k in ks if over(k, a)]; ex = sum(sum(cell[W[k], Q[k]]) / len(cell[W[k], Q[k]]) for k in f) / len(f); r = sum(over(k, b) for k in f) / len(f)
    print(a, b, '앞 해 넘은 관의 뒤 해 몫 %.1f%% | 주체·크기만으로 나올 몫 %.1f%% | 배수 %.2f' % (100 * r, 100 * ex, r / ex))
    for w in ('지자체', '교육청'): print('  ', w, rep([k for k in ks if W[k] == w], a, b))
kq = [k for k in always0 if W.get(k) == '지자체' or W.get(k) == '교육청']
Q, _ = quart([k for k in kz if ok(k, 2025)], 2025); g = lambda i: [k for k in Q if Q[k] == i]
print('네 해 관의 내리 0 몫, 크기묶음', [pc(sum(k in always0 for k in g(i)), len(g(i))) for i in range(4)], '주체', {w: pc(sum(W.get(k) == w for k in always0), sum(W.get(k) == w for k in kz)) for w in ('지자체', '교육청', '사립')})
print('내리 0 가운데 네 해 다른 제적 칸도 모두 0', pc(sum(not any(any(L[t][k]['o']) for t in Y) for k in always0), len(always0)))
def gapbad(k, t): return (L[t - 1][k]['S'] + L[t][k]['A'] - L[t][k]['D'] - L[t][k]['S']) * 100 > L[t - 1][k]['S']
q = [k for k in always0 if all(ok(k, t) for t in Y[1:])]
print('내리 0 가운데 한 해라도 1% 넘게 사라짐', pc(sum(any(gapbad(k, t) for t in Y[1:]) for k in q), len(q)), '세 번 모두 장부 딱 맞음', pc(sum(all(L[t - 1][k]['S'] + L[t][k]['A'] == L[t][k]['S'] for t in Y[1:]) for k in q), len(q)))
for t in Y[1:]:
    new = [k for k in L[t] if age(k, t) in (0, 1)]; old = [k for k in L[t] if k not in new and ok(k, t)]
    print(t, '처음 나온 지 1~2해 관을 빼고 0 몫', pc(sum(L[t][k]['D'] == 0 for k in old), len(old)))
print('제적 0 인 관을 뺀 주체 견주기(크기 묶음은 뺀 뒤 다시 냄)')
for t in Y[1:]:
    ks = [k for k in L[t] if ok(k, t) and L[t][k]['D'] > 0 and W.get(k) in ('지자체', '교육청')]; Q, _ = quart(ks, t)
    G = {(w, i): [over(k, t) for k in ks if W[k] == w and Q[k] == i] for w in ('지자체', '교육청') for i in range(4)}
    ne = sum(len(G['교육청', i]) for i in range(4))
    print(' ', t, {w: [pc(sum(G[w, i]), len(G[w, i])) for i in range(4)] for w in ('지자체', '교육청')}, '교육청 %.1f%% 맞춘 지자체 %.1f%%' % (100 * sum(sum(G['교육청', i]) for i in range(4)) / ne, 100 * sum(sum(G['지자체', i]) / len(G['지자체', i]) * len(G['교육청', i]) for i in range(4)) / ne))
