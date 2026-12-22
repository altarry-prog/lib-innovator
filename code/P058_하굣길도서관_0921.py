r"""P058 첫 바퀴 — 초등학교 800 m 안에 평일 15~17시 내내 여는 공공도서관. 정의: lab/board/P058/본추정_정의.md
다시 돌리기: python3 code/P058_하굣길도서관_0921.py [HangJeongDong_ver20261001.geojson]   (pyproj·shapely·scipy·numpy)
geojson 은 vuski/admdongkor ver20261001 (3번 '밤 배정'과 좌표 점검에만 씀; 없으면 건너뜀). 학교 이름·좌표는 찍지 않는다."""
import collections as C, csv, gzip, json, os, re, sys
import numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from P044_휴관일풀기 import parse, sig_key  # noqa: E402
from P044_넷째바퀴 import dedup_D  # noqa: E402
CS = os.environ.get('CULTURE_STANDARD', '/home/claude/culture-standard'); GL = os.environ.get('GOV_LIB_DATA', '/home/claude/gov-lib-data')
W = '월화수목금'; BC = ('경기도', '부천시')
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
rd = lambda p: list(csv.DictReader(gzip.open(f'{CS}/data/{p}/latest.csv.gz', 'rt', encoding='utf-8-sig')))


def xy(r):
    try: la, lo = float(r['LATITUDE']), float(r['LONGITUDE'])
    except ValueError: return None
    return tr(lo, la) if 33 <= la <= 39 and 124 <= lo <= 132 else None


def hm(s):
    m = re.fullmatch(r'(\d\d?):(\d\d)', s.strip()); return int(m[1]) * 60 + int(m[2]) if m else None


# 도서관
raw = rd('lbrry')
for i, r in enumerate(raw):
    r['_i'], r['_k'], r['_p'], r['_n'] = i, sig_key(r), parse(r['CLOSE_DAY']), r['LBRRY_NM'].replace(' ', '')
pub = dedup_D([r for r in raw if r['LBRRY_SE'] == '공공도서관'])[2]
have = {(r['_k'], r['_n']) for r in pub}; ch = {}
for r in raw:
    k = (r['_k'], r['_n'])
    if r['LBRRY_SE'] == '어린이도서관' and k not in have and (k not in ch or r['REFERENCE_DATE'] > ch[k]['REFERENCE_DATE']): ch[k] = r
allv = pub + list(ch.values())
small = [r for r in raw if r['LBRRY_SE'] == '작은도서관' and r['_k'] == BC]
for r in allv + small:
    r['_xy'] = xy(r); o, c = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])
    r['_a'] = o is not None and c is not None and o <= 900 and c >= 1020
    r['_nt'] = o is not None and c is not None and o <= 1200 < c
print('도서관: 규칙 D', len(pub), '+ 어린이', len(ch), '=', len(allv), '· 좌표 없음', sum(not r['_xy'] for r in allv), dict(C.Counter(r['_k'][0] for r in allv if not r['_xy'])),
      '· 15~17시 내내 안 여는 관', sum(not r['_a'] for r in allv), '· 휴관일 모름', sum(r['_p']['모름'] for r in allv))
L = [r for r in allv if r['_xy']]; B = [r for r in allv if r['_k'] == BC]
print('부천 관', len(B), '· 요일별 매주 휴관', {d: sum(d in r['_p']['매주'] for r in B) for d in W}, '· 15~17시 여는 관', sum(r['_a'] for r in B))

# 학교
S = [r for r in rd('school-location') if r['SCHOOL_SE'] == '초등학교' and r['OPER_STTUS'] == '운영']
for r in S: r['_ad'] = r['RDNMADR'] or r['LNMADR']; r['_xy'] = xy(r); r['_sd'] = r['_ad'].split()[0]
print('초등학교', len(S), '· 좌표 없음', sum(not r['_xy'] for r in S), '(인천', sum(not r['_xy'] and r['_sd'] == '인천광역시' for r in S), ')')
SX = [r for r in S if r['_xy']]; bs = [r for r in SX if r['_ad'].startswith('경기도 부천시')]
al = [r for r in csv.DictReader(open(f'{GL}/data/schoollib/2026/초등_이용현황.csv', encoding='utf-8-sig'))]
ab = {r['SCHUL_NM'].replace(' ', ''): int(r['LYR_ALL_STDNT_FGR'] or 0) for r in al if r['ADRCD_NM'].startswith('경기도 부천시')}
print('학교알리미 2026: 전국', len(al), '부천', len(ab), '· 표준데이터 부천', len(bs), '· 이름이 같은 학교', sum(r['SCHOOL_NM'].replace(' ', '') in ab for r in bs))
wt = np.array([ab.get(r['SCHOOL_NM'].replace(' ', ''), 0) for r in bs], float); print('부천 학생 수 합', int(wt.sum()), '· 0명인 학교', int((wt == 0).sum()))


def near(ss, ls, rad): return cKDTree([r['_xy'] for r in ls]).query_ball_point([s['_xy'] for s in ss], rad)
def op(r, d, part=False): return r['_a'] and d not in r['_p']['매주'] and not (part and d in r['_p']['일부주'])


def run(lab, ss, ls, rad=800, w=None, part=False):
    N = near(ss, ls, rad); w = np.ones(len(ss)) if w is None else w
    hit = {d: np.array([any(op(ls[i], d, part) for i in n) for n in N]) for d in W}
    v = {d: float((hit[d] * w).sum()) for d in W}; T = w.sum(); mid = (v['화'] + v['수'] + v['목']) / 3
    anyd = float((np.array([any(ls[i]['_a'] for i in n) for n in N]) * w).sum())
    print(f'[{lab}] 분모 {T:,.0f} | ' + ' '.join(f'{d} {v[d]:,.0f}({v[d] / T:.1%})' for d in W) + f' | 휴관 안 따짐 {anyd:,.0f}({anyd / T:.1%}) | 월−화목 {(v["월"] - mid) / T * 100:+.1f}%p 금−화목 {(v["금"] - mid) / T * 100:+.1f}%p | 화~목엔 있고 월엔 없음 {((hit["화"] & ~hit["월"]) * w).sum():,.0f} · 월·금 둘 다 없음(화엔 있음) {((hit["화"] & ~hit["월"] & ~hit["금"]) * w).sum():,.0f}')
    return hit


print('\n== 부천 =='); run('본 추정 800m', bs, B)
for m in (500, 1000, 1500): run(f'곁판 {m}m', bs, B, m)
run('곁판 학생 수', bs, B, w=wt); run('곁판 시 밖 관도', bs, L); run('곁판 작은도서관(좌표 있는 것)도', bs, B + [r for r in small if r['_xy']])
print('작은도서관 부천', len(small), '좌표 있음', sum(bool(r['_xy']) for r in small))
near_b = [r for r in allv if r['_k'][0] == '인천광역시' and r['SIGNGU_NM'].strip() in ('부평구', '계양구')]
print('이웃 부평·계양 관', len(near_b), '좌표 없음', sum(not r['_xy'] for r in near_b))
print('\n== 전국 =='); ni = [r for r in SX if r['_sd'] != '인천광역시']
run('둘째 전국(인천 뺌) 800m', ni, L); run('곁판 일부 주도 쉼', ni, L, part=True); run('곁판 인천 넣음', SX, L)
for m in (500, 1500): run(f'곁판 {m}m', ni, L, m)
run('곁판 경기', [r for r in ni if r['_sd'] == '경기도'], L); run('곁판 경기에서 부천 뺌', [r for r in ni if r['_sd'] == '경기도' and not r['_ad'].startswith('경기도 부천시')], L)

if len(sys.argv) > 1:  # 3. 결과물 1호 배정
    from shapely.geometry import Point, shape
    from shapely.ops import transform
    sg = {r['행정구역코드']: int(r['인구']) for r in csv.DictReader(open(f'{GL}/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시군구'].startswith('부천시')}
    F = json.load(open(sys.argv[1]))['features']
    G = {str(f['properties']['adm_cd']): transform(tr, shape(f['geometry'])) for f in F if str(f['properties']['adm_cd']) in sg}
    assert len(G) == 37
    ks = sorted(G); P = np.array([sg[k] for k in ks]); D = np.array([[G[k].distance(Point(r['_xy'])) for r in B] for k in ks]) <= 1500
    print('\n부천 학교 점이 부천 37동 안', sum(any(g.covers(Point(r['_xy'])) for g in G.values()) for r in bs), '/', len(bs))
    A = np.array([[np.hypot(s['_xy'][0] - r['_xy'][0], s['_xy'][1] - r['_xy'][1]) for r in B] for s in bs]) <= 800
    nt = np.array([r['_nt'] for r in B]); af = np.array([r['_a'] for r in B]); E = [i for i in range(16) if nt[i]]
    cl = {d: np.array([d in r['_p']['매주'] for r in B]) for d in '월금'}; nmz = [r['_n'].replace('도서관', '') for r in B]
    cur = tuple('월' if cl['월'][i] else '금' for i in E); print('밤 11관', len(E), dict(C.Counter(cur)))
    R = []
    for s in range(1 << len(E)):
        a = tuple('금' if s >> j & 1 else '월' for j in range(len(E))); c = {d: cl[d].copy() for d in '월금'}
        for j, i in enumerate(E): c['월'][i], c['금'][i] = a[j] == '월', a[j] == '금'
        ng = {d: int(P[~D[:, nt & ~c[d]].any(1)].sum()) for d in '월금'}; sc = {d: int(A[:, af & ~c[d]].any(1).sum()) for d in '월금'}
        R.append((sum(x != y for x, y in zip(a, cur)), max(ng.values()), min(sc.values()), sc['월'], sc['금'], ng['월'], ng['금'], a))
    show = lambda r: f"바꿈 {r[0]} 밤 나쁜 쪽 {r[1]:,}(월 {r[5]:,}·금 {r[6]:,}) 하굣길 나쁜 쪽 {r[2]}교(월 {r[3]}·금 {r[4]}, 합 {r[3] + r[4]}) " + ' '.join(f'{nmz[i]}→{x}' for i, x, y in zip(E, r[7], cur) if x != y)
    print('지금:', show(next(r for r in R if r[0] == 0)))
    for t in ({'역곡': '금', '상동': '월'}, {'오정': '월', '상동': '월'}):
        a = tuple(t.get(nmz[i], y) for i, y in zip(E, cur)); print('1호 예:', show(next(r for r in R if r[7] == a)))
    mb = min(r[1] for r in R); best = [r for r in R if r[1] == mb]
    print(f'밤 최선 {mb:,} {len(best)}가지 · 하굣길 나쁜 쪽 분포', sorted(C.Counter(r[2] for r in best).items())); [print('   2관:', show(r)) for r in best if r[0] == 2]
    ms = max(r[2] for r in R); hb = [r for r in R if r[2] == ms]
    print(f'하굣길 최선 {ms}교 {len(hb)}가지 · 최소 바꿈 {min(r[0] for r in hb)} · 그 밤 나쁜 쪽 범위 {min(r[1] for r in hb):,}~{max(r[1] for r in hb):,} · 둘 다 최선 {sum(r[1] == mb for r in hb)}가지')
    for k in (1, 2, 3): x = [r for r in R if r[0] == k]; print(f'{k}관 바꿈 {len(x)}가지: 하굣길 나쁜 쪽 최선', max(r[2] for r in x), '분포', sorted(C.Counter(r[2] for r in x).items()))
    print('하굣길 월+금 합 범위', min(r[3] + r[4] for r in R), max(r[3] + r[4] for r in R))
    # --- 아래는 첫 계산 뒤에 더한 것(곁판) ---
    now = next(r for r in R if r[0] == 0)
    for k in (1, 2, 11):
        x = [r for r in R if 1 <= r[0] <= k]; g = [r for r in x if r[1] < now[1] and r[2] > now[2]]
        print(f'[뒤에 더함] {k}관까지 바꿈 {len(x)}가지 중 밤도 하굣길도 지금보다 나은 것 {len(g)}가지 · 그중 밤 최소 {min(r[1] for r in g):,}(하굣길 {max(r[2] for r in g if r[1] == min(q[1] for q in g))}교) · 하굣길 최대 {max(r[2] for r in g)}교(밤 {min(r[1] for r in g if r[2] == max(q[2] for q in g)):,}) · 밤은 나아지고 하굣길은 나빠지는 것 {sum(r[1] < now[1] and r[2] < now[2] for r in x)}')
    for lab, rad, ww in (('500m', 500, None), ('800m', 800, None), ('1000m', 1000, None), ('1500m', 1500, None), ('800m 학생 수', 800, wt)):
        Q = np.array([[np.hypot(s['_xy'][0] - r['_xy'][0], s['_xy'][1] - r['_xy'][1]) for r in B] for s in bs]) <= rad; v = np.ones(64) if ww is None else ww
        def sch(a):
            c = {d: cl[d].copy() for d in '월금'}
            for j, i in enumerate(E): c['월'][i], c['금'][i] = a[j] == '월', a[j] == '금'
            return tuple(int((Q[:, af & ~c[d]].any(1) * v).sum()) for d in '월금')
        ex = [tuple(t.get(nmz[i], y) for i, y in zip(E, cur)) for t in ({'역곡': '금', '상동': '월'}, {'오정': '월', '상동': '월'})]
        b = [min(sch(r[7])) for r in best]; c0 = min(sch(cur))
        print(f'[뒤에 더함] {lab} (월,금) 지금 {sch(cur)} · 1호 표준 예 {sch(ex[0])} · 1호 자료실 예 {sch(ex[1])} · 밤 최선 32가지 나쁜 쪽 {min(b)}~{max(b)} (지금보다 나음 {sum(x > c0 for x in b)}·같음 {sum(x == c0 for x in b)}·못함 {sum(x < c0 for x in b)})')
    mf = [i for i in range(16) if cl['월'][i] or cl['금'][i]]; z = []
    for i in mf:
        c = {d: cl[d].copy() for d in '월금'}; c['월'][i], c['금'][i] = cl['금'][i], cl['월'][i]
        z.append(min(int(A[:, af & ~c[d]].any(1).sum()) for d in '월금'))
    print('[뒤에 더함] 밤에 닫는 관까지 월·금 휴관', len(mf), '관 중 1관만 바꿀 때 하굣길 나쁜 쪽 최선', max(z), '교(맛보기 23교와 견줌)')
    # 좌표 점검: 학교 점이 든 행정동의 시군구가 주소에 적힌 시군구와 같은가
    from shapely import STRtree
    g = [transform(tr, shape(f['geometry'])) for f in F]; T = STRtree(g); C0 = C.Counter()
    for r in SX:
        h = T.query(Point(r['_xy']), predicate='within'); q = F[h[0]]['properties'] if len(h) else None
        C0['바다·밖' if q is None else '같음' if all(w in q['sggnm'].replace(' ', '') for w in r['_ad'].split()[1:2]) or q['sidonm'].startswith('세종') and r['_sd'].startswith('세종') else '다름'] += 1
    print('[좌표 점검] 학교 점의 시군구와 주소', dict(C0))
