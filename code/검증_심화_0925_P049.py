"""P049 방 가림판(A·B·C) 검증원 독립 계산 — 정의 글(방가림_정의.md·본추정_정의.md)만 보고 따로 짬.
연구원 코드(P049_*)는 보지도 부르지도 않음. 좌표·관 이름은 찍지 않는다.
다시 돌리기: python3 code/검증_심화_0925_P049.py <행정동 경계 geojson 경로>
"""
import csv, gzip, json, re, sys
from collections import defaultdict, Counter
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.ops import transform

H = '/home/claude/'
LAB = H + 'lib-innovator/lab/board/'
GEO = sys.argv[1]
CITIES = '창원 화성 성남 청주 부천 남양주 천안 전주 안산 평택 안양 김해 파주 시흥'.split()
CITIES = [c + '시' for c in CITIES]
DAYS = '월화수목금'
T = 1500.0
TF = Transformer.from_crs(4326, 5179, always_xy=True).transform


def table(path):
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


# ---- 휴관 요일('매주'만) ----
NTH = re.compile('첫|둘|셋|넷|다섯|마지막|격주|세째|주째|번째|[세두네]\\s*번|[1-5]\\s*주')


def weekly_closed(raw):
    """매주 쉬는 요일 집합. 빈칸·장기 휴관은 빈 집합(= 여는 것으로 침)."""
    raw = raw or ''
    if not raw.strip() or any(k in raw for k in ('공사', '운영중단', '휴관중')):
        return set()
    # 손 규칙 둘: 결과가 모두 '일부주' → 매주는 빈 집합
    if raw in ('매주 월요일(단, 둘째, 넷째 월요일 제외)+1월1일+설날(당일)+추석(당일)',
               '연중무휴(자료실 휴실 : 신정 명절연휴 매월 둘째 월요일)'):
        return set()
    s = raw
    room = re.search(r'자료실\s*\(([^)]*)\)', s), re.search(r'\(\s*자료실([^)]*)\)', s)
    room = [m for m in room if m]
    if room:
        s = min(room, key=lambda m: m.start()).group(1)

    def pull(m):  # 월(첫째·셋째 주) → "첫째 셋째 주 월"
        return re.sub('[+·]', ' ', m[2]) + ' ' + m[1]
    s = re.sub(r'([월화수목금토일])(?:요일)?\(([^)]*주[^)]*)\)', pull, s)
    s = re.sub(r'\([^)]*\)', ' ', s)
    s = re.sub(r'「[^」]*」', ' ', s)
    for p in (r'\d+\s*월\s*\d+\s*일?', r'\d+\.\s*\d+\.?', r'일요일?\s*[을은이과를]?\s*제외(?:한|하고)?',
              r'법정\s*공휴일과\s*겹치는\s*일요일', r'명절\s*연휴와\s*이어지는\s*토·일', '문화재단|수리|보수'):
        s = re.sub(p, ' ', s)
    s = s.replace('주말', '토+일')
    out = set()
    for part in re.split(r'[+,，、/]|및|과\s|\d\)', s):
        if NTH.search(part):
            continue
        n = len(part)
        for i, ch in enumerate(part):
            if ch not in '월화수목금토일':
                continue
            if part[i + 1:i + 3] == '요일':
                out.add(ch)
                continue
            hangul = lambda c: '가' <= c <= '힣'
            left = i == 0 or not hangul(part[i - 1]) or part[i - 1] in '주째'
            if left and (i + 1 == n or not hangul(part[i + 1])):
                out.add(ch)
    return out


# ---- 도서관 ----
def mins(s):
    m = re.fullmatch(r'\s*(\d{1,2}):?(\d{2})(?:\d{2})?\s*', s or '')
    return int(m[1]) * 60 + int(m[2]) if m else None


def xy(r):
    try:
        la, lo = float(r['LATITUDE']), float(r['LONGITUDE'])
    except ValueError:
        return None
    return Point(TF(lo, la)) if 33 <= la <= 39 and 124 <= lo <= 132 else None


def city_of(r):
    w = r['SIGNGU_NM'].replace('\u3000', '').split()
    return w[0] if w else ''


groups = defaultdict(list)
for i, r in enumerate(table(H + 'culture-standard/data/lbrry/latest.csv.gz')):
    if r['LBRRY_SE'] == '공공도서관' and city_of(r) in CITIES:
        groups[r['CTPRVN_NM'].strip(), city_of(r), r['LBRRY_NM'].replace(' ', '')].append((i, r))
libs = defaultdict(list)
nocoord = Counter()
for (sd, c, _), g in groups.items():
    g.sort(key=lambda t: t[0])
    g.sort(key=lambda t: t[1]['REFERENCE_DATE'], reverse=True)  # 안정 정렬: 같은 날이면 먼저 나온 줄
    r = g[0][1]
    pt = next((p for p in (xy(q) for _, q in g) if p), None)
    nocoord[c] += pt is None
    o, e = mins(r['WEEKDAY_OPER_OPEN_HHMM']), mins(r['WEEKDAY_OPER_COLSE_HHMM'])
    libs[c].append(dict(nm=r['LBRRY_NM'], hh=r['WEEKDAY_OPER_OPEN_HHMM'] + '-' + r['WEEKDAY_OPER_COLSE_HHMM'], close=e,
                        pt=pt, shut=weekly_closed(r['CLOSE_DAY']),
                        A=o is not None and e is not None and o <= 1200 < e))

# ---- 증거 ----
ord_rows = table(LAB + 'P041/P041_조례_맞대기_명단_D.csv')
rd_rows = [r for r in table(LAB + 'P041/P041_맞대기_명단_D.csv') if r['판'] == '느슨' and r['표준_종류'] == '공공도서관']
stat = Counter()
for c in CITIES:
    for l in libs[c]:
        if not l['A']:
            l['ev'], l['B'], l['C'] = '', False, False
            continue
        a = [r for r in ord_rows if r['시군구'].startswith(c) and r['표준_이름'] == l['nm'] and r['표준_평일'] == l['hh']]
        b = [r for r in rd_rows if c in r['시군구'] and r['표준_이름'] == l['nm'] and r['표준_평일'] == l['hh']]
        y = any(r['판정'] in ('열람실과 같음', '폐관만 열람실') for r in a)
        y2 = any(mins(r['열람실자료_평일'].split('-')[-1]) == l['close'] for r in b)
        rr = any(r['판정'] in ('자료실과 같음', '폐관만 자료실') for r in a)
        stat['조례 줄 붙음'] += bool(a); stat['열람실 줄 붙음'] += bool(b); stat['두 명단 다 붙음'] += bool(a and b)
        stat['조례 Y'] += y; stat['열람실 Y'] += y2; stat['둘 다 Y'] += y and y2
        multi = len(a) > 1 or len(b) > 1  # 정한 것: '둘 이상'은 한 명단 안에서 센다
        stat['한 명단에 두 줄'] += multi
        stat['판정 ' + '/'.join(r['판정'] for r in a)] += bool(a)
        ev = '엇갈림' if multi or ((y or y2) and rr) else 'Y' if y or y2 else 'R' if rr else 'N'
        night = False
        for r in a:
            t = [mins(x) for x in r['조례_자료실'].split('-')]
            if len(t) == 2 and None not in t:
                night |= t[0] <= 1200 < t[1]
            else:
                stat['자료실 범위 못 읽음'] += 1
        stat['Y 중 자료실 20시 품음'] += ev == 'Y' and night
        l['ev'], l['B'], l['C'] = ev, ev != 'Y' or night, ev == 'R' or (ev == 'Y' and night)

# ---- 동 잇기 ----
feats = defaultdict(list)
for f in json.load(open(GEO, encoding='utf-8'))['features']:
    p = f['properties']
    for c in CITIES:
        if p['sggnm'].startswith(c):
            feats[c].append((p['adm_cd'], p['adm_nm'].split()[-1], f['geometry']))
dong, lost = defaultdict(list), []
sgis = defaultdict(list)
for r in table(H + 'gov-lib-data/data/sgis/emd_2025.csv'):
    c = r['시군구'].split()[0]
    if c in CITIES:
        sgis[c].append(r)
link2 = Counter()
for c in CITIES:
    used, rest = set(), []
    pairs = []
    for r in sgis[c]:
        k = [i for i, f in enumerate(feats[c]) if f[0] == r['행정구역코드'] and f[1] == r['행정구역명']]
        if k:
            used.add(k[0]); pairs.append((r, k[0]))
        else:
            rest.append(r)
    for r in rest:
        k = [i for i, f in enumerate(feats[c]) if i not in used and f[1] == r['행정구역명']]
        if k:
            used.add(k[0]); pairs.append((r, k[0])); link2[c] += 1
        else:
            lost.append((c, r['행정구역명']))
    for r, i in pairs:
        dong[c].append((int(r['인구']), transform(TF, shape(feats[c][i][2]))))

# ---- 빈틈 ----
res = {}
for c in CITIES:
    tot = sum(p for p, _ in dong[c])
    near = [[l['pt'] is not None and g.distance(l['pt']) <= T for l in libs[c]] for _, g in dong[c]]
    for v in 'ABC':
        gap = [sum(p for (p, _), nr in zip(dong[c], near)
                   if not any(n and l[v] and d not in l['shut'] for n, l in zip(nr, libs[c]))) for d in DAYS]
        w = max(gap)
        res[c, v] = (w, DAYS[gap.index(w)], w / tot)
rank = {(c, v): 1 + sum(res[k, v][2] < res[c, v][2] for k in CITIES) for c in CITIES for v in 'ABC'}

want = {r['시']: int(r['빈틈인구']) for r in table(LAB + 'P049/P049_도시별_밤빈틈.csv') if r['군'] == '14곳'}
bad = [(c, res[c, 'A'][0], want.get(c)) for c in CITIES if res[c, 'A'][0] != want.get(c)]
print('판 A 맞춤:', len(CITIES) - len(bad), '/ 14 · 다른 곳', bad)
print('못 이은 동:', lost, '· 이름으로 이은 동', dict(link2), '· 좌표 없는 관', sum(nocoord.values()))
if bad:
    sys.exit('판 A 가 안 맞아 판 B·C 를 내지 않음')
tot = Counter()
for c in sorted(CITIES, key=lambda c: rank[c, 'A']):
    e = Counter(l['ev'] for l in libs[c] if l['A']); tot += e
    print(c, '20시관', sum(e.values()), *(f'{k}{e[k]}' for k in ('Y', 'R', '엇갈림', 'N')),
          *(f'| {v} {res[c, v][0]:,} {res[c, v][1]} {res[c, v][2] * 100:.2f}% {rank[c, v]}위 (여는 관 {sum(l[v] for l in libs[c])})' for v in 'ABC'))
print('합', sum(tot.values()), dict(tot), '· Y/R 붙은 시', sum(any(l['ev'] in ('Y', 'R') for l in libs[c]) for c in CITIES),
      '· 엇갈림까지', sum(any(l['ev'] in ('Y', 'R', '엇갈림') for l in libs[c]) for c in CITIES))
print('A→B 순위 바뀐 시', sum(rank[c, 'A'] != rank[c, 'B'] for c in CITIES), '· A→C', sum(rank[c, 'A'] != rank[c, 'C'] for c in CITIES))
print('부천 판별 순위', [rank['부천시', v] for v in 'ABC'], '· 누리집 372,567 과 차', [res['부천시', v][0] - 372567 for v in 'ABC'])
print('점검', dict(stat))
