# -*- coding: utf-8 -*-
"""P001·P014·P021 주장 독립 재검증 (12-21 21시 바퀴, Opus 검증원).

연구원 스크립트를 보지 않고 원천에서 처음부터 다시 센다. 외부 라이브러리 없이 돈다.
좌표는 계산에만 쓰고 출력하지 않는다(동 이름·인구·거리 집계만 낸다).

쓰는 법:
  python3 code/검증_P001_P014_P021_2121.py <gov-lib-data 경로> <culture-standard 경로> <행정동 geojson 경로> [lib-innovator 경로]
행정동 경계: https://raw.githubusercontent.com/vuski/admdongkor/master/ver20261001/HangJeongDong_ver20261001.geojson
(CC BY 4.0, 원자료 SGIS 행정동 경계 공공누리 1유형)
"""
import csv, gzip, json, math, re, sys
from collections import Counter, defaultdict

GLD, CS, GEO = sys.argv[1], sys.argv[2], sys.argv[3]
LAB = sys.argv[4] if len(sys.argv) > 4 else '.'

R = 6371.0088
LAT0 = 37.50
KX = math.pi / 180 * R * math.cos(math.radians(LAT0))  # km per deg lon
KY = math.pi / 180 * R                                   # km per deg lat


def hav(a, b):
    (x1, y1), (x2, y2) = a, b
    p1, p2 = math.radians(y1), math.radians(y2)
    dp, dl = p2 - p1, math.radians(x2 - x1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def pip_ring(pt, ring):
    x, y = pt; ins = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]; x2, y2 = ring[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xi > x:
                ins = not ins
    return ins


def pip(pt, mpoly):
    for poly in mpoly:
        if pip_ring(pt, poly[0]) and not any(pip_ring(pt, h) for h in poly[1:]):
            return True
    return False


def ring_area_c(ring):
    a = cx = cy = 0.0; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]; x2, y2 = ring[(i + 1) % n]
        c = x1 * y2 - x2 * y1
        a += c; cx += (x1 + x2) * c; cy += (y1 + y2) * c
    return a / 2, cx, cy


def area_centroid(mpoly):
    # 경위도를 국소 평면(km)으로 바꿔 면적 가중 중심
    A = MX = MY = 0.0
    for poly in mpoly:
        for k, ring in enumerate(poly):
            a, cx, cy = ring_area_c([(x * KX, y * KY) for x, y in ring])
            if a == 0: continue
            gx, gy = cx / (6 * a), cy / (6 * a)      # 고리 하나의 중심
            w = abs(a) if k == 0 else -abs(a)        # 바깥 고리 +, 구멍 -
            A += w; MX += w * gx; MY += w * gy
    return (MX / A / KX, MY / A / KY)


def vertex_mean(mpoly):
    pts = [p for poly in mpoly for p in poly[0][:-1]]
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def rep_point(mpoly):
    # 가장 큰 조각에서, 면적 중심 위도를 지나는 가로선의 가장 긴 안쪽 구간 가운데(항상 경계 안)
    best = max(mpoly, key=lambda p: abs(ring_area_c([(x * KX, y * KY) for x, y in p[0]])[0]))
    cx, cy = area_centroid([best])
    for dy in [0, 1e-5, -1e-5, 3e-5, -3e-5]:
        y = cy + dy; xs = []
        for ring in best:
            n = len(ring)
            for i in range(n):
                x1, y1 = ring[i]; x2, y2 = ring[(i + 1) % n]
                if (y1 > y) != (y2 > y):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        if len(xs) >= 2:
            segs = [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]
            a, b = max(segs, key=lambda s: s[1] - s[0])
            return ((a + b) / 2, y)
    return (cx, cy)


def seg_dist_km(p, a, b):
    px, py = p[0] * KX, p[1] * KY; ax, ay = a[0] * KX, a[1] * KY; bx, by = b[0] * KX, b[1] * KY
    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def edge_dist(p, mpoly):
    return min(seg_dist_km(p, r[i], r[(i + 1) % len(r)]) for poly in mpoly for r in poly for i in range(len(r)))


# ---------- 원천 읽기 ----------
def sgis(year):
    rows = list(csv.DictReader(open(f'{GLD}/data/sgis/emd_{year}.csv', encoding='utf-8-sig')))
    return {r['행정구역코드']: r for r in rows if r['시군구'].startswith('부천')}

S25 = sgis(2025); S20 = sgis(2020)
POP = {c: int(r['인구']) for c, r in S25.items()}
NAME = {c: r['행정구역명'] for c, r in S25.items()}
TOT = sum(POP.values())

geo = json.load(open(GEO, encoding='utf-8'))
G = {}
for f in geo['features']:
    p = f['properties']
    if p['adm_cd'] in S25:
        g = f['geometry']; mp = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        G[p['adm_cd']] = dict(nm=p['adm_nm'].split()[-1], gu=p['sggnm'].replace('부천시', ''), cd2=p['adm_cd2'], mp=mp)

std = list(csv.DictReader(gzip.open(f'{CS}/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
def isbc(x): return '부천' in (x['SIGNGU_NM'] or '') or (x['RDNMADR'] or '').startswith('경기도 부천')
BL = [x for x in std if isbc(x) and x['LBRRY_SE'] == '공공도서관']
for x in BL: x['pt'] = (float(x['LONGITUDE']), float(x['LATITUDE']))

out = {}
def say(k, v):
    out[k] = v; print(f'{k}: {v}')

# ---------- C001-01 ----------
mois = [r for r in csv.reader(open(f'{GLD}/data/population/by_sigungu_202512.csv', encoding='utf-8-sig')) if len(r) > 3 and r[1] == '부천시']
say('C001-01', f'SGIS2025 {len(POP)}동 합 {TOT} / 행안부202512 {mois[0][3]} / 차 {TOT-int(mois[0][3])} ({(TOT-int(mois[0][3]))/int(mois[0][3])*100:.2f}%)')

# ---------- C021-01·02 ----------
gu = Counter(r['시군구'] for r in S25.values())
same = all(set((c, r['행정구역명']) for c, r in sgis(y).items()) == set((c, r['행정구역명']) for c, r in S25.items()) for y in range(2020, 2025))
say('C021-01', f'{len(S25)}동 {dict(gu)} 2020~2025 코드·이름 같음={same}')
link = {r['SGIS코드']: r for r in csv.DictReader(open(f'{LAB}/lab/board/P021/부천37동_코드연결표.csv', encoding='utf-8-sig'))}
m_name = sum(G[c]['nm'] == NAME[c] for c in G)
m_cd2 = sum(link.get(c, {}).get('행정기관코드(경계사본)') == G[c]['cd2'] for c in G)
pref = Counter((c[:5], G[c]['cd2'][:5]) for c in G)
say('C021-02', f'경계 adm_cd∩SGIS={len(G)}/37, 이름 같음 {m_name}, 연결표 10자리 같음 {m_cd2}, 구 접두 {dict(pref)}, adm_cd2 고유 {len(set(g["cd2"] for g in G.values()))}')

# ---------- 도서관 → 동 ----------
for x in BL:
    x['dong'] = [c for c in G if pip(x['pt'], G[c]['mp'])]
    x['edge'] = min(edge_dist(x['pt'], G[c]['mp']) for c in x['dong']) if x['dong'] else None
libdong = Counter(c for x in BL for c in x['dong'])
say('C014-04', f'표준 공공 {len(BL)}곳 → {len(libdong)}개 동, 2곳 이상 동={[NAME[c] for c,n in libdong.items() if n>1]}, 꿈여울={[NAME[c] for x in BL if "꿈여울" in x["LBRRY_NM"] for c in x["dong"]]}, 역곡밝은={[NAME[c] for x in BL if "역곡밝은" in x["LBRRY_NM"] for c in x["dong"]]}, 경계 100m 안 {sum(x["edge"]<0.1 for x in BL)}곳·110m 안 {sum(x["edge"]<0.11 for x in BL)}곳')
HAS = set(libdong)
say('C001-05', f'있음 {len(HAS)}동 {sum(POP[c] for c in HAS)}명 / 없음 {37-len(HAS)}동 {sum(POP[c] for c in POP if c not in HAS)}명')

# ---------- C014-01 총람 대조 ----------
ch = [r for r in csv.DictReader(open(f'{GLD}/data/chongram-lib/list.csv', encoding='utf-8-sig')) if r['sggCd'] == '41190']
def norm(s): return s.replace('부천시립', '').strip()
cn = set(norm(r['lbrryNm']) for r in ch); sn = set(norm(x['LBRRY_NM']) for x in BL)
say('C014-01', f'표준 {len(BL)}곳 좌표 {sum(1 for x in BL if x["LATITUDE"])} / 총람 {len(ch)}곳 / 총람에만 {sorted(cn-sn)} / 표준에만 {sorted(sn-cn)}')

# ---------- C001-02·03·06·07 이름 규칙 ----------
def bracket(addr):
    m = re.findall(r'\(([^)]*?동)\)', addr)
    return m[0].strip() if m else None
GU_OF = {c: G[c]['gu'] for c in G}
def cand(addr):
    d = bracket(addr); stem = d[:-1] if d else None
    gm = re.search(r'(원미구|소사구|오정구)', addr)
    cs = [c for c in G if stem and NAME[c].startswith(stem)]
    if gm: cs = [c for c in cs if GU_OF[c] == gm.group(1)]
    return d, cs, (gm.group(1) if gm else None)
res = Counter(); rows = []
for r in ch:
    d, cs, g = cand(r['instAddr'])
    k = '실패' if not cs else ('확실' if len(cs) == 1 else '모호')
    res[k] += 1; rows.append((norm(r['lbrryNm']), d, g, [NAME[c] for c in cs], k))
say('C001-02', f'{dict(res)}')
for t in rows: print('   ', t)
# 역곡도서관 주소 구와 역곡3동의 구
say('역곡규칙', f'역곡도서관 주소 구={[t[2] for t in rows if t[0]=="역곡도서관"]}, 역곡동 어간 후보(구 거르기 전)={[NAME[c] for c in G if NAME[c].startswith("역곡")]}, 역곡3동 경계 구={[G[c]["gu"] for c in G if NAME[c]=="역곡3동"]}, SGIS 구={[S25[c]["시군구"] for c in S25 if NAME[c]=="역곡3동"]}')
def nocand(assign_fail_to_gu, with_gu_filter=True):
    cov = set()
    for r in ch:
        d, cs, g = cand(r['instAddr'])
        if not with_gu_filter:
            stem = d[:-1] if d else None; cs = [c for c in G if stem and NAME[c].startswith(stem)]
        if cs: cov |= set(cs)
        elif assign_fail_to_gu and g: cov |= {c for c in G if GU_OF[c] == g}
    no = [c for c in G if c not in cov]
    return sorted(NAME[c] for c in no), sum(POP[c] for c in no)
for a in (True, False):
    for gf in (True, False):
        n, p = nocand(a, gf)
        say(f'후보없음 실패구배정={a} 구거르기={gf}', f'{len(n)}곳 {p}명 {n}')
b = [c for c in S25 if NAME[c] == '범박동'][0]
say('범박', f'2020 {S20[b]["인구"]} → 2025 {S25[b]["인구"]} ({(int(S25[b]["인구"])/int(S20[b]["인구"])-1)*100:+.2f}%)')
# C001-07
ok = 0; bad = []
for x in BL:
    d, cs, g = cand(x['RDNMADR'] if bracket(x['RDNMADR'] or '') else [r['instAddr'] for r in ch if norm(r['lbrryNm']) == norm(x['LBRRY_NM'])][0])
    if set(x['dong']) & set(cs): ok += 1
    else: bad.append((norm(x['LBRRY_NM']), d, [NAME[c] for c in x['dong']]))
say('C001-07', f'동 이름 후보 안 {ok}/16, 어긋남 {bad}')

# ---------- 거리 ----------
CEN = {
    '면적중심': {c: area_centroid(G[c]['mp']) for c in G},
    '꼭짓점평균': {c: vertex_mean(G[c]['mp']) for c in G},
    '안쪽대표점': {c: rep_point(G[c]['mp']) for c in G},
}
def dist_table(libs, cen):
    return {c: min(hav(cen[c], l['pt']) for l in libs) for c in G}
def summ(dt, th):
    o = [c for c in dt if dt[c] > th]
    return len(o), sum(POP[c] for c in o), sorted((NAME[c], round(dt[c], 2)) for c in o)
DT = {}
for k, cen in CEN.items():
    dt = dist_table(BL, cen); DT[k] = dt
    for th in (1.0, 1.5, 2.0):
        n, p, l = summ(dt, th)
        say(f'C014-02 {k} >{th}km', f'{n}동 {p}명 ({p/TOT*100:.1f}%) {l if th>=1.5 else ""}')
    print('    1.0~1.1km 동:', sorted((NAME[c], round(v, 3)) for c, v in dt.items() if 0.95 < v <= 1.1))

# C014-03 부천 밖 포함
bc = CEN['면적중심']; cx = sum(v[0] for v in bc.values()) / 37; cy = sum(v[1] for v in bc.values()) / 37
OUT = [x for x in std if not isbc(x) and x['LBRRY_SE'] in ('공공도서관', '어린이도서관', '장애인도서관') and x['LATITUDE'].strip()]
for x in OUT: x['pt'] = (float(x['LONGITUDE']), float(x['LATITUDE']))
OUT = [x for x in OUT if hav((cx, cy), x['pt']) <= 15]
say('C014-03 바깥 15km 안', f'{len(OUT)}곳')
for k, cen in CEN.items():
    dt = dist_table(BL + OUT, cen)
    for th in (1.0, 1.5, 2.0):
        n, p, l = summ(dt, th)
        say(f'C014-03 {k} >{th}km', f'{n}동 {p}명 {l if th>=1.5 else ""}')

# C014-05 탐욕 추가 (면적중심)
for k in ('면적중심', '안쪽대표점'):
    cen = CEN[k]; libs = [l['pt'] for l in BL]; steps = []
    for step in range(2):
        best = None
        for c in sorted(G, key=lambda c: NAME[c]):
            cand_l = libs + [cen[c]]
            o = sum(POP[d] for d in G if min(hav(cen[d], q) for q in cand_l) > 1.5)
            if best is None or o < best[1]: best = (c, o)
        libs.append(cen[best[0]]); steps.append((NAME[best[0]], best[1]))
    say(f'C014-05 {k}', steps)

# ---------- 교차표 (C001-05 × C014-02) ----------
for k in CEN:
    dt = DT[k]; t = defaultdict(lambda: [0, 0, []])
    for c in G:
        key = ('있음' if c in HAS else '없음', '밖' if dt[c] > 1.5 else '안')
        t[key][0] += 1; t[key][1] += POP[c]; t[key][2].append(NAME[c])
    say(f'교차 {k}', {f'{a}/{b}': (v[0], v[1], v[2] if b == '밖' else '') for (a, b), v in sorted(t.items())})

# ---------- 평일 20시 개관 (GPT P014) ----------
def open_at(x, day, hhmm='20:00'):
    o, c = x['WEEKDAY_OPER_OPEN_HHMM'], x['WEEKDAY_OPER_COLSE_HHMM']
    closed = re.split(r'\+', x['CLOSE_DAY'] or '')
    if day in [s.strip()[:1] for s in closed]: return False
    return o <= hhmm < c
for day in ('월', '화', '수', '목', '금'):
    lib = [x for x in BL if open_at(x, day)]
    for k in CEN:
        dt = dist_table(lib, CEN[k])
        n, p, l = summ(dt, 1.5)
        say(f'20시 {day} {k}', f'여는 관 {len(lib)}곳 → 1.5km 밖 {n}동 {p}명 {l}')

json.dump(out, open('/dev/null', 'w'))

# ---------- 덧붙임: 판정표·동점·경계 근처·GPT 1km ----------
cov_name = set(); cov_gu = set()
for r in ch:
    d, cs, g = cand(r['instAddr'])
    if cs: cov_name |= set(cs)
    elif g: cov_gu |= {c for c in G if GU_OF[c] == g}
cls = Counter('좌표로 있음' if c in HAS else '이름 후보만' if c in cov_name else '구만 일치' if c in cov_gu else '후보 없음' for c in G)
say('C001-06 판정표', dict(cls))
say('경계 근처 도서관', sorted((norm(x['LBRRY_NM']), round(x['edge'] * 1000)) for x in BL if x['edge'] < 0.15))
cen = CEN['면적중심']; libs = [l['pt'] for l in BL]
ties = sorted(NAME[c] for c in G if sum(POP[d] for d in G if min(hav(cen[d], q) for q in libs + [cen[c]]) > 1.5) == 18661)
say('C014-05 1곳째 동점(18,661명) 후보', f'{len(ties)}동 {ties}')
for k in CEN:
    dt = DT[k]; no = [c for c in G if c not in HAS]
    say(f'GPT 22동 중 1.0km 안 {k}', sum(dt[c] <= 1.0 for c in no))
    dto = dist_table(BL + OUT, CEN[k])
    say(f'GPT 22동 중 바깥 포함 1.5km 안 {k}', sum(dto[c] <= 1.5 for c in no))
    print('    상3동 바깥 포함 거리', [round(dto[c], 2) for c in G if NAME[c] == '상3동'])
