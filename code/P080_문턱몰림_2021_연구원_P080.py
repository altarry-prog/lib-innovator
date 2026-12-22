#!/usr/bin/env python3
"""P080 첫 바퀴: 작은도서관 면적·장서가 등록 문턱(33㎡·1천 점) 바로 위에 몰려 있나.
정의: lab/board/P080/정의_2021_연구원_P080.md
쓰는 법: python3 code/P080_문턱몰림_2021_연구원_P080.py [자료 저장소들이 있는 폴더]
관 이름은 찍지 않는다."""
import os, re, sys
import numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm

뿌리 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
d = pd.read_csv(os.path.join(뿌리, 'culture-standard/data/lbrry/latest.csv.gz'), dtype=str, keep_default_na=False, encoding='utf-8-sig')
원 = d[d.LBRRY_SE == '작은도서관'].copy()
원['곳'] = 원.CTPRVN_NM + '|' + 원.SIGNGU_NM
원['이름'] = 원.LBRRY_NM.str.replace(r'\s', '', regex=True)
원['차례'] = range(len(원))
정 = 원.sort_values(['REFERENCE_DATE', '차례'], ascending=[False, True]).drop_duplicates(['곳', '이름']).sort_values('차례')
print('모든 줄', len(d), '작은도서관', len(원), '겹침 지운 뒤', len(정), '시군구', 정.곳.nunique(), '시도', 정.CTPRVN_NM.nunique())
print('기준일 해', 정.REFERENCE_DATE.str[:4].value_counts().sort_index().to_dict())

판 = {'면적': dict(칸='BULD_AR', T=33, w=(5, 3), 평=[49, 66, 82, 99, 132, 165], 둥근=[50, 60, 70, 80, 90, 100, 120, 150],
                 훑기=range(38, 171), 맞춤=[(43, 500), (53, 500)]),
      '장서': dict(칸='BOOK_CO', T=1000, w=(500, 250), 평=[], 둥근=[1500, 2000, 2500, 3000, 4000, 5000, 6000, 7000, 8000, 10000],
                 훑기=range(1500, 10001, 100), 맞춤=[(1500, 30000), (2500, 30000)])}


def 셈(x, T, w):
    return int(((x >= T - w) & (x < T)).sum()), int(((x >= T) & (x < T + w)).sum())


def 비(x, T, w):
    a, b = 셈(x, T, w)
    return b / a if a else float('inf')


def 선(x, lo, hi, T, w):
    y = np.log(x[(x >= lo) & (x < hi)])
    L, H = np.log(lo), np.log(hi)
    def 음(p):
        m, s = p[0], np.exp(p[1])
        return -(norm.logpdf(y, m, s).sum() - len(y) * np.log(max(norm.cdf(H, m, s) - norm.cdf(L, m, s), 1e-300)))
    r = minimize(음, [y.mean(), np.log(y.std())], method='Nelder-Mead', options=dict(xatol=1e-7, fatol=1e-7, maxiter=5000))
    m, s = r.x[0], np.exp(r.x[1])
    F = lambda v: norm.cdf(np.log(v), m, s)
    k = len(y) / (F(hi) - F(lo))
    return k * (F(T) - F(T - w)), k * (F(T + w) - F(T)), m, s, len(y)


for 이름, q in 판.items():
    print('\n=====', 이름)
    for 표, s in (('겹침 지움', 정), ('원본', 원)):
        v = pd.to_numeric(s[q['칸']].str.strip(), errors='coerce')
        x = v[v > 0]
        T = q['T']
        print(f'[{표}] 빈칸 {int(v.isna().sum())} 0 {int((v == 0).sum())} 값 있음 {len(x)} 문턱 아래 {int((x < T).sum())} 딱 문턱 {int((x == T).sum())} 가운데 {x.median():.1f}',
              '너비별 아래/위', {w: 셈(x, T, w) for w in q['w']}, '비', [round(비(x, T, w), 2) for w in q['w']])
    v = pd.to_numeric(정[q['칸']].str.strip(), errors='coerce')
    x, 곳 = v[v > 0], 정.곳[v > 0]
    for w in q['w']:
        for g in ('평', '둥근'):
            print(' 거짓', g, 'w', w, [(t, *셈(x, t, w), round(비(x, t, w), 2), '딱', int((x == t).sum())) for t in q[g]])
    w = q['w'][0]
    훑 = sorted(((비(x, t, w), t, *셈(x, t, w)) for t in q['훑기']), reverse=True)[:4]
    print(' 훑기 큰 넷', 훑)
    for lo, hi in q['맞춤']:
        for ww in q['w']:
            a, b, m, s, n = 선(x, lo, hi, q['T'], ww)
            print(f' 선 {lo}~{hi} n={n} m={m:.3f} s={s:.3f} w={ww}: 기대 아래 {a:.1f} 위 {b:.1f} 비 {b / a:.2f}')
    # 시군구 하나씩 빼기
    끝 = []
    for g in 곳.unique():
        y = x[곳 != g]
        R = 비(y, q['T'], w)
        끝.append((R, max(비(y, t, w) for t in q['평'] + q['둥근']), max(비(y, t, w) for t in q['훑기'])))
    print(' 하나씩 빼기: 비', min(e[0] for e in 끝), '~', max(e[0] for e in 끝), '거짓보다 큼', all(e[0] > e[1] for e in 끝), '훑기보다 큼', all(e[0] > e[2] for e in 끝), len(끝))
    위 = 곳[(x >= q['T']) & (x < q['T'] + w)]
    print(' 문턱 위 칸의 시군구 수', 위.nunique(), '가장 많은 곳 몫', 위.value_counts().iloc[0])
    칸들 = np.arange(q['T'] - 3 * w, q['T'] + 8 * w + 1, w)
    print(' 칸별', [(int(t), int(((x >= t) & (x < t + w)).sum())) for t in 칸들 if t >= 0])

공 = re.compile('시청|군청|구청|도청|주민센터|행정복지센터|읍사무소|면사무소|시립|구립|군립|교육청|문화재단|공단|[시군구]$')
묶 = 정.OPER_INSTITUTION_NM.str.strip().map(lambda t: '빈칸' if not t else '지자체·공공 이름' if 공.search(t) else '그 밖')
for k, s in 정.groupby(묶):
    a, b = (pd.to_numeric(s[c].str.strip(), errors='coerce') for c in ('BULD_AR', 'BOOK_CO'))
    print(k, len(s), '면적 값', int((a > 0).sum()), '33 아래/위', 셈(a, 33, 5), '가운데', a[a > 0].median(), '| 장서', 셈(b, 1000, 500), '가운데', b[b > 0].median())
print('그 밖 이름 보기(가짓수)', 정[묶 == '그 밖'].OPER_INSTITUTION_NM.nunique())
a, b = (pd.to_numeric(정[c].str.strip(), errors='coerce') for c in ('BULD_AR', 'BOOK_CO'))
print('둘 다 있음', int(((a > 0) & (b > 0)).sum()), '면적 33~38 이면서 장서 1000~1500', int((a.ge(33) & a.lt(38) & b.ge(1000) & b.lt(1500)).sum()),
      '면적 33 아래 또는 장서 1000 아래', int((((a > 0) & (a < 33)) | ((b > 0) & (b < 1000))).sum()), '33~38 의 장서 가운데', b[a.ge(33) & a.lt(38)].median())
u = 정.SIGNGU_NM == '부천시'
print('부천', int(u.sum()), '면적 38 미만', int((a[u] < 38).sum()), '장서 1500 미만', int((b[u] < 1500).sum()), '면적 빈칸', int(a[u].isna().sum()))
