#!/usr/bin/env python3
"""P064 둘째 바퀴 — 99관의 설립 주체, 닫는 시각 세 갈래, 연면적 맞춘 차이. 정의: lab/board/P064/둘째바퀴_정의_1321.md
쓰는 법: python3 code/P064_둘째바퀴_1321.py [자료 폴더=/home/claude]
이음·읽기·T 는 첫 바퀴 코드(P064_밤자료실_사서_1221.py)의 앞부분을 그대로 실행해 쓴다. 관 이름은 찍지 않는다."""
import contextlib, io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv = sys.argv[:2]
__file__ = os.path.join(HERE, 'P064_밤자료실_사서_1221.py')
src = open(__file__, encoding='utf-8').read().split('def run(')[0]   # 이음·대상 D·구간 CUT·함수 T 까지만
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, __file__, 'exec'))

lib = lambda r: float(r['lbrjCnnmCnt'])
for r in D:
    e = read(r['g']['RECSROOM_OPEN_TM_INFO'])[1]
    r['k'] = '없음' if e is None else '전' if e < 1200 else '정각' if e == 1200 else '넘어'
M = [r for r in D if r['lbrryFndnMnbdNm'] == '지자체']

def diff(R, isA):
    """isA(r) 인 관 − 아닌 관. C064-02 방식"""
    y = np.array([lib(r) for r in R]); n = np.array([bool(isA(r)) for r in R]); k = np.digitize([float(r['fcar']) for r in R], CUT)
    Q = [q for q in range(5) if min(((k == q) & n).sum(), ((k == q) & ~n).sum()) >= 5]
    if not Q: return dict(Q=[])
    t, w = T(y, n, k, 5, np.mean, 5); city = np.array([r['c'] for r in R]); ci = {}
    for nm, cs in (('가나다순', sorted(set(city))), ('파일순', list(dict.fromkeys(city)))):
        by = [np.flatnonzero(city == c) for c in cs]; rng = np.random.default_rng(64); Z = []
        for _ in range(2000):
            ix = np.concatenate([by[j] for j in rng.integers(0, len(cs), len(cs))]); Z.append(T(y[ix], n[ix], k[ix], 5, np.mean, 1, Q)[0])
        ci[nm] = tuple(np.nanpercentile(Z, [2.5, 97.5])) + (int(np.isnan(Z).sum()),)
    rng = np.random.default_rng(64); S = []; idx = [np.flatnonzero(k == q) for q in range(5)]
    for _ in range(10000):
        m = n.copy()
        for ix in idx: m[ix] = m[rng.permutation(ix)]
        S.append(T(y, m, k, 5, np.mean, 5)[0])
    p = (np.sum(np.abs(S) >= abs(t) - 1e-12) + 1) / 10001
    return dict(Q=Q, raw=y[n].mean() - y[~n].mean(), t=t, w=w, ci=ci, p=p, city=len(set(city)))
def show(lab, d):
    if not d['Q']: print(f'  {lab}: 두 갈래 모두 5관 이상인 구간이 없음 — 견줄 수 없음'); return
    print(f"  {lab}: 그냥 {d['raw']:+.2f} → 맞춤 {d['t']:+.2f} (구간 {[NAME[q] for q in d['Q']]}, 관 {d['w']}, 시군 {d['city']}) " + ' · '.join(f'{a} {v[0]:+.2f}~{v[1]:+.2f}(빈 번 {v[2]})' for a, v in d['ci'].items()) + (f" · p {d['p']:.4f}" if d['p'] >= .001 else ' · p 0.001 미만'))

print('[맞춰 보기]', len(J), way, len(D), C(r['lbrryFndnMnbdNm'] for r in D), '전국 사서', sum(map(lib, ALL)))
N = [r for r in D if r['g']['가']]; print('  밤', len(N), '3명 이하', sum(lib(r) <= 3 for r in N), "· '넘어'와 밤이 다른 관", sum((r['k'] == '넘어') != bool(r['g']['가']) for r in D))
assert (len(J), len(D), len(M), len(N), sum(lib(r) <= 3 for r in N)) == (323, 316, 305, 221, 99)
for lab, R in (('교육청 포함', D), ('지자체만', M)): show('C064-02 ' + lab, diff(R, lambda r: r['g']['가']))
print('[a] 설립 주체'); 
for s in ('지자체', '교육청'):
    v = [lib(r) for r in N if r['lbrryFndnMnbdNm'] == s]; print(f'  {s} 밤 {len(v)} · 3명 이하 {sum(x <= 3 for x in v)}')
print('[b] 세 갈래')
for lab, R in (('교육청 포함', D), ('지자체만', M), ('교육청', [r for r in D if r not in M])):
    print(' ', lab, len(R), dict(C(r['k'] for r in R)))
    if lab == '교육청': continue
    for k in ('전', '정각', '넘어'):
        v = np.array([lib(r) for r in R if r['k'] == k]); a = [float(r['fcar']) for r in R if r['k'] == k]; b = C(int(np.digitize(x, CUT)) for x in a)
        print(f'    {k} {len(v)}관 · 사서 가운데 {np.median(v)} (25~75% {np.percentile(v,25)}~{np.percentile(v,75)}) · 3명 이하 {sum(v<=3)} ({100*np.mean(v<=3):.1f}%) · 0명 {sum(v==0)} · 연면적 가운데 {np.median(a):.0f} · 구간별 관 {[b[q] for q in range(5)]}')
print('[c] 연면적 맞춘 차이')
for a, b in (('넘어', '전'), ('정각', '전'), ('넘어', '정각')):
    for lab, R in (('교육청 포함', D), ('지자체만', M)): show(f'{a} − {b} · {lab}', diff([r for r in R if r['k'] in (a, b)], lambda r: r['k'] == a))

# ---------- 값을 본 뒤에 더한 확인 (정의 글 8절)
print('[뒤에 더함]')
P = [r for r in D if r['k'] in ('넘어', '전')]; band = lambda r: int(np.digitize(float(r['fcar']), CUT))
print('  넘어 − 전 의 두 구간에 든 교육청 관', sum(band(r) in (1, 2) for r in P if r not in M), '· 정각 두 구간의 교육청 관', sum(band(r) in (1, 2) for r in D if r not in M and r['k'] == '정각'))
for q in (1, 2): print('  지자체', NAME[q], '연면적 가운데(전·정각·넘어)', [round(med([float(r['fcar']) for r in M if r['k'] == k and band(r) == q])) for k in ('전', '정각', '넘어')])
R = [r for r in M if r['k'] in ('넘어', '전') and 660 <= float(r['fcar']) < 3000]
X = np.array([[1, r['k'] == '넘어', float(r['fcar']) / 1000] for r in R], float); y = np.array([lib(r) for r in R]); ct = np.array([r['c'] for r in R]); cs = sorted(set(ct)); rng = np.random.default_rng(64)
fit = lambda ix: np.linalg.lstsq(X[ix], y[ix], rcond=None)[0][1]
Z = [fit(np.concatenate([np.flatnonzero(ct == cs[j]) for j in rng.integers(0, len(cs), len(cs))])) for _ in range(2000)]
print(f'  넘어 − 전, 660~3,000㎡ {len(R)}관(시군 {len(cs)}), 연면적을 직선으로 맞춤 {fit(np.arange(len(R))):+.2f} 재표집 {np.percentile(Z,2.5):+.2f}~{np.percentile(Z,97.5):+.2f}')
