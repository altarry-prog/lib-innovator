#!/usr/bin/env python3
"""P088 밤배정 — 평일 밤 문 여는 관을 k곳만 더 늘린다면, 거리로 본 빈틈을 가장 많이 줄이는 관은 어디인가.

정의와 통과 조건: lab/board/P088/2026-12-22-2221-정의와-시험.md (이 코드보다 먼저 씀). 표준 라이브러리만 쓴다.
말하는 것은 시간표와 직선거리로 본 '닿는 인구'뿐이다. 이용이 느는지, 인력·예산이 되는지는 다루지 않는다. 좌표는 찍지 않는다.

쓰는 법:
  python3 code/P088_밤배정.py --인구 <gov-lib-data>/data/sgis/emd_2025.csv --관 <culture-standard>/data/lbrry/latest.csv.gz \
      --경계 <HangJeongDong_ver20261001.geojson> --시 부천시 [--시간표 lab/board/P032/P032_관별_시간표.csv --판 "자료실(누리집)"]
      [--k 3] [--거리 1500] [--시각 20:00] [--늘여는관 시정담벼락] [--평일시각 역곡도서관=09:00-21:00]
"""
import argparse, csv, gzip, itertools, json, math
from collections import namedtuple

평일 = '월화수목금'

# ── 좌표·거리 ────────────────────────────────────────────────
def tm5179(lon, lat):
    """경위도 → EPSG:5179(GRS80, 중앙 127.5·38, 축척 0.9996, 1,000,000/2,000,000) — 크뤼거 급수."""
    a, f = 6378137.0, 1 / 298.257222101
    n = f / (2 - f); e = math.sqrt(f * (2 - f))
    A = a / (1 + n) * (1 + n**2 / 4 + n**4 / 64)
    al = (n/2 - 2*n**2/3 + 5*n**3/16, 13*n**2/48 - 3*n**3/5, 61*n**3/240)
    def 앞(p, dl):
        s = math.sin(p); t = math.sinh(math.atanh(s) - e * math.atanh(e * s))
        xi, et = math.atan2(t, math.cos(dl)), math.asinh(math.sin(dl) / math.hypot(t, math.cos(dl)))
        X = xi + sum(c * math.sin(2*j*xi) * math.cosh(2*j*et) for j, c in enumerate(al, 1))
        E = et + sum(c * math.cos(2*j*xi) * math.sinh(2*j*et) for j, c in enumerate(al, 1))
        return E, X
    E, X = 앞(math.radians(lat), math.radians(lon - 127.5)); _, X0 = 앞(math.radians(38.0), 0.0)
    return 1e6 + 0.9996 * A * E, 2e6 + 0.9996 * A * (X - X0)

def 변들(polys):
    for poly in polys:
        for ring in poly:
            for i in range(len(ring) - 1):
                yield ring[i], ring[i + 1]

def 넓이(polys):
    def s(r): return abs(sum(r[i][0]*r[i+1][1] - r[i+1][0]*r[i][1] for i in range(len(r)-1))) / 2
    return sum(s(p[0]) - sum(s(h) for h in p[1:]) for p in polys)

def 최단거리(polys, x, y):
    """점에서 다각형까지 최단거리(안쪽이면 0)."""
    안, best = False, math.inf
    for (x1, y1), (x2, y2) in 변들(polys):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): 안 = not 안
        dx, dy = x2 - x1, y2 - y1; L = dx*dx + dy*dy
        t = 0 if L == 0 else max(0, min(1, ((x-x1)*dx + (y-y1)*dy) / L))
        best = min(best, math.hypot(x - x1 - t*dx, y - y1 - t*dy))
    return 0.0 if 안 else best

def 칸점(polys, g=50):
    """g m 칸(원점 0, 칸 가운데)의 점 중 다각형 안에 드는 것."""
    E = list(변들(polys)); ys = [p[1] for e in E for p in e]; out = []
    for r in range(int(min(ys) // g), int(max(ys) // g) + 1):
        y = r * g + g / 2
        cs = sorted(x1 + (y-y1)*(x2-x1)/(y2-y1) for (x1, y1), (x2, y2) in E if (y1 > y) != (y2 > y))
        for a, b in zip(cs[::2], cs[1::2]):
            c = math.ceil((a - g/2) / g)
            while c * g + g/2 < b: out.append((c * g + g/2, y)); c += 1
    return out

# ── 자료 읽기 ────────────────────────────────────────────────
Dong = namedtuple('Dong', 'name pop polys')
class Lib:
    """시간 = {요일: (개관분, 폐관분) 또는 None(쉼)}"""
    def __init__(s, name, x, y, 시간, 크기=0.0): s.name, s.x, s.y, s.시간, s.크기 = name, x, y, 시간, 크기
    def 연다(s, d, m): t = s.시간[d]; return t is not None and t[0] <= m < t[1]

def 분(s):
    try: h, m = s.strip().split(':')[:2]; return int(h) * 60 + int(m)
    except ValueError: return None

def 휴관요일(s):
    날, 못푼 = set(), []
    for t in s.split('국가지정공휴일')[0].split('+'):
        t = t.strip()
        if t in ('', '연중무휴'): continue
        k = t[:-2] if t.endswith('요일') else t
        if len(k) == 1 and k in '월화수목금토일': 날.add(k)
        else: 못푼.append(t)
    return 날, 못푼

def 동읽기(인구, 경계, 시):
    pop = {}
    with open(인구, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['시군구'].split()[:1] == [시]: pop[r['행정구역코드']] = (r['행정구역명'], int(r['인구']))
    out = {}
    with open(경계, encoding='utf-8') as f: feats = json.load(f)['features']
    for ft in feats:
        k = str(ft['properties'].get('adm_cd', ''))
        if k in pop:
            g = ft['geometry']; ps = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
            out[k] = Dong(*pop[k], [[[tm5179(*c[:2]) for c in ring] for ring in p] for p in ps])
    빠짐 = [pop[k][0] for k in pop if k not in out]
    return [out[k] for k in sorted(out)], 빠짐

def 관읽기(path, 시, 늘여는관=(), 시간표=None, 판=None, 평일시각=None):
    rows, 못푼 = {}, []
    with gzip.open(path, 'rt', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['RDNMADR'].split()[1:2] != [시]: continue
            늘 = r['LBRRY_SE'] != '공공도서관'
            if 늘 and not any(n in r['LBRRY_NM'] for n in 늘여는관): continue
            if not r['LONGITUDE'] or not r['LATITUDE']: 못푼.append(f"{r['LBRRY_NM']}: 좌표 없음"); continue
            k = r['LBRRY_NM'].replace(' ', '')
            if k not in rows or r['REFERENCE_DATE'] > rows[k][0]['REFERENCE_DATE']: rows[k] = (r, 늘)
    표 = {}
    if 시간표:
        with open(시간표, encoding='utf-8-sig') as f:
            표 = {r['도서관'].replace(' ', ''): r for r in csv.DictReader(f) if r['운영시간판'] == 판}
        없음 = [k for k, (_, 늘) in rows.items() if not 늘 and k not in 표]
        if 없음: raise SystemExit(f'시간표에 없는 관: {없음}')
    libs = []
    for k, (r, 늘) in sorted(rows.items()):
        쉼, 모름 = 휴관요일(r['CLOSE_DAY']); 못푼 += [f'{k}: {t}' for t in 모름]
        시간 = {}
        for d in 평일:
            if k in 표 and not 늘:
                v = 표[k][d]; o, c = (None, None) if v == '휴관' else map(분, v.split('-'))
            else:
                o, c = (None, None) if d in 쉼 else (분(r['WEEKDAY_OPER_OPEN_HHMM']), 분(r['WEEKDAY_OPER_COLSE_HHMM']))
            if o is not None and k in (평일시각 or {}): o, c = 평일시각[k]
            시간[d] = None if o is None or c is None else (o, c)
        libs.append(Lib(k, *tm5179(float(r['LONGITUDE']), float(r['LATITUDE'])), 시간, float(r['BULD_AR'] or 0)))
    return libs, 못푼

# ── 셈 ──────────────────────────────────────────────────────
class 문제:
    """잣대='하한': 동 전체가 밖인 동의 인구 / '추정': 동 인구 × 밖에 있는 50m 칸의 몫."""
    def __init__(s, dongs, libs, 거리=1500.0, 시각=1200, 요일=평일, 잣대='하한'):
        s.dongs, s.libs, s.T, s.m, s.days = dongs, libs, 거리, 시각, 요일
        if 잣대 == '하한':
            s.무게 = [float(d.pop) for d in dongs]
            닿음 = [[최단거리(d.polys, L.x, L.y) <= 거리 for d in dongs] for L in libs]
        else:
            pts = [(d.pop, 칸점(d.polys)) for d in dongs]
            s.무게 = [p / len(c) for p, c in pts for _ in c]
            닿음 = [[math.hypot(x - L.x, y - L.y) <= 거리 for _, c in pts for x, y in c] for L in libs]
        s.닿음 = [sum(1 << i for i, v in enumerate(r) if v) for r in 닿음]
        s.지금 = {d: s._합(i for i, L in enumerate(libs) if L.연다(d, 시각)) for d in 요일}
        s._캐시 = {}
        s.후보 = [i for i, L in enumerate(libs) if not all(L.연다(d, 시각) for d in 요일)]
    def _합(s, idx):
        b = 0
        for i in idx: b |= s.닿음[i]
        return b
    def _빈틈(s, b):
        if b not in s._캐시: s._캐시[b] = sum(w for i, w in enumerate(s.무게) if not b >> i & 1)
        return s._캐시[b]
    def 값(s, 고른=()):
        """고른 관(번호)을 모든 요일 그 시각에 여는 것으로 치고 요일별 빈틈."""
        더 = s._합(고른); return {d: s._빈틈(s.지금[d] | 더) for d in s.days}
    def 최대(s, 고른=()): return max(s.값(고른).values())
    def 이름(s, 고른): return tuple(sorted(s.libs[i].name for i in 고른))
    def 풀기(s, k):
        표 = []
        for c in itertools.combinations(s.후보, k):
            v = s.값(c); 표.append((max(v.values()), sum(v.values()), s.이름(c), c))
        표.sort(); 끝 = 표[0]
        큰 = tuple(sorted(s.후보, key=lambda i: (-s.libs[i].크기, s.libs[i].name))[:k])
        return dict(k=k, 고른=끝[3], 이름=끝[2], 최대=끝[0], 합=끝[1], 요일별=s.값(끝[3]),
                    동점=[t[2] for t in 표 if t[0] == 끝[0]], 합동점=[t[2] for t in 표 if t[:2] == 끝[:2]],
                    무작위=sum(t[0] for t in 표) / len(표), 조합수=len(표), 큰관=s.이름(큰), 큰관값=s.최대(큰), 큰관번호=큰)
    def 드는밤(s, 고른):
        """(쉬는 날에 여는 밤 수, 늦게까지 늘리는 밤 수)"""
        쉼 = sum(s.libs[i].시간[d] is None for i in 고른 for d in s.days)
        return 쉼, sum(not s.libs[i].연다(d, s.m) for i in 고른 for d in s.days) - 쉼

def 짧게(names): return '·'.join(n.replace('도서관', '') for n in names) or '없음'

def 보이기(p, K, 제목):
    v = p.값(); m0 = max(v.values()); 온 = sum(d.pop for d in p.dongs)
    print(f'\n## {제목}: 후보 {len(p.후보)}관, 지금 ' + ' '.join(f'{d} {x:,.0f}' for d, x in v.items())
          + f' → 가장 나쁜 날 {m0:,.0f}명({m0 / 온:.2%})')
    for k in range(1, min(K, len(p.후보)) + 1):
        r = p.풀기(k); a, b = p.드는밤(r['고른'])
        print(f"k={k}: {짧게(r['이름'])} | " + ' '.join(f'{d} {x:,.0f}' for d, x in r['요일별'].items())
              + f" | 최대 {r['최대']:,.0f} (-{(1 - r['최대'] / m0) if m0 else 0:.1%}) | 최댓값 동점 {len(r['동점'])}가지, 합까지 동점 {len(r['합동점'])}가지"
              + f" | 무작위 평균 {r['무작위']:,.0f} | 큰 관부터({짧게(r['큰관'])}) {r['큰관값']:,.0f} | 쉬는 날 여는 밤 {a}·늦추는 밤 {b}")
        if 1 < len(r['동점']) <= 12: print('    최댓값이 같은 답: ' + ' / '.join(짧게(t) for t in r['동점']))

def main():
    ap = argparse.ArgumentParser(description='밤에 여는 관을 k곳 더 늘릴 때의 배정안(시간표·직선거리로만 잰 값)')
    for a in ('--인구', '--관', '--경계', '--시'): ap.add_argument(a, required=True)
    ap.add_argument('--시간표'); ap.add_argument('--판'); ap.add_argument('--k', type=int, default=3)
    ap.add_argument('--거리', type=float, default=1500); ap.add_argument('--시각', default='20:00')
    ap.add_argument('--늘여는관', action='append', default=[], help='공공도서관이 아니어도 넣을 관 이름의 일부(제 시간표대로 여는 것으로)')
    ap.add_argument('--평일시각', action='append', default=[], help='관이름=09:00-21:00')
    a = ap.parse_args()
    고침 = {n: tuple(map(분, t.split('-'))) for n, t in (x.split('=') for x in a.평일시각)}
    dongs, 빠짐 = 동읽기(a.인구, a.경계, a.시)
    libs, 못푼 = 관읽기(a.관, a.시, a.늘여는관, a.시간표, a.판, 고침)
    print(f'# {a.시} · {a.판 or "표준데이터 평일 시각"} · {a.시각} · {a.거리:,.0f}m · {len(dongs)}동 {sum(d.pop for d in dongs):,}명 '
          f'· 넓이 {sum(넓이(d.polys) for d in dongs) / 1e6:.3f}㎢ · {len(libs)}관')
    print(f'경계에 못 이은 동 {len(빠짐)}: {빠짐} / 못 푼 글자·좌표 없음 {len(못푼)}: {못푼}')
    if not dongs or not libs: raise SystemExit('동이나 관이 없음')
    보이기(문제(dongs, libs, a.거리, 분(a.시각)), a.k, '주 문제(평일 다섯 밤 모두 연다고 칠 때)')
    for d in '월금': 보이기(문제(dongs, libs, a.거리, 분(a.시각), d), a.k, f'곁 문제({d}요일 밤만)')
    print('\n시간표와 직선거리로 본 값이다. 이용이 느는지, 인력·예산이 되는지는 말하지 않는다.')

if __name__ == '__main__': main()
