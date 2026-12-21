#!/usr/bin/env python3
"""P032 요일·시각을 넣은 도서관 접근성 (부천 37동, 공공도서관 16곳, 직선 1.5km).

방법은 P014 v2(code/P014_면적표본_후보지.py)와 같다: 동 안 50m 격자점, 하한(동 전체가 밖)·면적 균등 추정·상한(일부라도 밖).
운영시간은 두 판으로 센다.
  넓은판 '열람실(표준)': 전국도서관표준데이터의 평일·토요일 운영시간 칸(부천은 07~22시가 많음 = 학습실·열람실 시간).
                         일요일은 HOLIDAY_* 칸을 일요일 시간으로 본다(추정).
  엄격판 '자료실(누리집)': 부천시립도서관 누리집 이용시간 표의 종합자료실 시간(아래 BCL_ROOM, 손으로 옮김).
  곁판   '자료실+꿈빛라운지': 엄격판에 꿈빛도서관 꿈빛라운지(평일·주말 09~22시)를 더함.
휴관일 규칙(부천 16곳): CLOSE_DAY 에서 '국가지정공휴일' 앞부분만 잘라 '+' 로 나누고, 한 글자 요일(월~일)만 정기휴관 요일로 본다.
  ('일요일제외', '일요일이 ... 겹치는' 의 '일' 은 요일로 보지 않는다. 공휴일·대체공휴일·임시휴관은 반영 안 함 = 시간표상 운영)
여는 관: 그 요일이 정기휴관이 아니고 개관 ≤ 시각 < 폐관, 00:00~00:00 은 닫힘.

쓰는 법: python3 code/P032_요일시각_접근성.py <gov-lib-data> <lbrry latest.csv.gz> <admdongkor geojson> [CSV 쓸 폴더]
  (환경변수 P032_DAYS5=0 이면 '휴관일을 화·수·목으로 넓힌' 민감도(5^n 조합)를 건너뛴다)
좌표는 찍지 않는다. 출력은 동 이름·인구·관 이름·요일·시각뿐.
"""
import sys, os, csv, json, gzip, math, itertools, collections
import numpy as np

G, LB, ADM = sys.argv[1:4]
OUTDIR = sys.argv[4] if len(sys.argv) > 4 else None
STEP = 50.0; LAT0 = 37.50; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110950.0
T = 1500.0
DAYS = '월화수목금토일'

def xy(lon, lat): return ((lon - 126.78) * KX, (lat - LAT0) * KY)
def pip(x, y, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]; x2, y2 = ring[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c

# ---- 인구·경계·격자 (P014 v2 와 같음) ----
sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
TOT = sum(v[1] for v in sg.values())
dong = {}
for f in json.load(open(ADM))['features']:
    k = str(f['properties'].get('adm_cd', ''))
    if k in sg:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        dong[k] = [[[xy(*p[:2]) for p in ring] for ring in poly] for poly in polys]
assert len(dong) == 37
keys = sorted(dong); PX, PY, PD = [], [], []
for di, k in enumerate(keys):
    polys = dong[k]
    xs = [p[0] for poly in polys for p in poly[0]]; ys = [p[1] for poly in polys for p in poly[0]]
    x = math.floor(min(xs) / STEP) * STEP + STEP / 2
    while x < max(xs):
        y = math.floor(min(ys) / STEP) * STEP + STEP / 2
        while y < max(ys):
            if any(pip(x, y, poly[0]) and not any(pip(x, y, h) for h in poly[1:]) for poly in polys):
                PX.append(x); PY.append(y); PD.append(di)
            y += STEP
        x += STEP
PX, PY, PD = np.array(PX), np.array(PY), np.array(PD)
NP = np.bincount(PD, minlength=37); POP = np.array([sg[k][1] for k in keys], dtype=float)
print(f'격자점 {len(PX)}(50m) · 격자 면적 합 {len(PX)*STEP*STEP/1e6:.2f}㎢ · 인구 {int(TOT):,}')

# ---- 도서관·운영시간 ----
def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None
def closed_days(s):
    head = s.split('국가지정공휴일')[0]
    return {t for t in head.split('+') if t in DAYS and len(t) == 1}
libs = []
for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')):
    if r['LBRRY_SE'] == '공공도서관' and r['RDNMADR'].startswith('경기도 부천시'):
        libs.append(dict(name=r['LBRRY_NM'], short=r['LBRRY_NM'].replace('도서관', ''), p=xy(float(r['LONGITUDE']), float(r['LATITUDE'])),
                         wk=(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])),
                         sat=(hm(r['SAT_OPER_OPER_OPEN_HHMM']), hm(r['SAT_OPER_CLOSE_HHMM'])),
                         sun=(hm(r['HOLIDAY_OPER_OPEN_HHMM']), hm(r['HOLIDAY_CLOSE_OPEN_HHMM'])),
                         close=closed_days(r['CLOSE_DAY'])))
assert len(libs) == 16
cnt = collections.Counter(d for L in libs for d in L['close'])
print('정기휴관 요일별 관 수(표준 CLOSE_DAY 규칙):', dict(cnt))

# 부천시립도서관 누리집 '이용시간' 표의 종합자료실 시간 (출처: https://www.bcl.go.kr/site/homepage/menu/viewMenu?menuid=019002004)
# 평일
H = lambda a, b: (a * 60, b * 60)
BCL_WK = {**{n: H(9, 22) for n in ['상동', '원미', '한울빛', '송내', '오정', '별빛마루', '수주']},
          **{n: H(9, 18) for n in ['심곡', '책마루', '동화', '꿈빛', '북부', '역곡']},
          '꿈여울': H(9, 21), '도당': H(10, 19), '역곡밝은': H(10, 19)}
# 토·일: 14개소 09~17, 도당 10~19, 동화 09~18
BCL_WE = {n: H(9, 17) for n in BCL_WK}; BCL_WE['도당'] = H(10, 19); BCL_WE['동화'] = H(9, 18)
assert set(BCL_WK) == {L['short'] for L in libs}

def table(basis):
    """관마다 요일 -> (개관, 폐관) 분. 휴관 요일은 None."""
    out = {}
    for L in libs:
        s = L['short']; t = {}
        for d in DAYS:
            if d in L['close']: t[d] = None; continue
            if basis == '열람실(표준)':
                o, c = L['wk'] if d in '월화수목금' else (L['sat'] if d == '토' else L['sun'])
            else:
                o, c = BCL_WK[s] if d in '월화수목금' else BCL_WE[s]
                if basis == '자료실+꿈빛라운지' and s == '꿈빛': o, c = H(9, 22)
            t[d] = None if (o is None or c is None or o == c) else (o, c)
        out[L['name']] = t
    return out
def is_open(t, d, m): return t[d] is not None and t[d][0] <= m < t[d][1]

# ---- 거리·지표 ----
DIST = np.array([np.hypot(PX - L['p'][0], PY - L['p'][1]) for L in libs])   # 16 x 점
def metric_mask(mask):
    """mask: 16개 bool. -> (하한 동수, 하한 인구, 추정 인구, 상한 동수, 상한 인구, 동별 밖 비율)"""
    if not mask.any(): fr = np.ones(37)
    else:
        far = DIST[mask].min(axis=0) > T
        fr = np.bincount(PD, weights=far, minlength=37) / NP
    lo = fr == 1; hi = fr > 0
    return int(lo.sum()), int(POP[lo].sum()), float((fr * POP).sum()), int(hi.sum()), int(POP[hi].sum()), fr
NAMES = [L['name'] for L in libs]

SCEN = [('화', 14 * 60, '평일 14시(화~목)'), ('월', 14 * 60, '월 14시'), ('금', 14 * 60, '금 14시'),
        ('화', 20 * 60, '화~목 20시'), ('월', 20 * 60, '월 20시'), ('금', 20 * 60, '금 20시'),
        ('토', 18 * 60, '토 18시'), ('토', 14 * 60, '토 14시'), ('일', 14 * 60, '일 14시'), ('일', 18 * 60, '일 18시')]
BASES = ['열람실(표준)', '자료실(누리집)', '자료실+꿈빛라운지']
rows_scen, rows_dong = [], []
for b in BASES:
    tb = table(b)
    print(f'\n=== {b} ===')
    ev = [n for n in NAMES if is_open(tb[n], '화', 1200)]
    print(f'평일(화) 20시에 여는 곳 {len(ev)}관: {", ".join(ev)}')
    for d, m, lab in SCEN:
        mask = np.array([is_open(tb[n], d, m) for n in NAMES])
        nlo, plo, est, nhi, phi, fr = metric_mask(mask)
        tag = ' (일요일 시간은 HOLIDAY 칸 = 추정)' if (d == '일' and b == '열람실(표준)') else ''
        print(f'[{lab}] 여는 곳 {mask.sum()} · 1.5km 밖 하한 {nlo}동 {plo:,}명 · 추정 {round(est):,}명({100*est/TOT:.1f}%) · 상한 {nhi}동 {phi:,}명{tag}')
        rows_scen.append([b, lab, int(mask.sum()), ' '.join(n.replace('도서관', '') for n, o in zip(NAMES, mask) if o), nlo, plo, round(est), round(100 * est / TOT, 1), nhi, phi])
        for i, k in enumerate(keys):
            rows_dong.append([b, lab, sg[k][0], sg[k][1], round(float(fr[i]), 3), '밖(동 전체)' if fr[i] == 1 else ('일부 밖' if fr[i] > 0 else '안'), round(float(fr[i]) * sg[k][1])])

# ---- 휴관일 다시 짜기 ----
def rotation(b):
    tb = table(b)
    E = [i for i, n in enumerate(NAMES) if is_open(tb[n], '화', 1200)]   # 평일 저녁 여는 관
    n = len(E); ev_names = [NAMES[i] for i in E]
    cur = [('월' if '월' in libs[i]['close'] else '금' if '금' in libs[i]['close'] else '?') for i in E]
    assert '?' not in cur
    # 평일 20시 여는 관의 부분집합(2^n)마다 지표 미리 계산. bit j = E[j] 가 연다
    LBP = np.zeros(1 << n); LBN = np.zeros(1 << n, dtype=int); EST = np.zeros(1 << n)
    for s in range(1 << n):
        mask = np.zeros(16, bool)
        for j in range(n):
            if s >> j & 1: mask[E[j]] = True
        nlo, plo, est, *_ = metric_mask(mask); LBP[s] = plo; LBN[s] = nlo; EST[s] = est
    FULL = (1 << n) - 1
    print(f'\n=== 휴관일 다시 짜기 [{b}] 평일 20시 여는 {n}관, 1.5km ===')
    # (가) 월/금 두 요일만: a = 금요일에 쉬는 관 집합(bit). 월 여는 = a, 금 여는 = FULL^a
    res = []
    for a in range(1 << n):
        mon, fri = a, FULL ^ a
        res.append((max(LBP[mon], LBP[fri]), EST[mon] + EST[fri], a, LBP[mon], LBP[fri], LBN[mon], LBN[fri], EST[mon], EST[fri]))
    acur = sum(1 << j for j in range(n) if cur[j] == '금')
    def show(r, label):
        worst, ssum, a, lm, lf, nm, nf, em, ef = r
        ch = [ev_names[j].replace('도서관', '') + ('→금' if (a >> j & 1) else '→월') for j in range(n) if ((a >> j & 1) != (acur >> j & 1))]
        print(f'  {label}: 월 하한 {nm}동 {int(lm):,} · 금 하한 {nf}동 {int(lf):,} (나쁜 쪽 {int(worst):,}) · 추정 월 {round(em):,}+금 {round(ef):,}={round(ssum):,} · 바꾼 관 {len(ch)}: {", ".join(ch) or "없음"}')
        return [b, label, nm, int(lm), nf, int(lf), int(worst), round(em), round(ef), round(ssum), len(ch), ' '.join(ch)]
    out = [show(res[acur], '지금 배정')]
    out.append(show(min(res, key=lambda r: (r[0], r[1])), '최선(나쁜 쪽 하한 최소, 동점이면 추정 합 최소)'))
    out.append(show(min(res, key=lambda r: (r[1], r[0])), '최선(추정 합 최소)'))
    bw = min(r[0] for r in res); bs = min(round(r[1]) for r in res)
    print(f'  같은 최선값을 내는 배정 수: 나쁜 쪽 하한 {bw:,.0f} → {sum(1 for r in res if r[0] == bw)}가지, 추정 합 {bs:,} → {sum(1 for r in res if round(r[1]) == bs)}가지 (최선 배정은 하나가 아님)')
    for k in (1, 2, 3):
        cand = [r for r in res if bin(r[2] ^ acur).count('1') <= k]
        out.append(show(min(cand, key=lambda r: (r[0], r[1])), f'{k}관까지만 바꿀 때 최선(나쁜 쪽 하한 기준)'))
        out.append(show(min(cand, key=lambda r: (r[1], r[0])), f'{k}관까지만 바꿀 때 최선(추정 합 기준)'))
    # (나) 민감도: 휴관 요일을 월~금 다섯 중에서 고름(5^n). 평가: 다섯 평일 중 나쁜 날 하한, 다섯 날 추정 합
    if os.environ.get('P032_DAYS5', '1') != '0':
        def five(assign):   # assign: (m, n) 요일 번호 0~4
            worst = np.zeros(len(assign)); ssum = np.zeros(len(assign)); per = []
            for d in range(5):
                s = ((assign != d) * (1 << np.arange(n))).sum(axis=1)
                worst = np.maximum(worst, LBP[s]); ssum += EST[s]; per.append(s)
            return worst, ssum, per
        curv = np.array([[0 if c == '월' else 4 for c in cur]])
        w0, s0, _ = five(curv)
        best_w = best_s = None; tot = 5 ** n; CH = 1 << 21; WS = []
        for st in range(0, tot, CH):
            idx = np.arange(st, min(tot, st + CH))
            A = np.stack([(idx // 5 ** j) % 5 for j in range(n)], axis=1)
            w, s, _ = five(A); WS.append((w.min(), (w == w.min()).sum(), np.round(s).min(), (np.round(s) == np.round(s).min()).sum()))
            o = np.lexsort((s, w))[0]
            if best_w is None or (w[o], s[o]) < best_w[:2]: best_w = (w[o], s[o], A[o].copy())
            o = np.lexsort((w, s))[0]
            if best_s is None or (s[o], w[o]) < best_s[:2]: best_s = (s[o], w[o], A[o].copy())
        mw = min(x[0] for x in WS); ms = min(x[2] for x in WS)
        print(f'    같은 최선값 조합 수: 나쁜 날 하한 {int(mw):,} → {sum(x[1] for x in WS if x[0] == mw):,}가지 · 추정 합 {int(ms):,} → {sum(x[3] for x in WS if x[2] == ms):,}가지')
        def desc(A):
            return ' '.join(f'{ev_names[j].replace("도서관", "")}:{"월화수목금"[A[j]]}' for j in range(n))
        print(f'  [민감도 월~금 5요일, {tot:,}조합] 지금: 나쁜 날 하한 {int(w0[0]):,} · 다섯 날 추정 합 {round(s0[0]):,}')
        print(f'    나쁜 날 하한 최소: {int(best_w[0]):,} (추정 합 {round(best_w[1]):,}) — {desc(best_w[2])}')
        print(f'    다섯 날 추정 합 최소: {round(best_s[0]):,} (나쁜 날 하한 {int(best_s[1]):,}) — {desc(best_s[2])}')
        out.append([b, '민감도(월~금): 지금', '', '', '', '', int(w0[0]), '', '', round(s0[0]), '', ''])
        out.append([b, '민감도(월~금): 나쁜 날 하한 최소', '', '', '', '', int(best_w[0]), '', '', round(best_w[1]), '', desc(best_w[2])])
        out.append([b, '민감도(월~금): 다섯 날 추정 합 최소', '', '', '', '', int(best_s[1]), '', '', round(best_s[0]), '', desc(best_s[2])])
    return out
rot = []
for b in BASES[:2]: rot += rotation(b)

if OUTDIR:
    os.makedirs(OUTDIR, exist_ok=True)
    w = csv.writer(open(f'{OUTDIR}/P032_시각표별_요약.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['운영시간판', '시각표', '여는관수', '여는관', '하한_동수', '하한_인구', '추정_인구_면적균등', '추정_비율%', '상한_동수', '상한_인구']); w.writerows(rows_scen)
    w = csv.writer(open(f'{OUTDIR}/P032_시각표별_동.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['운영시간판', '시각표', '행정동', '인구_SGIS2025', '1.5km밖_면적비율', '판정', '1.5km밖_추정인구_면적균등']); w.writerows(rows_dong)
    w = csv.writer(open(f'{OUTDIR}/P032_휴관일_다시짜기.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['운영시간판', '경우', '월_하한동수', '월_하한인구', '금_하한동수', '금_하한인구', '나쁜쪽_하한인구', '월_추정', '금_추정', '추정_합', '바꾼관수', '바꾼관']); w.writerows(rot)
    w = csv.writer(open(f'{OUTDIR}/P032_관별_시간표.csv', 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['운영시간판', '도서관'] + list(DAYS))
    for b in BASES:
        tb = table(b)
        for n in NAMES:
            w.writerow([b, n] + ['휴관' if tb[n][d] is None else f'{tb[n][d][0]//60:02d}:{tb[n][d][0]%60:02d}-{tb[n][d][1]//60:02d}:{tb[n][d][1]%60:02d}' for d in DAYS])
    print('CSV 씀:', OUTDIR)
