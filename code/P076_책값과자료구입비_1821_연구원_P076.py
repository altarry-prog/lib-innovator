#!/usr/bin/env python3
"""P076 발행년별 책값 · 총람 자료구입비 두 해 — lab/board/P076/정의_1821_연구원_P076.md 를 옮긴 것.
쓰는 법: python3 code/P076_책값과자료구입비_1821_연구원_P076.py [자료 저장소들이 있는 폴더]   (공개 원천만 읽는다. 옛 판은 git 이력에서 읽음)"""
import collections, csv, io, os, subprocess, sys
import numpy as np, pandas as pd
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OLD, NEW = '56124fd99595f7bb2491706bf463c19e0549af55', '5daeb51fb58412cd68fb0178560600bc48d33626'
NB = r'(?i)전자자료|전자책|비디오|DVD|디브이디|녹음자료|오디오|CD-ROM'
rng = np.random.default_rng(1821)
q3 = lambda v: '·'.join(f'{z:,.0f}' for z in np.percentile(v, [25, 50, 75]))
pc = lambda a, b: f'{100 * (b / a - 1):+.1f}%'


def load(d, n, ycol='발행년', t='서명', pub='발행자'):
    x = pd.read_csv(f'{R}/culture-files/data/{d}/latest.csv.gz', dtype=str, keep_default_na=False); assert len(x) == n
    p = pd.to_numeric(x['가격'].str.replace(r'[,원\s]', '', regex=True), errors='coerce')
    o = pd.DataFrame({'p': np.floor(p), 'y': pd.to_numeric(x[ycol].str.extract(r'((?:19|20)\d\d)')[0]), 'strict': x[ycol].str.match(r'\d{4}'), 't': x[t]})
    o.loc[o.y > 2026, 'y'] = np.nan
    o['pub'] = x[pub] if pub in x else ''
    o['nb'] = x[t].str.contains(NB, regex=True)
    if '청구기호' in x:
        o['pre'] = x['청구기호'].str.replace(r'\d.*', '', regex=True).str.strip(); o['k'] = x['청구기호'].str.extract(r'(\d)')[0]
        o['nb'] |= o.pre.eq('DV')
    b = o[~o.nb]; o['ok'] = ~o.nb & o.p.between(1000, 100000) & o.y.notna()
    print(f'\n## {d} 줄 {n:,} | 종이책 아님 {o.nb.sum():,} | 값 빈칸 {b.p.isna().sum():,}·0 {(b.p == 0).sum():,}·1~999 {b.p.between(1, 999).sum():,}·10만 초과 {(b.p > 1e5).sum():,} | 해 못 읽음 {b.y.isna().sum():,} | 쓴 줄 {o.ok.sum():,}')
    return x, o


def med(o, lo=2008):
    g = {int(y): v.p.values for y, v in o[o.ok].groupby('y') if len(v) > 100}
    print('  해: 줄 | 사분위 | 평균'); [print(f'  {y}: {len(v):,} | {q3(v)} | {v.mean():,.0f}') for y, v in g.items() if y >= lo]
    return g


def rise(nm, o, a, b):
    g = lambda d, y: d[d.ok & (d.y == y)].p.values
    A, B = g(o, a), g(o, b)
    if min(len(A), len(B)) <= 100: print(f'  {nm} {a}→{b}: 줄 모자람 {len(A)}·{len(B)}'); return
    m = np.median(A), np.median(B)
    bt = [np.median(rng.choice(B, len(B))) / np.median(rng.choice(A, len(A))) - 1 for _ in range(2000)]
    u = o[o.ok].drop_duplicates(['t', 'pub', 'y', 'p']); s = o[o.strict]
    c = [f'{np.median(g(d, a)):,.0f}→{np.median(g(d, b)):,.0f} {pc(np.median(g(d, a)), np.median(g(d, b)))}' for d in (u, s)]
    print(f'  {nm} {a}→{b}: {m[0]:,.0f}→{m[1]:,.0f} {pc(*m)} (되뽑기 {100*np.percentile(bt,2.5):.1f}~{100*np.percentile(bt,97.5):.1f}) 줄 {len(A):,}·{len(B):,} | 한 해 평균 {100*((m[1]/m[0])**(1/(b-a))-1):.2f}% | 평균값 {pc(A.mean(), B.mean())} | 같은 책 한 번 {c[0]} | 첫 네 글자 숫자 {c[1]}')


_, ye = load('15086772', 153847); med(ye); rise('예산군', ye, 2014, 2023); rise('예산군', ye, 2015, 2023)
for nm, w in (('어린이(아·유)', ye.pre.isin(['아', '유'])), ('머리글자 없음·문학', ye.pre.eq('') & ye.k.eq('8')), ('머리글자 없음·그 밖', ye.pre.eq('') & ye.k.ne('8'))):
    rise(' ' + nm, ye[w], 2014, 2023); rise(' ' + nm, ye[w], 2015, 2023)
z = ye[ye.ok]; print('  어린이 몫', {y: round(100 * z[z.y == y].pre.isin(['아', '유']).mean(), 1) for y in (2014, 2015, 2023)})
_, bu = load('15060954', 14788); med(bu); rise('부산 남구', bu, 2014, 2024); rise('부산 남구', bu, 2015, 2023); rise('부산 남구', bu, 2015, 2024)
xu, ul = load('15050253', 6385, '출판년도', '도서명', '출판사'); med(ul); rise('울산 동구', ul, 2015, 2024); rise('울산 동구', ul, 2015, 2023)
ul['r'] = xu['등록일자'].str[:4].astype(int); e = ul.copy(); e['y'] = e.r; e['ok'] = ~e.nb & e.p.between(1000, 100000)
print(' 등록 해별'); med(e); rise('울산 동구 등록 해', e, 2022, 2025); d = (ul.r - ul.y)[~ul.nb & ul.y.notna()]
print(f'  등록 해 − 출판년도 0~1년 {d.between(0, 1).sum():,}/{len(d):,} = {100 * d.between(0, 1).mean():.1f}%', d.value_counts().sort_index().head(8).to_dict())
xg, ga = load('15071671', 76406); ga['r'] = xg['구입년도'].astype(int); w = ga[~ga.nb & ga.y.notna()]; d = w.r - w.y
print(f'  구입년도 − 발행년 0~1년 {d.between(0, 1).sum():,}/{len(d):,} = {100 * d.between(0, 1).mean():.1f}% | 0년 {(d == 0).sum():,} 1년 {(d == 1).sum():,} 음수 {(d < 0).sum()} 5년 이상 {100 * (d >= 5).mean():.1f}%', {y: round(100 * d[w.r == y].between(0, 1).mean(), 1) for y in (2019, 2020)})


def rows(c):
    p = f'{R}/gov-lib-data/data/chongram-lib/list.csv'
    try: t = subprocess.check_output(['git', '-C', f'{R}/gov-lib-data', 'show', c + ':data/chongram-lib/list.csv'], stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        import hashlib; t = open(p, 'rb').read(); assert c == NEW and hashlib.sha256(t).hexdigest().startswith('58666288')
    r = list(csv.DictReader(io.StringIO(t.decode('utf-8-sig')))); f = 1000 if c == NEW else 1
    for x in r:
        x['i'] = x['instId'].strip(); m = [int(x[k]) for k in ('lbctCt', 'operBgtDataPhct', 'operBgtEtcOpct', 'bgtAmt')]
        assert sum(m[:3]) == m[3] and all(z % f == 0 for z in m); x['d'], x['b'], x['j'] = m[1] // f, m[3] // f, x['lbrryFndnMnbdNm']
    return r


o, n = rows(OLD), rows(NEW); C = collections.Counter; co, cn = C(x['i'] for x in o), C(x['i'] for x in n)
ids = {i for i in co if i and co[i] == cn[i] == 1}; O = {x['i']: x for x in o}; N = {x['i']: x for x in n}
P = [(O[i], N[i]) for i in sorted(ids)]; print('\n## 총람', len(o), len(n), '이음', len(P)); assert (len(o), len(n), len(P)) == (1271, 1296, 1140)
for k in 'db':
    v = np.array([b[k] / a[k] for a, b in P if a[k] and b[k]]); print(f'  단위 확인 {k}: 비(÷1000 뒤)의 1·5·25·50·75·95·99% ', np.round(np.percentile(v, [1, 5, 25, 50, 75, 95, 99]), 3), '0.1 아래', (v < .1).sum(), '10 위', (v > 10).sum())


def cnt(nm, L):
    V = [(a, b) for a, b in L if a > 0 and b > 0]; m = len(V); u = sum(b > a for a, b in V); s = sum(b == a for a, b in V); t = sum((a - b) * 10 > a for a, b in V)
    t2 = sum((b - a) * 10 > a for a, b in V)
    print(f'  {nm}: 쌍 {len(L)} 값 있음 {m} | 는 {u} ({100*u/m:.1f}%) 같음 {s} 준 {m-u-s} ({100*(m-u-s)/m:.1f}%) | 10% 넘게 준 {t} ({100*t/m:.1f}%) 10% 넘게 는 {t2} ({100*t2/m:.1f}%) | 비의 가운데 {np.median([b/a for a, b in V]):.4f} 합의 비 {sum(b for _, b in L)/sum(a for a, _ in L):.4f}'); return V


V = cnt('자료구입비 모두', [(a['d'], b['d']) for a, b in P]); cnt('예산 모두', [(a['b'], b['b']) for a, b in P])
for j in ('지자체', '교육청', '사립'): cnt('자료구입비 ' + j, [(a['d'], b['d']) for a, b in P if b['j'] == j])
print('  예산은 늘었는데 자료구입비는 준 관', sum(b['b'] > a['b'] and b['d'] < a['d'] for a, b in P if a['d'] and b['d'] and a['b'] and b['b']))
g = [C(), C()]; k = [C(), C()]
for h, r in enumerate((o, n)):
    for x in r: g[h][x['sggCd'], x['j']] += x['d']; k[h][x['sggCd'], x['j']] += 1
both = [z for z in g[0] if z in g[1]]; cnt('시군구×주체 묶음 합', [(g[0][z], g[1][z]) for z in both]); cnt('  줄 수 같은 묶음', [(g[0][z], g[1][z]) for z in both if k[0][z] == k[1][z]])
sh = lambda L: '·'.join(f'{100*z:.1f}' for z in np.percentile(L, [25, 50, 75]))
for nm, r in (('2023', o), ('2024', n)):
    for j in ('모두', '지자체', '교육청', '사립'):
        L = [x['d'] / x['b'] for x in r if x['b'] and j in ('모두', x['j'])]; print(f'  몫 {nm} {j} n={len(L)} 사분위 {sh(L)}%', '| 자료구입비 0', sum(x['d'] == 0 for x in r if x['b'] and j in ('모두', x['j'])))
L = [(a['d'] / a['b'], b['d'] / b['b']) for a, b in P if a['d'] and b['d']]; print('  이은 쌍 몫', sh([a for a, _ in L]), '→', sh([b for _, b in L]), '| 몫이 준 관', sum(b < a for a, b in L), '/', len(L))
B = [(a['d'], b['d']) for a, b in P if b['sggCd'] == '41190']; print('  부천 이은 줄', len(B), '/ 새 판', sum(x['sggCd'] == '41190' for x in n), '준 줄', sum(b < a for a, b in B), '는 줄', sum(b > a for a, b in B))
for t in (0, 1, 2, 2.5, 3, 3.5, 4, 5): print(f'  {t}% 이상 는 관', sum((b - a) * 1000 >= t * 10 * a and b > a for a, b in V), '/', len(V))
for nm, a, b, y in (('예산군 2014→2023', 13000, 15000, 9), ('부산 남구 2014→2024', 13000, 18000, 10), ('부산 남구 2015→2023', 11000, 17000, 8)):
    h = (b / a) ** (1 / y); print(f'  책값 한 해 평균 {nm} {100*(h-1):.2f}% → 그만큼 넘게 는 관', sum(d >= c * h for c, d in V), '/', len(V))
# 민감도: C069-04 의 주소 잇기 114쌍을 더함
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = [sys.argv[0], R]
import P069_주소잇기_1521 as J
T, _ = J.link([x for x in o if x['i'] not in ids], [x for x in n if x['i'] not in ids])
cnt('번호 + 주소로 이은 쌍', [(a['d'], b['d']) for a, b in P] + [(x['d'], y['d']) for x, y, _ in T])
print('  두 판 모든 줄 합의 비', round(sum(x['d'] for x in n) / sum(x['d'] for x in o), 4))
# 단위·뜻 확인: 국가도서관통계에서 만든 시군구 지표(2024년 결산 자료구입비, 천원)와 같은 곳의 수만 찍는다
S = {'충청북도': '충북', '충청남도': '충남', '전라북도': '전북', '전북특별자치도': '전북', '전라남도': '전남', '경상북도': '경북', '경상남도': '경남'}
G = C()
for x in n: w = x['instAddr'].split(); G[S.get(w[0], w[0][:2]), w[1]] += x['d']
I = [r for r in csv.DictReader(open(f'{R}/gov-lib-data/data/indicators/by_sigungu_2024.csv', encoding='utf-8-sig')) if r['지표id'] == 'acq_pc' and r['분자']]
K = [r for r in I if (r['시도'], r['시군구']) in G]; print('  시군구 합이 2024년 결산 자료구입비(천원)와 같은 곳', sum(float(r['분자']) == G[r['시도'], r['시군구']] for r in K), '/ 맞댄 곳', len(K), '/ 지표', len(I))
