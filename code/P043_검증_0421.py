# P043 검증원 재계산 (2026-12-22 04:21 바퀴) — 연구원 스크립트를 보지 않고 주장 문장과 원천만으로 따로 씀.
# 쓰는 법: python3 code/P043_검증_0421.py <경계 geojson>
#   환경변수 DATA_ROOT(기본 ..): culture-standard, gov-lib-data, gov-ax-lab, bucheon-diorama 가 놓인 폴더
#   경계: github.com/vuski/admdongkor ver20261001/HangJeongDong_ver20261001.geojson (sha256 843ece3a…a605)
# 출력은 곳 수·동 수·인구 합만. 사립 작은도서관 이름·주소·좌표는 찍지 않는다.
import csv, gzip, json, os, re, sys
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer

ROOT = os.environ.get('DATA_ROOT', os.path.join(os.path.dirname(__file__), '..', '..'))
P = lambda *a: os.path.join(ROOT, *a)
geo = sys.argv[1]

std = list(csv.DictReader(gzip.open(P('culture-standard/data/lbrry/latest.csv.gz'), 'rt', encoding='utf-8-sig')))
bc = [x for x in std if x['RDNMADR'].startswith('경기도 부천시')]
small = [x for x in bc if x['LBRRY_SE'] == '작은도서관']
pub = {x['LBRRY_NM']: x for x in bc if x['LBRRY_SE'] == '공공도서관'}

# ---- C043-01 ----
print('== C043-01')
print('부천 작은도서관 줄', len(small), '기준일', {x['REFERENCE_DATE'] for x in small})
for k in ['WEEKDAY_OPER_OPEN_HHMM', 'WEEKDAY_OPER_COLSE_HHMM', 'CLOSE_DAY']:
    print(' 빈칸', k, sum(1 for x in small if not x[k].strip()))
print(' 토 개관 00:00', sum(1 for x in small if x['SAT_OPER_OPER_OPEN_HHMM'].strip() == '00:00'))
nocoord = [x for x in small if not (x['LATITUDE'].strip() and x['LONGITUDE'].strip())]
print(' 좌표 빈칸', len(nocoord), '/ 좌표 있는 줄의 운영기관', {x['OPER_INSTITUTION_NM'] for x in small if x not in nocoord})

mc = list(csv.DictReader(open(P('gov-ax-lab/data/clean/small-libs/2026-11-25-부천시.csv'), encoding='utf-8-sig')))
def norm(t):
    t = re.sub(r'\(.*?\)', '', t)
    for w in [' ', '작은도서관', '도서관', '부천시']:
        t = t.replace(w, '')
    return t
def hits(nm, pool):
    a = norm(nm)
    return [y for y in pool if a and (a == norm(y['이름']) or a in norm(y['이름']) or norm(y['이름']) in a)]
mpub = [y for y in mc if y['운영유형'] == '공립']; mpri = [y for y in mc if y['운영유형'] == '사립']
print(' 누리집 목록', len(mc), '공립', len(mpub), '사립', len(mpri))
got = set(); exact_pub = exact_pri = 0
for x in small:
    h = hits(x['LBRRY_NM'], mpub)
    if len(h) == 1: got.add(h[0]['번호'])
    exact_pub += any(norm(y['이름']) == norm(x['LBRRY_NM']) for y in mpub)
    exact_pri += any(norm(y['이름']) == norm(x['LBRRY_NM']) for y in mpri)
print(' 공립과 이름 맞음(포함 규칙, 서로 다른 곳)', len(got), '/ 정확히 같음', exact_pub, '/ 사립과 정확히 같음', exact_pri)

# ---- 공간 준비 ----
tf = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
pop = {r['행정구역코드']: (r['행정구역명'], int(r['인구'])) for r in csv.DictReader(open(P('gov-lib-data/data/sgis/emd_2025.csv'), encoding='utf-8-sig')) if r['시군구'].startswith('부천')}
G = json.load(open(geo))
dongs = {f['properties']['adm_cd']: transform(tf, shape(f['geometry'])) for f in G['features'] if f['properties']['adm_cd'] in pop}
assert len(dongs) == 37 and sum(p for _, p in pop.values()) == 785571

def pt(lon, lat): return transform(tf, Point(float(lon), float(lat)))
def lower(points):
    out = [c for c, g in dongs.items() if all(g.distance(p) > 1500 for p in points)]
    return len(out), sum(pop[c][1] for c in out), sorted(pop[c][0] for c in out)

def offdays(cd):
    head = cd.split('국가지정공휴일')[0]
    return {t for t in head.split('+') if len(t) == 1}
def hm(t):
    h, m = t.strip().split(':'); return int(h) * 60 + int(m)

# 공공 여는 관(C032-01 문장 그대로)
PUB = {
    '월': ['오정도서관', '꿈여울도서관', '한울빛도서관', '송내도서관', '상동도서관'],
    '금자료실': ['원미도서관', '별빛마루도서관', '수주도서관'],
    '금열람실': ['역곡도서관', '북부도서관', '원미도서관', '꿈빛도서관', '별빛마루도서관', '수주도서관'],
    '화목자료실': ['원미도서관', '별빛마루도서관', '수주도서관', '오정도서관', '꿈여울도서관', '한울빛도서관', '송내도서관', '상동도서관'],
}
# 표준 시간으로 열람실판 월·금 재확인
for d, key in [('월', '월'), ('금', '금열람실')]:
    o = [n for n, x in pub.items() if d not in offdays(x['CLOSE_DAY']) and hm(x['WEEKDAY_OPER_OPEN_HHMM']) <= 1200 < hm(x['WEEKDAY_OPER_COLSE_HHMM'])]
    assert sorted(o) == sorted(PUB[key]), (d, o)
pubpts = {k: [pt(pub[n]['LONGITUDE'], pub[n]['LATITUDE']) for n in v] for k, v in PUB.items()}
print('== 공공만 재현')
for k in PUB: print(' ', k, lower(pubpts[k])[:2])

# 작은도서관 좌표: 표준 → 없으면 diorama 공립 같은 이름
dio = [x for x in json.load(open(P('bucheon-diorama/data/libraries.json')))['libraries'] if x['kind'] == 'small']
dpub = {norm(x['name']): x for x in dio if x.get('founder') == '공립'}
def spt(x, fill):
    if x['LATITUDE'].strip(): return pt(x['LONGITUDE'], x['LATITUDE'])
    if fill and norm(x['LBRRY_NM']) in dpub:
        y = dpub[norm(x['LBRRY_NM'])]; return pt(y['lng'], y['lat'])
    return None

def run(label, incl, fill):
    print('==', label)
    for day, keys in [('월', ['월']), ('금', ['금자료실', '금열람실']), ('화', ['화목자료실'])]:
        op = [x for x in small if day not in offdays(x['CLOSE_DAY']) and x['CLOSE_DAY'] != '' and
              hm(x['WEEKDAY_OPER_OPEN_HHMM']) <= 1200 and (1200 <= hm(x['WEEKDAY_OPER_COLSE_HHMM']) if incl else 1200 < hm(x['WEEKDAY_OPER_COLSE_HHMM']))]
        pts = [p for p in (spt(x, fill) for x in op) if p is not None]
        for k in keys:
            n, s, names = lower(pubpts[k] + pts)
            print(f'  {day}20 {k}: 작은 연 곳 {len(op)}(좌표 {len(pts)}) → 하한 {n}동 {s:,}', names)

run('C043-02 본판(개관≤20<폐관)', False, True)
run('C043-03 (가) 폐관 20:00 포함, 좌표 채움', True, True)
run('C043-03 (가) 폐관 20:00 포함, 좌표 못 채운 곳 뺌', True, False)
allpts = [pt(x['lng'], x['lat']) for x in dio if x.get('lat') and x.get('lng')]
print('== C043-03 (나) diorama 작은도서관', len(dio), '곳(좌표', len(allpts), ') 모두 20시에 엶')
for k in PUB:
    print(' ', k, lower(pubpts[k] + allpts)[:2])
