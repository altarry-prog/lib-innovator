#!/usr/bin/env python3
"""P014 (12-22 01시 연구원) 비교 도시 14곳을 격자 없는 경계 방식(C014-14 정의)으로 다시 잰다 + 경계 연결 규칙을 드러낸다.
연결 규칙(읍면동 SGIS emd_2025 ↔ vuski 경계):
  1차 SGIS 행정구역코드 == 경계 adm_cd 이고 이름(adm_nm 마지막 낱말 == 행정구역명)도 같을 때만 (경계 feature 는 sggnm 이 '<시>시' 로 시작하는 것만 — 예: '전주시완산구')
  2차 1차에서 안 맞은 SGIS 줄은, 같은 시 경계 중 1차에 쓰이지 않은 것에서 adm_nm 마지막 낱말 == SGIS 행정구역명 인 것
  3차 그래도 없으면 그 읍면동은 계산에서 뺀다(인구 분모에서도 뺌). 쓰이지 않은 경계도 뺀다. 명단을 찍는다.
  코드는 같은데 이름이 다른 쌍(1차에서 안 이음)도 찍는다.
도서관: 표준데이터 LBRRY_SE=공공도서관, 주소(RDNMADR, 없으면 LNMADR) 둘째 낱말 또는 SIGNGU_NM 첫 낱말이 '<시>시',
  공백 뺀 이름이 같으면 한 곳(좌표 있는 줄), 경위도 소수 4자리가 같으면 한 곳. 이웃 시 도서관·시각 조건 없음.
기하: EPSG:5179. 하한=동 다각형 최단거리>T, 상한=동−∪원(quad_segs=256) 넓이>1㎡, 추정=Σ 인구×남은 넓이/동 넓이(면적 균등 가정).
쓰는 법: python3 -I code/P014_비교도시_경계.py <gov-lib-data> <lbrry latest.csv.gz> <geojson>
좌표는 찍지 않는다.
"""
import sys, csv, gzip, json, re
import warnings; warnings.filterwarnings('ignore')
import numpy as np
from shapely.geometry import shape, Point
from shapely.ops import transform, unary_union
from pyproj import Transformer
G, LB, ADM = sys.argv[1:4]
T = 1500
CITIES = ['전주', '파주', '천안', '청주', '김해', '안산', '부천', '창원', '남양주', '성남', '평택', '화성', '시흥', '안양']
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
SG = list(csv.DictReader(open(f'{G}/data/sgis/emd_2025.csv', encoding='utf-8-sig')))
FEAT = json.load(open(ADM, encoding='utf-8'))['features']
STD = list(csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')))
def addr_city(r):
    a = (r['RDNMADR'] or r['LNMADR'] or '').split(); return a[1] if len(a) > 1 else ''
def libs(c):
    rows = [r for r in STD if r['LBRRY_SE'] == '공공도서관' and (addr_city(r) == c + '시' or (r['SIGNGU_NM'] or '').split()[0:1] == [c + '시'])]
    named = {}
    for r in rows:
        k = re.sub(r'\s', '', r['LBRRY_NM'])
        if k not in named or (not named[k]['LATITUDE'].strip() and r['LATITUDE'].strip()): named[k] = r
    seen, out, dates = set(), [], []
    for r in named.values():
        if not (r['LATITUDE'].strip() and r['LONGITUDE'].strip()): continue
        key = (round(float(r['LONGITUDE']), 4), round(float(r['LATITUDE']), 4))
        if key in seen: continue
        seen.add(key); out.append(Point(tr(float(r['LONGITUDE']), float(r['LATITUDE'])))); dates.append(r.get('REFERENCE_DATE', ''))
    return out, len(rows), dates
RES = {}
for c in CITIES:
    sg = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in SG if r['시군구'].split()[0] == c + '시'}
    gf = {str(f['properties']['adm_cd']): f for f in FEAT if str(f['properties'].get('sggnm', '')).startswith(c + '시')}
    link, by_code_namediff, by_name, dropped = {}, [], [], []
    for k in sg:
        if k in gf:
            gn = gf[k]['properties']['adm_nm'].split()[-1]
            if gn == sg[k][0]: link[k] = gf[k]
            else: by_code_namediff.append(f'{sg[k][0]}(경계 같은 코드는 {gn})')
    used = set(link)
    free = {gf[k]['properties']['adm_nm'].split()[-1]: k for k in gf if k not in used}
    for k in sg:
        if k in link: continue
        if sg[k][0] in free:
            link[k] = gf[free[sg[k][0]]]; used.add(free[sg[k][0]]); by_name.append(sg[k][0])
        else: dropped.append(f'{sg[k][0]}({sg[k][1]:,}명)')
    unused = [gf[k]['properties']['adm_nm'].split()[-1] for k in gf if k not in used]
    L, nrow, dates = libs(c)
    ks = sorted(link); POLY = [transform(tr, shape(link[k]['geometry'])) for k in ks]; POP = np.array([sg[k][1] for k in ks], float)
    AREA = np.array([p.area for p in POLY]); NM = [sg[k][0] for k in ks]
    D = np.array([min(p.distance(q) for q in L) for p in POLY])
    U = unary_union([q.buffer(T, quad_segs=256) for q in L])
    oa = np.array([POLY[j].difference(U).area if D[j] <= T else AREA[j] for j in range(len(ks))])
    lo, hi = D > T, oa > 1.0; est = oa / AREA * POP
    for part in ('전체', '동만'):
        m = np.array([True] * len(ks)) if part == '전체' else np.array([n.endswith('동') for n in NM])
        tot = POP[m].sum()
        RES[(c, part)] = (tot, POP[m & lo].sum() / tot * 100, est[m].sum() / tot * 100, POP[m & hi].sum() / tot * 100, int((m & lo).sum()), int((m & hi).sum()), est[m].sum())
    dd = sorted(d for d in dates if d)
    print(f'{c}: SGIS {len(sg)} · 1차 코드·이름 {len(sg) - len(by_name) - len(dropped)}(코드 같고 이름 다름 {len(by_code_namediff)}: {", ".join(by_code_namediff)}) · 2차 이름 {len(by_name)}: {", ".join(by_name)} · 3차 빠짐 {len(dropped)}: {", ".join(dropped)} · 안 쓴 경계 {unused}')
    print(f'   도서관 줄 {nrow} → 계산 {len(L)}곳, 기준일 {dd[0] if dd else "?"}~{dd[-1] if dd else "?"} | 인구 {int(RES[(c,"전체")][0]):,} 넓이 {AREA.sum()/1e6:.1f}㎢ | 하한 {RES[(c,"전체")][4]}동 {RES[(c,"전체")][1]:.1f}% · 추정 {RES[(c,"전체")][2]:.1f}% · 상한 {RES[(c,"전체")][5]}동 {RES[(c,"전체")][3]:.1f}%')
for part in ('전체', '동만'):
    for j, nm in ((1, '하한%'), (2, '추정%'), (3, '상한%')):
        order = sorted(CITIES, key=lambda c: RES[(c, part)][j])
        print(f'[{part}] {nm} 낮은 순:', ' < '.join(f'{c} {RES[(c, part)][j]:.1f}' for c in order))
