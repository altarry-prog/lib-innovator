"""열째 바퀴 검증원(2026-12-22 03:21): C041-05·C041-09 독립 재계산. 연구원 코드 안 봄."""
import csv, gzip, re, sys, collections, glob, os
STD = '/home/claude/culture-standard/data/lbrry/latest.csv.gz'
RR = '/home/claude/gov-lib-data/data/reading-rooms/list.csv'
ORD = '/home/claude/gov-lib-data/data/ordinance'
OUT = '/tmp/claude-0/-home-claude/46a024be-cfe2-56c2-8576-e30712d303a7/scratchpad/검증0321/c041_05_내명단.csv'

def rd(p, gz=False):
    f = gzip.open(p, 'rt', encoding='utf-8-sig') if gz else open(p, encoding='utf-8-sig')
    return list(csv.DictReader(f))

STRIP = '--strip' in sys.argv  # 표준 SIGNGU_NM 끝 전각공백(U+3000) 지움 여부
std = rd(STD, True); rr = rd(RR)
print('표준', len(std), '열람실', len(rr))

def sido_eq(r, s):
    if r == s: return True
    return r in ('전라남도', '광주광역시') and s == '전남광주통합특별시'
def sgg_set(x):
    out = {x['sggNm'].strip()}
    t = x['lclgvNm'].split()
    if len(t) >= 2: out.add(t[1])
    return out
def norm(n):
    n = re.sub(r'\([^)]*\)', '', n); n = re.sub(r'\s+', '', n)
    if n.endswith('도서관'): n = n[:-3]
    return n
def naddr(a):
    a = re.sub(r'\([^)]*\)', '', a or ''); return re.sub(r'\s+', '', a)

def match_loose(x):
    cands = [i for i, s in enumerate(std) if sido_eq(x['ctpvNm'].strip(), s['CTPRVN_NM'].strip()) and (s['SIGNGU_NM'].strip() if STRIP else s['SIGNGU_NM']) in sgg_set(x)]
    nx = norm(x['pblibNm'])
    a = [i for i in cands if norm(std[i]['LBRRY_NM']) == nx]
    if len(a) == 1: return a[0], '가'
    ax = naddr(x['pblibRoadNmAddr'])
    b = [i for i in cands if ax and naddr(std[i]['RDNMADR']) == ax]
    if len(b) == 1: return b[0], '나'
    c = [i for i in cands if len(nx) >= 3 and len(norm(std[i]['LBRRY_NM'])) >= 3 and (nx in norm(std[i]['LBRRY_NM']) or norm(std[i]['LBRRY_NM']) in nx)]
    if len(c) == 1: return c[0], '다'
    return None, None

m = {}
for j, x in enumerate(rr):
    i, step = match_loose(x)
    if i is not None: m[j] = (i, step)
cnt = collections.Counter(i for i, _ in m.values())
drop = [j for j, (i, _) in m.items() if cnt[i] > 1]
for j in drop: del m[j]
print('느슨판 붙음', len(m), '겹쳐 뺌', len(drop), '단계', collections.Counter(s for _, s in m.values()))
print('표준 종류', collections.Counter(std[i]['LBRRY_SE'] for i, _ in m.values()))

def tm_s(v):
    v = (v or '').strip()
    if not v or v == '00:00' or not re.match(r'^\d{1,2}:\d{2}$', v): return None
    h, mm = v.split(':'); return int(h) * 60 + int(mm)
def tm_r(v):
    v = (v or '').strip()
    if not v or not v.isdigit() or len(v) < 4: return None
    if v.startswith('2400'): return 1440
    t = int(v[:2]) * 60 + int(v[2:4])
    return None if t == 0 else t   # 000000 은 모름으로 봄(00:00 규칙 대칭)
def judge(so, sc, ro, rc, t):
    if None in (so, sc, ro, rc): return '모름'
    if abs(so - ro) <= t and abs(sc - rc) <= t: return '같음'
    if so >= ro - t and sc <= rc + t: return '짧음'
    if so <= ro + t and sc >= rc - t: return '김'
    return '엇갈림'

rows = []
for t in (0, 30):
    c = collections.Counter(); closeonly = collections.Counter(); short_sameclose = 0
    for j, (i, step) in m.items():
        s, x = std[i], rr[j]
        so, sc = tm_s(s['WEEKDAY_OPER_OPEN_HHMM']), tm_s(s['WEEKDAY_OPER_COLSE_HHMM'])
        ro, rc = tm_r(x['wkdyOperBgngTm']), tm_r(x['wkdyOperEndTm'])
        g = judge(so, sc, ro, rc, t); c[g] += 1
        if t == 0:
            if None not in (sc, rc):
                closeonly['같음' if sc == rc else ('이름' if sc < rc else '늦음')] += 1
            if g == '짧음' and sc == rc: short_sameclose += 1
            rows.append([x['ctpvNm'], x['lclgvNm'], x['pblibNm'], s['LBRRY_NM'], step, s['WEEKDAY_OPER_OPEN_HHMM'], s['WEEKDAY_OPER_COLSE_HHMM'], x['wkdyOperBgngTm'], x['wkdyOperEndTm'], g])
    print(f'허용 {t}분', dict(c))
    if t == 0: print('폐관만', dict(closeonly), '짧음중 폐관같음', short_sameclose)
with open(OUT, 'w', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['ctpvNm','lclgvNm','pblibNm','LBRRY_NM','단계','표준개관','표준폐관','열람개관','열람폐관','판정0분']); w.writerows(rows)

# ---- C041-09: 부천 표준 공공도서관(교육청 아님) 평일 시각
print('--- C041-09 표준 부천')
bc = [s for s in std if s['CTPRVN_NM'] == '경기도' and s['SIGNGU_NM'].startswith('부천') and s['LBRRY_SE'] == '공공도서관']
for s in bc:
    print(s['LBRRY_NM'], '|', s['OPER_INSTITUTION_NM'], '|', s['WEEKDAY_OPER_OPEN_HHMM'], s['WEEKDAY_OPER_COLSE_HHMM'])

# ---- C014-23 열람실판 하한(지금·(가)·(나)) — 주장 문장의 정의대로
if '--p014' in sys.argv:
    import json, itertools, numpy as np, shapely
    from shapely.geometry import shape, Point
    from pyproj import Transformer
    GEO = sys.argv[sys.argv.index('--p014') + 1]
    tr = Transformer.from_crs(4326, 5179, always_xy=True)
    sg = [r for r in rd('/home/claude/gov-lib-data/data/sgis/emd_2025.csv') if r['시군구'].startswith('부천')]
    pop = {r['행정구역코드']: int(r['인구']) for r in sg}
    print('SGIS 부천 동', len(pop), '인구합', sum(pop.values()))
    gj = json.load(open(GEO, encoding='utf-8'))
    dongs = []
    for f in gj['features']:
        cd = str(f['properties'].get('adm_cd'))
        if cd in pop:
            g = shapely.transform(shape(f['geometry']), lambda xy: np.column_stack(tr.transform(xy[:, 0], xy[:, 1])))
            dongs.append((cd, f['properties'].get('adm_nm'), g))
    print('다각형 맞춘 동', len(dongs))
    libs = [s for s in std if s['LBRRY_SE'] == '공공도서관' and s['RDNMADR'].startswith('경기도 부천시')]
    print('도서관', len(libs))
    DAYS = '월화수목금'
    def closed(cd):
        cd = cd.split('국가지정공휴일')[0]
        return {p for p in cd.split('+') if len(p) == 1}
    L = []
    for s in libs:
        o, c = tm_s(s['WEEKDAY_OPER_OPEN_HHMM']), tm_s(s['WEEKDAY_OPER_COLSE_HHMM'])
        ev = o is not None and c is not None and o <= 1200 and c > 1200
        x, y = tr.transform(float(s['LONGITUDE']), float(s['LATITUDE']))
        L.append(dict(n=s['LBRRY_NM'], cl=closed(s['CLOSE_DAY']), ev=ev, p=Point(x, y)))
    for l in L: print(' ', l['n'], sorted(l['cl']), l['ev'])
    D = np.array([[d[2].distance(l['p']) for l in L] for d in dongs])  # 동×관
    P = np.array([pop[d[0]] for d in dongs])
    def lower(openmask_day, extra=None):  # openmask_day: 요일별 관 열림 bool 배열
        worst = 0
        for m in openmask_day:
            cov = (D[:, m] <= 1500).any(axis=1) if m.any() else np.zeros(len(dongs), bool)
            if extra is not None: cov = cov | extra
            worst = max(worst, P[~cov].sum())
        return worst
    base = [np.array([l['ev'] and d not in l['cl'] for l in L]) for d in DAYS]
    print('지금 열람실판 하한', lower(base))
    tue = [i for i, l in enumerate(L) if l['ev'] and '화' not in l['cl']]
    print('화 20시 여는 관', len(tue), [L[i]['n'] + ''.join(sorted(L[i]['cl'])) for i in tue])
    best = None
    for bits in itertools.product('월금', repeat=len(tue)):
        cl = {i: b for i, b in zip(tue, bits)}
        m = [np.array([l['ev'] and ((d != cl[k]) if k in cl else d not in l['cl']) for k, l in enumerate(L)]) for d in DAYS]
        v = lower(m)
        nchg = sum(1 for i, b in cl.items() if b not in L[i]['cl'])
        if best is None or (v, nchg) < best[:2]: best = (v, nchg, bits)
    print('(가) 최선 하한', best[0], '바꾼 관', best[1], [L[i]['n'] + '→' + b for i, b in zip(tue, best[2]) if b not in L[i]['cl']])
    # (나) 50m 격자
    allg = shapely.union_all([d[2] for d in dongs]); x0, y0, x1, y1 = allg.bounds
    xs = np.arange(np.ceil(x0 / 50) * 50, x1 + 1, 50); ys = np.arange(np.ceil(y0 / 50) * 50, y1 + 1, 50)
    gx, gy = np.meshgrid(xs, ys); pts = shapely.points(gx.ravel(), gy.ravel())
    inside = np.zeros(len(pts), bool)
    for d in dongs: inside |= shapely.contains(d[2], pts)
    pts = pts[inside]; print('(나) 후보점', len(pts))
    ND = np.array([shapely.distance(d[2], pts) for d in dongs]) <= 1500  # 동×점
    covs = [(D[:, m] <= 1500).any(axis=1) if m.any() else np.zeros(len(dongs), bool) for m in base]
    worst = np.zeros(len(pts))
    for cv in covs:
        un = ~(cv[:, None] | ND)
        worst = np.maximum(worst, (P[:, None] * un).sum(axis=0))
    mn = worst.min(); idx = np.where(worst == mn)[0]
    dn = collections.Counter(next(d[1] for d in dongs if d[2].contains(pts[i])) for i in idx)
    print('(나) 최소 하한', int(mn), '점 수', len(idx), dict(dn))
