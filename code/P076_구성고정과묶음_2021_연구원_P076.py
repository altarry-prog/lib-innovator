#!/usr/bin/env python3
"""P076 셋째(닫는 바퀴) — lab/board/P076/정의_2021_연구원_P076.md 를 옮긴 것. 공개 원천만 읽는다.
쓰는 법: python3 code/P076_구성고정과묶음_2021_연구원_P076.py [자료 저장소들이 있는 폴더]"""
import collections, csv, io, math, os, subprocess, sys
import numpy as np, pandas as pd
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OLD, NEW = '56124fd99595f7bb2491706bf463c19e0549af55', '5daeb51fb58412cd68fb0178560600bc48d33626'
NB = r'(?i)전자자료|전자책|비디오|DVD|디브이디|녹음자료|오디오|CD-ROM'
A, B = 2014, 2023


def rd(d, n):
    x = pd.read_csv(f'{R}/culture-files/data/{d}/latest.csv.gz', dtype=str, keep_default_na=False); assert len(x) == n, (d, len(x)); return x


def yr(s): y = pd.to_numeric(s.str.extract(r'((?:19|20)\d\d)')[0]); return y.where(y <= 2026)
def price(s): return np.floor(pd.to_numeric(s.str.replace(r'[,원\s]', '', regex=True), errors='coerce'))
def key(t, p):
    c = lambda s: s.str.replace(r'[^0-9A-Za-z가-힣]', '', regex=True).str.lower()
    k = c(t.str.split(r'[:=/;(\[]', n=1, regex=True).str[0]) + '|' + c(p.str.replace(r'\(주\)|㈜|주식회사|도서출판|출판사', '', regex=True))
    return k.where(~(k.str.startswith('|') | k.str.endswith('|')))


def wq(p, w, qs):
    i = np.argsort(p, kind='stable'); c = np.cumsum(w[i]) / w.sum(); return [p[i][min(np.searchsorted(c, q - 1e-9), len(p) - 1)] for q in qs]


def weights(g, share):  # 줄마다 갈래 몫 ÷ 갈래 줄 수
    n = g.value_counts(); return g.map(lambda z: share.get(z, 0) / n[z]).values


def fixed(nm, o, col, boot=True):
    a, b = o[o.y == A], o[o.y == B]; sa, sb = (d[col].value_counts(normalize=True) for d in (a, b)); pa, pb = a.p.values, b.p.values
    one = lambda v: np.ones(len(v)); Q = (.25, .5, .75)
    q14, q23, f23 = wq(pa, one(pa), Q), wq(pb, one(pb), Q), wq(pb, weights(b[col], sa), Q)
    r14 = wq(pa, weights(a[col], sb), Q); up = lambda n, m: f'{100 * (n / m - 1):+.1f}%'
    print(f'\n## {nm} [{col}, 칸 {len(sa)}] 줄 {len(a):,}·{len(b):,} | 못 맞춘 2014 몫 {100 * sa[~sa.index.isin(sb.index)].sum():.2f}%')
    print(f'  2014 사분위 {q14} | 2023 묶지 않음 {q23} | 2023 묶음 {f23} | numpy 가운데 {np.median(pa):,.0f}·{np.median(pb):,.0f}')
    print('  오름 묶지 않음', [up(x, y) for x, y in zip(q23, q14)], '| 묶음', [up(x, y) for x, y in zip(f23, q14)], '| 거꾸로 묶음', [up(x, y) for x, y in zip(q23, r14)])
    for t, w in (('묶지 않음', one(pb)), ('묶음', weights(b[col], sa))): z = wq(pb, w, (.48, .5, .52)); print(f'  경계 {t} 0.48·0.5·0.52: {z}', [up(x, q14[1]) for x in z])
    if len(sa) <= 2:
        for g in sa.index: x, y = (np.median(d[d[col] == g].p) for d in (a, b)); print(f'   {g}: 몫 {100*sa[g]:.1f}→{100*sb[g]:.1f}% | {x:,.0f}→{y:,.0f} {up(y, x)}')
    if boot:
        rng = np.random.default_rng(2021); L, ga, gb = [], [a[a[col] == g].p.values for g in sa.index], [b[b[col] == g].p.values for g in sa.index]
        for _ in range(1000):
            f = lambda G: (np.concatenate([rng.choice(v, len(v)) for v in G]), np.concatenate([np.full(len(v), s / len(v)) for v, s in zip(G, sa)]))
            L.append(wq(*f(gb), (.5,))[0] / wq(*f(ga), (.5,))[0] - 1)
        print('  되뽑기(묶음)', [f'{100*z:.1f}%' for z in np.percentile(L, [2.5, 97.5])])


def fine(o):  # 두 해 모두 30줄 이상인 칸만 두고 나머지는 합침
    c = o.c + '/' + o.k; n = [c[o.y == z].value_counts() for z in (A, B)]; ok = {g for g in n[0].index if n[0][g] >= 30 and n[1].get(g, 0) >= 30}
    return c.where(c.isin(ok), o.c + '/나머지')


q2, q = rd('15086772', 153847), rd('15113594', 229306)
pre = q2['청구기호'].str.replace(r'\d.*', '', regex=True).str.strip(); kid = lambda s: s.map({True: '어린이', False: '그 밖'})
e = pd.DataFrame({'p': price(q2['가격']), 'y': yr(q2['발행년']), 'c': kid(pre.isin(['아', '유'])), 'k': q2['청구기호'].str.extract(r'(\d)')[0].fillna('없음'), 'nb': q2['서명'].str.contains(NB, regex=True) | pre.eq('DV')})
T = pd.concat([pd.DataFrame({'k': key(q['도서명'], q['발행자명']), 'y': yr(q['발행연도'])}), pd.DataFrame({'k': key(q2['서명'], q2['발행자']), 'y': yr(q2['발행년'])})]).dropna().drop_duplicates()
n = T.k.value_counts(); mt = T[T.k.isin(n[n == 1].index)].set_index('k').y
D = pd.DataFrame({'k': key(q['도서명'], q['발행자명']), 'd': q['도서분류명'].str.strip()}).dropna(); D = D[D.d != ''].drop_duplicates(); n = D.k.value_counts(); md = D[D.k.isin(n[n == 1].index)].set_index('k').d
print('파주 도서분류명', q['도서분류명'].value_counts().head(15).to_dict())
x0 = rd('15119625', 424668); x = x0[x0['자료구분'].eq('책') & ~x0['자료실'].isin(['전자도서관', '전자자료실', '문서고(DVD,블루레이)'])].reset_index(drop=True); kk = key(x['서명'], x['발행자'])
c = pd.DataFrame({'p': price(x['가격']), 'y': kk.map(mt), 'c': kid(x['자료실'].str.contains('어린이|유아')), 'k': kk.map(md).fillna('없음'), 'nb': x['서명'].str.contains(NB, regex=True)})
for nm, o, na, nb in (('예산군', e, 9468, 3274), ('충남도서관', c, 3846, 9929)):
    o = o[~o.nb & o.p.between(1000, 100000) & o.y.isin([A, B])].copy(); assert ((o.y == A).sum(), (o.y == B).sum()) == (na, nb), (nm, (o.y == A).sum(), (o.y == B).sum())
    fixed(nm, o, 'c'); o['잘게'] = fine(o); print('  주제 없음 몫', {z: round(100 * o[o.y == z].k.eq('없음').mean(), 1) for z in (A, B)}); fixed(nm, o, '잘게')

# --- 정의 5절(값을 본 뒤 더한 것): 발행년이 어느 도시에서 왔나, 예산군 열쇠로만 다시 ---
yP, yY = (pd.DataFrame({'k': a, 'y': b}).dropna().drop_duplicates() for a, b in ((key(q['도서명'], q['발행자명']), yr(q['발행연도'])), (key(q2['서명'], q2['발행자']), yr(q2['발행년']))))
print('\n## 5절: 파주 발행연도별 줄', {int(k): v for k, v in yr(q['발행연도']).value_counts().sort_index().items() if k >= 2010})
z = c[~c.nb & c.p.between(1000, 100000)].copy(); z['kk'] = kk[z.index]
for h in (A, B):
    w = z[z.y == h].kk; print(f'  충남 {h}년 줄 {len(w):,}: 파주에 있는 열쇠 {w.isin(set(yP.k)).sum():,}, 예산군에 있는 열쇠 {w.isin(set(yY.k)).sum():,}')
def uniq(t): n = t.k.value_counts(); return t[t.k.isin(n[n == 1].index)].set_index('k')
c2 = c.copy(); c2['y'] = kk.map(uniq(yY).y); Dy = pd.DataFrame({'k': key(q2['서명'], q2['발행자']), 'd': e.k}).dropna().drop_duplicates(); c2['k'] = kk.map(uniq(Dy).d).fillna('없음')
c2 = c2[~c2.nb & c2.p.between(1000, 100000) & c2.y.isin([A, B])].copy(); fixed('충남도서관(예산군 열쇠로만 해를 붙임)', c2, 'c'); c2['잘게'] = fine(c2); print('  주제 없음 몫', {h: round(100 * c2[c2.y == h].k.eq('없음').mean(), 1) for h in (A, B)}); fixed('충남도서관(예산군 열쇠로만)', c2, '잘게')
ee = e[~e.nb & e.p.between(1000, 100000) & e.y.isin([A, B])].copy(); ee['kk'] = key(q2['서명'], q2['발행자'])[ee.index]
for h in (A, B): print(f'  예산군 {h}: 가장 흔한 값', (100 * ee[ee.y == h].p.value_counts(normalize=True)).round(1).head(4).to_dict())
for nm, o in (('예산군', ee), ('충남(두 도시 열쇠)', c[~c.nb & c.p.between(1000, 100000) & c.y.isin([A, B])]), ('충남(예산군 열쇠)', c2)):
    a, b = o[o.y == A], o[o.y == B]; sa = a.c.value_counts(normalize=True); m = b.groupby('c').p.mean()
    print(f'  평균값 {nm}: {a.p.mean():,.0f} → {b.p.mean():,.0f} ({100*(b.p.mean()/a.p.mean()-1):+.1f}%), 묶음 {(m*sa).sum():,.0f} ({100*((m*sa).sum()/a.p.mean()-1):+.1f}%)')

print('\n## 충남 입수구분', x0['입수구분'].value_counts().to_dict()); p0 = price(x0['가격']); z = p0.isna() | p0.eq(0); px = price(x['가격']); zx = px.isna() | px.eq(0)
print(f"  Project Gutenberg {x0['발행자'].eq('Project Gutenberg').sum():,}줄(그중 값 0·빈칸 {(x0['발행자'].eq('Project Gutenberg') & z).sum():,}) | 책·종이 방 {len(x):,}줄 가운데 값 0·빈칸 {zx.sum():,} ({100*zx.mean():.1f}%)")
print('  값 0·빈칸 몫(방별)', {k: f'{100*v:.1f}%' for k, v in zx.groupby(x['자료실']).mean().sort_values(ascending=False).items() if (x['자료실'] == k).sum() > 1000})
pub = x['발행자'].str.contains(r'문화원|연구원|역사문화|박물관|점자도서관|충청남도|교육청|시청|군청|[가-힣]{2}[시군]$', regex=True); print(f'  기관·문화원으로 보이는 발행자 {pub.sum():,}줄, 그중 값 0·빈칸 {(pub & zx).sum():,}; 나머지 {(~pub).sum():,}줄 중 {(~pub & zx).sum():,}')


ROW = []
def rows(c):
    t = subprocess.check_output(['git', '-C', f'{R}/gov-lib-data', 'show', c + ':data/chongram-lib/list.csv']).decode('utf-8-sig')
    r = list(csv.DictReader(io.StringIO(t))); f = 1000 if c == NEW else 1; ROW.append((r, f)); S = collections.defaultdict(lambda: [0, 0, 0])
    for z in r:
        assert int(z['operBgtDataPhct']) % f == 0; g = S[z['sggCd'].strip(), z['lbrryFndnMnbdNm'].strip()]; g[0] += int(z['operBgtDataPhct']) // f; g[1] += int(z['clctnBkDataCnt'] or 0); g[2] += 1
    print('  판', c[:7], len(r), '줄, 묶음', len(S), '빈 코드', sum(not k[0] for k in S)); return S


print('\n## 총람 묶음'); O, N = rows(OLD), rows(NEW); both = [k for k in O if k in N]; V = [k for k in both if O[k][0] and N[k][0]]; W = [k for k in V if O[k][1]]
print('  두 판', len(both), '값 있음', len(V), '장서도', len(W), '| 모든 줄 합의 비', round(sum(v[0] for v in N.values()) / sum(v[0] for v in O.values()), 4))


def binom(a, b): n = a + b; k = min(a, b); return min(1, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
def show(nm, L):
    m = len(L)
    if not m: return
    P = [(O[k][0], N[k][0]) for k in L]; u = sum(b > a for a, b in P); d = sum(b < a for a, b in P); f = lambda k: f'{k}({100*k/m:.1f}%)'
    print(f'  {nm}: {m} | 는 {f(u)} 같음 {m-u-d} 준 {f(d)} | 10% 넘게 준 {f(sum((a-b)*10 > a for a, b in P))} 는 {f(sum((b-a)*10 > a for a, b in P))} | 변화율 가운데 {100*np.median([b/a-1 for a, b in P]):.2f}% | 이항 p {binom(u, d):.4f} | 합의 비 {sum(b for _, b in P)/sum(a for a, _ in P):.4f}')


for nm, S in (('모두', W), ('지자체', [k for k in W if k[1] == '지자체']), ('교육청', [k for k in W if k[1] == '교육청'])):
    print(nm); show('전체', S)
    for a, b in ((0, 10), (10, 20), (20, 50), (50, 10**6)): show(f'장서 합 {a}만~{b}만', [k for k in S if a * 10**4 <= O[k][1] < b * 10**4])
    for a, b in ((0, 5), (5, 10), (10, 20), (20, 10**6)): show(f'  관 평균 {a}만~{b}만', [k for k in S if a * 10**4 <= O[k][1] / O[k][2] < b * 10**4])
print('곁들임'); show('줄 수 같은 묶음', [k for k in W if O[k][2] == N[k][2]]); show('옛 판에 관 하나', [k for k in W if O[k][2] == 1]); show('관 둘 이상', [k for k in W if O[k][2] > 1])

# --- 정의 5절: 줄 수가 바뀐 묶음, 이은 관을 묶음 안의 관 수로 가름, 부천 ---
show('줄 수 늘어난 묶음', [k for k in W if N[k][2] > O[k][2]]); show('줄 수 줄어든 묶음', [k for k in W if N[k][2] < O[k][2]])
(ro, _), (rn, _) = ROW; I = lambda r: collections.Counter(z['instId'].strip() for z in r); co, cn = I(ro), I(rn); M = {z['instId'].strip(): z for z in ro}
P = [(M[i], z) for z in rn for i in [z['instId'].strip()] if i and co[i] == cn[i] == 1 and int(M[i]['operBgtDataPhct']) and int(z['operBgtDataPhct'])]; assert len(P) == 1130
for nm, t in (('묶음에 관 하나', lambda n: n == 1), ('묶음에 관 둘 이상', lambda n: n > 1)):
    L = [(int(a['operBgtDataPhct']), int(b['operBgtDataPhct']) / 1000) for a, b in P if t(O[a['sggCd'].strip(), a['lbrryFndnMnbdNm'].strip()][2])]; u, d = sum(b > a for a, b in L), sum(b < a for a, b in L)
    print(f'  이은 관 — {nm}: {len(L)}관 는 {u} 준 {d} ({100*d/len(L):.1f}%) 이항 p {binom(u, d):.2g}')
u, d = (sum(f(int(b['operBgtDataPhct']) / 1000, int(a['operBgtDataPhct'])) for a, b in P) for f in (lambda x, y: x > y, lambda x, y: x < y)); print('  이은 관 모두', u, d, f'이항 p {binom(u, d):.2g}')
k = ('41190', '지자체'); print('  부천 지자체 묶음 줄 수', O[k][2], N[k][2], '방향', '준' if N[k][0] < O[k][0] else '는', f'{100*(N[k][0]/O[k][0]-1):+.1f}%')
