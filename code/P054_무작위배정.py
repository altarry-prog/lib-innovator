#!/usr/bin/env python3
"""P054 — 지금의 휴관 요일 배정은 '같은 요일 이름표를 관끼리 섞은 것'들 가운데 몇 번째인가 (평일 20시 1.5km 밖 인구, 가장 나쁜 평일).

정의는 lab/board/P054/본추정_정의.md (계산 전에 적음). 잣대는 결과물 1호(code/P032_경계거리.py)의 하한과 같다.
쓰는 법: python3 code/P054_무작위배정.py <gov-lib-data> <admdongkor geojson> <CSV 폴더>
  (표준데이터 위치는 code/P044_둘째바퀴.py 의 CULTURE_STANDARD 환경변수) 좌표는 찍지 않는다.
"""
import sys, os, csv, json, gzip, itertools
import warnings; warnings.filterwarnings('ignore', category=DeprecationWarning)
import math
import numpy as np
from shapely import distance
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P044_둘째바퀴 import LBRRY, coord
from P044_휴관일풀기 import parse, sig_key
from P041_중복정리_D import dedup_D

G, ADM, OUT = sys.argv[1:4]
T, M, WD, SEED = 1500.0, 1200, '월화수목금', 54
CITY = ['창원시', '화성시', '성남시', '청주시', '부천시', '남양주시', '천안시', '전주시', '안산시', '평택시', '안양시', '김해시', '파주시', '시흥시',
        '수원시', '용인시', '고양시']
ROOM8 = {'상동', '원미', '한울빛', '송내', '오정', '별빛마루', '수주', '꿈여울'}   # 종합자료실이 평일 20시에 여는 관(C032-01)
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform


def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None


raw = [r for r in csv.DictReader(gzip.open(LBRRY, 'rt', encoding='utf-8-sig')) if r['LBRRY_SE'] == '공공도서관']
kept = dedup_D(raw)
print(f'공공도서관 {len(raw)}줄 → 규칙 D {len(kept)}줄')
nmk = lambda r: (sig_key(r), r['LBRRY_NM'].replace(' ', ''))
alt = {}
for r in raw:
    if coord(r) and (nmk(r) not in alt or r['REFERENCE_DATE'] > alt[nmk(r)]['REFERENCE_DATE']): alt[nmk(r)] = r
LIB = {}
for r in kept:
    k = sig_key(r)
    if k[1] not in CITY: continue
    c = coord(r) or (coord(alt[nmk(r)]) if nmk(r) in alt else None)
    if not c: print('좌표 없음(뺌):', k[1]); continue
    o, e = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM']); p = parse(r['CLOSE_DAY'])
    LIB.setdefault(k[1], []).append(dict(n=r['LBRRY_NM'].replace('도서관', ''), p=Point(tr(c[1], c[0])), at20=o is not None and e is not None and o <= M < e,
                                         every=frozenset(p['매주']) & set(WD), some=frozenset(p['일부주']) & set(WD)))

SG = list(csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')))
FEAT = json.load(open(ADM, encoding='utf-8'))['features']


def link(city):   # code/P049_전국밤빈틈.py link() 와 같은 규칙
    sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in SG if r['시군구'].split()[0] == city}
    gf = {str(f['properties']['adm_cd']): f for f in FEAT if str(f['properties'].get('sggnm', '')).startswith(city)}
    nm = lambda k: gf[k]['properties']['adm_nm'].split()[-1]
    L = {k: k for k in sg if k in gf and nm(k) == sg[k][0]}; used = set(L.values())
    free = {nm(k): k for k in gf if k not in used}
    for k in sg:
        if k not in L: L[k] = free.pop(sg[k][0])
    ks = sorted(L)
    return np.array([sg[k][1] for k in ks], np.int64), [transform(tr, shape(gf[L[k]]['geometry'])) for k in ks]


# 이름표는 월~금만 본다(토·일 휴관은 평일 빈틈과 무관 → 빈 이름표). '월+일' 과 '월' 은 같은 이름표.
def lab2closed(labels):   # 이름표 목록 -> n x 5 (참 = 그 요일 휴관)
    return np.array([[d in s for d in WD] for s in labels], bool)


def daygap(N, pop, op):
    """N: 동x관(1.5km 안), op: 판 x 관 x 5(그날 20시에 연다) -> 판 x 5 빈틈 인구"""
    out = np.empty((len(op), 5), np.int64); Nf = N.astype(np.float32)
    for s in range(0, len(op), 5000):
        o = op[s:s + 5000].astype(np.float32)
        cov = np.einsum('jn,pnd->pjd', Nf, o, optimize=True) > 0.5
        out[s:s + 5000] = np.einsum('pjd,j->pd', ~cov, pop)
    return out


def summ(W, w0):
    return dict(가짓수=len(W), 작은몫=100 * (W < w0).mean(), 같은몫=100 * (W == w0).mean(), 최소=int(W.min()), 하위5=int(np.percentile(W, 5)),
                중앙=int(np.median(W)), 평균=int(W.mean()), 최대=int(W.max()), 최소_가짓수=int((W == W.min()).sum()))


def show(t, s, w0):
    print(f'  {t}: 실제 {w0:,} · {s["가짓수"]:,}가지 중 더 작은 것 {s["작은몫"]:.2f}% · 같은 것 {s["같은몫"]:.2f}% · 최소 {s["최소"]:,}({s["최소_가짓수"]}가지) · 5% {s["하위5"]:,} · 중앙 {s["중앙"]:,} · 평균 {s["평균"]:,} · 최대 {s["최대"]:,}')


def multiset(labels):   # 이름표를 섞은 서로 다른 배정 모두 (종류 3 이하)
    kinds = sorted(set(labels), key=lambda x: (-labels.count(x), sorted(x))); n = len(labels); res = []
    def rec(left, i, cur):
        if i == len(kinds) - 1:
            a = cur.copy(); a[list(left)] = i; res.append(a); return
        for c in itertools.combinations(left, labels.count(kinds[i])):
            a = cur.copy(); a[list(c)] = i; rec([x for x in left if x not in c], i + 1, a)
    rec(list(range(n)), 0, np.zeros(n, np.int8))
    return kinds, np.array(res)


os.makedirs(OUT, exist_ok=True); rows = []
# ---------------- 부천 ----------------
pop, polys = link('부천시'); L = LIB['부천시']; n = len(L)
N = np.array([[distance(p, l['p']) <= T for l in L] for p in polys])
labels = [l['every'] for l in L]; assert n == 16 and not any(l['some'] for l in L) and pop.sum() == 785571
cnt = {}
for s in labels: cnt[''.join(sorted(s))] = cnt.get(''.join(sorted(s)), 0) + 1
kinds, A = multiset(labels); KC = lab2closed(kinds); C = KC[A]
bases = {'표준데이터 평일 운영시간': np.array([l['at20'] for l in L]), '종합자료실 시간': np.array([l['n'].strip() in ROOM8 for l in L])}
assert bases['종합자료실 시간'].sum() == 8
rng = np.random.default_rng(SEED)
for b, at in bases.items():
    C0 = lab2closed(labels); d0 = daygap(N, pop, (at[:, None] & ~C0)[None])[0]; w0 = int(d0.max())
    ev = np.where(at)[0]
    print(f'\n=== 부천 [{b}] 20시 여는 {at.sum()}관, 이름표 {cnt}, 여는 관의 이름표 {[ "".join(labels[i]) for i in ev]} ===\n  실제 요일별 빈틈 월~금: {d0.tolist()}')
    if b.startswith('표준'): assert d0.tolist() == [178230, 0, 0, 0, 115538]
    D = daygap(N, pop, at[None, :, None] & ~C); W = D.max(1)
    print('  화·수·목 빈틈이 배정마다 다른가(0 이어야):', int((D[:, 1:4] != d0[1:4]).sum()))
    print('  모두 월요일 휴관이면 섞은 값의 퍼짐(0 이어야):', int(np.ptp(daygap(N, pop, np.stack([(at[:, None] & ~lab2closed([frozenset('월')] * n)[rng.permutation(n)]) for _ in range(200)])).max(1))))
    s = summ(W, w0); show('(가) 요일만 섞기 16관', s, w0); rows.append(['부천시', b, '요일만(16관, 모두 셈)', w0, *s.values()])
    pm = np.array([rng.permutation(n) for _ in range(2000)]); wr = daygap(N, pop, at[None, :, None] & ~C0[pm]).max(1)
    show('    확인: 무작위 2,000번', summ(wr, w0), w0)
    ham = (C != C0[None]).any(2).sum(1)   # 요일이 바뀐 관 수(맞바꾸기 = 2관)
    print('    요일이 바뀐 관 수별 최소 W:', {int(h): int(W[ham == h].min()) for h in np.unique(ham)[:7]}, '· 최소값에 닿는 가장 적은 관 수', int(ham[W == W.min()].min()))
    sat = [i for i in range(n) if not labels[i]]; assert len(sat) == 1
    fx = W[~C[:, sat[0]].any(1)]; print(f'    토요일 휴관인 1관(20시 {"엶" if at[sat[0]] else "안 엶"})은 그대로 둘 때: {len(fx):,}가지 · 더 작은 것 {100*(fx < w0).mean():.2f}% · 최소 {int(fx.min()):,} · 중앙 {int(np.median(fx)):,}')
    for t in (1000., 1200., 2000.):   # 거리 잣대 민감도(계산 뒤에 더한 것)
        N2 = np.array([[distance(p, l['p']) <= t for l in L] for p in polys]); a0 = int(daygap(N2, pop, (at[:, None] & ~C0)[None]).max()); show(f'  (민감도 {t:.0f}m) 요일만', summ(daygap(N2, pop, at[None, :, None] & ~C).max(1), a0), a0)
    # 20시에 여는 관 가운데 월요일 휴관 수로 나눠 봄(설명용)
    mon = (C[:, :, 0] & at).sum(1); m0 = int((C0[:, 0] & at).sum())
    print(f'    여는 관 중 월 휴관 수(실제 {m0}):', {int(k): (int((mon == k).sum()), int(np.median(W[mon == k]))) for k in np.unique(mon)})
    k2, A2 = multiset([labels[i] for i in ev]); C2 = np.repeat(C0[None], len(A2), 0); C2[:, ev] = lab2closed(k2)[A2]
    s = summ(daygap(N, pop, at[None, :, None] & ~C2).max(1), w0); show('(가2) 20시 여는 관끼리만 섞기', s, w0); rows.append(['부천시', b, '요일만(20시 여는 관끼리, 모두 셈)', w0, *s.values()])
    E = np.zeros((0, n), bool); cs = list(itertools.combinations(range(n), int(at.sum()))); E = np.zeros((len(cs), n), bool)
    for i, c in enumerate(cs): E[i, list(c)] = True
    s = summ(daygap(N, pop, E[:, :, None] & ~C0[None]).max(1), w0); show('(나) 저녁 여는 관만 섞기', s, w0); rows.append(['부천시', b, '저녁만(모두 셈)', w0, *s.values()])
    al = daygap(N, pop, (np.ones(n, bool)[:, None] & ~C0)[None])[0]; print('  참고: 16관이 모두 20시에 열고 요일은 그대로면 월~금', al.tolist())
    nc = daygap(N, pop, np.repeat(at[None, :, None], 5, 2))[0]; print('  참고: 휴관이 없으면', nc.tolist())
    # 자유: 여는 관마다 월~금 하루씩 (비트표)
    e = len(ev); tab = np.array([pop[~(N[:, ev] & np.array([(x >> j) & 1 for j in range(e)], bool)).any(1)].sum() for x in range(1 << e)]); best = None; full = (1 << e) - 1
    for st in range(0, 5 ** e, 1 << 21):
        idx = np.arange(st, min(5 ** e, st + (1 << 21))); cl = np.zeros((5, len(idx)), np.int32); v = idx.copy()
        for j in range(e):
            q = v % 5; v //= 5
            for d in range(5): cl[d] |= (q == d).astype(np.int32) << j
        w = np.max([tab[full ^ cl[d]] for d in range(5)], 0).min(); best = w if best is None else min(best, w)
    print(f'  요일 분포까지 자유(월~금 5^{e}): 최소 {int(best):,}'); rows.append(['부천시', b, f'요일 분포 자유(5^{e})', w0, 5 ** e, '', '', int(best), '', '', '', '', ''])

# ---------------- 다른 시 ----------------
print('\n=== 17개 시 (배정이 30만 가지 이하면 모두 셈, 넘으면 무작위 20,000번 시드 54) ===')
for city in CITY:
    pop, polys = link(city); L = LIB[city]; n = len(L); at = np.array([l['at20'] for l in L])
    N = np.array([[distance(p, l['p']) <= T for l in L] for p in polys])
    for v in ('일부 주=안 쉼', '일부 주=늘 쉼'):
        C0 = lab2closed([l['every'] | (l['some'] if '늘' in v else frozenset()) for l in L])
        d0 = daygap(N, pop, (at[:, None] & ~C0)[None])[0]; w0 = int(d0.max()); rng = np.random.default_rng(SEED)
        lb = [''.join(d for d, c in zip(WD, r) if c) for r in C0]; ways = math.factorial(n)
        for x in set(lb): ways //= math.factorial(lb.count(x))
        if ways <= 300000: kk, AA = multiset([frozenset(x) for x in lb]); CC = lab2closed(kk)[AA]; how = '모두 셈'
        else: CC = C0[np.array([rng.permutation(n) for _ in range(20000)])]; how = '무작위 20,000번'
        W = daygap(N, pop, at[None, :, None] & ~CC).max(1); s = summ(W, w0)
        same = W.min() == W.max() == w0
        print(f'{city} [{v}] {n}관(20시 {at.sum()}, 일부 주 {sum(bool(l["some"]) for l in L)}) 요일별 {C0.sum(0).tolist()} · 인구 {pop.sum():,} · 실제 {100*w0/pop.sum():.2f}% ' + ('섞어도 안 바뀜' if same else ''))
        show('  ', s, w0)
        if same: s['작은몫'] = s['같은몫'] = ''
        rows.append([city, '표준데이터 평일 운영시간', f'요일만({how}) · {v}', w0, *s.values()])
for r in rows:
    for i in (5, 6):
        if isinstance(r[i], float): r[i] = f'{r[i]:.2f}'
with open(f'{OUT}/P054_섞은값_요약.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['시', '운영시간판', '섞은 것', '실제_가장나쁜평일_빈틈', '가짓수', '실제보다_작은_배정%', '실제와_같은_배정%', '최소', '하위5%', '중앙', '평균', '최대', '최소인_가짓수']); w.writerows(rows)
