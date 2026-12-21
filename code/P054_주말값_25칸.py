#!/usr/bin/env python3
"""P054 둘째 바퀴 — 가. 휴관 요일을 섞을 때 주말(토 14·토 18·일 14시) 빈틈이 치르는 값(부천)  나. 요일×몇째 주 25칸으로 섞기(17개 시).
정의는 lab/board/P054/둘째바퀴_정의.md (계산 전에 적음). 잣대·동 잇기·규칙 D 는 code/P054_무작위배정.py 의 앞부분('부천' 절 앞까지)을 그대로 실행해 쓴다.
쓰는 법: python3 code/P054_주말값_25칸.py <gov-lib-data> <admdongkor geojson> <CSV 폴더>   좌표·관별 줄 세우기는 찍지 않는다.
"""
import sys, os, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SRC = open(f'{HERE}/P054_무작위배정.py', encoding='utf-8').read().split("os.makedirs(OUT, exist_ok=True); rows = []")[0]
__file__ = f'{HERE}/P054_무작위배정.py'
exec(compile(SRC, __file__, 'exec'))   # raw·kept·alt·nmk·link·hm·parse·multiset·daygap·T·M·WD·SEED·CITY·ROOM8 …
from P044_휴관일풀기 import closed_on

ROW = {}
for r in kept:
    k = sig_key(r)
    if k[1] in CITY and (coord(r) or (nmk(r) in alt and coord(alt[nmk(r)]))): ROW.setdefault(k[1], []).append(r)   # LIB 과 같은 차례
assert all(len(ROW[c]) == len(LIB[c]) for c in CITY)

# ================= 가. 부천 주말 =================
pop, polys = link('부천시'); L = LIB['부천시']; R = ROW['부천시']; n = len(L); assert n == 16
N = np.array([[distance(p, l['p']) <= T for l in L] for p in polys])
bits = ((np.arange(1 << n)[:, None] >> np.arange(n)) & 1).astype(np.float32)
TAB = ((bits @ N.T.astype(np.float32)) < 0.5).astype(np.int64) @ pop      # 여는 관 묶음(비트) -> 빈틈 인구
mask = lambda b: int(sum(1 << i for i in range(n) if b[i]))
full7 = [frozenset(parse(r['CLOSE_DAY'])['매주']) for r in R]
sat0 = [i for i in range(n) if '토' in full7[i]]; sun0 = tuple(i for i in range(n) if '일' in full7[i]); fri0 = tuple(i for i in range(n) if '금' in full7[i])
assert len(sat0) == 1 and len(sun0) == 2 and len(fri0) == 5; sat0 = sat0[0]
rng_open = lambda o, e, m: o is not None and e is not None and o <= m < e


def hours_std():
    wk = [(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])) for r in R]
    sa = [(hm(r['SAT_OPER_OPER_OPEN_HHMM']), hm(r['SAT_OPER_CLOSE_HHMM'])) for r in R]
    su = [(hm(r['HOLIDAY_OPER_OPEN_HHMM']), hm(r['HOLIDAY_CLOSE_OPEN_HHMM'])) for r in R]
    return wk, sa, su


def hours_room():
    t = {r['도서관'].replace('도서관', ''): r for r in csv.DictReader(open(f'{HERE}/../lab/board/P032/P032_관별_시간표.csv', encoding='utf-8-sig')) if r['운영시간판'] == '자료실(누리집)'}
    f = lambda s: (None, None) if s == '휴관' else tuple(hm(x) for x in s.split('-'))
    q = [t[l['n'].strip()] for l in L]
    return [f(x['수']) for x in q], [f(x['토']) for x in q], [f(x['일']) for x in q]


for name, (wk, sa, su) in {'표준데이터 시간': hours_std(), '종합자료실 시간': hours_room()}.items():
    sa = [wk[i] if i == sat0 else sa[i] for i in range(n)]; su = [(540, 1020) if i in sun0 else su[i] for i in range(n)]   # 가정(정의 글)
    at = mask([rng_open(*x, M) for x in wk]); s14 = mask([rng_open(*x, 840) for x in sa]); s18 = mask([rng_open(*x, 1080) for x in sa]); u14 = mask([rng_open(*x, 840) for x in su])
    ALL = (1 << n) - 1; lab0 = ['토' if i == sat0 else '금' if i in fri0 else '월' for i in range(n)]
    F = {}
    for s in range(n):   # 토 휴관 관 s, 금 5관 -> W
        rest = [i for i in range(n) if i != s]
        for c in itertools.combinations(rest, 5):
            f = sum(1 << i for i in c); mo = ALL ^ f ^ (1 << s)
            F[(s, f)] = max(int(TAB[at & ~mo]), int(TAB[at & ~f]), int(TAB[at]))   # 월 / 금 / 화~목
    S14 = [int(TAB[s14 & ~(1 << s)]) for s in range(n)]; S18 = [int(TAB[s18 & ~(1 << s)]) for s in range(n)]
    U = {c: int(TAB[u14 & ~((1 << c[0]) | (1 << c[1]))]) for c in itertools.combinations(range(n), 2)}
    f0 = sum(1 << i for i in fri0); w0 = F[(sat0, f0)]; now = (S14[sat0], S18[sat0], U[sun0])
    print(f'\n=== 가. 부천 [{name}] 지금 W {w0:,} · 토14·토18·일14 = {now} · 배정 {len(F):,}×45 = {len(F)*45:,}')
    if name.startswith('표준'): assert w0 == 178230 and now == (0, 55015, 0) and at.bit_count() == 11
    else: assert w0 == 372567 and now == (0, 592287, 0)
    fx = {f: w for (s, f), w in F.items() if s == sat0}; v = np.array(list(fx.values())); mn = v.min()
    moved = lambda f: (f ^ f0).bit_count()
    print(f'  [본 추정] 주말 그대로 {len(v):,}가지: 지금보다 작은 {100*(v<w0).mean():.2f}% ({(v<w0).sum()}) · 같은 {100*(v==w0).mean():.2f}% ({(v==w0).sum()}) · 중앙 {int(np.median(v)):,} · 최소 {mn:,} ({(v==mn).sum()}가지, 바뀌는 관 가장 적게 {min(moved(f) for f, w in fx.items() if w == mn)})')
    print('    0 시험: 주말 그대로 판의 주말 값 = 지금 (토·일 휴관이 같으므로) 다른 횟수', sum((S14[sat0], S18[sat0], U[sun0]) != now for _ in fx))
    lo = min(F.values()); best = [(s, f) for (s, f), w in F.items() if w == lo]
    ss = [s for s, f in best]
    print(f'  최소 W {lo:,} 배정 {len(best)}가지(일 휴관 짝 빼고) · 토 휴관이 지금 관인 것 {sum(s == sat0 for s in ss)} · 토 휴관이 20시 여는 관인 것 {sum(at >> s & 1 for s in ss)} · 토 휴관 관의 가짓수 {len(set(ss))}')
    for t, a in (('토14', S14), ('토18', S18)):
        q = np.array([a[s] for s in ss]); print(f'    {t}: 최소 {q.min():,} · 중앙 {int(np.median(q)):,} · 최대 {q.max():,} · 지금보다 큰 배정 {int((q > a[sat0]).sum())}/{len(q)} · 값 {sorted(set(q.tolist()))}')
    prs = lambda s, f: [U[c] for c in U if not ((f | 1 << s) >> c[0] & 1) and not ((f | 1 << s) >> c[1] & 1)]
    q = np.array([x for s, f in best for x in prs(s, f)]); assert len(q) == 45 * len(best)
    print(f'    일14(일 휴관 2관을 월 휴관 10관 안에서 고르는 45짝까지 {len(q):,}가지): 최소 {q.min():,} · 중앙 {int(np.median(q)):,} · 최대 {q.max():,} · 0 인 것 {100*(q==0).mean():.1f}%')
    ok = {(s, f): w for (s, f), w in F.items() if S14[s] <= now[0] and S18[s] <= now[1] and min(prs(s, f)) <= now[2]}
    m2 = min(ok.values()); b2 = [k for k, w in ok.items() if w == m2]
    print(f'  주말 셋이 지금보다 안 나빠지는 배정 가운데 최소 W {m2:,} ({len(b2)}가지, 토 휴관이 지금 관인 것 {sum(s == sat0 for s, f in b2)}) · 토14·18 이 지금 이하인 토 휴관 관 수 {sum(S14[s] <= now[0] and S18[s] <= now[1] for s in range(n))}/16')
    print(f'    그 배정에서 요일이 바뀌는 관이 가장 적은 것 {min(sum(lab0[i] != ('토' if i == s else '금' if f >> i & 1 else '월') for i in range(n)) for s, f in b2)}관')
    # (계산 뒤에 더한 것) 토 20시, 그리고 지금 토요일에 쉬는 관이 토요일에 17시까지만 연다고 치면
    s20 = mask([rng_open(*x, M) for x in sa]); s18b = s18 & ~(1 << sat0)
    print(f'    [더한 것] 토20: 지금 {int(TAB[s20 & ~(1 << sat0)]):,} → 최소 W 배정 {sorted(set(int(TAB[s20 & ~(1 << s)]) for s in ss))} · 토18(가정을 17시 폐관으로 바꾸면): 지금 {int(TAB[s18b]):,} → {sorted(set(int(TAB[s18b & ~(1 << s)]) for s in ss))}')
    n20 = int(TAB[s20 & ~(1 << sat0)]); o3 = {k: w for k, w in ok.items() if int(TAB[s20 & ~(1 << k[0])]) <= n20}
    chg = lambda s, f: sum(lab0[i] != ('토' if i == s else '금' if f >> i & 1 else '월') for i in range(n)); m3 = min(o3.values())
    print(f'    [더한 것] 토14·토18·토20·일14 넷 다 지금 이하인 배정의 최소 W {m3:,} · 바뀌는 관 가장 적게 {min(chg(*k) for k, w in o3.items() if w == m3)}관')
    # 토 휴관 관을 어디로 옮기든: 토18 값의 갈래
    print('    토 휴관을 옮길 때 토18 값 갈래(값: 관 수)', {x: S18.count(x) for x in sorted(set(S18))}, '· 토14', {x: S14.count(x) for x in sorted(set(S14))})

# ================= 나. 25칸 =================
def table(p, how):
    q = p
    if how == '마지막=4주': q = dict(p, 주={d: (w if w is None else {4 if x == 'L' else x for x in w}) for d, w in p['주'].items()})
    un = how == '주모름=쉼'
    return tuple(bool(c) if (c := closed_on(q, d, w)) is not None else un for d in WD for w in range(1, 6))


def gaps(N, pop, op):   # op: 판 x 관 x 칸 -> 판 x 칸
    out = []; Nf = N.astype(np.float32)
    for s in range(0, len(op), 4000): out.append(np.einsum('pjd,j->pd', np.matmul(Nf[None], op[s:s + 4000].astype(np.float32)) < 0.5, pop))
    return np.concatenate(out)


print('\n=== 나. 25칸으로 섞기 ===')
old = {}
for r in csv.DictReader(open(f'{HERE}/../lab/board/P054/P054_섞은값_요약.csv', encoding='utf-8-sig')):
    if '일부 주=안 쉼' in r['섞은 것']: old[r['시']] = (int(r['실제_가장나쁜평일_빈틈']), r['실제보다_작은_배정%'])
out = []
for city in CITY:
    pop, polys = link(city); L = LIB[city]; n = len(L); at = np.array([l['at20'] for l in L]); tot = int(pop.sum())
    N = np.array([[distance(p, l['p']) <= T for l in L] for p in polys]); P = [parse(r['CLOSE_DAY']) for r in ROW[city]]
    npart = sum(bool(l['some']) for l in L); part20 = sum(bool(l['some']) and l['at20'] for l in L)
    unk = sum(any(closed_on(p, d, 1) is None for d in WD) for p in P); last = sum(any(w and 'L' in w for d, w in p['주'].items() if d in WD) for p in P)
    rec = dict(시=city, 관수=n, 일부주_관=npart, 주모름_관=unk, 마지막주_관=last)
    for how in ('본', '마지막=4주', '주모름=쉼'):
        lb = [table(p, how) for p in P]; kinds = sorted(set(lb), key=lambda x: (-lb.count(x), x)); ways = math.factorial(n)
        for x in kinds: ways //= math.factorial(lb.count(x))
        K = np.array(kinds, bool); idx0 = np.array([kinds.index(x) for x in lb]); cols, inv = np.unique(K, axis=1, return_inverse=True); inv = np.asarray(inv).ravel()
        if ways <= 300000: _, A = multiset([frozenset([i]) for i in idx0]); kk = _; A = np.array([list(x)[0] for x in kk])[A]; assert len(A) == ways; m = '모두 셈'
        else: rng = np.random.default_rng(SEED); A = idx0[np.array([rng.permutation(n) for _ in range(20000)])]; m = '무작위 20,000번'
        g0 = gaps(N, pop, (at[:, None] & ~cols[idx0])[None])[0][inv]; g = gaps(N, pop, at[None, :, None] & ~cols[A])
        cnt = np.bincount(inv, minlength=cols.shape[1])
        for z, w0, W in (('W25', int(g0.max()), g.max(1)), ('평균', int(g0.sum()), g @ cnt)):
            lt, eq = 100 * (W < w0).mean(), 100 * (W == w0).mean(); flat = W.min() == W.max()
            if how == '본' or npart: print(f'{city} [{how}·{z}] {n}관 일부주 {npart}(20시 여는 {part20}) 주모름 {unk} 마지막주 {last} · {len(A):,}가지({m}) · 지금 {w0 if z == "W25" else w0/25:,.0f} ({100*w0/tot/(1 if z=="W25" else 25):.2f}%) · 작은 {lt:.2f} · 같은 {eq:.2f} · 가운데자리 {lt+eq/2:.2f}' + (' · 섞어도 안 바뀜' if flat else ''))
            rec[f'{how}_{z}_작은%'], rec[f'{how}_{z}_같은%'], rec[f'{how}_{z}_가운데자리'] = ('', '', '안 바뀜') if flat else (f'{lt:.2f}', f'{eq:.2f}', f'{lt+eq/2:.2f}')
            if how == '본' and z == 'W25' and npart == 0: d = abs(float(old[city][1]) - round(lt, 2)); print('   0 시험(C054-03 과 차이):', round(d, 2)); assert w0 == old[city][0]
    # (계산 뒤에 더한 것) ㄱ 20시에 여는 관끼리만 섞기  ㄴ 거리 1.0·2.0km  ㄷ 창원만 40만 번(씨앗 55)
    lb = [table(p, '본') for p in P]; ev = np.where(at)[0]; X = np.array(lb, bool); cols, inv = np.unique(X, axis=1, return_inverse=True); inv = np.asarray(inv).ravel(); cnt = np.bincount(inv, minlength=cols.shape[1])
    def pos(N, pm, z='W25'):
        a = N.astype(np.float32); g0 = gaps(N, pop, (at[:, None] & ~cols)[None]); r = []
        fn = (lambda g: g.max(1)) if z == 'W25' else (lambda g: g @ cnt); w0 = fn(g0)[0]
        W = np.concatenate([fn(gaps(N, pop, at[None, :, None] & ~cols[pm[i:i + 20000]])) for i in range(0, len(pm), 20000)])
        return '안 바뀜' if W.min() == W.max() else round(float(100 * ((W < w0).mean() + (W == w0).mean() / 2)), 2)
    rng = np.random.default_rng(SEED); pa = np.array([rng.permutation(n) for _ in range(20000)]); pe = np.tile(np.arange(n), (20000, 1)); pe[:, ev] = ev[np.array([rng.permutation(len(ev)) for _ in range(20000)])]
    N1, N2 = [np.array([[distance(p, l['p']) <= t for l in L] for p in polys]) for t in (1000., 2000.)]
    ex = dict(여는관끼리_W25=pos(N, pe), 여는관끼리_평균=pos(N, pe, '평균'), 거리1km_W25=pos(N1, pa), 거리2km_W25=pos(N2, pa)); print('   [더한 것, 20,000번 가운데자리]', ex)
    rec.update({'더한것_' + k: v for k, v in ex.items()})
    if city == '창원시': rng = np.random.default_rng(55); print('   창원 40만 번:', pos(N, np.array([rng.permutation(n) for _ in range(400000)])), '· 서로 다른 배정', math.factorial(n) // math.prod(math.factorial(lb.count(x)) for x in set(lb)))
    out.append(rec)
os.makedirs(OUT, exist_ok=True)
with open(f'{OUT}/P054_25칸_섞기.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
