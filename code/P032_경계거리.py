#!/usr/bin/env python3
"""P032 v2 — 격자 없이 '동 경계까지 최단거리'로 다시 센 요일·시각 접근성 (부천 37동, 공공도서관 16곳, 직선 1.5km).

아스트라(gpt 2026-12-21-2313)가 짚은 '격자 원점에 따라 결론이 바뀜'을 없애려고 격자를 쓰지 않는다.
정의(모두 EPSG:5179 미터 좌표, pyproj always_xy 로 EPSG:4326 → EPSG:5179):
  동 다각형 : vuski/admdongkor ver20261001 HangJeongDong_ver20261001.geojson 중 adm_cd 가 SGIS emd_2025.csv 부천 37동 코드와 같은 것
  도서관 점 : 전국도서관표준데이터(culture-standard data/lbrry/latest.csv.gz) LBRRY_SE='공공도서관' 이고 RDNMADR 이 '경기도 부천시'로 시작하는 16줄의 LONGITUDE/LATITUDE
  여는 관   : code/P032_요일시각_접근성.py 의 table() 과 같다(정기휴관 요일 아님 + 개관 ≤ 시각 < 폐관). 두 판: 열람실(표준)·자료실(누리집)
  하한(동 전체가 밖) : min_관 distance(동 다각형, 관 점) > 1,500m. shapely distance 는 다각형 안쪽 포함(관이 동 안이면 0).
  상한(동 일부라도 밖): 동 다각형 − ∪ 1.5km 원 의 면적 > 1㎡ (원은 buffer quad_segs=256 다각형. 바늘 조각 제거용 1㎡; 민감도로 >0, >100㎡ 도 출력)
  추정(면적 균등 가정): Σ_동 인구 × (동 다각형 − ∪ 원) 면적 / 동 면적  — 격자 대신 정확한 면적(원 근사 오차만 있음)
쓰는 법: python3 -I code/P032_경계거리.py <gov-lib-data> <lbrry latest.csv.gz> <geojson> [CSV 폴더]
좌표는 찍지 않는다.
"""
import sys, os, csv, json, gzip, collections
import numpy as np
from shapely.geometry import shape, Point
import warnings; warnings.filterwarnings('ignore', category=DeprecationWarning)
from shapely.ops import transform, unary_union
from pyproj import Transformer

G, LB, ADM = sys.argv[1:4]
OUTDIR = sys.argv[4] if len(sys.argv) > 4 else None
T = 1500.0; DAYS = '월화수목금토일'; QS = 256
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform

sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {}
for f in json.load(open(ADM))['features']:
    k = str(f['properties'].get('adm_cd', ''))
    if k in sg: geo[k] = transform(tr, shape(f['geometry']))
assert len(geo) == 37 == len(sg)
keys = sorted(geo); POLY = [geo[k] for k in keys]; AREA = np.array([p.area for p in POLY])
POP = np.array([sg[k][1] for k in keys], dtype=float); DN = [sg[k][0] for k in keys]; TOT = POP.sum()

def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None
def closed_days(s):
    return {t for t in s.split('국가지정공휴일')[0].split('+') if t in DAYS and len(t) == 1}
libs = []
for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')):
    if r['LBRRY_SE'] == '공공도서관' and r['RDNMADR'].startswith('경기도 부천시'):
        libs.append(dict(name=r['LBRRY_NM'], short=r['LBRRY_NM'].replace('도서관', ''), p=Point(tr(float(r['LONGITUDE']), float(r['LATITUDE']))),
                         wk=(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])),
                         sat=(hm(r['SAT_OPER_OPER_OPEN_HHMM']), hm(r['SAT_OPER_CLOSE_HHMM'])),
                         sun=(hm(r['HOLIDAY_OPER_OPEN_HHMM']), hm(r['HOLIDAY_CLOSE_OPEN_HHMM'])),
                         close=closed_days(r['CLOSE_DAY'])))
assert len(libs) == 16
NAMES = [L['name'] for L in libs]
H = lambda a, b: (a * 60, b * 60)
BCL_WK = {**{n: H(9, 22) for n in ['상동', '원미', '한울빛', '송내', '오정', '별빛마루', '수주']},
          **{n: H(9, 18) for n in ['심곡', '책마루', '동화', '꿈빛', '북부', '역곡']},
          '꿈여울': H(9, 21), '도당': H(10, 19), '역곡밝은': H(10, 19)}
BCL_WE = {n: H(9, 17) for n in BCL_WK}; BCL_WE['도당'] = H(10, 19); BCL_WE['동화'] = H(9, 18)
def table(basis):
    out = {}
    for L in libs:
        s = L['short']; t = {}
        for d in DAYS:
            if d in L['close']: t[d] = None; continue
            if basis == '열람실(표준)':
                o, c = L['wk'] if d in '월화수목금' else (L['sat'] if d == '토' else L['sun'])
            else:
                o, c = BCL_WK[s] if d in '월화수목금' else BCL_WE[s]
            t[d] = None if (o is None or c is None or o == c) else (o, c)
        out[L['name']] = t
    return out
def is_open(t, d, m): return t[d] is not None and t[d][0] <= m < t[d][1]

D = np.array([[p.distance(L['p']) for L in libs] for p in POLY])     # 37 x 16 다각형-점 최단거리
BUF = [L['p'].buffer(T, quad_segs=QS) for L in libs]
_cache = {}
def metric(mask):
    key = tuple(bool(x) for x in mask)
    if key in _cache: return _cache[key]
    idx = [i for i, o in enumerate(mask) if o]
    if not idx: dmin = np.full(37, np.inf); out_area = AREA.copy()
    else:
        dmin = D[:, idx].min(axis=1); U = unary_union([BUF[i] for i in idx])
        out_area = np.array([POLY[j].difference(U).area if dmin[j] <= T else AREA[j] for j in range(37)])
    lo = dmin > T; fr = out_area / AREA; hi = out_area > 1.0
    r = dict(lo=lo, nlo=int(lo.sum()), plo=int(POP[lo].sum()), est=float((fr * POP).sum()), fr=fr, out_area=out_area,
             nhi=int(hi.sum()), phi=int(POP[hi].sum()), nhi0=int((out_area > 0).sum()), nhi100=int((out_area > 100).sum()))
    _cache[key] = r; return r

print(f'37동 인구 {int(TOT):,} · 동 면적 합 {AREA.sum()/1e6:.2f}㎢ (EPSG:5179)')
SCEN = [('화', 840, '평일 14시(화~목)'), ('화', 1200, '화~목 20시'), ('월', 1200, '월 20시'), ('금', 1200, '금 20시'),
        ('토', 1080, '토 18시'), ('토', 840, '토 14시'), ('일', 840, '일 14시')]
BASES = ['열람실(표준)', '자료실(누리집)']
rows_s, rows_d = [], []
for b in BASES:
    tb = table(b); print(f'\n=== {b} ===')
    for d, m, lab in SCEN:
        mask = np.array([is_open(tb[n], d, m) for n in NAMES]); r = metric(mask)
        opn = ' '.join(n.replace('도서관', '') for n, o in zip(NAMES, mask) if o)
        lod = ' '.join(DN[j] for j in range(37) if r['lo'][j])
        print(f'[{lab}] 여는 {mask.sum()}관({opn}) · 하한 {r["nlo"]}동 {r["plo"]:,} · 추정 {round(r["est"]):,} · 상한 {r["nhi"]}동 {r["phi"]:,} (>0: {r["nhi0"]}동, >100㎡: {r["nhi100"]}동)')
        if r['nlo']: print(f'    하한 동: {lod}')
        rows_s.append([b, lab, int(mask.sum()), opn, r['nlo'], r['plo'], round(r['est']), r['nhi'], r['phi'], lod])
        for j in range(37):
            rows_d.append([b, lab, DN[j], int(POP[j]), round(float(r['fr'][j]), 4), '밖(동 전체)' if r['lo'][j] else ('일부 밖' if r['out_area'][j] > 1 else '안')])

def rotation(b):
    tb = table(b)
    E = [i for i, n in enumerate(NAMES) if is_open(tb[n], '화', 1200)]; n = len(E); ev = [NAMES[i].replace('도서관', '') for i in E]
    # 비트 x 의 j 가 1 = 그 관이 금요일 휴관(= 월요일에 연다). 월 여는 집합 = x, 금 여는 집합 = FULL^x
    cur = ['월' if '월' in libs[i]['close'] else '금' for i in E]
    LBP = np.zeros(1 << n); EST = np.zeros(1 << n)
    for s in range(1 << n):
        mask = np.zeros(16, bool)
        for j in range(n):
            if s >> j & 1: mask[E[j]] = True
        r = metric(mask); LBP[s] = r['plo']; EST[s] = r['est']
    FULL = (1 << n) - 1; acur = sum(1 << j for j in range(n) if cur[j] == '금')
    a = np.arange(1 << n); W = np.maximum(LBP[a], LBP[FULL ^ a]); S = EST[a] + EST[FULL ^ a]
    ham = np.array([bin(x ^ acur).count('1') for x in a])
    bw = W.min(); best = np.where(W == bw)[0]; kmin = ham[best].min()
    print(f'\n=== 휴관일 월/금 다시 짜기 [{b}] 평일 20시 여는 {n}관: {" ".join(f"{e}({c})" for e, c in zip(ev, cur))} ===')
    print(f'  지금: 월 하한 {int(LBP[acur]):,} · 금 하한 {int(LBP[FULL ^ acur]):,} · 나쁜 쪽 {int(W[acur]):,} · 추정 합 {round(S[acur]):,}')
    print(f'  최선 나쁜 쪽 하한 {int(bw):,} → {len(best)}가지, 최소 바꿀 관 수 {kmin}')
    out = [[b, '지금', int(W[acur]), round(S[acur]), 0, '']]
    for x in best[ham[best] == kmin]:
        ch = ', '.join(f'{ev[j]}→{"금" if x >> j & 1 else "월"}' for j in range(n) if (x >> j & 1) != (acur >> j & 1))
        print(f'    {kmin}관 바꿈: {ch} (월 {int(LBP[x]):,} / 금 {int(LBP[FULL ^ x]):,} / 추정 합 {round(S[x]):,})')
        out.append([b, f'최선 하한(최소 {kmin}관 바꿈)', int(bw), round(S[x]), kmin, ch])
    for k in range(1, kmin):
        c = np.where(ham <= k)[0]; o = c[np.argmin(W[c])]
        print(f'    {k}관까지만 바꾸면 나쁜 쪽 하한 최선 {int(W[o]):,}')
        out.append([b, f'{k}관까지만 바꿀 때 최선 하한', int(W[o]), round(S[o]), k, ''])
    so = np.argmin(S)
    ch = ', '.join(f'{ev[j]}→{"금" if so >> j & 1 else "월"}' for j in range(n) if (so >> j & 1) != (acur >> j & 1))
    print(f'  추정 합 최소 {round(S[so]):,} (나쁜 쪽 하한 {int(W[so]):,}, {ham[so]}관 바꿈: {ch})')
    out.append([b, '추정 합 최소', int(W[so]), round(S[so]), int(ham[so]), ch])
    # 민감도: 휴관 요일 월~금 5^n
    tot = 5 ** n; CH = 1 << 20; bwv = None; bsv = None; cw = 0
    pw = 1 << np.arange(n)
    curA = np.array([0 if c == '월' else 4 for c in cur])
    def five(A):
        w = np.zeros(len(A)); s = np.zeros(len(A))
        for d in range(5):
            sub = ((A != d) * pw).sum(axis=1); w = np.maximum(w, LBP[sub]); s += EST[sub]
        return w, s
    w0, s0 = five(curA[None, :])
    for st in range(0, tot, CH):
        idx = np.arange(st, min(tot, st + CH)); A = np.stack([(idx // 5 ** j) % 5 for j in range(n)], axis=1)
        w, s = five(A)
        if bwv is None or w.min() < bwv: bwv = w.min(); cw = int((w == bwv).sum())
        elif w.min() == bwv: cw += int((w == bwv).sum())
        bsv = s.min() if bsv is None else min(bsv, s.min())
    print(f'  [민감도 월~금 {tot:,}조합] 나쁜 날 하한 {int(w0[0]):,} → 최소 {int(bwv):,} ({cw:,}가지) · 다섯 날 추정 합 {round(s0[0]):,} → 최소 {round(bsv):,}')
    out.append([b, '민감도(월~금) 나쁜 날 하한', int(w0[0]), int(bwv), '', f'{cw}가지'])
    out.append([b, '민감도(월~금) 다섯 날 추정 합', round(s0[0]), round(bsv), '', ''])
    return out
rot = []
for b in BASES: rot += rotation(b)

if OUTDIR:
    os.makedirs(OUTDIR, exist_ok=True)
    w = csv.writer(open(f'{OUTDIR}/P032_v2_시각표별_요약.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['운영시간판', '시각표', '여는관수', '여는관', '하한_동수', '하한_인구', '추정_인구_면적균등', '상한_동수', '상한_인구', '하한_동']); w.writerows(rows_s)
    w = csv.writer(open(f'{OUTDIR}/P032_v2_시각표별_동.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['운영시간판', '시각표', '행정동', '인구_SGIS2025', '1.5km밖_면적비율', '판정']); w.writerows(rows_d)
    w = csv.writer(open(f'{OUTDIR}/P032_v2_휴관일_다시짜기.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['운영시간판', '경우', '나쁜쪽_하한(민감도는 지금값)', '추정_합(민감도는 최선값)', '바꾼관수', '바꾼관']); w.writerows(rot)
    print('CSV 씀:', OUTDIR)
