#!/usr/bin/env python3
"""P076 둘째 — lab/board/P076/정의_1921_연구원_P076.md 를 옮긴 것. 공개 원천만 읽는다.
쓰는 법: python3 code/P076_목록넓힘과크기띠_1921_연구원_P076.py [자료 저장소들이 있는 폴더]"""
import collections, csv, io, os, subprocess, sys
import numpy as np, pandas as pd
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OLD, NEW = '56124fd99595f7bb2491706bf463c19e0549af55', '5daeb51fb58412cd68fb0178560600bc48d33626'
NB = r'(?i)전자자료|전자책|비디오|DVD|디브이디|녹음자료|오디오|CD-ROM'


def rd(d, n):
    x = pd.read_csv(f'{R}/culture-files/data/{d}/latest.csv.gz', dtype=str, keep_default_na=False); assert len(x) == n, (d, len(x)); return x


def yr(s): y = pd.to_numeric(s.str.extract(r'((?:19|20)\d\d)')[0]); return y.where(y <= 2026)
def price(s): return np.floor(pd.to_numeric(s.str.replace(r'[,원\s]', '', regex=True), errors='coerce'))


def frame(x, t, p, y):
    o = pd.DataFrame({'t': x[t], 'p': price(x[p]), 'y': y, 'nb': x[t].str.contains(NB, regex=True)}); return o


def head(nm, o):
    b = o[~o.nb]; o['ok'] = ~o.nb & o.p.between(1000, 100000) & o.y.notna()
    print(f'\n## {nm} 줄 {len(o):,} | 종이책 아님 {o.nb.sum():,} | 값 빈칸 {b.p.isna().sum():,} · 0 {(b.p == 0).sum():,} · 1~999 {b.p.between(1, 999).sum():,} · 10만 초과 {(b.p > 1e5).sum():,} | 해 없음 {b.y.isna().sum():,} | 쓴 줄 {o.ok.sum():,}')
    return o


G = {}
def rise(nm, o, a, b, keep=False):
    A, B = (o[o.ok & (o.y == z)].p.values for z in (a, b)); 
    if min(len(A), len(B)) <= 100: print(f'  {nm} {a}→{b} 줄 모자람 {len(A)}·{len(B)}'); return
    m, k = np.median(A), np.median(B); g = (k / m) ** (1 / (b - a)) - 1
    rng = np.random.default_rng(1921); bt = [np.median(rng.choice(B, len(B))) / np.median(rng.choice(A, len(A))) - 1 for _ in range(1000)]
    print(f'  {nm} {a}→{b}: {m:,.0f} → {k:,.0f}원 {100*(k/m-1):+.1f}% | 한 해 {100*g:.2f}% | 줄 {len(A):,}·{len(B):,} | 되뽑기 {100*np.percentile(bt,2.5):.1f}~{100*np.percentile(bt,97.5):.1f}%')
    if keep: G[nm, a, b] = g


def years(o): print('  해별 가운데 값', {int(y): (int(np.median(v.p)), len(v)) for y, v in o[o.ok & (o.y >= 2012)].groupby('y') if len(v) > 100})


x = rd('15086772', 153847); ye = frame(x, '서명', '가격', yr(x['발행년'])); ye['nb'] |= x['청구기호'].str.replace(r'\d.*', '', regex=True).str.strip().eq('DV')
head('예산군(기준)', ye); years(ye)
for b in (2019, 2021, 2023): rise('예산군', ye, 2014, b, b == 2023)
rise('예산군', ye, 2015, 2023)
for nm, d, n, t, p, y, b in (('국토정보교육원', '15112703', 24957, '서명', '정리가격', '출판년', 2023), ('한국동서발전', '15064438', 16597, '책이름', '가격(원)', '출판일', 2019), ('광주 동구', '15133484', 72180, '제목', '가격', '출판일', 2021)):
    x = rd(d, n); o = head(nm, frame(x, t, p, yr(x[y]))); years(o); rise(nm, o, 2014, b, True)
    o['ok'] &= ~o.duplicated(['t', 'p', 'y']); rise('   (서명·값·해 같은 줄 한 번)', o, 2014, b)
x = rd('15138028', 2649); o = head('용인 대출베스트(곁)', frame(x, '제목', '가격', yr(x['발행연도']))); rise('용인', o, 2015, 2023); yong = pd.Series(o.p.values, x['국제표준도서번호'])

isb = lambda s: s.str.replace(r'\D', '', regex=True).where(lambda z: z.str.match(r'97[89]\d{10}$'))
M = []
for d, n, i, y in (('15113594', 229306, '국제표준도서번호', '발행연도'), ('15037752', 62488, '국제표준도서번호', '출판년'), ('3038399', 6372, 'ISBN', '발행년'), ('15134969', 4337, '국제표준도서번호', '출판연도')):
    x = rd(d, n); m = pd.DataFrame({'i': isb(x[i]), 'y': yr(x[y])}).dropna(); print(f'  해 표 {d}: 쓸 줄 {len(m):,} ISBN {m.i.nunique():,}'); M.append(m)
M = pd.concat(M).drop_duplicates(); k = M.i.value_counts(); mp = M[M.i.isin(k[k == 1].index)].set_index('i').y
print(f'  ISBN → 해 {len(mp):,}개, 해가 갈려 버린 ISBN {(k > 1).sum():,}')
x = rd('15119625', 424668); print('  입수구분', dict(x['입수구분'].value_counts()))
x = x[x['자료구분'].eq('책') & ~x['자료실'].isin(['전자도서관', '전자자료실', '문서고(DVD,블루레이)'])].reset_index(drop=True); i = isb(x.ISBN)
print(f'  책·종이 방 {len(x):,}줄, ISBN 있음 {i.notna().sum():,}, 해 붙음 {i.isin(mp.index).sum():,}')
ibn = i.map(mp)
key = lambda t, p: t.str.split(r'[:=/;(\[]', n=1, regex=True).str[0].str.replace(r'[^0-9A-Za-z가-힣]', '', regex=True).str.lower() + '|' + p.str.replace(r'\(주\)|㈜|주식회사|도서출판|출판사', '', regex=True).str.replace(r'[^0-9A-Za-z가-힣]', '', regex=True).str.lower()
bad = lambda k: k.str.startswith('|') | k.str.endswith('|')
q = rd('15113594', 229306); q2 = rd('15086772', 153847)
T = pd.concat([pd.DataFrame({'k': key(q['도서명'], q['발행자명']), 'y': yr(q['발행연도'])}), pd.DataFrame({'k': key(q2['서명'], q2['발행자']), 'y': yr(q2['발행년'])})]).dropna()
T = T[~bad(T.k)].drop_duplicates(); k = T.k.value_counts(); mt = T[T.k.isin(k[k == 1].index)].set_index('k').y
kk = key(x['서명'], x['발행자']); ty = kk.map(mt); print(f'  서명+발행자 → 해 {len(mt):,}개, 갈려 버린 열쇠 {(k > 1).sum():,} | 붙은 줄 {ty.notna().sum():,}/{len(x):,}')
w = ty.notna() & ibn.notna(); print(f'  검산: ISBN 으로도 붙은 줄 {w.sum():,} 가운데 같은 해 {(ty[w] == ibn[w]).sum():,}, 1년 안 {((ty[w]-ibn[w]).abs() <= 1).sum():,}')
o = head('충남도서관', frame(x, '서명', '가격', ty)); o['i'] = kk; o['c'] = x['자료실'].str.contains('어린이|유아'); years(o)
z = o[~o.nb & o.p.between(1000, 100000)]; print(f'  값 가운데 해 붙은 줄 {np.median(z[z.y.notna()].p):,.0f} / 안 붙은 줄 {np.median(z[z.y.isna()].p):,.0f}')
rise('충남도서관', o, 2014, 2023, True); rise('충남도서관', o, 2015, 2023); rise('충남도서관', o, 2014, 2021); rise('충남도서관', o, 2014, 2019)
rise('  어린이 쪽', o[o.c], 2014, 2023); rise('  그 밖', o[~o.c], 2014, 2023)
print('  어린이 쪽 몫', {a: round(100 * o[o.ok & (o.y == a)].c.mean(), 1) for a in (2014, 2023)})
u = o[o.ok].groupby('i').agg(p=('p', 'median'), y=('y', 'first'), ok=('ok', 'first')); rise('  열쇠 한 번', u, 2014, 2023)
yk = pd.DataFrame({'k': key(q2['서명'], q2['발행자']), 'p': ye.p.values, 'y': ye.y.values, 'ok': ye.ok.values}); yk = yk[yk.ok & ~bad(yk.k)]
e2 = yk[yk.k.isin(set(o[o.ok].i))].copy(); rise('  예산군에서 충남에도 있는 책만', e2, 2014, 2023)
c = yk.groupby('k').p.median().rename('q'); j = u.join(c, how='inner'); print(f'  예산군과 같은 열쇠 {len(j):,}개 중 값이 같은 것 {(j.p == j.q).sum():,} ({100*(j.p == j.q).mean():.1f}%), 10% 안 {(abs(j.p/j.q-1) <= .1).mean()*100:.1f}%')
gp = rd('15133484', 72180); gf = pd.DataFrame({'k': key(gp['제목'], gp['출판사']), 'p': price(gp['가격'])}); gf = gf[gf.p.between(1000, 100000) & ~bad(gf.k)].groupby('k').p.median().rename('q'); j = c.rename('p').to_frame().join(gf, how='inner'); print(f'  광주 동구와 예산군 같은 열쇠 {len(j):,}개 중 값이 같은 것 {100*(j.p == j.q).mean():.1f}%')


def rows(c):
    t = subprocess.check_output(['git', '-C', f'{R}/gov-lib-data', 'show', c + ':data/chongram-lib/list.csv']).decode('utf-8-sig')
    r = list(csv.DictReader(io.StringIO(t))); f = 1000 if c == NEW else 1
    for x in r: x['i'] = x['instId'].strip(); x['d'] = int(x['operBgtDataPhct']) / f; x['s'] = int(x['clctnBkDataCnt'] or 0)
    return r


o, n = rows(OLD), rows(NEW); co, cn = (collections.Counter(x['i'] for x in r) for r in (o, n)); O = {x['i']: x for x in o}
P = [(O[x['i']], x) for x in n if x['i'] and co[x['i']] == cn[x['i']] == 1]; V = [(a, b) for a, b in P if a['d'] and b['d']]
print('\n## 총람', len(o), len(n), '이음', len(P), '두 해 값', len(V)); assert (len(o), len(n), len(P), len(V)) == (1271, 1296, 1140, 1130)
W = [(a, b) for a, b in V if a['s'] > 0]; print('장서 수도 있음', len(W)); gs = min(G.values()), max(G.values()); print('g', {k: round(100 * v, 2) for k, v in G.items()})


def band(nm, L):
    m = len(L); r = np.array([b['d'] / a['d'] - 1 for a, b in L]); u = sum(b['d'] > a['d'] for a, b in L); dn = sum(b['d'] < a['d'] for a, b in L)
    t = sum((a['d'] - b['d']) * 10 > a['d'] for a, b in L); t2 = sum((b['d'] - a['d']) * 10 > a['d'] for a, b in L); f = lambda k: f'{k}({100*k/m:.1f}%)'
    q = np.percentile(r, [25, 50, 75]) * 100; w = [100 * ((1 + np.median(r)) / (1 + g) - 1) for g in gs]
    print(f'  {nm}: {m}관 | 는 {f(u)} 같음 {m-u-dn} 준 {f(dn)} | 10% 넘게 준 {f(t)} 는 {f(t2)} | 변화율 사분위 {q[0]:.1f} · {q[1]:.2f} · {q[2]:.1f}% | 정가 권수 어림 {w[1]:.1f} ~ {w[0]:.1f}% | 합의 비 {sum(b["d"] for _, b in L)/sum(a["d"] for a, _ in L):.4f}')


E = ((0, 5), (5, 10), (10, 20), (20, 10**6))
for nm, S in (('모두', W), ('지자체', [z for z in W if z[1]['lbrryFndnMnbdNm'] == '지자체']), ('교육청', [z for z in W if z[1]['lbrryFndnMnbdNm'] == '교육청'])):
    print(nm); band('전체', S)
    for a, b in E: band(f'{a}만~{b}만', [z for z in S if a * 10**4 <= z[0]['s'] < b * 10**4])
K = np.array([[sum(b['d'] < a['d'] for a, b in S), sum(b['d'] >= a['d'] for a, b in S)] for S in ([z for z in W if a * 10**4 <= z[0]['s'] < b * 10**4] for a, b in E)])
X = K.sum(1, keepdims=True) * K.sum(0) / K.sum(); print('띠 × 준/그 밖 카이제곱', round(((K - X) ** 2 / X).sum(), 2), '(자유도 3, 5% 문턱 7.81)')
print('새 판 장서로 띠를 나눔'); [band(f'{a}만~{b}만', [z for z in W if a * 10**4 <= z[1]['s'] < b * 10**4]) for a, b in E]
