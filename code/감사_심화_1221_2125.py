#!/usr/bin/env python3
"""심화 바퀴(12-21 21:25) 팀장 감사: C021-02·C001-05(경계 사본), C023-01(조례 206), C008-03(정책연구 제목).
쓰는 법: python3 code/감사_심화_1221_2125.py <gov-lib-data> <bucheon-diorama> <culture-research> <lbrry.csv.gz> <adm.geojson>
좌표·원문은 찍지 않는다(개수·합계만)."""
import sys, csv, json, gzip, re, collections
G, B, R, LB, ADM = sys.argv[1:6]

def pip(x, y, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i][:2]; x2, y2 = ring[(i + 1) % n][:2]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c

# ---- SGIS 부천
sg = {}
for r in csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')):
    if r['시군구'].startswith('부천시'): sg[r['행정구역코드']] = (r['시군구'], r['행정구역명'], int(r['인구']))
print('SGIS 부천 동', len(sg), '인구합', sum(v[2] for v in sg.values()))

# ---- 경계 사본(비공개 사본, 원천 공개)
bj = json.load(open(f'{B}/data/map/bucheon.json'))
pv = {(d['gu'], d['name']): d for d in bj['dong']}
sgk = {(v[0].replace('부천시', '').strip(), v[1]): k for k, v in sg.items()}
print('C021-02 사본 동', len(pv), '이름 1:1 짝', len(set(pv) & set(sgk)), '10자리 코드 고유', len({d['code'] for d in bj['dong']}))
pref = collections.Counter((sgk[k][:5], pv[k]['code'][:5]) for k in pv if k in sgk)
print('  구 접두 짝', dict(pref))

# ---- 공개 경계
pub = {}
for f in json.load(open(ADM))['features']:
    p = f['properties']
    if str(p.get('adm_cd', '')) in sg:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        pub[str(p['adm_cd'])] = polys
print('공개 경계 부천 동', len(pub))

# ---- 표준데이터 부천 공공도서관
libs = [r for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig'))
        if r['LBRRY_SE'] == '공공도서관' and r['RDNMADR'].startswith('경기도 부천시')]
print('표준 부천 공공도서관', len(libs), '좌표 있음', sum(1 for r in libs if r['LATITUDE'] and r['LONGITUDE']))
def dong_priv(x, y):
    for k, d in pv.items():
        rings = d['rings']
        if rings and isinstance(rings[0][0][0], (int, float)):
            if pip(x, y, rings[0]) and not any(pip(x, y, h) for h in rings[1:]): return sgk.get(k)
        else:
            for poly in rings:
                if pip(x, y, poly[0]): return sgk.get(k)
def dong_pub(x, y):
    for k, polys in pub.items():
        for poly in polys:
            if pip(x, y, poly[0]) and not any(pip(x, y, h) for h in poly[1:]): return k
a = collections.Counter(); b = collections.Counter(); diff = 0
for r in libs:
    x, y = float(r['LONGITUDE']), float(r['LATITUDE'])
    da, db = dong_priv(x, y), dong_pub(x, y); a[da] += 1; b[db] += 1; diff += da != db
for nm, c in (('사본', a), ('공개', b)):
    has = set(c) - {None}
    print(f'C001-05 [{nm} 경계] 도서관 든 동', len(has), '인구', sum(sg[k][2] for k in has),
          '/ 없는 동', len(sg) - len(has), '인구', sum(v[2] for k, v in sg.items() if k not in has), '/ 동 못 찾음', c[None])
print('  두 경계에서 동이 다른 도서관', diff)

# ---- C023-01
EXC = ['작은', '장난감', '사립', '기증', '위탁', '이동', '학교', '점자', '장애', '사용료']
rows = list(csv.DictReader(open(f'{G}/data/ordinance/index.csv', encoding='utf-8-sig')))
def units(need, also_dokseo=False):
    s = set()
    for r in rows:
        if r['종류'] != '조례' or r['기초'].startswith('_'): continue
        n = re.sub(r'\s', '', r['자치법규명'])
        if '도서관' not in n or any(e in n for e in EXC): continue
        if any(w in n for w in need) or (also_dokseo and '독서' in n): s.add((r['광역'], r['기초']))
    return s
A = units(['설치', '운영']); Bq = units(['설치', '운영'], True); C = units(['설치', '운영', '관리', '설립'], True)
print('C023-01 설치|운영', len(A), '/ +독서', len(Bq), '/ +관리·설립·독서', len(C))
for nm, s in (('설치|운영', A), ('+독서', Bq), ('넓음', C)):
    print(f'  [{nm}] 경기', sum(1 for g, _ in s if g == '경기도'), '시 단위', sum(1 for _, k in s if k.endswith('시')), '부천', ('경기도', '부천시') in s)
print('  +독서 로 늘어난 곳', sorted(Bq - A), '| 넓음에서 더 늘어난 곳', sorted(C - Bq))
try:
    jt = {(r.get('광역') or r.get('시도'), r.get('기초') or r.get('시군구')) for r in csv.DictReader(open('lab/board/P023/P023_지자체별_판정.csv', encoding='utf-8-sig'))}
    print('  판정표 곳 수', len(jt), '| 판정표에만', sorted(jt - A), '| 내 명단(설치|운영)에만', sorted(A - jt))
except Exception as e: print('  판정표 대조 실패', e)

# ---- C008-03
ix = list(csv.DictReader(open(f'{R}/index.csv', encoding='utf-8-sig')))
pr = list(csv.DictReader(open(f'{G}/data/research/prism.csv', encoding='utf-8-sig')))
tcol = next(c for c in pr[0] if '과제명' in c or 'title' in c.lower())
ncol = next((c for c in pr[0] if '과제번호' in c or c.lower() in ('id', 'asmt_id')), None)
for nm, rws, tc, nc in (('비공개 목록(파일)', ix, '과제명', '과제번호'), ('공개 프리즘', pr, tcol, ncol)):
    t = {}
    for r in rws: t[r.get(nc) or r[tc]] = r[tc]
    dd = {k for k, v in t.items() if '독서동아리' in v}; sp = {k for k, v in t.items() if '서포터' in v}
    spl = {k for k in sp if '도서관' in t[k]}
    print(f'C008-03 [{nm}] 줄 {len(rws)} 과제 {len(t)} | 독서동아리 {len(dd)} | 서포터 {len(sp)} (도서관과 함께 {len(spl)})', sorted(dd))
