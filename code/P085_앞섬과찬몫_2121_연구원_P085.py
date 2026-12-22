#!/usr/bin/env python3
"""P085 도서관 강좌의 앞섬과 찬 몫. 정의: lab/board/P085/정의_2121_연구원_P085.md
원천(공개, 제한 없음): gov-lib-data data/dg/15126482-2-getLectureList/list.csv
커밋 3c41e54c1c9f14f17c3fbf01659e7ca1f9ecb864
쓰기: python3 code/P085_앞섬과찬몫_2121_연구원_P085.py [gov-lib-data 폴더]
기관 이름은 찍지 않는다."""
import sys
import numpy as np, pandas as pd
root = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data'
d = pd.read_csv(f'{root}/data/dg/15126482-2-getLectureList/list.csv', dtype=str, keep_default_na=False)
x = d[d.organNm.str.contains('도서관')].drop_duplicates('lectureId').copy()
for c in ['onApplyNum', 'offApplyNum', 'totalApplyUserCnt', 'waitUserCnt']:
    x[c] = pd.to_numeric(x[c])
x['cap'] = x.onApplyNum + x.offApplyNum
x['app'] = x.totalApplyUserCnt
x['lead'] = (pd.to_datetime(x.lectureStartYmd) - pd.to_datetime(x.applyStartYmd)).dt.days
x['fill'] = x['app'] / x.cap
x['full'] = x['app'] >= x.cap
x['want'] = (x['app'] + x.waitUserCnt) / x.cap
x['band'] = pd.cut(x.lead, [-1, 17, 27, 9999], labels=['~17', '18~27', '28~'])
y = x[x.lectureStatusNm == '모집종료']
m = y[y.cap >= 2]
z = m[m['app'] == 0]
print('줄', len(d), '도서관', len(x), x.organNm.nunique(), '모집종료', len(y), y.organNm.nunique(), '정원2+', len(m), m.organNm.nunique())
print('신청0: 모집종료', (y['app'] == 0).sum(), '정원1', ((y['app'] == 0) & (y.cap == 1)).sum(), '정원2+', len(z),
      '폐강 표시', z.lectureNm.str.contains('폐강').sum(), '대기>0', (z.waitUserCnt > 0).sum(),
      '| 폐강 표시인데 신청>0', (m.lectureNm.str.contains('폐강') & (m['app'] > 0)).sum())

def rho(a, b):
    return np.corrcoef(a, b)[0, 1]
def all_(t, col='fill', n=1000):
    a, b = t.lead.rank().values, t[col].rank().values
    g = np.random.default_rng(85)
    s = [rho(g.permutation(a), b) for _ in range(n)]
    return rho(a, b), *np.percentile(s, [2.5, 97.5]), len(t)
def within(t, col='fill', n=1000):
    A, B = [], []
    for _, q in t.groupby('organNm'):
        if len(q) >= 5 and q.lead.nunique() > 1 and q[col].nunique() > 1:
            A.append(q.lead.rank().values / (len(q) + 1) - .5)
            B.append(q[col].rank().values / (len(q) + 1) - .5)
    b = np.concatenate(B); g = np.random.default_rng(85)
    s = [rho(np.concatenate([g.permutation(a) for a in A]), b) for _ in range(n)]
    return rho(np.concatenate(A), b), *np.percentile(s, [2.5, 97.5]), len(b), len(A)
f = lambda r: f'{r[0]:+.3f} [{r[1]:+.3f}, {r[2]:+.3f}] ' + ' '.join(map(str, r[3:]))
extra = x[x.lectureStatusNm.isin(['모집종료', '추가접수']) & (x.cap >= 2)]
for name, keep in [('0 넣은 판', lambda t: t), ('0 뺀 판', lambda t: t[t['app'] > 0])]:
    t = keep(m)
    print(f'\n## {name}', len(t), '다 참', t.full.sum(), f'{t.full.mean():.1%}', '찬 몫 가운데', round(t.fill.median(), 3), '앞섬 가운데', t.lead.median())
    print(t.groupby('band', observed=True).agg(n=('fill', 'size'), 기관=('organNm', 'nunique'), 찬몫=('fill', 'median'), 다참=('full', 'sum'), 몫=('full', 'mean')).round(3))
    print('(가)', f(all_(t)))
    print('(나)', f(within(t)))
    lo = [within(t[t.organNm != o]) for o in t.organNm.unique()]
    print('하나씩 빼기', f'{min(r[0] for r in lo):+.3f}~{max(r[0] for r in lo):+.3f}', '범위 밖', sum(not r[1] <= r[0] <= r[2] for r in lo), '/', len(lo))
    print('추가접수 더함', f(within(keep(extra))))
    print('신청+대기', f(within(t, 'want')))
    print('60일 넘음 뺌', f(within(t[t.lead <= 60])))
