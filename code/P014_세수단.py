#!/usr/bin/env python3
"""P014 (12-22 03시 연구원) 평일 밤 빈틈을 줄이는 세 수단 한 표 + 점 격자 민감도.

잣대는 결과물 1호(lab/results/P032/)·C032-03·C014-20 과 같다:
  동      : vuski/admdongkor ver20261001 행정동 다각형 중 adm_cd 가 SGIS emd_2025.csv 부천 37동 코드와 같은 것
  도서관  : 전국도서관표준데이터 LBRRY_SE='공공도서관', RDNMADR 이 '경기도 부천시'로 시작하는 16줄 LONGITUDE/LATITUDE
  좌표    : EPSG:4326 → EPSG:5179 (pyproj always_xy)
  여는 관 : 정기휴관 요일(CLOSE_DAY 를 '국가지정공휴일' 앞에서 자르고 '+' 로 나눈 한 글자 요일)이 아니고 개관 ≤ 20:00 < 폐관
            열람실판 = 표준데이터 WEEKDAY_OPER 칸, 자료실판 = C032-01 누리집 종합자료실 시간(BCL_WK)
  하한(그날) : 그날 여는 관(과 새 분관 점)까지 동 다각형 최단거리(shapely distance, 안쪽 포함)가 모두 > 1,500m 인 동의 인구 합
  상한(그날) : 동 다각형 − ∪ 1.5km 원(buffer quad_segs=256) 넓이 > 1㎡ 인 동의 인구 합
  추정(그날) : Σ 동 인구 × 남은 넓이 / 동 넓이 (면적 균등 가정)
  가장 나쁜 날: 월·화·수·목·금 20시 값 중 최대. 하한·추정·상한 각각 따로 최대를 잡는다(화=수=목).
수단:
  (가) 휴관 요일 바꾸기 = C032-04: 화 20시에 여는 관(열람실 11·자료실 8)의 정기휴관을 월/금 안에서 모든 조합(2^n).
       관 j 가 금 휴관이면 월에 열고 금에 닫음, 월 휴관이면 그 반대. 화~목에는 모두 연다. 나머지 관은 평일 20시에 닫혀 있음(바꿔도 그대로).
       고르는 법: ① 가장 나쁜 날 하한 최소 ② 바꾼 관 수 최소 ③ 가장 나쁜 날 추정 최소.
  (나) 분관 1곳 = C014-20: 월~금 20시 모두 여는 새 점 하나(가정). 후보점 = EPSG:5179 좌표가 (원점 + 간격 배수)인 점 중 부천 37동 다각형 안(contains).
       기본 간격 50m 원점 (0,0). 고르는 법: ① 가장 나쁜 날 하한 최소 ② 가장 나쁜 날 추정 최소 ③ 점 번호 앞.
  (다) 둘 다 : 분관 먼저(나의 하한 최소 점들 각각에서 휴관 2^n 최선) / 휴관 먼저(가의 최소 바꿈 최선 조합들 각각에서 분관 점 최선) /
       함께(2^n × 후보점 전수, 하한 기준). 같은 하한을 내는 (조합, 점) 중 바꾼 관 수 최소, 그다음 추정 최소(정확히 잼, 최대 MAXEX 쌍까지).
  민감도: (나)만 간격 50m 원점 (0,0)(25,0)(0,25)(25,25), 간격 40m·100m 원점 (0,0).
쓰는 법: python3 -I code/P014_세수단.py <gov-lib-data> <lbrry latest.csv.gz> <geojson> [CSV 폴더 또는 -] [간격,원점x,원점y 기본 50,0,0]
좌표는 찍지 않는다(동 이름만).
"""
import sys, os, csv, json, gzip
import warnings; warnings.filterwarnings('ignore')
import numpy as np, shapely
from shapely.geometry import shape, Point
from shapely.ops import transform, unary_union
from pyproj import Transformer

G, LB, ADM = sys.argv[1:4]
OUTDIR = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != '-' else None
GRID = tuple(float(v) for v in sys.argv[5].split(',')) if len(sys.argv) > 5 else (50.0, 0.0, 0.0)   # 수단 계산용 후보점 격자: 간격,원점x,원점y
T = 1500.0; DAYS = '월화수목금토일'; QS = 256; MAXEX = 300
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {}
for f in json.load(open(ADM))['features']:
    k = str(f['properties'].get('adm_cd', ''))
    if k in sg: geo[k] = transform(tr, shape(f['geometry']))
assert len(geo) == 37 == len(sg)
keys = sorted(geo); POLY = [geo[k] for k in keys]; AREA = np.array([p.area for p in POLY])
POP = np.array([sg[k][1] for k in keys], dtype=float); DN = [sg[k][0] for k in keys]
PA = np.array(POLY, dtype=object)
def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None
def closed_days(s): return {t for t in s.split('국가지정공휴일')[0].split('+') if t in DAYS and len(t) == 1}
libs = []
for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')):
    if r['LBRRY_SE'] == '공공도서관' and r['RDNMADR'].startswith('경기도 부천시'):
        libs.append(dict(name=r['LBRRY_NM'], short=r['LBRRY_NM'].replace('도서관', ''), p=Point(tr(float(r['LONGITUDE']), float(r['LATITUDE']))),
                         wk=(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])), close=closed_days(r['CLOSE_DAY'])))
assert len(libs) == 16
H = lambda a, b: (a * 60, b * 60)
BCL_WK = {**{n: H(9, 22) for n in ['상동', '원미', '한울빛', '송내', '오정', '별빛마루', '수주']},
          **{n: H(9, 18) for n in ['심곡', '책마루', '동화', '꿈빛', '북부', '역곡']},
          '꿈여울': H(9, 21), '도당': H(10, 19), '역곡밝은': H(10, 19)}
def open_at(basis, L, d, m=1200):
    if d in L['close']: return False
    o, c = L['wk'] if basis == '열람실(표준)' else BCL_WK[L['short']]
    return o is not None and c is not None and o != c and o <= m < c
D0 = np.array([[p.distance(L['p']) for L in libs] for p in POLY])
BUF = [L['p'].buffer(T, quad_segs=QS) for L in libs]
_uc = {}
def lib_union(idx):
    k = tuple(idx)
    if k not in _uc: _uc[k] = unary_union([BUF[i] for i in idx]) if idx else None
    return _uc[k]
def exact(idx, P=None):
    """→ (하한 bool, 하한 인구, 추정, 상한 인구)"""
    d = D0[:, idx].min(axis=1) if idx else np.full(37, np.inf)
    U = lib_union(idx)
    if P is not None:
        d = np.minimum(d, np.array([p.distance(P) for p in POLY])); B = P.buffer(T, quad_segs=QS)
        U = B if U is None else U.union(B)
    oa = np.array([POLY[j].difference(U).area if (U is not None and d[j] <= T) else AREA[j] for j in range(37)])
    lo = d > T
    return lo, int(POP[lo].sum()), float((oa / AREA * POP).sum()), int(POP[oa > 1.0].sum())

def grid(g, ox, oy):
    CITY = unary_union(POLY); x0, y0, x1, y1 = CITY.bounds
    xs = np.arange(np.ceil((x0 - ox) / g) * g + ox, x1, g); ys = np.arange(np.ceil((y0 - oy) / g) * g + oy, y1, g)
    X, Y = np.meshgrid(xs, ys); X, Y = X.ravel(), Y.ravel(); CD = np.full(len(X), -1)
    for j, p in enumerate(POLY):
        m = shapely.contains_xy(p, X, Y); CD[m & (CD < 0)] = j
    k = CD >= 0; X, Y, CD = X[k], Y[k], CD[k]
    DP = shapely.distance(PA[None, :], shapely.points(X, Y)[:, None])
    return X, Y, CD, (DP <= T)

def lo_vec(idx): return (D0[:, idx].min(axis=1) > T) if idx else np.ones(37, bool)

X, Y, CD, COV = grid(*GRID)
COVf = COV.astype(np.float64)
print(f'[준비] 후보점 간격 {GRID[0]:g}m 원점({GRID[1]:g},{GRID[2]:g}) {len(X):,}')

# ---- (12-22 04시 추가) 낮·밤 함께 보기: 여섯째 인자 '낮밤' 이면 이것만 하고 끝낸다 ----
#  낮 덮임 D(p) = 평소(16곳 모두, 시각 안 봄) 1.5km 밖 추정 인구 중 새 점 p 의 1.5km 안에 드는 몫.
#     고를 때는 C014-19 의 20m 칸 근사(남은 조각을 EPSG:5179 20m 칸, 칸 중심 조각 안, 칸 값=동 인구/동 넓이×400㎡, 칸 중심 ≤1,500m),
#     고른 점의 값은 exact()(quad_segs=256 원 합집합, 면적 균등)로 다시 잰다.
#  밤 덮임 N(p) = 지금 가장 나쁜 날(월~금 20시) 하한 − 새 점을 더한 가장 나쁜 날 하한 (C014-20 정의).
#  함께 점수 S_w(p) = w·D(p)/max D + (1−w)·N(p)/max N. 본 추정 w=0.5. 같으면 D 큰 것, 그다음 점 순서.
#  w 를 0~1 로 0.001 씩 움직여 1위 점이 든 동이 바뀌는 곳을 찾고, 바뀌는 두 점 사이 정확한 문턱을 식으로 잰다.
if len(sys.argv) > 6 and sys.argv[6] == '낮밤':
    print(f'[인구] SGIS 2025 부천 37동 합 {int(POP.sum()):,}')
    ALL = list(range(16)); U16 = lib_union(ALL)
    cx, cy, cw, cd = [], [], [], []
    for j, p in enumerate(POLY):
        r = p.difference(U16)
        if r.area <= 1: continue
        x0, y0, x1, y1 = r.bounds
        XX, YY = np.meshgrid(np.arange(np.floor(x0 / 20) * 20 + 10, x1, 20), np.arange(np.floor(y0 / 20) * 20 + 10, y1, 20))
        XX, YY = XX.ravel(), YY.ravel(); m = shapely.contains_xy(r, XX, YY)
        cx += list(XX[m]); cy += list(YY[m]); cw += [POP[j] / AREA[j] * 400] * int(m.sum()); cd += [j] * int(m.sum())
    cx, cy, cw = map(np.array, (cx, cy, cw))
    e16 = exact(ALL)
    print(f'[낮 평소] 16곳 1.5km 밖 추정 {e16[2]:,.0f} (C014-14: 49,219) · 칸 {len(cx):,} 칸 합 {cw.sum():,.0f} (C014-19: 49,241)')
    D = np.zeros(len(X))
    for s in range(0, len(X), 500):
        d2 = (X[s:s+500, None] - cx[None]) ** 2 + (Y[s:s+500, None] - cy[None]) ** 2
        D[s:s+500] = ((d2 <= T * T) * cw[None]).sum(1)
    def D_exact(p): return e16[2] - exact(ALL, Point(X[p], Y[p]))[2]
    RES = []
    for basis in ('열람실(표준)', '자료실(누리집)'):
        LO = {d: lo_vec([i for i, L in enumerate(libs) if open_at(basis, L, d)]) for d in '월화금'}
        W0 = max(int(LO[d] @ POP) for d in LO)
        W = np.max(np.stack([(LO[d][None] & ~COV) @ POP for d in '월화금']), axis=0)
        N = W0 - W
        Dm, Nm = D.max(), N.max(); pd_, pn_ = int(np.argmax(D)), None
        # 밤 최적: N 최대 중 D 최대
        hn = np.where(N == Nm)[0]; pn_ = int(hn[np.argmax(D[hn])])
        def best(w):
            Sc = w * D / Dm + (1 - w) * N / Nm; mx = Sc.max(); c = np.where(Sc >= mx - 1e-12)[0]
            return int(c[np.argmax(D[c])])
        p5 = best(0.5)
        print(f'\n===== {basis} · 밤 = 평일 20시 · 지금 가장 나쁜 날 하한 {W0:,}')
        for lab, p in (('낮 최적', pd_), ('밤 최적', pn_), ('함께 w=0.5', p5)):
            de = D_exact(p)
            print(f'  {lab}: {DN[CD[p]]} · 낮 덮임 칸 {D[p]:,.0f}(정확 {de:,.0f}) = 낮 최댓값의 {D[p]/Dm*100:.1f}% · 밤 하한 {int(W[p]):,} (덮임 {int(N[p]):,} = 밤 최댓값의 {N[p]/Nm*100:.1f}%)')
            RES.append([basis, lab, DN[CD[p]], round(D[p]), round(de), round(D[p] / Dm * 100, 1), int(W[p]), int(N[p]), round(N[p] / Nm * 100, 1)])
        # 같은 S(0.5) 최댓값을 내는 점들이 든 동
        S5 = 0.5 * D / Dm + 0.5 * N / Nm; t5 = np.argsort(-S5)[:2000]
        top = {}
        for p in t5:
            j = DN[CD[p]]
            if j not in top: top[j] = (round(S5[p], 4), round(D[p]), int(N[p]))
            if len(top) == 6: break
        print('  w=0.5 동별 최고 점수 상위 6동:', ' · '.join(f'{k} {v[0]}(낮 {v[1]:,}·밤 {v[2]:,})' for k, v in top.items()))
        # 문턱
        prev = None; segs = []
        for w in np.round(np.arange(0, 1.0001, 0.001), 3):
            p = best(w)
            if prev is None or p != prev[1]:
                if prev is not None:
                    a, b = prev[1], p   # 두 점 점수가 같아지는 w: w(Da-Db)/Dm + (1-w)(Na-Nb)/Nm = 0
                    dA = (D[a] - D[b]) / Dm; nA = (N[a] - N[b]) / Nm
                    wx = nA / (nA - dA) if nA != dA else float('nan')
                    segs.append((round(float(wx), 4), DN[CD[a]], DN[CD[b]], round(D[b]), int(N[b])))
                prev = (w, p)
        print(f'  w=0 에서 1위: {DN[CD[best(0.0)]]} · 바뀌는 곳: ' + ' | '.join(f'w={s[0]} {s[1]}→{s[2]}(낮 {s[3]:,}·밤 {s[4]:,})' for s in segs))
        RES.append([basis, '문턱', ' | '.join(f'w={s[0]}:{s[1]}→{s[2]}' for s in segs), '', '', '', '', '', ''])
    if OUTDIR:
        os.makedirs(OUTDIR, exist_ok=True)
        w_ = csv.writer(open(f'{OUTDIR}/P014_낮밤_한장.csv', 'w', encoding='utf-8-sig', newline=''))
        w_.writerow(['운영시간판', '고르는 법', '점이 든 동', '낮덮임_칸근사', '낮덮임_정확', '낮_최댓값대비%', '밤_가장나쁜날하한', '밤덮임', '밤_최댓값대비%']); w_.writerows(RES)
        print('CSV 씀:', OUTDIR)
    sys.exit(0)
OUT = []; SENS = []; DONGS = []

def worst3(per):  # per: {'월','화','금'} → exact tuple
    return max(per[d][1] for d in per), max(per[d][2] for d in per), max(per[d][3] for d in per)

for basis in ('열람실(표준)', '자료실(누리집)'):
    E = [i for i, L in enumerate(libs) if open_at(basis, L, '화')]; n = len(E); ev = [libs[i]['short'] for i in E]
    cur = ['월' if '월' in libs[i]['close'] else '금' for i in E]
    acur = sum(1 << j for j in range(n) if cur[j] == '금')   # 비트 1 = 금 휴관 = 월에 연다
    FULL = (1 << n) - 1
    def sets(s): return {'월': [E[j] for j in range(n) if s >> j & 1], '화': list(E), '금': [E[j] for j in range(n) if not s >> j & 1]}
    # 지금 열려 있는 집합이 지금 시간표와 같은지 확인
    for d in '월화금': assert sorted(sets(acur)[d]) == [i for i, L in enumerate(libs) if open_at(basis, L, d)], (basis, d)
    S = np.arange(1 << n)
    LOm = np.array([lo_vec(sets(s)['월']) for s in S]); LOf = np.array([lo_vec(sets(s)['금']) for s in S]); LOt = lo_vec(E)
    ham = np.array([bin(s ^ acur).count('1') for s in S])
    LBm0 = LOm @ POP; LBf0 = LOf @ POP; LBt0 = LOt @ POP
    def ex3(s, P=None):
        st = sets(s); return {d: exact(st[d], P) for d in '월화금'}
    def chg(s): return ', '.join(f'{ev[j]}→{"금" if s >> j & 1 else "월"}휴관' for j in range(n) if (s >> j & 1) != (acur >> j & 1)) or '바꿈 없음'
    def pick(cands):  # cands: list of (s, p or -1) 하한 같음 → 바꾼 관 최소, 추정 최소
        km = min(ham[s] for s, p in cands); cc = [c for c in cands if ham[c[0]] == km]
        best = None; ests = []
        for s, p in cc[:MAXEX]:
            per = ex3(s, None if p < 0 else Point(X[p], Y[p])); w = worst3(per); ests.append(w[1])
            if best is None or w[1] < best[1][1]: best = ((s, p), w, per)
        return best, km, len(cc), (min(ests), max(ests))
    print(f'\n===== {basis} · 평일 20시 · 바꿀 수 있는 관 {n}: ' + ' '.join(f'{e}({c}휴)' for e, c in zip(ev, cur)))
    # 지금
    per0 = ex3(acur); w0 = worst3(per0)
    print(f'[지금] 가장 나쁜 날 하한 {w0[0]:,} · 추정 {round(w0[1]):,} · 상한 {w0[2]:,} | 월 {per0["월"][1]:,} 화~목 {per0["화"][1]:,} 금 {per0["금"][1]:,}')
    OUT.append([basis, '지금', '', w0[0], round(w0[1]), w0[2], per0['월'][1], per0['화'][1], per0['금'][1], 0, '', '', ''])
    # (가)
    Wa = np.maximum(np.maximum(LBm0, LBf0), LBt0); ba = Wa.min()
    best, km, nc, er = pick([(int(s), -1) for s in np.where(Wa == ba)[0]])
    (sa, _), wa, pera = best
    print(f'[가 휴관 바꾸기] 하한 최소 {int(ba):,} ({int((Wa == ba).sum())}조합, 최소 {km}관 바꿈 {nc}조합 · 그중 추정 {round(er[0]):,}~{round(er[1]):,}) → 고른 것 {chg(sa)}: 추정 {round(wa[1]):,} 상한 {wa[2]:,} | 월 {pera["월"][1]:,} 화~목 {pera["화"][1]:,} 금 {pera["금"][1]:,}')
    OUT.append([basis, '(가) 휴관 바꾸기', chg(sa), wa[0], round(wa[1]), wa[2], pera['월'][1], pera['화'][1], pera['금'][1], km, '', f'{int((Wa == ba).sum())}', f'{round(er[0])}~{round(er[1])}'])
    # (나) 분관만 (지금 휴관)
    def lb_pts(s):
        m = LBm0[s] - (COVf @ (LOm[s] * POP)); f = LBf0[s] - (COVf @ (LOf[s] * POP)); t = LBt0 - (COVf @ (LOt * POP))
        return np.round(m), np.round(t), np.round(f)
    m_, t_, f_ = lb_pts(acur); Wb = np.maximum(np.maximum(m_, t_), f_); bb = Wb.min(); hb = np.where(Wb == bb)[0]
    best, _, _, er = pick([(acur, int(p)) for p in hb]); (_, pb), wb, perb = best
    dist_f = {int(v): int((f_[hb] == v).sum()) for v in np.unique(f_[hb])}; dist_t = {int(v): int((t_[hb] == v).sum()) for v in np.unique(t_[hb])}; dist_m = {int(v): int((m_[hb] == v).sum()) for v in np.unique(m_[hb])}
    hd = ', '.join(f'{DN[j]} {int((CD[hb] == j).sum())}' for j in sorted(set(CD[hb])))
    print(f'[나 분관만] 하한 최소 {int(bb):,} — 점 {len(hb)}개({hd}) · 그 점들에서 월 하한 {dist_m} · 화~목 {dist_t} · 금 {dist_f} · 추정 {round(er[0]):,}~{round(er[1]):,}')
    print(f'   고른 점(추정 최소) {DN[CD[pb]]}: 추정 {round(wb[1]):,} 상한 {wb[2]:,} | 월 {perb["월"][1]:,} 화~목 {perb["화"][1]:,} 금 {perb["금"][1]:,}')
    OUT.append([basis, '(나) 분관 1곳', DN[CD[pb]], wb[0], round(wb[1]), wb[2], perb['월'][1], perb['화'][1], perb['금'][1], 0, hd, f'{len(hb)}', f'{round(er[0])}~{round(er[1])}'])
    OUT.append([basis, '(나) 하한 최소 점들의 날별 하한 분포', '', '', '', '', str(dist_m), str(dist_t), str(dist_f), '', '', '', ''])
    # (다) 함께 — 전수 2^n × 점
    bestW = np.full(len(X), np.inf); joint = []
    for s in S:
        m_, t_, f_ = lb_pts(int(s)); W = np.maximum(np.maximum(m_, t_), f_)
        bestW = np.minimum(bestW, W)
        joint.append(W.min())
    joint = np.array(joint); bj = joint.min()
    jc = []
    for s in np.where(joint == bj)[0]:
        m_, t_, f_ = lb_pts(int(s)); W = np.maximum(np.maximum(m_, t_), f_)
        jc += [(int(s), int(p)) for p in np.where(W == bj)[0]]
    best, km, nc, er = pick(jc); (sj, pj), wj, perj = best
    jd = sorted({DN[CD[p]] for s, p in jc if ham[s] == km})
    print(f'[다 함께 전수] 하한 최소 {int(bj):,} — (조합,점) {len(jc)}쌍, 최소 {km}관 바꿈 {nc}쌍(점이 든 동: {" ".join(jd)}) · 추정 {round(er[0]):,}~{round(er[1]):,}(앞 {min(nc, MAXEX)}쌍)')
    print(f'   고른 것: 분관 {DN[CD[pj]]} + {chg(sj)} → 추정 {round(wj[1]):,} 상한 {wj[2]:,} | 월 {perj["월"][1]:,} 화~목 {perj["화"][1]:,} 금 {perj["금"][1]:,}')
    OUT.append([basis, '(다) 둘 다 · 함께 전수', f'{DN[CD[pj]]} + {chg(sj)}', wj[0], round(wj[1]), wj[2], perj['월'][1], perj['화'][1], perj['금'][1], km, ' '.join(jd), f'{len(jc)}', f'{round(er[0])}~{round(er[1])}'])
    # (다) 분관 먼저: (나) 하한 최소 점들 각각 → 휴관 최선
    o1 = []
    for p in hb:
        cv = COV[p]
        Wm = (LOm & ~cv) @ POP; Wf = (LOf & ~cv) @ POP; Wt = (LOt & ~cv) @ POP
        W = np.maximum(np.maximum(Wm, Wf), Wt); o1.append((W.min(), p, np.where(W == W.min())[0]))
    v1 = min(o[0] for o in o1); c1 = [(int(s), int(o[1])) for o in o1 if o[0] == v1 for s in o[2]]
    vr = (int(min(o[0] for o in o1)), int(max(o[0] for o in o1)))
    best, km, nc, er = pick(c1); (s1, p1), w1, per1 = best
    print(f'[다 분관 먼저] (나)의 점 {len(hb)}개 각각에서 휴관 최선 하한 {vr[0]:,}~{vr[1]:,} · 최소 {int(v1):,}, 최소 {km}관 바꿈 → 분관 {DN[CD[p1]]} + {chg(s1)}: 추정 {round(w1[1]):,} 상한 {w1[2]:,}')
    OUT.append([basis, '(다) 둘 다 · 분관 먼저', f'{DN[CD[p1]]} + {chg(s1)}', w1[0], round(w1[1]), w1[2], per1['월'][1], per1['화'][1], per1['금'][1], km, '', f'{vr[0]}~{vr[1]}', f'{round(er[0])}~{round(er[1])}'])
    # (다) 휴관 먼저: (가) 최소 바꿈 최선 조합들 각각 → 분관 최선
    sa_all = [int(s) for s in np.where((Wa == ba) & (ham == ham[np.where(Wa == ba)[0]].min()))[0]]
    o2 = []
    for s in sa_all:
        m_, t_, f_ = lb_pts(s); W = np.maximum(np.maximum(m_, t_), f_); o2.append((W.min(), s, np.where(W == W.min())[0]))
    v2 = min(o[0] for o in o2); vr2 = (int(v2), int(max(o[0] for o in o2)))
    c2 = [(o[1], int(p)) for o in o2 if o[0] == v2 for p in o[2]]
    best, _, nc, er = pick(c2); (s2, p2), w2, per2 = best
    print(f'[다 휴관 먼저] (가) 최소 {ham[sa_all[0]]}관 바꿈 최선 {len(sa_all)}조합 각각에서 분관 최선 하한 {vr2[0]:,}~{vr2[1]:,} → 분관 {DN[CD[p2]]} + {chg(s2)}: 추정 {round(w2[1]):,} 상한 {w2[2]:,}')
    OUT.append([basis, '(다) 둘 다 · 휴관 먼저', f'{DN[CD[p2]]} + {chg(s2)}', w2[0], round(w2[1]), w2[2], per2['월'][1], per2['화'][1], per2['금'][1], int(ham[s2]), '', f'{vr2[0]}~{vr2[1]}', f'{round(er[0])}~{round(er[1])}'])

    # 민감도 (나)
    for g, ox, oy in [(50, 0, 0), (50, 25, 0), (50, 0, 25), (50, 25, 25), (40, 0, 0), (100, 0, 0)]:
        Xg, Yg, CDg, COVg = grid(float(g), float(ox), float(oy))
        def lbg(cv): return np.maximum(np.maximum((LOm[acur][None] & ~cv) @ POP, (LOf[acur][None] & ~cv) @ POP), (LOt[None] & ~cv) @ POP)
        Wg = lbg(COVg); bg = Wg.min(); hg = np.where(Wg == bg)[0]
        hd = ', '.join(f'{DN[j]} {int((CDg[hg] == j).sum())}' for j in sorted(set(CDg[hg])))
        per_dong = [int(Wg[CDg == j].min()) if (CDg == j).any() else -1 for j in range(37)]
        print(f'[민감도 나] 간격 {g}m 원점({ox},{oy}) 점 {len(Xg):,}: 하한 최소 {int(bg):,} — 점 {len(hg)}개({hd})')
        SENS.append([basis, g, f'({ox},{oy})', len(Xg), int(bg), len(hg), hd])
        DONGS.append([basis, f'{g}m({ox},{oy})'] + per_dong)

if OUTDIR:
    os.makedirs(OUTDIR, exist_ok=True)
    w = csv.writer(open(f'{OUTDIR}/P014_세수단_한표.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['운영시간판', '수단', '고른것(분관을 둔 동·바꾼 관)', '가장나쁜날_하한', '가장나쁜날_추정', '가장나쁜날_상한', '월_하한', '화수목_하한', '금_하한',
                '바꾼관수', '하한최소_점이든_동', '같은하한_조합수_또는_범위', '같은하한_중_추정범위']); w.writerows(OUT)
    w = csv.writer(open(f'{OUTDIR}/P014_세수단_격자민감도.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['운영시간판', '간격m', '원점m', '후보점수', '가장나쁜날_하한_최소', '그값_점수', '그점이_든_동']); w.writerows(SENS)
    w = csv.writer(open(f'{OUTDIR}/P014_세수단_동별최선하한_격자별.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['운영시간판', '격자'] + DN); w.writerows(DONGS)
    print('CSV 씀:', OUTDIR)
