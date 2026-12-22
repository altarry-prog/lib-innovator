#!/usr/bin/env python3
"""심화 바퀴 감사(2026-12-22 09:25) — 팀장이 주장 문장과 정의 글만 보고 원천에서 다시 계산.
대상: C032-07, C054-01, C054-04(①), C046-04. 합산 값만 찍는다(좌표·관별 값 안 찍음).
쓰기: python3 code/감사_심화_1222_0925.py <자료 저장소들이 있는 폴더> <행정동 경계 geojson>
"""
import sys, csv, gzip, json, re, math, itertools, statistics, collections
BASE, GEO = sys.argv[1], sys.argv[2]

# ---------- 표준데이터
rows = list(csv.DictReader(gzip.open(f'{BASE}/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
pub = [r for r in rows if r['LBRRY_SE'] == '공공도서관']
print('공공도서관 줄', len(pub))

def sig_key(r):
    sido, sgg = r['CTPRVN_NM'].strip(), r['SIGNGU_NM'].replace('\u3000', '').strip()
    if sgg.startswith('서울특별시 '): sgg = sgg[len('서울특별시 '):]
    sgg = {'깅화군': '강화군', '하양읍': '경산시', '없음': ''}.get(sgg, sgg)
    if sido == '전남광주통합특별시':
        sido = '광주광역시' if sgg in ('동구', '서구', '남구', '북구', '광산구') else '전라남도'
    if sido == '인천광역시':
        if sgg in ('서해구', '검단구'): sgg = '서구'
        if sgg in ('제물포구', '영종구', '중구', '동구'): sgg = '중동묶음'
    m = re.match(r'^(\S+시) \S+구$', sgg)
    if m: sgg = m.group(1)
    return sido, sgg

def keep_latest(items, keyf):
    groups = collections.OrderedDict()
    for i, r in enumerate(items):
        k = keyf(r)
        if k is None: k = ('__solo', i)
        groups.setdefault(k, []).append(r)
    out = []
    for g in groups.values():
        best = g[0]
        for r in g[1:]:
            if r['REFERENCE_DATE'] > best['REFERENCE_DATE']: best = r
        out.append(best)
    return out

nm = lambda r: re.sub(r'\s+', '', r['LBRRY_NM'])
s1 = keep_latest(pub, lambda r: (sig_key(r), nm(r)))
PRE = ('전라남도교육청', '광주광역시교육청', '전남광주통합특별시교육청')
def k2(r):
    n = nm(r)
    for p in PRE:
        if n.startswith(p): return (sig_key(r), n[len(p):])
    return None
s2 = keep_latest(s1, k2)
def strip_edu(n):
    i = n.find('교육청')
    if i < 0: return n
    rest = n[i + 3:]
    if rest.startswith('소속') or rest in ('', '도서관'): return n
    return rest
def k3(r):
    a = r['RDNMADR'].split('(')[0].split()
    if len(a) < 2: return None
    return (strip_edu(nm(r)), a[-2], a[-1])
s3 = keep_latest(s2, k3)
print('규칙 D 줄 수', len(pub), '→', len(s1), '→', len(s2), '→', len(s3))

def hm(s):
    m = re.fullmatch(r'(\d{1,2}):(\d{2})', (s or '').strip())
    if not m: return None
    v = int(m.group(1)) * 60 + int(m.group(2))
    return None if v == 0 else v
print('\n[C032-07]')
ok = [r for r in s3 if hm(r['WEEKDAY_OPER_COLSE_HHMM']) is not None]
late = lambda r: hm(r['WEEKDAY_OPER_COLSE_HHMM']) > 20 * 60
def frac(sel):
    L = [r for r in ok if sel(r)]
    return sum(late(r) for r in L), len(L)
print('전국', frac(lambda r: True), '경기', frac(lambda r: r['CTPRVN_NM'] == '경기도'),
      '대구', frac(lambda r: r['CTPRVN_NM'] == '대구광역시'), '부천', frac(lambda r: r['CTPRVN_NM'] == '경기도' and r['SIGNGU_NM'] == '부천시'))
bysido = collections.defaultdict(list)
for r in ok: bysido[r['CTPRVN_NM']].append(late(r))
mn = min(bysido.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))
print('최저 시도', mn[0], sum(mn[1]), len(mn[1]))
gg = collections.defaultdict(list)
for r in ok:
    if r['CTPRVN_NM'] == '경기도': gg[r['SIGNGU_NM']].append(late(r))
gg3 = {k: sum(v) / len(v) for k, v in gg.items() if len(v) >= 3}
rank = sorted(gg3.values(), reverse=True)
print('경기 3관 이상 시군', len(gg3), '부천 순위(높은 쪽부터)', rank.index(gg3['부천시']) + 1, '같은 비율 곳', rank.count(gg3['부천시']) - 1)

# ---------- 부천 섞기
print('\n[C054-01 · C054-04①]')
from shapely.geometry import shape, Point
from shapely.ops import transform
import pyproj
tf = pyproj.Transformer.from_crs(4326, 5179, always_xy=True).transform
bc = [r for r in pub if r['RDNMADR'].startswith('경기도 부천시')]
print('부천 공공 줄', len(bc))
def label(r):
    head = r['CLOSE_DAY'].split('국가지정공휴일')[0]
    d = [c for c in '월화수목금' if c in head]
    return d[0] if len(d) == 1 else ('없음' if not d else '+'.join(d))
lab = [label(r) for r in bc]
print('이름표', collections.Counter(lab))
def open20(r):
    o, c = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])
    return o is not None and c is not None and o <= 1200 < c
o20 = [open20(r) for r in bc]
print('20시 여는 관', sum(o20))
pts = [transform(tf, Point(float(r['LONGITUDE']), float(r['LATITUDE']))) for r in bc]
pop = {}
for r in csv.DictReader(open(f'{BASE}/gov-lib-data/data/sgis/emd_2025.csv', encoding='utf-8-sig')):
    if r['시군구'].startswith('부천시'): pop[r['행정구역코드']] = int(r['인구'])
print('부천 동', len(pop), '인구', sum(pop.values()))
gj = json.load(open(GEO))
dong = []
for f in gj['features']:
    cd = str(f['properties'].get('adm_cd'))
    if cd in pop:
        g = transform(tf, shape(f['geometry']))
        mask = 0
        for i, p in enumerate(pts):
            if o20[i] and g.distance(p) <= 1500: mask |= 1 << i
        dong.append((pop[cd], mask))
print('이은 동', len(dong))
def gap(closed):
    return sum(p for p, m in dong if m & ~closed == 0)
base = gap(0)
def W(assign):
    M = sum(1 << i for i, a in enumerate(assign) if a == '월')
    F = sum(1 << i for i, a in enumerate(assign) if a == '금')
    return max(gap(M), gap(F), base)
cur = W(lab)
print('지금 W', cur, '(휴관 없는 날', base, ')')
n = len(bc); idx = range(n)
def run(free_positions):
    vals, best = [], None
    for none_i in free_positions:
        rest = [i for i in idx if i != none_i]
        for fr in itertools.combinations(rest, 5):
            a = ['월'] * n; a[none_i] = '없음'
            for i in fr: a[i] = '금'
            w = W(a); ch = sum(x != y for x, y in zip(a, lab))
            vals.append((w, ch))
    ws = [v[0] for v in vals]; mnw = min(ws)
    print('  가짓수', len(ws), '작음', sum(w < cur for w in ws), f'{100*sum(w < cur for w in ws)/len(ws):.2f}%',
          '같음', sum(w == cur for w in ws), f'{100*sum(w == cur for w in ws)/len(ws):.2f}%',
          '중앙', statistics.median(ws), '최소', mnw, '최소 가짓수', ws.count(mnw), '최소 중 바뀐 관 가장 적게', min(c for w, c in vals if w == mnw))
print(' 모두 섞기(C054-01):'); run(idx)
print(' 평일 휴관 없는 관 고정(C054-01 끝·C054-04①):'); run([lab.index('없음')])

# ---------- 사서 기준
print('\n[C046-04]')
ch = list(csv.DictReader(open(f'{BASE}/gov-lib-data/data/chongram-lib/list.csv', encoding='utf-8-sig')))
popsd = collections.Counter(); tot = 0
for r in csv.DictReader(open(f'{BASE}/gov-lib-data/data/population/by_sigungu_202312.csv', encoding='utf-8-sig')):
    if ' ' in r['시군구'].strip(): continue
    sd = r['행정기관코드'][:2]; sd = {'42': '51', '45': '52'}.get(sd, sd)
    popsd[sd] += int(r['총인구']); tot += int(r['총인구'])
nlib = collections.Counter(r['sggCd'][:2] for r in ch)
print('총람 줄', len(ch), '전국 인구', tot, '경기 관당 인구', round(popsd['41'] / nlib['41']))
tgt = [r for r in ch if r['lbrryFndnMnbdNm'] in ('지자체', '교육청')]
print('대상', len(tgt), collections.Counter(r['lbrryFndnMnbdNm'] for r in tgt), '사서 현원 합', sum(float(r['lbrjCnnmCnt'] or 0) for r in ch))
def std(r, areaoff=False):
    ppl = popsd[r['sggCd'][:2]] / nlib[r['sggCd'][:2]]
    A = math.floor((ppl - 20000) / 20000) if ppl >= 20000 else 0
    ar = float(r['fcar'] or 0)
    B = 0 if areaoff or ar < 330 else math.floor((ar - 330) / 330)
    return 4 + A + B
cities = {'김해': '4825', '남양주': '4136', '부천': '4119', '성남': '4113', '시흥': '4139', '안산': '4127', '안양': '4117', '전주': '5211',
          '창원': '4812', '천안': '4413', '청주': '4311', '파주': '4148', '평택': '4122', '화성': '4159'}
res = {}
for c, cd in cities.items():
    L = [r for r in tgt if r['sggCd'][:4] == cd]
    cur_ = sum(float(r['lbrjCnnmCnt'] or 0) for r in L)
    res[c] = (len(L), sum(std(r) for r in L), cur_, sum(std(r, True) for r in L),
              sum(1 for r in L if float(r['lbrjCnnmCnt'] or 0) >= std(r, True)),
              sum(float(r['lbrjCnnmCnt'] or 0) for r in L if float(r['lbrjCnnmCnt'] or 0) >= std(r, True)))
b = res['부천']
print('부천', '관', b[0], '기준', b[1], '현원', b[2], f'{100*b[2]/b[1]:.1f}%', '| 면적 몫 0:', b[3], f'{100*b[2]/b[3]:.1f}%', '기준 이상 관', b[4], '그 현원', b[5])
o1 = sorted(res, key=lambda c: -res[c][2] / res[c][1]); o2 = sorted(res, key=lambda c: -res[c][2] / res[c][3])
print('연면적 판:', ', '.join(f'{c}({res[c][0]}, {100*res[c][2]/res[c][1]:.1f})' for c in o1))
print('부천 순위', o1.index('부천') + 1, '/ 면적 몫 0 판', o2.index('부천') + 1, '아래:', [(c, f'{100*res[c][2]/res[c][3]:.1f}') for c in o2[o2.index('부천') + 1:]])
