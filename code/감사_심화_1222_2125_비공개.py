"""심화 감사 2026-12-22 21:25 — C069-31(제적 0 은 누구인가) 가운데 해마다 몫·내리 0·크기 사분위·새 관.
원천은 비공개로 옮긴 자료(culture-research Release from-public 의 data_libsta.tar.gz). **Actions 에서 돌리지 말 것(값이 찍힌다). 찍힌 값은 저장소에 옮기지 않는다 — 어림말 폭에 드는지만 적는다.**
쓰는 법: python3 code/감사_심화_1222_2125_비공개.py <data/libsta 폴더>
정의: lab/board/P069/정의_1821_연구원_P069라.md 1·3·5절(설립 주체 잇기는 이번 감사에서 안 봄).
"""
import csv, glob, sys, os, statistics, collections
P = '소장자료_연간 증가 및 제적 자료 수_'
def n(s):
    s = (s or '').replace(',', '').strip()
    if s == '': return None
    try: return float(s)
    except Exception: return None
Y = {}; files = {}
for y in (2022, 2023, 2024, 2025):
    g = collections.defaultdict(set); fl = collections.defaultdict(set)
    for f in glob.glob(os.path.join(sys.argv[1], str(y), '*.csv')):
        if os.path.basename(f) == 'by_sigungu.csv': continue
        for r in csv.DictReader(open(f, encoding='utf-8-sig')):
            def col(a): return r.get(P + a) if (P + a) in r else r.get(P + a.replace('자료수_', '자료_'))
            S = (n(r.get('소장자료_도서자료수_국내서_합계')) or 0) + (n(r.get('소장자료_도서자료수_국외서_합계')) or 0)
            D = n(col('연간제적자료수_도서자료'))
            A = (n(col('연간증가자료수_도서자료_구입')) or 0) + (n(col('연간증가자료수_도서자료_기증')) or 0)
            g[r['libCode']].add((S, D, A)); fl[r['libCode']].add(os.path.basename(f))
    Y[y] = {k: next(iter(v)) for k, v in g.items() if len(v) == 1}; files[y] = fl
    d = [v for v in Y[y].values() if v[1] is not None]
    print(y, '관', len(Y[y]), 'D 있음', len(d), '0 몫 %.1f' % (100 * sum(v[1] == 0 for v in d) / len(d)))
com = [k for k in Y[2022] if all(k in Y[y] and Y[y][k][1] is not None for y in Y)]
p = 1
for y in Y: p *= sum(Y[y][k][1] == 0 for k in com) / len(com)
print('네 해 같은 관', len(com), '내리 0 %.1f' % (100 * sum(all(Y[y][k][1] == 0 for y in Y) for k in com) / len(com)), '우연 %.2f' % (100 * p))
for t in (2023, 2024, 2025):
    v = [(Y[t - 1][k][0], Y[t][k][1]) for k in Y[t] if k in Y[t - 1] and Y[t - 1][k][0] > 0 and Y[t][k][0] > 0 and Y[t][k][1] is not None]
    q = statistics.quantiles([a for a, _ in v], n=4, method='inclusive')
    b = [[], [], [], []]
    for a, d in v: b[0 if a <= q[0] else 1 if a <= q[1] else 2 if a <= q[2] else 3].append(d == 0)
    print(t, '크기 띠 0 몫', ['%.1f' % (100 * sum(x) / len(x)) for x in b], len(v))
for t in (2024, 2025):
    allf = lambda y: {f for s in files[y].values() for f in s}
    z0 = [k for k in Y[t] if k not in files[t - 1] and files[t][k] & allf(t - 1) and Y[t][k][1] is not None]
    z1 = [k for k in Y[t] if k in files[t - 1] and k not in files[t - 2] and files[t - 1][k] & allf(t - 2) and Y[t][k][1] is not None]
    zero = [k for k in Y[t] if Y[t][k][1] == 0]
    print(t, '0 해째', len(z0), '0 몫 %.1f' % (100 * sum(Y[t][k][1] == 0 for k in z0) / max(1, len(z0))),
          '0 인 관 중 0·1 해째 몫 %.1f' % (100 * len([k for k in zero if k in set(z0) | set(z1)]) / len(zero)))
