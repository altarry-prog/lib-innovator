#!/usr/bin/env python3
"""P043 — 작은도서관을 더하면 부천 평일 밤 8시 빈틈(결과물 1호, C032-03)이 얼마로 주나.

방법은 code/P032_경계거리.py 와 같다(동 다각형까지 최단거리, EPSG:5179, 1.5km, 하한 = 동 전체가 밖인 동의 SGIS 2025 인구 합).
  1) 공식 값 재현: 공공도서관 16곳만으로 C032-03 의 하한 값을 다시 낸다(맞지 않으면 멈춤).
  2) 작은도서관 점을 더한다. 작은도서관이 '그 시각 연다' = 정기휴관 요일 아님 + 개관 ≤ 20:00 < 폐관(공공과 같은 규칙).
     토요일 칸 00:00~00:00 은 닫힘. 공공도서관 시간은 두 판(열람실=표준, 자료실=누리집) 그대로, 작은도서관 시간은 표준데이터 하나뿐.
  판 A(본) 공립 : 표준데이터 LBRRY_SE='작은도서관', RDNMADR '경기도 부천시'로 시작(19줄). 이 19줄은 문체부 작은도서관 누리집
                   부천 목록(2026-11-25)의 운영유형 '공립' 19곳과 이름·주소로 19/19 맞는다 → 표준데이터의 부천 작은도서관 = 공립뿐.
  판 B 전부   : 표준데이터에 사립 줄이 0 이라 판 A 와 같다(따로 셈해 같은지 확인만).
  판 A'(민감도): 폐관 시각이 20:00 인 곳도 20시에 연 것으로(개관 ≤ 20:00 ≤ 폐관).
  판 C(가정 상한, 시간 모름): 누리집 79곳(공립 19 + 사립 60)이 모두 그 시각 연다고 치면. 사립은 운영 시간 자료가 없다.
  좌표: 표준데이터 LONGITUDE/LATITUDE. 표준데이터에 좌표가 없는 곳(13곳)과 판 C 의 사립은 bucheon-diorama data/libraries.json
        (누리집 주소를 브이월드로 바꾼 좌표, 비공개 저장소의 사본)에서 이름으로 가져온다. 좌표·사립 이름은 찍지 않는다.
쓰는 법: python3 -I code/P043_작은도서관_밤빈틈.py <gov-lib-data> <culture-standard> <admdongkor geojson> [bucheon-diorama] [요약 CSV]
"""
import sys, csv, json, gzip, re, collections
import numpy as np
import warnings; warnings.filterwarnings('ignore', category=DeprecationWarning)
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer

G, CS, ADM = sys.argv[1:4]
DIO = sys.argv[4] if len(sys.argv) > 4 else None
LB = f'{CS}/data/lbrry/latest.csv.gz'
T = 1500.0; DAYS = '월화수목금토일'
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform

sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
geo = {}
for f in json.load(open(ADM))['features']:
    k = str(f['properties'].get('adm_cd', ''))
    if k in sg: geo[k] = transform(tr, shape(f['geometry']))
assert len(geo) == 37 == len(sg)
keys = sorted(geo); POLY = [geo[k] for k in keys]
POP = np.array([sg[k][1] for k in keys], dtype=float); DN = [sg[k][0] for k in keys]

def hm(s):
    try: h, m = s.split(':')[:2]; return int(h) * 60 + int(m)
    except Exception: return None
def closed_days(s): return {t for t in s.split('국가지정공휴일')[0].split('+') if t in DAYS and len(t) == 1}
def rec(r):
    p = Point(tr(float(r['LONGITUDE']), float(r['LATITUDE']))) if r['LONGITUDE'].strip() and r['LATITUDE'].strip() else None
    return dict(name=r['LBRRY_NM'], short=r['LBRRY_NM'].replace('도서관', ''), p=p, oper=r['OPER_INSTITUTION_NM'],
                wk=(hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])),
                sat=(hm(r['SAT_OPER_OPER_OPEN_HHMM']), hm(r['SAT_OPER_CLOSE_HHMM'])), close=closed_days(r['CLOSE_DAY']))
ROWS = [r for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')) if r['RDNMADR'].startswith('경기도 부천시')]
libs = [rec(r) for r in ROWS if r['LBRRY_SE'] == '공공도서관']
small = [rec(r) for r in ROWS if r['LBRRY_SE'] == '작은도서관']
assert len(libs) == 16
print(f'표준데이터 부천: 공공 {len(libs)} · 작은 {len(small)} · 기타 {len(ROWS)-len(libs)-len(small)} (기준일 {collections.Counter(r["REFERENCE_DATE"] for r in ROWS)})')

# ---- 빈칸 비율(작은도서관 줄) ----
for col, lab in [('WEEKDAY_OPER_OPEN_HHMM', '평일 개관'), ('WEEKDAY_OPER_COLSE_HHMM', '평일 폐관'), ('SAT_OPER_OPER_OPEN_HHMM', '토 개관'),
                 ('CLOSE_DAY', '휴관일'), ('LATITUDE', '위도'), ('LONGITUDE', '경도')]:
    v = [r[col].strip() for r in ROWS if r['LBRRY_SE'] == '작은도서관']
    print(f'  빈칸 {lab}: {sum(1 for x in v if not x)}/{len(v)}' + (f' · 00:00 {sum(1 for x in v if x=="00:00")}' if 'HHMM' in col else ''))

# ---- 공공 시간표 (P032_경계거리.py 와 같음) ----
H = lambda a, b: (a * 60, b * 60)
BCL_WK = {**{n: H(9, 22) for n in ['상동', '원미', '한울빛', '송내', '오정', '별빛마루', '수주']},
          **{n: H(9, 18) for n in ['심곡', '책마루', '동화', '꿈빛', '북부', '역곡']},
          '꿈여울': H(9, 21), '도당': H(10, 19), '역곡밝은': H(10, 19)}
def pub_open(L, basis, d, m, incl_close=False):
    if d in L['close']: return False
    o, c = (L['wk'] if basis == '열람실(표준)' else BCL_WK[L['short']]) if d in '월화수목금' else L['sat']
    if o is None or c is None or o == c: return False
    return o <= m <= c if incl_close else o <= m < c

# ---- 좌표 보충(bucheon-diorama, 비공개 사본: 이름으로만 잇고 찍지 않음) ----
norm = lambda s: re.sub(r'[\s()·]|작은도서관|도서관|부천시', '', s)
dio_small = []
if DIO:
    dio_small = [x for x in json.load(open(f'{DIO}/data/libraries.json'))['libraries'] if x['kind'] == 'small']
    print(f'누리집 목록(diorama 사본): 작은도서관 {len(dio_small)} · {dict(collections.Counter(x["founder"] for x in dio_small))}')
    byname = collections.defaultdict(list)
    for x in dio_small: byname[norm(x['name'])].append(x)
    nmatch = collections.Counter()
    for s in small:
        c = byname.get(norm(s['name']), [])
        if len(c) != 1:  # 이름이 조금 다르면 포함 관계로
            c = [x for k, v in byname.items() for x in v if k and (k in norm(s['name']) or norm(s['name']) in k)]
        if len(c) == 1:
            nmatch[c[0]['founder']] += 1; s['founder'] = c[0]['founder']
            if s['p'] is None and c[0]['lat']: s['p'] = Point(tr(float(c[0]['lng']), float(c[0]['lat']))); s['p_src'] = 'diorama'
        else: nmatch['못 맞춤'] += 1
    print(f'표준 작은 {len(small)}줄 ↔ 누리집: {dict(nmatch)}')
print(f'표준 작은도서관 좌표: 있음 {sum(1 for s in small if s["p"] is not None)}/{len(small)} (diorama 로 채운 것 {sum(1 for s in small if s.get("p_src"))})')

def small_open(s, d, m, incl_close=False):
    if d in s['close']: return False
    o, c = s['wk'] if d in '월화수목금' else s['sat']
    if o is None or c is None or o == c: return False
    return o <= m <= c if incl_close else o <= m < c

def lower(points):
    if not points: return np.ones(37, bool)
    dmin = np.array([min(p.distance(q) for q in points) for p in POLY])
    return dmin > T
def show(lab, points):
    lo = lower(points); return int(lo.sum()), int(POP[lo].sum()), [DN[j] for j in range(37) if lo[j]]

# ---- 1) 공식 값 재현 (C032-03) ----
WANT = {('열람실(표준)', '월'): 178230, ('열람실(표준)', '금'): 115538, ('열람실(표준)', '화'): 0,
        ('자료실(누리집)', '월'): 178230, ('자료실(누리집)', '금'): 372567, ('자료실(누리집)', '화'): 84022}
SC = [('월', '월 20시'), ('화', '화~목 20시'), ('금', '금 20시')]
M = 1200
out = []
print('\n=== 1) 공공 16곳만 — C032-03 재현 ===')
for b in ['열람실(표준)', '자료실(누리집)']:
    for d, lab in SC:
        pts = [L['p'] for L in libs if pub_open(L, b, d, M)]
        n, pop, dn = show(lab, pts)
        ok = '맞음' if pop == WANT[(b, d)] else f'다름(C032-03 {WANT[(b, d)]:,})'
        print(f'[{b}] {lab}: 여는 공공 {len(pts)} · 하한 {n}동 {pop:,} — {ok}')
        assert pop == WANT[(b, d)]

# ---- 2) 작은도서관 더하기 ----
def run(tag, chooser):
    print(f'\n=== {tag} ===')
    for b in ['열람실(표준)', '자료실(누리집)']:
        for d, lab in SC:
            P = [L['p'] for L in libs if pub_open(L, b, d, M)]
            add = chooser(d)
            miss = sum(1 for s in add if s is None)
            add = [s for s in add if s is not None]
            n0, p0, _ = show(lab, P); n1, p1, dn = show(lab, P + add)
            print(f'[{b}] {lab}: 더한 작은 {len(add)}곳(좌표 없음 {miss}) · 하한 {n0}동 {p0:,} → {n1}동 {p1:,} (줄어듦 {p0-p1:,}, {100*(p0-p1)/p0 if p0 else 0:.1f}%)')
            if n1: print(f'      남은 동: {" ".join(dn)}')
            out.append([tag, b, lab, len(add), n0, p0, n1, p1, p0 - p1])

def chooseA(d, incl=False, who=None):
    sel = [s for s in small if (who is None or who(s)) and small_open(s, d, M, incl)]
    return [s['p'] for s in sel]
# 열린 작은도서관 이름(공립만 출력)
for d, lab in SC:
    o = [s for s in small if small_open(s, d, M)]; o2 = [s for s in small if small_open(s, d, M, True)]
    pubnm = lambda xs: ', '.join(s['name'] if s.get('founder', '공립' if s['oper'] == '경기도 부천시청' else '?') == '공립' else '(사립)' for s in xs)
    print(f'{lab} 여는 작은도서관(표준): 엄격 {len(o)}곳 [{pubnm(o)}] · 폐관 포함 {len(o2)}곳 [{pubnm(o2)}]')
run('판 A(본) 공립 — 표준데이터 작은도서관, 개관≤20시<폐관', lambda d: chooseA(d, False, (lambda s: s.get('founder') == '공립') if DIO else None))  # diorama 없으면 표준 19줄 전부(19/19 공립으로 확인됨)
run('판 B 전부 — 표준데이터 작은도서관 전부', lambda d: chooseA(d, False))
run("판 A' 민감도 — 폐관 20:00 도 연 것으로", lambda d: chooseA(d, True))
if dio_small:
    allp = [Point(tr(float(x['lng']), float(x['lat']))) if x['lat'] else None for x in dio_small]
    pubp = [p for p, x in zip(allp, dio_small) if x['founder'] == '공립']
    run('판 C 가정 상한 — 누리집 79곳이 모두 20시에 연다고 침(시간 모름)', lambda d: list(allp))
    run('판 C0 가정 — 누리집 공립 19곳이 모두 20시에 연다고 침', lambda d: list(pubp))

if len(sys.argv) > 5:
    w = csv.writer(open(sys.argv[5], 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['판', '공공시간판', '시각', '더한_작은도서관수', '공공만_하한동', '공공만_하한인구', '더한뒤_하한동', '더한뒤_하한인구', '줄어든인구']); w.writerows(out)
    print('CSV 씀:', sys.argv[5])
