#!/usr/bin/env python3
"""P074 책은 한 해 중 언제 들어오나. 정의: lab/board/P074/정의_1721_연구원_P074.md
원천 모두 공개(culture-files 15039110·15032550·15114522, 제한 없음). 관 이름 × 값은 찍지 않는다.
쓰기: python3 code/P074_등록달_1721_연구원_P074.py [culture-files 경로]"""
import sys, json
from itertools import combinations
import numpy as np, pandas as pd
R = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/culture-files'
F = {'울산': ('15039110', '등록일', '도서관구분'), '정읍': ('15032550', '입수일자', '배가 도서관'), '거제': ('15114522', '입수일자', '관리구분')}
D = {}
for c, (i, dc, lc) in F.items():
    d = pd.read_csv(f'{R}/data/{i}/latest.csv.gz', dtype=str, keep_default_na=False, encoding='utf-8-sig')
    m = json.load(open(f'{R}/data/{i}/meta.json', encoding='utf-8'))
    s = d[dc].str.strip(); ok = s != ''
    print(f"[재현] {c} 줄 {len(d)} / meta {m['건수']} 같음={len(d)==m['건수']} 관 {d[lc].nunique()} 빈 날짜 {(~ok).sum()} ({(~ok).mean()*100:.2f}%) 범위 {s[ok].str[:10].min()}~{s[ok].str[:10].max()} meta기준일 {m['기준일']}")
    x = pd.DataFrame({'lib': d[lc], 'd': pd.to_datetime(s.str[:10].where(ok)), 't': s.str[11:],
                      '책': d['매체구분'].eq('인쇄자료(책자형)') if c == '울산' else True})
    D[c] = x[ok]
u = D['울산']; nz = (u.t != '00:00:00').groupby(u.d.dt.year).mean()
print('[첫 해 규칙] 자정 아닌 시각이 절반 넘는 첫 해:', nz[nz > .5].index.min(), '| 책자형·날짜 있는 줄', int(u['책'].sum()))
q = lambda a, k=1: ' · '.join(f'{v:.{k}f}' for v in np.percentile(a, [25, 50, 75])) + f'  (최소 {min(a):.{k}f} 최대 {max(a):.{k}f})'

def gap(day, a, b):
    """day: 날마다 줄 수(a~b 모두). 가장 긴 0 구간 (길이, 시작, 끝)"""
    best = (0, None, None); run = 0
    for k, v in enumerate(day):
        run = run + 1 if v == 0 else 0
        if run > best[0]: best = (run, k - run + 1, k)
    return best

def table(x, years, thr, start=(1, 1), first=True):
    out = []
    f0 = x.groupby('lib').d.min()
    for lib, g in x.groupby('lib'):
        for y in years:
            a = pd.Timestamp(y, *start); b = a + pd.DateOffset(years=1) - pd.Timedelta(days=1)
            h = g[(g.d >= a) & (g.d <= b)]
            if len(h) < thr or (first and f0[lib] >= a): continue
            day = h.d.value_counts().reindex(pd.date_range(a, b), fill_value=0)
            n = day.groupby(day.index.month).sum().reindex(range(1, 13)).values
            nd = day.groupby(day.index.month).size().reindex(range(1, 13)).values
            r = n / nd; med = np.median(r[1:11]); L, i, j = gap(day.values, a, b)
            w = [day.index[k].month in (12, 1) for k in range(i, j + 1)] if L else []
            out.append(dict(lib=lib, y=y, n=len(h), p=n / n.sum(), q1=n[:3].sum() / n.sum() * 100, top=np.sort(n)[-2:].sum() / n.sum() * 100,
                            gap=L, win=any(w), exp=min(1, (62 + L - 1) / (366 - L)), dec=r[11] / med if med else np.nan, jan=r[0] / med if med else np.nan,
                            days=int((day > 0).sum()), maxday=day.max() / len(h)))
    return pd.DataFrame(out)

def show(t, name):
    print(f'\n== {name}: 관×해 {len(t)} ({t.lib.nunique()}관), 권수 합 {t.n.sum()}')
    P = np.vstack(t.p)
    print(' 달별 몫 가운데 값', np.round(np.median(P, 0) * 100, 1)); print(' 달별 몫 권수 합쳐서  ', np.round((P * t.n.values[:, None]).sum(0) / t.n.sum() * 100, 1))
    print(' 1~3월 몫', q(t.q1), '| 24.7% 아래', int((t.q1 < 90/365*100).sum()), '| 합쳐서', round((t.q1 * t.n).sum() / t.n.sum(), 1))
    print(' 큰 두 달', q(t.top), '| 절반 이상인 관×해', int((t.top >= 50).sum()))
    print(' 빈 기간', q(t.gap, 0), '| 30일+', int((t.gap >= 30).sum()), '60일+', int((t.gap >= 60).sum()), '| 등록 있는 날 수', q(t.days, 0))
    for k, nm in (('dec', '12월 비'), ('jan', '1월 비')):
        v = t[k].dropna(); print(f' {nm}', q(v, 2), f'| n {len(v)}, 0건 {int((v==0).sum())}, 0.5 미만 {int((v<.5).sum())}')

def repeat(t, sims=9999):
    M = {(a, b): p for a, b, p in zip(t.lib, t.y, t.p)}; ys = sorted(t.y.unique())
    pr = [(M[l, y], M[l, y + 1], y) for (l, y) in M if (l, y + 1) in M]
    A = np.array([a for a, _, _ in pr]); B = np.array([b for _, b, _ in pr]); Y = np.array([y for *_, y in pr])
    z = lambda X: (X - X.mean(1, keepdims=True)) / X.std(1, keepdims=True)
    top = lambda X: np.array([[k in np.argsort(-r, kind='stable')[:2] for k in range(12)] for r in X])
    ZA, ZB, TA, TB = z(A), z(B), top(A), top(B)
    c = (ZA * ZB).mean(1); o = (TA & TB).any(1).mean() * 100; mc = np.median(c)
    sp = np.median([pd.Series(a).corr(pd.Series(b), method='spearman') for a, b in zip(A, B)])
    rng = np.random.default_rng(74); sc = []; so = []
    for _ in range(sims):
        pm = {y: rng.permutation(12) for y in ys}
        ia = np.array([pm[y] for y in Y]); ib = np.array([pm[y + 1] for y in Y])
        sc.append(np.median((np.take_along_axis(ZA, ia, 1) * np.take_along_axis(ZB, ib, 1)).mean(1)))
        so.append((np.take_along_axis(TA, ia, 1) & np.take_along_axis(TB, ib, 1)).any(1).mean() * 100)
    sc, so = np.array(sc), np.array(so); e = 1e-12
    print(f' [되풀이] 짝 {len(c)} 상관', q(c, 2), f'| 0 넘는 짝 {int((c>0).sum())} | 스피어만 {sp:.2f} | 섞은 값 가운데 {np.median(sc):.2f}, 95% {np.percentile(sc,95):.2f}, p {(1+(sc>=mc-e).sum())/(sims+1):.4f}')
    print(f'          큰 두 달 겹침 {int((TA&TB).any(1).sum())}/{len(c)} = {o:.1f}% | 섞은 값 평균 {so.mean():.1f}, 95% {np.percentile(so,95):.1f}, p {(1+(so>=o-e).sum())/(sims+1):.4f}')
    print('          이웃한 해마다 상관 가운데 값', {int(y): round(float(np.median(c[Y == y])), 2) for y in sorted(set(Y))})
    s = [np.corrcoef(g.p.iloc[i], g.p.iloc[j])[0, 1] for _, g in t.groupby('y') for i, j in combinations(range(len(g)), 2)]
    print(f'          같은 해·다른 관 짝 {len(s)} 상관 가운데 값 {np.median(s):.2f}')

book = u[u['책']]; Y = range(2019, 2026)
T = table(book, Y, 200); show(T, '울산 본 판 2019~2025'); repeat(T)
print(' 해마다: 1~3월 몫·큰 두 달·12월 비·1월 비 가운데 값'); print(T.groupby('y').agg(관=('lib', 'size'), q1=('q1', 'median'), top=('top', 'median'), dec=('dec', 'median'), jan=('jan', 'median'), gap=('gap', 'median')).round(2).to_string())
for k, nm in (('M', '울산 공공'), ('S', '울산 작은')):
    t = T[T.lib.str[0] == k]; show(t, nm); repeat(t)
S = table(book, range(2019, 2025), 200, (7, 1))
for nm, s in (('모두', S), ('공공', S[S.lib.str[0] == 'M']), ('작은', S[S.lib.str[0] == 'S'])):
    print(f'\n== 울산 철 2019~2024 {nm}: 관×철 {len(s)}, 가장 긴 빈 기간', q(s.gap, 0), f'| 12·1월 걸침 {int(s.win.sum())} ({s.win.mean()*100:.1f}%) 기대 {s.exp.sum():.1f}')
show(table(D['정읍'], [2024], 200, first=False), '정읍 2024')
show(table(D['거제'], [2025], 200, (4, 1), first=False), '거제 2025-04~2026-03')
print('\n######## 문턱 바꾼 판')
for nm, t in (('100권', table(book, Y, 100)), ('400권', table(book, Y, 400)), ('2017~2025', table(book, range(2017, 2026), 200)), ('모든 매체', table(u, Y, 200)), ('하루 30%+ 뺌', T[T.maxday < .3])):
    show(t, nm); repeat(t)

print('\n######## 9절: 값을 본 뒤 더한 것')
def ratios(P_n, y):
    nd = np.array([pd.Period(f'{y}-{m}').days_in_month for m in range(1, 13)]); r = P_n / nd; o = []
    for m in range(12):
        k = [i for i in range(1, 11) if i != m]; b = np.median(r[k]); o.append(r[m] / b if b else np.nan)
    return o
t = T[T.lib.str[0] == 'M']; X = np.array([ratios(p * n, y) for p, n, y in zip(t.p, t.n, t.y)])
print(' 울산 공공 달마다 비: 0.5 미만', (X < .5).sum(0), '0건', (X == 0).sum(0), 'n', (~np.isnan(X)).sum(0), '가운데', np.round(np.nanmedian(X, 0), 2))
print(' 1월 0.5 미만: 해마다', {int(y): f'{int((g[:,0]<.5).sum())}/{len(g)}' for y in Y for g in [X[(t.y == y).values]]}, '관마다(이름 없이)', sorted(f'{int((X[(t.lib==l).values][:,0]<.5).sum())}/{int((t.lib==l).sum())}' for l in t.lib.unique()))
w = pd.read_csv(f'{R}/data/15089207/latest.csv.gz', dtype=str, keep_default_na=False, encoding='utf-8-sig')
import os
L41 = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../lab/board/P066/공공41.csv'), dtype=str, encoding='utf-8-sig')
names = set(L41.iloc[:, 0]) if set(L41.iloc[:, 0]) & set(w['도서관명']) else set(L41.iloc[:, 1])
w['d'] = pd.to_datetime(w['신청일자'].str[:10]); w = w[w['도서관명'].isin(names)]; o = []
for l, g in w.groupby('도서관명'):
    for y in range(2021, 2026):
        h = g[g.d.dt.year == y]
        if len(h) < 300 or g.d.min() > pd.Timestamp(y, 1, 1) or g.d.max() < pd.Timestamp(y, 12, 31): continue
        o.append(ratios(h.d.dt.month.value_counts().reindex(range(1, 13), fill_value=0).values, y))
o = np.array(o); print(f' [재현] 대구 신청 관 {len(names)} 대상 {len(o)} (C066-02: 163) 12월 비', q(o[:, 11], 2), '0건', int((o[:, 11] == 0).sum()))
print(' 대구 신청 1월 비', q(o[:, 0], 2), '0건', int((o[:, 0] == 0).sum()), '0.5 미만', int((o[:, 0] < .5).sum()))
z = u[u.d.dt.year.between(2019, 2023)]; print(' 발굴가 맛보기 재현(모든 매체 2019~2023 달별 %)', (z.d.dt.month.value_counts(normalize=True).sort_index() * 100).round(1).tolist())
g = book[book.d.dt.year.between(2019, 2025)]; k = g.groupby(['d']).lib.nunique()
print(' 등록 있는 날', len(k), '두 관 이상이 함께 등록한 날', int((k > 1).sum()))
