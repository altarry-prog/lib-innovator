#!/usr/bin/env python3
"""P064 첫 바퀴 — 경기 자료실 시간 × 총람 사서 현원. 정의: lab/board/P064/정의_1221.md
쓰는 법: python3 code/P064_밤자료실_사서_1221.py [자료 폴더=/home/claude] [확인=1]
원천(공개): gov-lib-data data/gg/TBGGIBLLBR/list.csv, data/chongram-lib/list.csv (둘 다 공공누리 1유형)
관 이름은 확인=1 일 때만 화면에 찍는다(파일로 남기지 않음)."""
import collections, csv, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from P049_자료실시간_1121 import read, n1, n2
B = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'; SHOW = len(sys.argv) > 2
C = collections.Counter; med = lambda v: float(np.median(v)) if len(v) else None
rd = lambda p: list(csv.DictReader(open(f'{B}/gov-lib-data/data/{p}', encoding='utf-8-sig')))

def road(addr):   # code/P055_밤개관_사서.py 의 road (경기만)
    t = re.sub(r'\([^)]*\)?', ' ', addr).split()[2:]
    while t and re.fullmatch(r'[가-힣0-9]+[구읍면]', t[0]): t = t[1:]
    x = re.sub(r'^[가-힣]{2,4}[읍면](?=[가-힣0-9]+(로|길)\d)', '', ''.join(t))
    m = re.search(r'([가-힣][가-힣0-9·.]*?(?:로|길)(?:[0-9가-힣]*?번?[가나다라마바사아자차카타파하]?길)?)(\d+(?:-\d+)?)(?!\d*번?[가-힣]?길)', x)
    return m[1] + ' ' + m[2] if m else None

G = rd('gg/TBGGIBLLBR/list.csv'); ALL = rd('chongram-lib/list.csv'); L = [r for r in ALL if r['sggCd'][:2] == '41']
print('경기 자료', len(G), '· 총람', len(ALL), '실적연도', C(r['crtrYr'] for r in ALL), '· 총람 경기', len(L), C(r['lbrryFndnMnbdNm'] for r in L))
print('현원 합: 전국', sum(float(r['lbrjCnnmCnt']) for r in ALL), '경기', sum(float(r['lbrjCnnmCnt']) for r in L), '관당', round(sum(float(r['lbrjCnnmCnt']) for r in L) / len(L), 3))
for g in G:
    g.update(c=g['시군구'].split()[0], nm=g['LIBRRY_NM'], rd=road(g['LOCPLC_ADDR']), l=None)
    a, b = read(g['RECSROOM_OPEN_TM_INFO']), read(g['RECSROOM_OPEN_TM_INFO'], side='일반열람실'); g['가'], g['나'] = a and a[0], b and b[0]
for r in L: r.update(c=r['instAddr'].split()[1], nm=r['lbrryNm'], rd=road(r['instAddr']), g=None)
print('시군', len({g['c'] for g in G}), len({r['c'] for r in L}), '한쪽에만', {g['c'] for g in G} ^ {r['c'] for r in L}, '· 도로 열쇠 없음', sum(not g['rd'] for g in G), sum(not r['rd'] for r in L))

def cont(r, g):
    p, q = n2(r['nm'], r['c']), n2(g['nm'], r['c']); return min(len(p), len(q)) >= 2 and (p in q or q in p)
way = C(); last = []
for t, eq in (('가', lambda r, g: n1(r['nm']) == n1(g['nm'])), ('나', lambda r, g: n2(r['nm'], r['c']) == n2(g['nm'], r['c'])), ('다', cont), ('라', lambda r, g: r['rd'] and r['rd'] == g['rd'])):
    P = [(i, j) for i, r in enumerate(L) if not r['g'] for j, g in enumerate(G) if not g['l'] and r['c'] == g['c'] and eq(r, g)]
    ci, cj = C(i for i, _ in P), C(j for _, j in P)
    for i, j in P:
        if ci[i] == cj[j] == 1: L[i]['g'] = G[j]; G[j]['l'] = L[i]; L[i]['w'] = t; way[t] += 1
J = [r for r in L if r['g']]
z = [(r['rd'] == r['g']['rd'], r['w']) for r in J if r['rd'] and r['g']['rd']]
print('이음', len(J), dict(way), '· 도로 열쇠가 둘 다 있는 쌍에서 같음', {t: f"{sum(a for a, w in z if w == t)}/{sum(w == t for _, w in z)}" for t in '가나다라'})
NG = [g for g in G if not g['l']]; NL = [r for r in L if not r['g']]
yr = lambda g: re.sub(r'\D', '', g['OPENHL_DE'])[:4]
def dup(a, B2): return any(a['c'] == b['c'] and (n2(a['nm'], a['c']) == n2(b['nm'], b['c']) or cont(a, b) or (a['rd'] and a['rd'] == b['rd'])) for b in B2)
print('못 이음 — 경기 자료 쪽', len(NG), '개관 2025년 이후', sum(yr(g) >= '2025' for g in NG), '여럿이 겹침', sum(dup(g, L) for g in NG), '운영', C(g['OPERT_INST_NM'] for g in NG), '이름에 작은도서관', sum('작은' in g['nm'] for g in NG),
      '밤(가판)', sum(bool(g['가']) for g in NG), '/', sum(g['가'] is not None for g in NG), '· 이은 쪽 밤', sum(bool(g['가']) for g in G if g['l']), '/', sum(g['가'] is not None for g in G if g['l']))
f = lambda R, k: med([float(r[k]) for r in R])
print('못 이음 — 총람 쪽', len(NL), C(r['lbrryFndnMnbdNm'] for r in NL), '여럿이 겹침', sum(dup(r, G) for r in NL), '사서·연면적 가운데', f(NL, 'lbrjCnnmCnt'), f(NL, 'fcar'), '· 이은 쪽', f(J, 'lbrjCnnmCnt'), f(J, 'fcar'))
if SHOW:
    for g in NG: print('  G', g['c'], g['nm'], g['rd'], g['OPENHL_DE'], g['가'])
    for r in NL: print('  L', r['c'], r['nm'], r['rd'], r['lbrjCnnmCnt'], r['fcar'], r['lbrryFndnMnbdNm'])
    for r in J:
        if r['w'] in '다라' or (r['rd'] and r['g']['rd'] and r['rd'] != r['g']['rd']): print('  =', r['w'], r['c'], r['nm'], r['rd'], '|', r['g']['nm'], r['g']['rd'])

D0 = [r for r in J if r['lbrryFndnMnbdNm'] in ('지자체', '교육청')]
D = [r for r in D0 if r['g']['가'] is not None and float(r['fcar'] or 0) > 0 and r['lbrjCnnmCnt'] != '']
print('\n국공립 이음', len(D0), '· 시각 모름', sum(r['g']['가'] is None for r in D0), '· 면적 0·빈칸', sum(float(r['fcar'] or 0) <= 0 for r in D0), '· 분석 대상', len(D), C(r['lbrryFndnMnbdNm'] for r in D))
CUT = [660, 1500, 3000, 5000]; NAME = ['660 미만', '660~1,500', '1,500~3,000', '3,000~5,000', '5,000 이상']
def T(y, n, k, K, how, lo, Q=None):   # Q = 견줄 구간을 못박음(시군 재표집 때 구간이 바뀌지 않게)
    s = w = 0
    for q in (range(K) if Q is None else Q):
        a, b = y[(k == q) & n], y[(k == q) & ~n]
        if min(len(a), len(b)) >= lo: s += (how(a) - how(b)) * (len(a) + len(b)); w += len(a) + len(b)
    return (s / w, w) if w else (np.nan, 0)
def run(R, lab, pan='가', col='lbrjCnnmCnt', K=5, lo=5, table=False, boot=True):
    y = np.array([float(r[col]) for r in R]); n = np.array([bool(r['g'][pan]) for r in R]); ar = np.array([float(r['fcar']) for r in R])
    if K == 5: k = np.digitize(ar, CUT)
    else: k = np.empty(len(R), int); k[np.argsort(ar, kind='stable')] = np.arange(len(R)) * K // len(R)
    if table:
        for q in range(K):
            a, b = (k == q) & n, (k == q) & ~n; ok = min(a.sum(), b.sum()) >= 5
            print(f'   {NAME[q]:12s} 밤 {a.sum():3d} 아님 {b.sum():3d}', f'사서 가운데 {med(y[a])} / {med(y[b])} 평균 {y[a].mean():.2f} / {y[b].mean():.2f} · 연면적 가운데 {med(ar[a]):.0f} / {med(ar[b]):.0f}' if ok else '(5관 미만 칸 — 값 비움)')
    out = []; idx = [np.flatnonzero(k == q) for q in range(K)]; city = np.array([r['c'] for r in R]); cs = sorted(set(city)); by = [np.flatnonzero(city == c) for c in cs]
    for nm, how in (('평균', np.mean), ('가운데', np.median)):
        t, w = T(y, n, k, K, how, lo); raw = how(y[n]) - how(y[~n]); rng = np.random.default_rng(64); S = []
        for _ in range(10000 if boot else 0):
            m = n.copy()
            for ix in idx: m[ix] = m[rng.permutation(ix)]
            S.append(T(y, m, k, K, how, lo)[0])
        S = np.array(S); rng = np.random.default_rng(64); Z = []; Z0 = []; Q = [q for q in range(K) if min(((k == q) & n).sum(), ((k == q) & ~n).sum()) >= lo]
        for _ in range(2000):
            ix = np.concatenate([by[j] for j in rng.integers(0, len(cs), len(cs))]); Z.append(T(y[ix], n[ix], k[ix], K, how, 1, Q)[0]); Z0.append(T(y[ix], n[ix], k[ix], K, how, lo)[0])
        out.append(f'{nm}: 그냥 {raw:+.2f} → 맞춤 {t:+.2f}(구간 관 {w})' + (f' 순열 95% {np.percentile(S,2.5):+.2f}~{np.percentile(S,97.5):+.2f} p={(np.sum(np.abs(S)>=abs(t)-1e-12)+1)/10001:.4f}' if boot else '') + f' 시군 재표집 {np.nanpercentile(Z,2.5):+.2f}~{np.nanpercentile(Z,97.5):+.2f} (구간 안 못박은 첫 실행 {np.nanpercentile(Z0,2.5):+.2f}~{np.nanpercentile(Z0,97.5):+.2f})')
    print(f'[{lab}] 관 {len(R)} 시군 {len(cs)} 밤 {n.sum()} 아님 {(~n).sum()} · 가운데 {med(y[n])} / {med(y[~n])}\n    ' + '\n    '.join(out))
    print('    밤인데 3명 이하', int((y[n] <= 3).sum()), '/', n.sum(), '· 그중 0명', int((y[n] == 0).sum()), '· 밤 아닌 관 중 3명 이하', int((y[~n] <= 3).sum()), '/', (~n).sum())
run(D, '본판: 가판·국공립·현원', table=True)
run(D, '나판(어느 한 자료실이라도)', pan='나', table=True)
run([r for r in D if r['lbrryFndnMnbdNm'] == '지자체'], '지자체 관만', boot=False)
run(D, '정원 칸', col='lbrjPrcpCnt', boot=False)
run(D, '연면적 열 묶음', K=10, lo=2, boot=False)
run([r for r in D if r['w'] in '가나'], '(다)(라) 이음 뺌', boot=False)
y = [float(r['lbrjCnnmCnt']) for r in D if r['g']['가']]; print('가판 밤 관 사서 분포', sorted(C(y).items()))
print('밤인데 3명 이하의 구간', C(NAME[int(np.digitize(float(r['fcar']), CUT))] for r in D if r['g']['가'] and float(r['lbrjCnnmCnt']) <= 3))

# ---------- 값을 본 뒤에 더한 확인 (정의 글 10절)
print('\n[뒤에 더함]')
M = [r for r in D if r['lbrryFndnMnbdNm'] == '지자체']; E = [r for r in D if r['lbrryFndnMnbdNm'] == '교육청']
print('교육청 관 밤/아님', C(bool(r['g']['가']) for r in E), '사서 가운데', f(E, 'lbrjCnnmCnt'), '3,000㎡ 미만', sum(float(r['fcar']) < 3000 for r in E))
run(M, '지자체 관만(순열도)', table=True)
run(M, '지자체 관만·나판', pan='나', table=True)
run(M, '지자체 관만·정원', col='lbrjPrcpCnt')
run(M, '지자체 관만·열 묶음', K=10, lo=2)
for nm, R in (('국공립', D), ('지자체', M)):
    R = [r for r in R if float(r['fcar']) < 3000]; a = np.array([float(r['fcar']) for r in R]); n = np.array([bool(r['g']['가']) for r in R]); y = np.array([float(r['lbrjCnnmCnt']) for r in R])
    X = np.c_[np.ones(len(R)), n, a / 1000]; b = np.linalg.lstsq(X, y, rcond=None)[0]; city = np.array([r['c'] for r in R]); cs = sorted(set(city)); rng = np.random.default_rng(64); Z = []
    for _ in range(2000):
        ix = np.concatenate([np.flatnonzero(city == cs[j]) for j in rng.integers(0, len(cs), len(cs))]); Z.append(np.linalg.lstsq(X[ix], y[ix], rcond=None)[0][1])
    lo = [np.linalg.lstsq(X[city != c], y[city != c], rcond=None)[0][1] for c in cs]
    print(f'  {nm} 3,000㎡ 미만 {len(R)}관, 연면적을 직선으로 맞춘 밤 차이 {b[1]:+.2f} 시군 재표집 {np.percentile(Z,2.5):+.2f}~{np.percentile(Z,97.5):+.2f} · 시군 하나 뺀 범위 {min(lo):+.2f}~{max(lo):+.2f}')
big = [r for r in D if float(r['fcar']) >= 3000]; print('3,000㎡ 이상', len(big), '밤', sum(bool(r['g']['가']) for r in big))
num = lambda s: int(s) if re.fullmatch(r'\d+', s or '') else None
q = [(num(r['g']['DMSTC_BOOK_DATA_CNT']), num(r['g']['FRN_BOOK_DATA_CNT']), num(r['clctnBkDataCnt'])) for r in J]; q = [x for x in q if None not in x]
print('기준 시점 짐작: 경기 자료 국내서+국외서 = 총람(2024년 실적) 장서', sum(a + b == c for a, b, c in q), '국내서만 =', sum(a == c for a, b, c in q), '1% 안', sum(abs(a + b - c) <= .01 * c for a, b, c in q), '/', len(q), '· 경기 자료 가장 늦은 개관일', max(g['OPENHL_DE'] for g in G))
no = [r for r in D if not r['g']['가']]; e = [read(r['g']['RECSROOM_OPEN_TM_INFO'])[1] for r in no]
print('밤이 아닌 관의 본 자료실 끝: 20:00 정각', e.count(1200), '· 18:00 이하', sum(x is not None and x <= 1080 for x in e), '· 18~20시 사이', sum(x is not None and 1080 < x < 1200 for x in e), '· 본 자료실 없음', e.count(None), '/', len(e), '· 정각 20시 관의 사서 가운데', med([float(r['lbrjCnnmCnt']) for r, x in zip(no, e) if x == 1200]))
print('밤 관 가운데 사서 3명 이하이고 3,000㎡ 이상', sum(bool(r['g']['가']) and float(r['lbrjCnnmCnt']) <= 3 and float(r['fcar']) >= 3000 for r in D))
