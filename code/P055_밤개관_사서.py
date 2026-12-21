#!/usr/bin/env python3
"""P055 — 밤에 여는 지자체 도서관은 정규직 사서가 더 많은가 (연면적 열 묶음 안에서 견줌).
정의: lab/board/P055/본추정_정의.md (계산 전에 고정)
쓰는 법: python3 code/P055_밤개관_사서.py [자료 저장소들이 있는 폴더] [--표본 50쌍을 쓸 임시 파일] [--못이은 임시 파일]
원천(공개): culture-standard/data/lbrry/latest.csv.gz, gov-lib-data/data/chongram-lib/list.csv(공공누리 1유형),
           gov-lib-data/data/population/by_sigungu_202312.csv
"""
import argparse, csv, gzip, os, re, sys
from collections import Counter, defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from P041_중복정리_D import dedup_D  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('lab', nargs='?', default=os.path.join(HERE, '..', '..'))
ap.add_argument('--표본'); ap.add_argument('--못이은')
ap.add_argument('--잇기만', action='store_true')
A = ap.parse_args()
시도표 = {'강원도': '강원', '강원특별자치도': '강원', '전라북도': '전북', '전북특별자치도': '전북', '광주광역시': '전남광주', '전라남도': '전남광주',
       '전남광주통합특별시': '전남광주', '경기': '경기도', '서울': '서울특별시'}
인천 = {'중구': '중동', '동구': '중동', '제물포구': '중동', '영종구': '중동', '서구': '서검', '서해구': '서검', '검단구': '서검'}


def region(addr):
    t = addr.split()
    s = 시도표.get(t[0], t[0])
    if s.startswith('세종'): return ('세종', '')
    g = t[1] if len(t) > 1 else ''
    return (s, 인천.get(g, g) if s == '인천광역시' else g)


def road(addr):
    t = re.sub(r'\([^)]*\)?', ' ', addr).split()[1:]
    if not region(addr)[0] == '세종': t = t[1:]
    while t and re.fullmatch(r'[가-힣0-9]+[구읍면]', t[0]): t = t[1:]
    x = re.sub(r'^[가-힣]{2,4}[읍면](?=[가-힣0-9]+(로|길)\d)', '', ''.join(t))
    m = re.search(r'([가-힣][가-힣0-9·.]*?(?:로|길)(?:[0-9가-힣]*?번?[가나다라마바사아자차카타파하]?길)?)(\d+(?:-\d+)?)(?!\d*번?[가-힣]?길)', x)
    return m.group(1) + ' ' + m.group(2) if m else None


SIDO = r'(전남광주통합특별시|서울특별시|[가-힣]{2}광역시|세종특별자치시|[가-힣]{2}특별자치도|경기도|강원도|충청[남북]도|전라[남북]도|경상[남북]도|제주도|서울시?)'


def name(nm, addr):
    x = re.sub(r'\([^)]*\)|\s|[·.\-]', '', nm)
    x = re.sub(SIDO, '', x).replace('교육청', '')
    g = addr.split()[1] if len(addr.split()) > 1 else ''
    if re.fullmatch(r'[가-힣]+[시군구]', g) and len(g) > 2:
        x = re.sub(g + '립?', '', x)
    x = re.sub(r'(시립|군립|구립|도립|공공)', '', x)
    y = re.sub(r'도서관$', '', x)
    return y or x or nm


rows = list(csv.DictReader(gzip.open(f'{A.lab}/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
S = [r for r in dedup_D(rows) if r['LBRRY_SE'] == '공공도서관']
C = list(csv.DictReader(open(f'{A.lab}/gov-lib-data/data/chongram-lib/list.csv', encoding='utf-8-sig')))
for r in S: r['g'], r['road'], r['n'] = region(r['RDNMADR']), road(r['RDNMADR']), name(r['LBRRY_NM'], r['RDNMADR'])
for r in C: r['g'], r['road'], r['n'], r['소속'] = region(r['instAddr']), road(r['instAddr']), name(r['lbrryNm'], r['instAddr']), r['lbrryFndnMnbdNm']


def close(r):
    try: h, m = map(int, r['WEEKDAY_OPER_COLSE_HHMM'].strip().split(':')[:2]); v = h * 60 + m
    except Exception: return None
    return None if v == 0 or v > 1440 else v


link, used = {}, set()
def step(tag, key):
    a, b = defaultdict(list), defaultdict(list)
    for i, r in enumerate(C):
        if i not in link and key(r): a[key(r)].append(i)
    for j, r in enumerate(S):
        if j not in used and key(r): b[key(r)].append(j)
    for k in a:
        if len(a[k]) == 1 == len(b.get(k, [])): link[a[k][0]] = (b[k][0], tag); used.add(b[k][0])


step('①주소+이름', lambda r: r['road'] and (r['g'], r['road'], r['n']))
step('②이름', lambda r: (r['g'], r['n']))
step('③주소', lambda r: r['road'] and (r['g'], r['road']))
P = [(i, j) for i, r in enumerate(C) if i not in link for j, s in enumerate(S) if j not in used and r['g'] == s['g']
     and min(len(r['n']), len(s['n'])) >= 2 and (r['n'] in s['n'] or s['n'] in r['n'])]
ci, cj = Counter(i for i, _ in P), Counter(j for _, j in P)
for i, j in P:
    if ci[i] == 1 == cj[j]: link[i] = (j, '④이름포함'); used.add(j)

지 = [i for i, r in enumerate(C) if r['소속'] == '지자체']
print('총람', len(C), '표준(규칙 D)', len(S), '| 주소 열쇠 없음', sum(not r['road'] for r in C), sum(not r['road'] for r in S))
for s in ('지자체', '교육청', '사립'):
    I = [i for i, r in enumerate(C) if r['소속'] == s]
    k = [i for i in I if i in link]; print(' ', s, len(k), '/', len(I), f'{100*len(k)/len(I):.1f}%', Counter(link[i][1] for i in k))
print('  표준 쪽에서 이어진 관', len(used), '/', len(S))
못 = [i for i in 지 if i not in link]
md = lambda I: np.median([float(C[i]['fcar']) for i in I])
ms = lambda I: np.median([float(C[i]['lbrjCnnmCnt']) for i in I])
print('  지자체 연면적·사서 가운데: 이음', md([i for i in 지 if i in link]), ms([i for i in 지 if i in link]), '못 이음', md(못), ms(못), '시도', Counter(C[i]['g'][0] for i in 못).most_common(8))
ar = [(float(C[i]['fcar']), float(S[link[i][0]]['BULD_AR'] or 0), link[i][1]) for i in 지 if i in link]
for t in sorted({x[2] for x in ar}):
    z = [abs(np.log(a / b)) for a, b, q in ar if q == t and a > 0 and b > 0]
    print('  면적 두 배 넘게 다른 쌍', t, sum(x > np.log(2) for x in z), '/', len(z), '10% 안', sum(x < np.log(1.1) for x in z))
rng = np.random.default_rng(55)
if A.표본:
    with open(A.표본, 'w') as f:
        for i in sorted(rng.choice([i for i in 지 if i in link], 50, replace=False)):
            j, t = link[i]; f.write(f"{t} | {C[i]['lbrryNm']} | {C[i]['instAddr']} | {C[i]['fcar']}\n      {S[j]['LBRRY_NM']} | {S[j]['RDNMADR']} | {S[j]['BULD_AR']}\n")
if A.못이은:
    with open(A.못이은, 'w') as f:
        for i in 못: f.write(f"C {C[i]['g']} {C[i]['lbrryNm']} | {C[i]['road']} | {C[i]['n']} | {C[i]['instAddr']}\n")
        for j, s in enumerate(S):
            if j not in used: f.write(f"S {s['g']} {s['LBRRY_NM']} | {s['road']} | {s['n']}\n")
if A.잇기만: sys.exit()

# ---------- 알려진 값
v = [close(s) for s in S]
print('\n[알려진 값] C032-07 850/1,316:', sum(x is not None and x > 1200 for x in v), '/', sum(x is not None for x in v),
      '| 지자체 관 1,008:', len(지), '| 사서 0 인 관 43:', sum(float(C[i]['lbrjCnnmCnt']) == 0 for i in 지),
      '| 이은 표에서 지자체 사서 0:', sum(float(C[i]['lbrjCnnmCnt']) == 0 for i in 지 if i in link), '| 부천', sum(s['g'] == ('경기도', '부천시') for s in S),
      '이은 부천', sum(C[i]['g'] == ('경기도', '부천시') for i in 지 if i in link))

# ---------- 인구(일반구는 시로 합침 = 이름에 빈칸 없는 줄)
pop = defaultdict(int)
for p in csv.DictReader(open(f'{A.lab}/gov-lib-data/data/population/by_sigungu_202312.csv', encoding='utf-8-sig')):
    n = p['시군구'].strip()
    if ' ' not in n: pop[region(p['시도'] + ' ' + n) if n else (시도표.get(p['시도'], p['시도']), '')] += int(p['총인구'])
if ('세종', '') not in pop:
    pop[('세종', '')] = max([q for k, q in pop.items() if k[0].startswith('세종')] or [0])


def table(소속):
    T = []
    for i in sorted(link):
        r, s = C[i], S[link[i][0]]
        if r['소속'] in 소속 and float(r['fcar']) > 0 and close(s) is not None:
            T.append((float(r['fcar']), close(s) > 1200, float(r['lbrjCnnmCnt']), float(r['empCnnmCnt']), r['g'], i))
    f = lambda k: np.array([t[k] for t in T], float)
    return dict(ar=f(0), n=f(1), y=f(2), e=f(3), g=[t[4] for t in T], i=[t[5] for t in T], p=np.array([pop.get(t[4], 0) for t in T], float))


def bins(ar):
    o = np.argsort(ar, kind='stable'); b = np.empty(len(ar), int); b[o] = 10 * np.arange(len(ar)) // len(ar); return b


def est(n, y, b, x=None):
    """묶음 고정효과 회귀의 '밤' 계수 = 무게 n1*n0/(n1+n0) 평균. x 가 있으면 묶음 안에서 함께 뺀다."""
    dm = lambda z: z - (np.bincount(b, z, 10) / np.maximum(np.bincount(b, minlength=10), 1))[b]
    d, w = dm(n), dm(y)
    if x is not None:
        q = dm(x); d = d - q * (q @ d) / (q @ q)
    return d @ w / (d @ d)


def boot(D, ycol, x=False, sel=None, seed=55, B=2000):
    idx = np.arange(len(D['ar'])) if sel is None else np.flatnonzero(sel)
    gs = defaultdict(list)
    for k in idx: gs[D['g'][k]].append(k)
    G = [np.array(z) for z in gs.values()]; rng = np.random.default_rng(seed); out = []
    for _ in range(B):
        k = np.concatenate([G[j] for j in rng.integers(0, len(G), len(G))])
        out.append(est(D['n'][k], ycol[k], bins(D['ar'][k]), np.log(D['ar'][k]) if x else None))
    return np.percentile(out, [2.5, 97.5]), len(G)


def show(tag, D, ycol, x=False, sel=None):
    k = slice(None) if sel is None else sel
    e = est(D['n'][k], ycol[k], bins(D['ar'][k]), np.log(D['ar'][k]) if x else None); c, G = boot(D, ycol, x, sel)
    print(f'{tag}: {e:+.2f}  95% {c[0]:+.2f} ~ {c[1]:+.2f}  (관 {len(ycol[k])}, 시군구 {G})')
    return e


D = table({'지자체'}); b = bins(D['ar']); N = D['n'] == 1
print('\n[대상] 이어진 지자체 관 중 쓴 것', len(N), '밤', N.sum(), f'{100*N.mean():.1f}%', '아님', (~N).sum())
print('크기 안 맞춤: 사서 평균', round(D['y'][N].mean(), 2), round(D['y'][~N].mean(), 2), '가운데', np.median(D['y'][N]), np.median(D['y'][~N]), '차', round(D['y'][N].mean() - D['y'][~N].mean(), 2))
show('[본 추정] 사서, 연면적 열 묶음', D, D['y'])
print('묶음 | 연면적 범위 | 밤 관·아닌 관 | 사서 평균 밤·아님 | 차 | 무게 몫%')
W = [N[b == k].sum() * (~N)[b == k].sum() / (b == k).sum() for k in range(10)]
for k in range(10):
    z = b == k; print(k + 1, f"{D['ar'][z].min():.0f}~{D['ar'][z].max():.0f}", (z & N).sum(), (z & ~N).sum(), round(D['y'][z & N].mean(), 2), round(D['y'][z & ~N].mean(), 2),
                      round(D['y'][z & N].mean() - D['y'][z & ~N].mean(), 2), round(100 * W[k] / sum(W), 1))
rng = np.random.default_rng(55); sh = []
for _ in range(1000):
    m = D['n'].copy()
    for k in range(10): z = np.flatnonzero(b == k); m[z] = rng.permutation(m[z])
    sh.append(est(m, D['y'], b))
print('[0 이어야] 섞은 평균', round(np.mean(sh), 3), '가운데 95%', np.percentile(sh, [2.5, 97.5]).round(2))
show('[0 이어야] log 연면적', D, np.log(D['ar']))
print('곁들임')
show(' 묶음+log 연면적', D, D['y'], x=True)
show(' 직원 전체', D, D['e'])
E2 = table({'지자체', '교육청'}); show(' 교육청 포함', E2, E2['y'])
print(' 인구 못 붙은 관', (D['p'] == 0).sum(), sorted({g for g, p in zip(D['g'], D['p']) if p == 0}))
mid = np.median(D['p']); big = D['p'] > mid
print(' 인구 가운데 값', mid)
show(' 인구 큰 시군구', D, D['y'], sel=big); show(' 인구 작은 시군구', D, D['y'], sel=~big)
print(' 밤 비율: 큰', round(100 * N[big].mean(), 1), '작은', round(100 * N[~big].mean(), 1))
B = np.array([g == ('경기도', '부천시') for g in D['g']])
print(' 부천', B.sum(), '밤', (B & N).sum(), '| 연면적 가운데 밤·아님', np.median(D['ar'][B & N]), np.median(D['ar'][B & ~N]), '사서 가운데', np.median(D['y'][B & N]), np.median(D['y'][B & ~N]))
res = D['y'] - np.array([D['y'][(b == k) & (D['n'] == m)].mean() for k, m in zip(b, D['n'])])
print(' 부천: 같은 크기 묶음·같은 쪽 평균보다 (평균 차)', '밤', round(res[B & N].mean(), 2), '아님', round(res[B & ~N].mean(), 2))
# 계산 뒤에 더한 확인: 잇기를 의심할 때 값이 버티나 (①로 이어졌고 두 자료 연면적이 10% 안에서 같은 쌍만)
q = np.array([link[i][1][0] == '①' and float(S[link[i][0]]['BULD_AR'] or 0) > 0 and abs(np.log(float(C[i]['fcar']) / float(S[link[i][0]]['BULD_AR']))) < np.log(1.1) for i in D['i']])
show(' (계산 뒤) 확실한 쌍만', D, D['y'], sel=q)
