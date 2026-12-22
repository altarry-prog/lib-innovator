"""P057 첫 바퀴: 이웃 관이 쉬는 날 / 쉰 다음 날의 이용. 정의는 lab/board/P057/본추정_정의.md.
원천: culture-files data/15031936(광산구)·15044589(광진)·15037600(파주), 이용조건 '제한 없음'. 합계·비율만 낸다."""
import os
import numpy as np, pandas as pd
R = os.environ.get('CULTURE_FILES', '/home/claude/culture-files') + '/data/'
rng = np.random.default_rng(57); B = 10000
def rd(i, cols): return pd.read_csv(f'{R}{i}/latest.csv.gz', encoding='utf-8-sig', dtype=str, usecols=cols)
nth = lambda t: (t.day - 1) // 7 + 1
def ratio(groups, B=B):
    """groups: [(견줄 날 값, 바탕 날 값)] 관마다. (합/합-1, 구간, 날 수)"""
    v = sum(a.mean() for a, b in groups) / sum(b.mean() for a, b in groups) - 1
    n = sum(rng.choice(a, (B, len(a))).mean(1) for a, b in groups)
    d = sum(rng.choice(b, (B, len(b))).mean(1) for a, b in groups)
    q = np.percentile(n / np.where(d == 0, np.nan, d) - 1, [2.5, 97.5])
    # 섞기: 관마다 날짜 이름표를 섞음
    s = 0
    for a, b in groups:
        z = np.concatenate([a, b]); s = s + np.array([(lambda w: [w[:len(a)].mean(), w[len(a):].mean()])(rng.permutation(z)) for _ in range(2000)])
    pv = np.mean(np.abs(np.log(s[:, 0] / s[:, 1])) >= abs(np.log(1 + v)) - 1e-12)
    return f"{v*100:+.1f}% [{q[0]*100:+.1f}, {q[1]*100:+.1f}] 섞기p={pv:.2f} 날수(견줌/바탕)={[(len(a),len(b)) for a,b in groups]}"

# ---- 광산구 2025
H = pd.to_datetime('2025-01-01 2025-01-27 2025-01-28 2025-01-29 2025-01-30 2025-03-01 2025-03-03 2025-05-05 2025-05-06 2025-06-03 2025-06-06 2025-08-15 2025-10-03 2025-10-05 2025-10-06 2025-10-07 2025-10-08 2025-10-09 2025-12-25'.split())
g = rd('15031936', ['도서관명', '이용일자']); print('광산구 줄', len(g))
A = g.groupby([pd.to_datetime(g['이용일자']), '도서관명']).size().unstack().reindex(pd.date_range('2025-01-02', '2025-12-31')).fillna(0)
OWN = {'장덕도서관': (1, 3), '이야기꽃도서관': (1, 3), '첨단도서관': (2, 4), '운남어린이도서관': (2, 4)}
mon = [t for t in A.index if t.dayofweek == 0 and t not in H]
def pick(lib, kind, lag=0):
    ow = OWN[lib]; ot = tuple({1, 2, 3, 4} - set(ow)); w = {'이웃': ot, '다섯째': (5,), '쉼': ow, '엶': ot + (5,)}[kind]
    d = [t + pd.Timedelta(days=lag) for t in mon if nth(t) in w]
    return A.loc[[t for t in d if t in A.index and t not in H], lib].to_numpy()
near = ['장덕도서관', '운남어린이도서관']; far = ['첨단도서관', '이야기꽃도서관']
f = lambda L, lag=0: ratio([(pick(l, '이웃', lag), pick(l, '다섯째', lag)) for l in L])
print('규칙 점검: 쉰 월요일 평균 ÷ 연 월요일 평균(네 관 합)', round(sum(pick(l,'쉼').mean() for l in OWN)/sum(pick(l,'엶').mean() for l in OWN), 3))
print('본 추정 가까운 짝 월', f(near)); print('0값1 먼 관 월', f(far)); print('0값2 가까운 짝 목', f(near, 3))
print('참고 먼 관 목', f(far, 3))
for l in near: print('  민감도 한 관', '장덕' if l == near[0] else '운남', f([l]))
print('보조나 쉰 다음 화', ratio([(pick(l, '쉼', 1), pick(l, '엶', 1)) for l in OWN]))
print('보조나 0값 쉰 주 목', ratio([(pick(l, '쉼', 3), pick(l, '엶', 3)) for l in OWN]))

# ---- 광진 2014
H4 = pd.to_datetime('2014-01-01 2014-01-30 2014-01-31 2014-02-01 2014-03-01 2014-05-05 2014-05-06 2014-06-04 2014-06-06 2014-08-15 2014-09-07 2014-09-08 2014-09-09 2014-09-10 2014-10-03 2014-10-09 2014-12-25'.split())
k = rd('15044589', ['일자', '소속기관', '합계']); tot = int(k.iloc[-1]['합계']); k = k.iloc[:-1]
k['n'] = k['합계'].astype(int); print('광진 합계 줄', tot, '다시 더한 값', k.n.sum())
P = k.pivot(index='일자', columns='소속기관', values='n'); P.index = pd.to_datetime(P.index); s = P['광진정보도서관']
D = pd.Timedelta(days=1)
tue = [t for t in s.index if t.dayofweek == 1 and not any((t + i * D) in H4 for i in (-1, 0, 1, 2)) and t + 2 * D in s.index]
C = [t for t in tue if nth(t) in (2, 4)]; O = [t for t in tue if nth(t) not in (2, 4)]
def gj(lag, ser=s):
    x = lambda L: np.array([ser[t + lag * D] for t in L if t + lag * D in ser.index and t + lag * D not in H4], float)
    return x(C), x(O)
for lag, nm in ((0, '쉰 화요일 자체'), (1, '보조가 다음 수'), (-2, '0값 이틀 전 일'), (-1, '참고 전날 월'), (2, '참고 목'), (3, '참고 금'), (4, '참고 토')):
    a, b = gj(lag); print('광진', nm, round(a.mean()), round(b.mean()), ratio([(a, b)]))
a0, b0 = gj(0); a1, b1 = gj(1); bs = []
for _ in range(B):
    i = rng.integers(0, len(a0), len(a0)); j = rng.integers(0, len(b0), len(b0))
    bs.append((a1[i].mean() - b1[j].mean()) / (b0[j].mean() - a0[i].mean()))
print('화요일에 준 권수', round(b0.mean() - a0.mean()), '수요일에 는 권수', round(a1.mean() - b1.mean()), '그 몫 %.1f%%' % ((a1.mean() - b1.mean()) / (b0.mean() - a0.mean()) * 100), '구간(%)', (np.percentile(bs, [2.5, 97.5]) * 100).round(1))
# 민감도: 달 고정효과(로그)
W = pd.DataFrame({'y': np.log([s[t + D] for t in tue]), 'c': [nth(t) in (2, 4) for t in tue], 'm': [t.month for t in tue]})
X = pd.get_dummies(W.m).astype(float).assign(c=W.c.astype(float)); print('  민감도 달 고정', round((np.exp(np.linalg.lstsq(X.to_numpy(), W.y, rcond=None)[0][-1]) - 1) * 100, 1))
print('  민감도 세 줄 합', ratio([gj(1, P.sum(axis=1))]))

# ---- 파주 2018-06
p = rd('15037600', ['도서관명', '도서명', '대출일시']); print('파주 줄', len(p))
for nm, q in (('겹친 줄 둠', p), ('겹친 줄 뺌', rd('15037600', None).drop_duplicates())):
    Z = q.groupby([pd.to_datetime(q['대출일시']), '도서관명']).size().unstack().reindex(pd.date_range('2018-06-09', '2018-06-30')).fillna(0)
    base = Z[Z.index.dayofweek.isin([1, 2, 3, 4]) & ~Z.index.isin(pd.to_datetime(['2018-06-12', '2018-06-13', '2018-06-14']))].mean()
    r = Z.loc[pd.to_datetime(['2018-06-11', '2018-06-18', '2018-06-25'])] / base
    r = r.loc[:, base >= 100]; v = r.to_numpy().ravel(); v = v[v >= .05]
    print(' ', nm, '하루 100권 넘는 관', r.shape[1], '연 월요일', len(v), '범위', v.min().round(2), v.max().round(2), '가운데', np.median(v).round(2))

# ---- 계산 뒤에 더한 점검: '문화가 있는 날'(2014년 매달 마지막 수요일, 대출 권수를 늘리는 곳이 있음)을 뺀 판
last = lambda t: (t + D + 7 * D).month != (t + D).month
for nm, L1, L2 in (('마지막 수요일 뺌', [t for t in C if not last(t)], [t for t in O if not last(t)]),
                   ('2째만/1·3째', [t for t in C if nth(t) == 2], [t for t in O if nth(t) < 5])):
    print('더한 점검 광진 다음 수', nm, ratio([(np.array([s[t + D] for t in L1], float), np.array([s[t + D] for t in L2], float))]))
print('파주 연 월요일 비(관 이름 없이):', sorted(float(x) for x in v.round(2)))
