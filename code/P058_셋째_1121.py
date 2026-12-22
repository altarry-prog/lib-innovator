#!/usr/bin/env python3
"""P058 셋째 바퀴 — ① 전국 문장의 휴관일 두 읽기 ② 2관 바꾸기에 공립 작은도서관 19곳 넣기 ③ 거리·시간 창 민감도 ④ 작은도서관이 안 열 때.
정의: lab/board/P058/셋째바퀴_정의_1121.md (계산 전에 적음)
다시 돌리기: python3 code/P058_셋째_1121.py [HangJeongDong_ver20261001.geojson]   (pyproj·numpy, geojson 을 주면 shapely 도)
geojson 은 '밤이 가장 나은 32가지'를 고르는 데만 쓴다. 학교 이름·좌표·관별 값은 찍지 않는다. bucheon-diorama(비공개)는 작은도서관 13곳 자리에만 쓴다."""
import csv, gzip, itertools as I, json, os, re, sys
import numpy as np
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P044_휴관일풀기 import parse, sig_key  # noqa: E402
from P044_넷째바퀴 import dedup_D  # noqa: E402
CS = os.environ.get('CULTURE_STANDARD', '/home/claude/culture-standard'); GL = os.environ.get('GOV_LIB_DATA', '/home/claude/gov-lib-data')
DIO = os.environ.get('DIORAMA', '/home/claude/bucheon-diorama')
W = '월화수목금'; tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
rd = lambda p: list(csv.DictReader(gzip.open(f'{CS}/data/{p}/latest.csv.gz', 'rt', encoding='utf-8-sig')))


def hm(s):
    m = re.fullmatch(r'(\d\d?):(\d\d)', s.strip()); return int(m[1]) * 60 + int(m[2]) if m else None


def xy(r):
    try: la, lo = float(r['LATITUDE']), float(r['LONGITUDE'])
    except ValueError: return None
    return tr(lo, la) if 33 <= la <= 39 and 124 <= lo <= 132 else None


raw = rd('lbrry')
for i, r in enumerate(raw):
    r['_i'], r['_k'], r['_p'], r['_n'] = i, sig_key(r), parse(r['CLOSE_DAY']), r['LBRRY_NM'].replace(' ', '')
    r['_o'], r['_c'], r['_xy'] = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM']), xy(r)
SC = [r for r in rd('school-location') if r['SCHOOL_SE'] == '초등학교' and r['OPER_STTUS'] == '운영']
for r in SC: r['_ad'], r['_xy'] = r['RDNMADR'] or r['LNMADR'], xy(r)
near = lambda ss, ls: np.hypot(*(np.array([s['_xy'] for s in ss])[:, None, :] - np.array([l['_xy'] for l in ls])[None]).transpose(2, 0, 1))

print('== 1. 전국: 휴관일 두 읽기 ==')
pub = dedup_D([r for r in raw if r['LBRRY_SE'] == '공공도서관'])[2]; have = {(r['_k'], r['_n']) for r in pub}; ch = {}
for r in raw:
    k = (r['_k'], r['_n'])
    if r['LBRRY_SE'] == '어린이도서관' and k not in have and (k not in ch or r['REFERENCE_DATE'] > ch[k]['REFERENCE_DATE']): ch[k] = r
N = [r for r in pub + list(ch.values()) if r['_xy']]; ns = [r for r in SC if r['_xy'] and not r['_ad'].startswith('인천광역시')]
D = near(ns, N) <= 800; am = np.array([r['_o'] is not None and r['_c'] is not None and r['_o'] <= 900 and r['_c'] >= 1020 for r in N])
GA = '연중무휴(자료실 휴실 : 신정 명절연휴 매월 둘째 월요일)'; NA = '마지막 주 월+국가지정 공휴일+12월 31일(자료실 매주 월 휴관)'
print('학교', len(ns), '도서관', len(pub), '+', len(ch), '→', len(N), '· ㄱ 줄', sum(r['CLOSE_DAY'] == GA for r in N), '· ㄴ 줄', sum(r['CLOSE_DAY'] == NA for r in N))
rooms = [r for r in N if re.search('자료실|열람실|공부방|학습실', r['CLOSE_DAY'])]; print('방을 나눠 적은 줄', len(rooms), '(좌표 있는 관 안)')


def nat(alt, lab):  # alt: {CLOSE_DAY: (매주, 일부주)}
    for part in (False, True):
        v = []
        for d in W:
            off = np.array([d in (alt.get(r['CLOSE_DAY'], (r['_p']['매주'], r['_p']['일부주']))[0]) or (part and d in alt.get(r['CLOSE_DAY'], (r['_p']['매주'], r['_p']['일부주']))[1]) for r in N])
            v.append(int(D[:, am & ~off].any(1).sum()))
        print(f'  {lab:<26} 일부 주={"쉼" if part else "엶"}', v, [f'{x / len(ns):.1%}' for x in v], f'월−화수목 {(v[0] - sum(v[1:4]) / 3) / len(ns) * 100:+.2f}%p')
        if lab.startswith('본값'): assert v[0] == (728 if part else 1140)


g, n = {GA: (set(), set())}, {NA: (set(), {'월'})}
nat({}, '본값(둘 다 자료실 쪽)'); nat({**g, **n}, '둘 다 도서관 쪽'); nat(g, 'ㄱ만 도서관 쪽'); nat(n, 'ㄴ만 도서관 쪽')
# 곁판: 어느 방이든 열면 엶 — 이 줄들은 열람실·공부방·건물 어느 하나가 매주 쉬지 않는다고 적혀 있음(ㄴ은 일부 주 월)
wide = {r['CLOSE_DAY']: (set(), set()) for r in rooms}; wide.update(n); nat(wide, '곁판 어느 방이든 열면')
print('  곁판이 덮어쓴 꼴', len(wide), '가지'); [print('    ', k) for k in wide]

print('\n== 2. 부천: 2관 바꾸기 ==')
S = [r for r in SC if r['_ad'].startswith('경기도 부천시')]; assert len(S) == 64 and all(r['_xy'] for r in S)
al = {r['SCHUL_NM'].replace(' ', '') for r in csv.DictReader(open(f'{GL}/data/schoollib/2026/초등_이용현황.csv', encoding='utf-8-sig')) if r['ADRCD_NM'].startswith('경기도 부천시')}
print('학교', len(S), '· 학교알리미 2026', len(al), '· 이름 같음', sum(r['SCHOOL_NM'].replace(' ', '') in al for r in S))
P = [r for r in raw if r['LBRRY_SE'] == '공공도서관' and r['SIGNGU_NM'] == '부천시']; M = [r for r in raw if r['LBRRY_SE'] == '작은도서관' and r['RDNMADR'].startswith('경기도 부천시')]
nm = lambda s: re.sub(r'\(.*?\)|\s|작은도서관|도서관|부천시', '', s)
dio = {nm(x['name']): x for x in json.load(open(f'{DIO}/data/libraries.json'))['libraries'] if x['kind'] == 'small' and x.get('founder') == '공립'}
for r in M:
    if not r['_xy']: x = dio[nm(r['LBRRY_NM'])]; r['_xy'] = tr(x['lng'], x['lat'])
A = P + M; NP = len(P); print('공공', NP, '작은', len(M)); assert (NP, len(M)) == (16, 19)
off = {d: np.array([d in {t for t in r['CLOSE_DAY'].split('국가지정공휴일')[0].split('+') if len(t) == 1} for r in A]) for d in W}
O, C = np.array([r['_o'] for r in A]), np.array([r['_c'] for r in A]); X = near(S, A)
print('가장 늦은 개관', O.max() / 60, '· 가장 이른 폐관', C.min() / 60)
isP = np.arange(len(A)) < NP; B8 = X <= 800; name = [r['_n'].replace('도서관', '') for r in P]; assert ((O <= 900) & (C >= 1020)).all()
def cnt(H, of, use, t=None): return [int(H[:, use & ~of[d] & (np.ones(len(A), bool) if t is None else t)].any(1).sum()) for d in W]


def moved(t):
    f = {d: off[d].copy() for d in W}
    for a, d in t.items():
        i = name.index(a); assert off['월' if d == '금' else '금'][i]; f['월'][i], f['금'][i] = d == '월', d == '금'
    return f


EX = {'지금': {}, '표준데이터 예시': {'역곡': '금', '상동': '월'}, '종합자료실 예시': {'오정': '월', '상동': '월'}}
for rad in (800, 600, 1000):
    H = X <= rad
    for k, t in EX.items():
        f = moved(t); p, a = cnt(H, f, isP), cnt(H, f, isP | True)
        only = [int((H[:, ~off[d] & ~isP].any(1) & ~H[:, isP & ~f[d]].any(1)).sum()) for d in W]
        print(f'  {rad}m {k:<9} 공공만 {p} | 공공+작은 {a} | 작은만 {only} | 월−화수목 공공 {(p[0] - p[1]) / .64:+.1f} 공공+작은 {(a[0] - a[1]) / .64:+.1f}%p')
        assert p[1] == p[2] == p[3] and a[1] == a[2] == a[3] and all(x <= y for x, y in zip(p, a))
        if rad == 800: assert (p[0], p[4]) == {'지금': (17, 29), '표준데이터 예시': (16, 29), '종합자료실 예시': (11, 34)}[k]
nt = np.array([r['_o'] <= 1200 < r['_c'] for r in P]); E = [i for i in range(NP) if nt[i]]; assert len(E) == 11
R = []
for bits in I.product('월금', repeat=11):
    f = {d: off[d].copy() for d in '월금'}
    for i, b in zip(E, bits): f['월'][i], f['금'][i] = b == '월', b == '금'
    R.append((f, [int(B8[:, isP & ~f[d]].any(1).sum()) for d in '월금'], [int(B8[:, ~f[d]].any(1).sum()) for d in '월금']))
rng = lambda v: (min(v), max(v))
print('2,048가지: 공공만 나쁜 날', rng([min(r[1]) for r in R]), '월+금', rng([sum(r[1]) for r in R]), '| 공공+작은 월', rng([r[2][0] for r in R]), '금', rng([r[2][1] for r in R]), '나쁜 날', rng([min(r[2]) for r in R]), '월+금', rng([sum(r[2]) for r in R]), '· 나쁜 날이 지금(51)보다 큼', sum(min(r[2]) > 51 for r in R), '같음', sum(min(r[2]) == 51 for r in R))
if len(sys.argv) > 1:
    from shapely import transform
    from shapely.geometry import Point, shape
    sg = {r['행정구역코드']: int(r['인구']) for r in csv.DictReader(open(f'{GL}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
    G = {str(f['properties']['adm_cd']): transform(shape(f['geometry']), tr, interleaved=False) for f in json.load(open(sys.argv[1]))['features'] if str(f['properties']['adm_cd']) in sg}
    ks = sorted(G); assert len(ks) == 37; pop = np.array([sg[k] for k in ks]); Q = np.array([[G[k].distance(Point(r['_xy'])) for r in P] for k in ks]) <= 1500
    gap = [max(int(pop[~Q[:, nt & ~r[0][d][:NP]].any(1)].sum()) for d in '월금') for r in R]; b = [r for r, g_ in zip(R, gap) if g_ == min(gap)]
    print('밤 최선', min(gap), len(b), '가지: 공공만 나쁜 날', rng([min(r[1]) for r in b]), '| 공공+작은 월', rng([r[2][0] for r in b]), '금', rng([r[2][1] for r in b]), '나쁜 날', rng([min(r[2]) for r in b]), '지금보다 큼·같음·작음', [sum(min(r[2]) > 51 for r in b), sum(min(r[2]) == 51 for r in b), sum(min(r[2]) < 51 for r in b)])
    assert (min(gap), len(b), rng([min(r[1]) for r in b])) == (111226, 32, (13, 19))

print('\n== 3. 민감도 24판 ==')
res = []
for rad, (s, e), full, sm in I.product((600, 800, 1000), ((900, 1020), (840, 1080)), (True, False), (False, True)):
    t = (O <= s) & (C >= e) if full else (O < e) & (C > s); v = cnt(X <= rad, off, isP | sm, t); res.append((rad, sm, tuple(v), v[0] < min(v[1:4]), v[0] < min(v[1:])))
print('판', len(res), '· 서로 다른 판', len({r[:3] for r in res}), '· (가) 월<화·수·목', sum(r[3] for r in res), '· (나) 월이 가장 적음', sum(r[4] for r in res))
for r in sorted(set(res)): print('  ', r)

print('\n== 4. 월요일에 연다고 적힌 작은도서관 k곳이 실제로 닫혀 있다면(800 m) ==')
ms = [i for i in range(NP, len(A)) if not off['월'][i]]; base = B8[:, isP & ~off['월']].any(1); print('월요일 여는 작은도서관', len(ms), '· 모두 닫히면', int(base.sum()))
for k in range(0, 6):
    v = [int((base | B8[:, [i for i in ms if i not in c]].any(1)).sum()) for c in I.combinations(ms, k)]; print(f'  k={k} 묶음 {len(v):,} 최소 {min(v)} 평균 {np.mean(v):.1f} 최대 {max(v)}')
only = B8[:, ms].any(1) & ~base; c1 = B8[only][:, ms].sum(1); print('  작은도서관만 있는 학교', int(only.sum()), '· 그중 여는 작은도서관이 1곳뿐', int((c1 == 1).sum()))
