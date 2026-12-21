#!/usr/bin/env python3
"""P001/P021 v2: 부천 공공도서관 -> 행정동 연결을 '좌표 + 행정동 경계'로 확정하고,
이름 연결(v1)과 비교해 행정동 37곳 x 판정 표를 만든다.
사용: python3 P001_행정동연결_v2.py [gov-lib-data] [culture-standard] [bucheon-diorama(경계만 읽음, 비공개 저장소)]
출력에는 좌표·상세주소를 찍지 않는다(도서관 이름·행정동 이름·건수만).
경계 원천: SGIS 행정동 경계(공공누리 1유형) · vuski/admdongkor ver20261001(CC BY 4.0) — 사본이 bucheon-diorama/data/map/bucheon.json 에 있음.
좌표 원천: 전국도서관표준데이터(culture-standard/data/lbrry/latest.csv.gz, 기준 2026-06-26)."""
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import csv, gzip, json, math, re, sys, collections
G = sys.argv[1] if len(sys.argv) > 1 else _os.path.join(LAB_DATA, 'gov-lib-data')
S = sys.argv[2] if len(sys.argv) > 2 else _os.path.join(LAB_DATA, 'culture-standard')
D = sys.argv[3] if len(sys.argv) > 3 else _os.path.join(LAB_DATA, 'bucheon-diorama')
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))
# --- SGIS 2025 동(코드·구·인구)
dongs = {}
for r in rd(f'{G}/data/sgis/emd_2025.csv'):
    if '부천' in r['시군구']: dongs[r['행정구역명']] = (r['행정구역코드'], r['시군구'].replace('부천시 ', ''), int(r['인구']))
print('SGIS 부천 동', len(dongs), '합', sum(v[2] for v in dongs.values()))
# --- 경계
bj = json.load(open(f'{D}/data/map/bucheon.json', encoding='utf-8'))
bd = {d['name']: d for d in bj['dong']}
print('경계 동', len(bd), '| SGIS와 이름 같음', set(bd) == set(dongs), '| 코드 같음', all(bd[n]['code'] == dongs[n][0] for n in dongs if n in bd))
# P021: SGIS 코드 <-> 경계 사본(행정기관코드 10자리) 코드를 동 이름으로 잇는다
import os
code_map = [(n, dongs[n][0], bd[n]['code']) for n in sorted(dongs, key=lambda x: dongs[x][0])]
print('코드 연결 37건, 이름 1:1', len({c[1] for c in code_map}) == 37 and len({c[2] for c in code_map}) == 37, '| SGIS코드 앞 5자리', collections.Counter(c[1][:5] for c in code_map), '| 경계코드 앞 5자리', collections.Counter(c[2][:5] for c in code_map))
OUT = os.environ.get('P021_OUT')
if OUT:
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['행정동', '구', 'SGIS코드', '행정기관코드(경계사본)', '인구2025(SGIS)'])
        for n, a, b in code_map: w.writerow([n, dongs[n][1], a, b, dongs[n][2]])
def inring(x, y, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]; x2, y2 = ring[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
KX, KY = 111320 * math.cos(math.radians(37.5)), 110540
def dist_m(x, y, ring):
    best = 1e18
    for i in range(len(ring)):
        ax, ay = ring[i]; bx, by = ring[(i + 1) % len(ring)]
        px, py, qx, qy = (x - ax) * KX, (y - ay) * KY, (bx - ax) * KX, (by - ay) * KY
        L = qx * qx + qy * qy; t = 0 if L == 0 else max(0, min(1, (px * qx + py * qy) / L))
        best = min(best, math.hypot(px - t * qx, py - t * qy))
    return best
def locate(lon, lat):
    hit = []
    for n, d in bd.items():
        if any(inring(lon, lat, ring) for ring in d['rings']): hit.append(n)
    if len(hit) != 1: return hit, None
    return hit, min(dist_m(lon, lat, ring) for ring in bd[hit[0]]['rings'])
# --- 표준데이터 부천
rows = list(csv.DictReader(gzip.open(f'{S}/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
bc = [r for r in rows if '부천' in r['SIGNGU_NM'] or '부천' in r['INSTT_NM'] or r['RDNMADR'].startswith('경기도 부천시')]
print('표준데이터 부천', len(bc), collections.Counter(r['LBRRY_SE'] for r in bc))
placed = []   # (이름, 종류, 동 or None, 경계까지 m)
for r in bc:
    try: lon, lat = float(r['LONGITUDE']), float(r['LATITUDE'])
    except ValueError: placed.append((r['LBRRY_NM'], r['LBRRY_SE'], None, None, r['RDNMADR'])); continue
    hit, dm = locate(lon, lat)
    placed.append((r['LBRRY_NM'], r['LBRRY_SE'], hit[0] if len(hit) == 1 else None, dm, r['RDNMADR']))
# 주소의 구와 경계의 구가 다른 곳 표시
mism = [(n, k, d, a) for n, k, d, m, a in placed if d and not any(g in a for g in [f'부천시 {dongs[d][1]}'])]
print('좌표 못 찾음', [p[0] for p in placed if p[2] is None])
print('주소의 구 != 경계의 구:', [(n, d) for n, k, d, a in mism])
print('경계까지 100 m 안(경계 단순화 오차 가능):', [(n, d, round(m)) for n, k, d, m, a in placed if d and m is not None and m < 100])
pub = {n.replace('부천시립', ''): d for n, k, d, m, a in placed if k == '공공도서관'}
smallc = collections.Counter(d for n, k, d, m, a in placed if k == '작은도서관' and d)
print('표준 공공도서관 -> 행정동:'); [print('  ', n, d) for n, d in sorted(pub.items())]
# --- 총람 18 vs 표준 16 이름 대응(총람에만 있는 곳)
chong = [r for r in rd(f'{G}/data/chongram-lib/list.csv') if r['sggCd'] == '41190']
cn = [r['lbrryNm'].replace('부천시립', '') for r in chong]
print('총람에만 있고 표준에 없음:', [n for n in cn if n not in pub], '| 표준에만:', [n for n in pub if n not in cn])
# --- 이름 연결(v1과 같은 규칙)
def nm_link(addr):
    m = re.search(r'\(([^)]*?동)\)', addr)
    d = m.group(1) if m else None
    if not d: return None, []
    c = [n for n in dongs if n == d or re.fullmatch(re.escape(d[:-1]) + r'\d동', n) or n.startswith(d[:-1])]
    return d, c
name_c = collections.defaultdict(set); gu_c = collections.defaultdict(set)
for r in chong:
    d, c = nm_link(r['instAddr']); gu = next((g for g in ('원미구', '소사구', '오정구') if g in r['instAddr']), None)
    if c:
        cc = [n for n in c if not gu or dongs[n][1] == gu]
        for n in cc: name_c[n].add(r['lbrryNm'])
    else:
        for n in dongs:
            if not gu or dongs[n][1] == gu: gu_c[n].add(r['lbrryNm'])
# --- 공공도서관 좌표 확정(표준 16 + 총람에만 있는 2곳은 보조: 만화=이름만, 해밀=정보나루 좌표 사본 쪽 판정 중2동)
# 해밀도서관(총람에만 있음, 표준데이터에 없음): 좌표가 없어 사본(정보나루 좌표, 비공개) 쪽 판정을 보조로 쓴다
dl = {r['name']: r for r in json.load(open(f'{D}/data/src/v2/libraries.json', encoding='utf-8'))}
extra = {'해밀도서관': dl['해밀도서관']['dong']} if '해밀도서관' in dl and dl['해밀도서관']['pos'] == '정확' else {}
print('보조(좌표 없는 총람 도서관):', extra, '| 만화도서관 사본 위치 품질:', dl['만화도서관']['pos'][:2])
# 교차 확인: 표준 좌표로 찾은 동 == 사본(정보나루 좌표) 동?
agree = dis = 0; dis_l = []
for n, k, d, m, a in placed:
    if d is None: continue
    cand = [r for nm, r in dl.items() if nm.replace('부천시립', '').replace(' ', '') in (n.replace(' ', ''),) or nm.replace('부천시립', '') == n]
    if cand and cand[0]['pos'] == '정확':
        if cand[0]['dong'] == d: agree += 1
        else: dis += 1; dis_l.append((n, d, cand[0]['dong'], round(m or -1)))
print('교차 확인 일치', agree, '불일치', dis, dis_l)
sm_dl = collections.Counter(r['dong'] for r in dl.values() if r['kind'] == '작은' and r['pos'] == '정확')
print('보조: 사본의 작은도서관(정확 19) 동 분포가 있는 동 수', len(sm_dl))
conf = collections.Counter(pub.values()); conf.update(extra.values())
print('\n행정동,구,인구2025,이름후보수,구만일치수,좌표확정_공공(표준),표준_작은도서관,판정')
tab = []
for n, (c, g, p) in sorted(dongs.items(), key=lambda x: x[1][0]):
    a, b, cf, sm = len(name_c[n]), len(gu_c[n]), conf[n], smallc[n]
    if cf: j = '좌표로 있음'
    elif a: j = '이름 후보만'
    elif b: j = '구만 일치'
    else: j = '후보 없음'
    tab.append((n, g, p, a, b, cf, sm, j)); print(*(n, g, p, a, b, cf, sm, j), sep=',')
print('판정별 동 수·인구:', {j: (sum(1 for t in tab if t[7] == j), sum(t[2] for t in tab if t[7] == j)) for j in ('좌표로 있음', '이름 후보만', '구만 일치', '후보 없음')})
no_name = [t for t in tab if t[3] == 0]
print('이름 후보 없음(구만+없음):', len(no_name), sum(t[2] for t in no_name), [t[0] for t in no_name])
print('  그중 구만 일치:', [t[0] for t in no_name if t[4]])
print('  v1 반론 재현 — 작동을 구 전체에 배정하면 후보 없는 동:', [t[0] for t in tab if not t[3] and not t[4]], sum(t[2] for t in tab if not t[3] and not t[4]))
print('좌표 없이 이름 후보도 없거나 이름 후보뿐인 동(좌표확정 0):', len([t for t in tab if t[5] == 0]), sum(t[2] for t in tab if t[5] == 0))
zero = [t for t in tab if t[5] == 0]
print('좌표확정 0곳 동:', [(t[0], t[2], t[6]) for t in zero])
print('  그중 사본 작은도서관(정확 19)도 0:', [(t[0], t[2]) for t in zero if sm_dl[t[0]] == 0 and t[6] == 0], sum(t[2] for t in zero if sm_dl[t[0]] == 0 and t[6] == 0))
print('  좌표확정 0 && 작은도서관(표준 좌표 6 또는 사본 19) 있는 동:', [(t[0], t[6], sm_dl[t[0]]) for t in zero if t[6] or sm_dl[t[0]]])
print('  표준 작은도서관 19 중 좌표 없는 수:', sum(1 for p in placed if p[1] == '작은도서관' and p[2] is None))
print('  (참고) 표준 작은도서관도 0:', [(t[0], t[2]) for t in zero if t[6] == 0], sum(t[2] for t in zero if t[6] == 0))
# --- 이름 연결 vs 좌표 연결 일치: 좌표로 찾은 동이 이름 후보 안에 들어 있는가 (표준 공공 16)
byname = {}
for r in chong:
    d, c = nm_link(r['instAddr']); gu = next((g for g in ('원미구', '소사구', '오정구') if g in r['instAddr']), None)
    byname[r['lbrryNm'].replace('부천시립', '')] = (set(n for n in c if not gu or dongs[n][1] == gu) if c else {n for n in dongs if not gu or dongs[n][1] == gu}, bool(c))
ok = [(n, d) for n, d in pub.items() if d in byname[n][0]]
bad = [(n, d, sorted(byname[n][0])) for n, d in pub.items() if d not in byname[n][0]]
print('\n이름 후보 안에 좌표 동 포함:', len(ok), '/', len(pub), '| 어긋남:', bad)
print('이름 연결이 실패(구 전체 후보)였던 도서관:', [n for n, v in byname.items() if not v[1]])
