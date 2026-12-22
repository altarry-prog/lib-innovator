"""검증원 4 (2026-12-22 10:21 바퀴): C053-06~08, C051-01~03 독립 재계산. 합계만 찍는다."""
import csv, sys
import numpy as np, pandas as pd
P = '/home/claude/pub/'

# --- C053 (열린재정 금액 자체는 찍지 않고 나눈 값만)
def total(y):
    n = s = 0
    with open(f'{P}gov-lib-data/data/openfiscal/ExpenditureBudgetInit5/{y}_문화체육관광부.csv', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['SACTV_NM'].startswith('공공도서관 개관시간 연장'):
                n += 1; s += int(r['Y_YY_DFN_MEDI_KCUR_AMT'])
    return n, s
b = {y: total(y) for y in (2023, 2024, 2027)}
print('C053 줄 수', {y: v[0] for y, v in b.items()})
one = b[2023][1] * 1000 / 585
print('C053-07 한 관 국비(만 원)', one / 1e4, '어림', one / .5 / 1e4)
print('C053-06 증가율 %', (b[2027][1] / b[2023][1] - 1) * 100)
print('C053-08 494/208', 494 / 208)
if len(sys.argv) > 1:  # 계획에 적힌 전국 국비(백만 원)를 인자로 받아 비교만
    print('C053-08 국비 같음?', b[2024][1] == int(sys.argv[1]) * 1000)

# --- C051
d = pd.read_csv(P + 'culture-files/data/15111938/latest.csv.gz', dtype=str, keep_default_na=False)
print('C051 총 줄', len(d), '같은 줄', int(d.duplicated().sum()))
t = pd.to_datetime(d['대출일시'], format='%Y-%m-%d %H:%M:%S')
r = pd.to_datetime(d['반납일시'].where(d['반납일시'] != ''), format='%Y-%m-%d %H:%M:%S')
print('기간', t.min().date(), t.max().date(), '반납 빈칸', int(r.isna().sum()))
sec = t.dt.hour * 3600 + t.dt.minute * 60 + t.dt.second
mid = sec < 600
hol = {'2019-' + x for x in '01-01 02-04 02-05 02-06 03-01 05-06 06-06 08-15 09-12 09-13 10-03 10-09 12-25'.split()}
day = t.dt.strftime('%Y-%m-%d')
wk = (t.dt.year == 2019) & (t.dt.dayofweek < 5)
base = wk & ~day.isin(hol) & ~mid
h = t.dt.hour
B = d[base]; hb = h[base]
print('C051-01', len(B), '아이디', B['아이디'].nunique(), '일', day[base].nunique(),
      '18~22', (hb.between(18, 21)).mean() * 100, '20~22', hb.isin([20, 21]).mean() * 100,
      '기준선(23h50m)', 4 / (24 - 1 / 6) * 100, 2 / (24 - 1 / 6) * 100)
x = wk & ~day.isin(hol)
print('  참고: 자정 줄을 넣으면', int(x.sum()), h[x].between(18, 21).mean() * 100, h[x].isin([20, 21]).mean() * 100)

# C051-02: 같은 책 다른 아이디 반납이 [t-300,t] / (t,t+300]
T = (t - pd.Timestamp('2018-01-01')).dt.total_seconds().to_numpy().astype(np.int64)
R = (r - pd.Timestamp('2018-01-01')).dt.total_seconds().to_numpy()
book = (d['도서명'] + '\x1f' + d['출판사명']).to_numpy(); ids = d['아이디'].to_numpy()
ret = {}
for i in np.flatnonzero(~np.isnan(R)):
    ret.setdefault(book[i], []).append((int(R[i]), ids[i]))
import bisect
for v in ret.values(): v.sort()
keys = {k: [a for a, _ in v] for k, v in ret.items()}
bef = np.zeros(len(d), bool); aft = bef.copy(); aft0 = bef.copy()
for i in range(len(d)):
    k = keys.get(book[i])
    if not k: continue
    v = ret[book[i]]; q = int(T[i])
    for j in range(bisect.bisect_left(k, q - 300), bisect.bisect_right(k, q + 300)):
        if v[j][1] == ids[i]: continue
        if k[j] <= q: bef[i] = True
        if k[j] > q: aft[i] = True
        if k[j] >= q: aft0[i] = True
m = mid.to_numpy()
for n, g in (('자정', m), ('나머지', ~m)):
    print('C051-02', n, int(g.sum()), '앞', bef[g].mean() * 100, '뒤(같은 초 뺌)', aft[g].mean() * 100, '뒤(같은 초 넣음)', aft0[g].mean() * 100)

# C051-03
B = B.assign(late=hb.isin([20, 21]), age=B['대출연령'].astype(int) // 10 * 10)
rng = np.random.default_rng(4)
a = {}
for g in (20, 30, 40, 50, 60):
    s = B[B.age == g]; a[g] = round(s.late.mean() * 100, 1)
    print('C051-03', g, len(s), s.late.mean() * 100, '아이디', s['아이디'].nunique())
print('  차이', max(a.values()) - min(a.values()), '그 밖 나이 줄', int((~B.age.isin(a)).sum()))
# 아이디를 전체 아이디에서 통째로 뽑음
u, inv = np.unique(B['아이디'], return_inverse=True)
N = {g: np.bincount(inv, (B.age == g).to_numpy().astype(float), len(u)) for g in a}
L = {g: np.bincount(inv, ((B.age == g) & B.late).to_numpy().astype(float), len(u)) for g in a}
res = {g: [] for g in a}; dif = []
for _ in range(1000):
    w = np.bincount(rng.integers(0, len(u), len(u)), minlength=len(u))
    p = {g: (L[g] @ w) / (N[g] @ w) * 100 for g in a}
    for g in a: res[g].append(p[g])
    dif.append(p[60] - p[30])
for g in a: print('  95%', g, np.percentile(res[g], [2.5, 97.5]).round(2))
print('  60대-30대 차이 95%', np.percentile(dif, [2.5, 97.5]).round(2))
# 60대 아이디만 뽑는 방식
q = N[60] > 0; n6, l6 = N[60][q], L[60][q]
z = [(lambda k: l6[k].sum() / n6[k].sum() * 100)(rng.integers(0, len(n6), len(n6))) for _ in range(1000)]
print('  60대 안에서만 뽑음', np.percentile(z, [2.5, 97.5]).round(2), '가장 많이 빌린 아이디 몫 %', n6.max() / n6.sum() * 100)
# 난수 폭: 씨앗 200개로 1,000번 구간을 되풀이해 끝값이 얼마나 흔들리나
def ends(seed, all_ids):
    g = np.random.default_rng(seed)
    n, l = (N[60], L[60]) if all_ids else (n6, l6)
    k = g.integers(0, len(n), (1000, len(n)))
    return np.percentile(l[k].sum(1) / n[k].sum(1) * 100, [2.5, 97.5])
for nm, f, S in (('전체에서', True, 40), ('60대에서', False, 200)):
    e = np.array([ends(s, f) for s in range(S)])
    print('  끝값 폭', nm, '아래', e[:, 0].min().round(2), e[:, 0].max().round(2), '위', e[:, 1].min().round(2), e[:, 1].max().round(2))
for nm, q in (('20살 미만', B.age < 20), ('70살 이상', B.age >= 70)):
    print('  다섯 띠 밖', nm, int(q.sum()), B[q].late.mean() * 100)
