"""검증원 4번(2026-12-22 09:21) — C044-01·04·11, C049-01·02·03·05·06 을 주장 문장·정의 파일만 보고 따로 계산.
쓰는 법: python3 code/검증_0921_4.py <HangJeongDong_ver20261001.geojson>
정의 읽기(계산 전): 휴관일은 규칙 v1 설명글을 보고 새로 짠 풀이(gorgi)로 풀고 풀기표 v1 과 견줌.
관 한 줄로: 규칙 D 세 단계. C049-01·02·03 은 1단계(1,350)만, C049-07·06 은 3단계까지. 좌표는 겹친 줄을 지운 뒤 본다.
"""
import csv, gzip, re, sys, json, collections
import numpy as np, shapely, pyproj
H = '/home/claude/'
WD = '월화수목금'
rd = lambda p: list(csv.DictReader((gzip.open if p.endswith('gz') else open)(p, 'rt', encoding='utf-8-sig')))
ALL = rd(H + 'culture-standard/data/lbrry/latest.csv.gz')
for i, r in enumerate(ALL): r['i'] = i

# ---------- 휴관일 풀기 (규칙 v1 설명글로 새로 씀): 매주=set, 일부={요일:set(주)|None}
D7 = '월화수목금토일'
NUM = {'첫': 1, '둘': 2, '셋': 3, '넷': 4, '다섯': 5, '세번': 3, '세째': 3, '두번': 2, '네번': 4, '마지막': 'L', '격주': '?'}
def gorgi(s):
    if s == '매주 월요일(단, 둘째, 넷째 월요일 제외)+1월1일+설날(당일)+추석(당일)': return set(), {'월': {1, 3, 5}}, False
    if s == '연중무휴(자료실 휴실 : 신정 명절연휴 매월 둘째 월요일)': return set(), {'월': {2}}, False
    if not s.strip() or any(w in s for w in ('공사', '운영중단', '휴관중')): return set(), {}, True
    m = re.search(r'자료실\s*\(([^)]*)\)', s) or re.search(r'\(\s*자료실([^)]*)\)', s)
    t = m[1] if m else s
    def front(m):
        return m[2].replace('+', ' ').replace('·', ' ') + ' ' + m[1]
    t = re.sub(r'([월화수목금토일])(?:요일)?\(([^)]*주[^)]*)\)', front, t)
    t = re.sub(r'\([^)]*\)', ' ', t); t = re.sub(r'「[^」]*」', ' ', t)
    t = re.sub(r'\d+\s*월\s*\d+\s*일?', ' ', t); t = re.sub(r'\d+\.\s*\d+\.?', ' ', t)
    t = re.sub(r'일요일?\s*(을|은|이|과|를)?\s*제외(한|하고)?', ' ', t)
    t = re.sub(r'법정\s*공휴일과\s*겹치는\s*일요일', ' ', t); t = re.sub(r'명절\s*연휴와\s*이어지는\s*토·일', ' ', t)
    for w in ('문화재단', '수리', '보수'): t = t.replace(w, ' ')
    t = t.replace('주말', '토+일')
    every, some, carry = set(), {}, set()
    for seg in re.split(r'[+,，、/]|및|과\s|\d\)', t):
        q = re.sub(r'\s+', '', seg)
        nums = {v for k, v in NUM.items() if k in q} | {int(x) for x in re.findall(r'(?<![\d.])([1-5])(?![\d.])', seg)}
        days = set(re.findall(r'([월화수목금토일])요일', seg))
        z = re.sub(r'[월화수목금토일]요일', '＃', seg)
        for j, ch in enumerate(z):
            if ch in D7:
                a, b = z[j-1:j], z[j+1:j+2]
                han = lambda c: bool(re.match('[가-힣]', c or ' '))
                if (not han(a) or a in '주째') and not han(b): days.add(ch)
        if not days: carry |= nums; continue
        if any(k in q for k in list(NUM)+['주째', '번째']) or re.search(r'[1-5]\s*주', seg):
            for d in days: some.setdefault(d, set()).update(nums | carry)
        else: every |= days
        carry = set()
    some = {d: (None if (not w or '?' in w) else w) for d, w in some.items() if d not in every}
    return every, some, False
FORM = {r['꼴']: r for r in rd(H + 'lib-innovator/lab/board/P044/휴관일_풀기표_v1.csv')}
def table(s):
    """풀기표 v1 칸 값 그대로"""
    if s == '금(첫째 주+셋째 주)+법정공휴일' and s not in FORM: return set(), {'금': {1, 3}}, False
    r = FORM[s]; wk = {}
    for tok in r['일부 주 몇째 주'].split():
        d, v = tok.split(':'); wk[d] = None if v == '모름' else {x if x == 'L' else int(x) for x in v.split('·')}
    return set(r['매주 요일']), {d: wk.get(d) for d in r['일부 주 요일']}, bool(r['모름'])
CL = {}
def shut(r, d, mode, w=None, unk=False):
    e, s, u = CL.setdefault(r['CLOSE_DAY'], table(r['CLOSE_DAY']))
    if d in e: return True
    if mode == '매주' or d not in s: return False
    if mode == '무시': return True
    return unk if s[d] is None else (w in s[d] or ('L' in s[d] and w in (4, 5)))

# ---------- 시군구 열쇠 · 규칙 D
def key(r):
    a, b = r['CTPRVN_NM'].strip(), r['SIGNGU_NM'].replace('\u3000', '').strip()
    if b.startswith('서울특별시 '): b = b[6:].strip()
    b = {'깅화군': '강화군', '하양읍': '경산시', '없음': ''}.get(b, b)
    if a == '전남광주통합특별시': a = '광주광역시' if b in ('동구', '서구', '남구', '북구', '광산구') else '전라남도'
    if a == '인천광역시': b = {'서해구': '서구', '검단구': '서구', '제물포구': '중구+동구', '영종구': '중구+동구', '중구': '중구+동구', '동구': '중구+동구'}.get(b, b)
    m = re.match(r'(\S+시)\s', b)
    return a, (m[1] if m else b)
nm = lambda r: re.sub(r'\s', '', r['LBRRY_NM'])
def dd(rows, kf):
    best, out = {}, []
    for r in rows:
        k = kf(r)
        if k is None: out.append(r)
        elif k not in best or r['REFERENCE_DATE'] > best[k]['REFERENCE_DATE']: best[k] = r
    return sorted(out + list(best.values()), key=lambda r: r['i'])
def k2(r):
    m = re.match('(전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)(.*)', nm(r)); return (key(r), m[2]) if m else None
def k3(r):
    n = nm(r); j = n.find('교육청'); s = n
    if j >= 0 and not n[j+3:].startswith('소속') and n[j+3:] not in ('', '도서관'): s = n[j+3:]
    return key(r), s, tuple(r['RDNMADR'].split('(')[0].split()[-2:])
def ruleD(rows):
    a = dd(rows, lambda r: (key(r), nm(r))); b = dd(a, k2); c = dd(b, k3); return a, b, c
PUB = [r for r in ALL if r['LBRRY_SE'] == '공공도서관']
KID = [r for r in ALL if r['LBRRY_SE'] in ('공공도서관', '어린이도서관')]
P1, P2, P3 = ruleD(PUB); K1, K2, K3 = ruleD(KID)
print('줄 수', len(PUB), len(P1), len(P2), len(P3), '|', len(KID), len(K1), len(K2), len(K3))

# ---------- C044-01·04
forms = collections.Counter(r['CLOSE_DAY'] for r in PUB)
diff = [k for k in forms if gorgi(k) != table(k)]
print('C044-01 꼴', len(forms), '내 풀이≠표', len(diff)); [print('  ', repr(k), gorgi(k), table(k)) for k in diff]
for lab, f in (('내풀이', gorgi), ('표', table)):
    P = [f(r['CLOSE_DAY']) for r in PUB]
    print(' ', lab, '모름', sum(p[2] for p in P), '없음', sum(not p[2] and not p[0] and not p[1] for p in P),
          '매주', {d: sum(d in p[0] for p in P) for d in D7}, '일부', {d: sum(d in p[1] for p in P) for d in D7})
print('  방별', sum(bool(re.search('열람실|공부방|학습실|자료실', r['CLOSE_DAY'])) for r in PUB), '표 방별', sum(n for k, n in forms.items() if FORM[k]['방별 표기']))
B = [r for r in PUB if key(r) == ('경기도', '부천시')]
print('C044-04 부천', len(B), {r['REFERENCE_DATE'] for r in B}, {d: sum(d in gorgi(r['CLOSE_DAY'])[0] for r in B) for d in D7}, '일부', sum(bool(gorgi(r['CLOSE_DAY'])[1]) for r in B),
      '토', [r['CLOSE_DAY'] for r in B if '토' in gorgi(r['CLOSE_DAY'])[0]], '일월', sum(gorgi(r['CLOSE_DAY'])[0] >= {'일', '월'} for r in B))
print('  꼴', collections.Counter(r['CLOSE_DAY'] for r in B))
print('  부천 전관휴관?', [d for d in WD if all(shut(r, d, '무시') for r in B)])

# ---------- C044-11
pop = {(r['시도'], r['시군구']): int(r['총인구']) for r in rd(H + 'gov-lib-data/data/population/by_sigungu_202512.csv')}
pop['인천광역시', '중구+동구'] = pop['인천광역시', '중구'] + pop['인천광역시', '동구']
def allshut(rows):
    G = collections.defaultdict(list)
    for r in rows: G[key(r)].append(r)
    big = {k: v for k, v in G.items() if len(v) >= 3}
    res = {'n': (len(big), sum(map(len, big.values())))}
    for mode in ('매주', '같은주', '무시'):
        for d in WD:
            if mode == '같은주': hit = {k for k, v in big.items() if any(all(shut(r, d, '주', w, True) for r in v) for w in range(1, 6))}
            else: hit = {k for k, v in big.items() if all(shut(r, d, mode) for r in v)}
            res[mode, d] = hit
            if hit or d == '월': print('  ', mode, d, len(hit), sum(len(big[k]) for k in hit), format(sum(pop[k] for k in hit), ','))
    print('  3관 이상', res['n'], '부천', len(G['경기도', '부천시']), any(('경기도', '부천시') in v for k, v in res.items() if k != 'n'))
    return res, G
print('새 꼴', {r['CLOSE_DAY'] for r in KID} - set(FORM), '내 풀이', [gorgi(k) for k in {r['CLOSE_DAY'] for r in KID} - set(FORM)])
print('C044-08 재현'); a, Ga = allshut(P3)
print('C044-11'); b, Gb = allshut(K3)
for m in ('매주', '같은주', '무시'):
    add = b[m, '월'] - a[m, '월']; print('  ', m, '더해짐', add, '빠짐', a[m, '월'] - b[m, '월'], [collections.Counter(r['LBRRY_SE'] for r in Gb[k]) for k in add])
if len(sys.argv) < 2: sys.exit()

# ================= 거리
GJ = json.load(open(sys.argv[1]))['features']
T = pyproj.Transformer.from_crs(4326, 5179, always_xy=True)
def proj(g): return shapely.transform(g, lambda c: np.column_stack(T.transform(c[:, 0], c[:, 1])))
ge = proj(np.array([shapely.from_geojson(json.dumps(f['geometry'])) for f in GJ]))
bad = ~shapely.is_valid(ge); print('잘못된 다각형', bad.sum()); ge[bad] = shapely.make_valid(ge[bad])
gp = [f['properties'] for f in GJ]
last = [p['adm_nm'].split()[-1] for p in gp]
SG = rd(H + 'gov-lib-data/data/sgis/emd_2025.csv')
def pts(rows):
    out = []
    for r in rows:
        try: y, x = float(r['LATITUDE']), float(r['LONGITUDE'])
        except ValueError: continue
        if 33 <= y <= 39 and 124 <= x <= 132: out.append(r)
    xy = T.transform([float(r['LONGITUDE']) for r in out], [float(r['LATITUDE']) for r in out])
    return out, shapely.points(np.column_stack(xy))
STRICT0 = '--개관0시닫힘' in sys.argv  # '00:00 은 닫힘'을 개관 시각에도 쓰는 읽기(민감도)
def open20(r):
    o, c = r['WEEKDAY_OPER_OPEN_HHMM'].strip(), r['WEEKDAY_OPER_COLSE_HHMM'].strip()
    if STRICT0 and o == '00:00': return False
    return bool(o) and bool(c) and c != '00:00' and o <= '20:00' < c
odd = {r[k] for r in KID for k in ('WEEKDAY_OPER_OPEN_HHMM', 'WEEKDAY_OPER_COLSE_HHMM') if not re.fullmatch(r'\d\d:\d\d', r[k])}
print('시각 이상 글자', odd, '개관 00:00 & 20시 여는 관', collections.Counter((key(r), r['WEEKDAY_OPER_COLSE_HHMM']) for r in K3 if r['WEEKDAY_OPER_OPEN_HHMM'] == '00:00' and open20(r)))
CELLS = [('매주', d, None) for d in WD] + [('주', d, w) for d in WD for w in range(1, 6)]
def gaps(polys, popu, libs, near):
    """near[i,j]: 동 i 가 관 j 에서 1500m 안. 칸마다 빈틈 인구"""
    op = np.array([[open20(r) and not shut(r, d, m, w) for r in libs] for m, d, w in CELLS])
    return [int(popu[~near[:, o].any(axis=1)].sum()) if o.any() else int(popu.sum()) for o in op]
def nearmat(pol, pt):
    N = np.zeros((len(pol), len(pt)), bool); tr = shapely.STRtree(pt)
    i, j = tr.query(pol, predicate='dwithin', distance=1500.0); N[i, j] = True; return N
def rank(d, me): return sum(v < d[me] for v in d.values()), sum(v == d[me] for v in d.values()) - 1, sum(v > d[me] for v in d.values())
CITY = '창원 화성 성남 청주 부천 남양주 천안 전주 안산 평택 안양 김해 파주 시흥'.split()
SIDO = {'창원': '경상남도', '김해': '경상남도', '청주': '충청북도', '천안': '충청남도', '전주': '전북특별자치도'}
sel, per = {}, {}
for c in CITY:
    n = c + '시'; rows = [r for r in SG if r['시군구'].split() and r['시군구'].split()[0] == n]
    cand = [i for i, p in enumerate(gp) if p['sggnm'].startswith(n)]; used = {}; miss = []
    for r in rows:
        h = [i for i in cand if gp[i]['adm_cd'] == r['행정구역코드'] and last[i] == r['행정구역명']]
        if h: used[r['행정구역코드']] = h[0]
    for r in rows:
        if r['행정구역코드'] in used: continue
        h = [i for i in cand if last[i] == r['행정구역명'] and i not in used.values()]
        if len(h) >= 1: used[r['행정구역코드']] = h[0]
        if len(h) != 1: miss.append((r['행정구역명'], len(h)))
    if miss: print('!!', c, miss)
    sel[c] = [used[r['행정구역코드']] for r in rows]; per[c] = np.array([int(r['인구']) for r in rows])
def fourteen(rows, title, detail=False):
    L, pt = pts(rows); print('\n##', title, len(rows), '좌표 없음', len(rows) - len(L))
    lab = {}
    for c in CITY:
        k = (SIDO.get(c, '경기도'), c + '시'); tot = per[c].sum(); pol = ge[sel[c]]
        idx = [i for i, r in enumerate(L) if key(r) == k]; assert idx, c
        if len(idx) != sum(key(r) == k for r in rows): print('좌표 없는 관 있음', c)
        own = gaps(pol, per[c], [L[i] for i in idx], nearmat(pol, pt[idx])); al = gaps(pol, per[c], L, nearmat(pol, pt))
        lab[c] = dict(tot=tot, 본=max(own[:5]) / tot, 칸=max(own[5:]) / tot, 전국=max(al[:5]) / tot, 평균=sum(own[5:]) / 25 / tot)
        if detail: print('  ', c, len(idx), '관', '인구', tot, '월~금', own[:5], '가장 나쁜', WD[own.index(max(own[:5]))])
    for m in ('본', '칸', '전국', '평균'):
        d = {c: v[m] for c, v in lab.items()}
        print(m, '부천 자리', 1 + rank(d, '부천')[0], '·'.join(f'{c} {100*v:.2f}' for c, v in sorted(d.items(), key=lambda x: x[1])))
    return lab
l1 = fourteen(P1, 'C049-01·02·03 (1단계 1,350)', True)
l3 = fourteen(P3, '규칙 D 공공')
lk = fourteen(K3, 'C049-07 어린이 넣음')
print('C049-07 네 잣대 모두 같음?', all(l3[c][m] == lk[c][m] for c in CITY for m in l3[c]), '1단계판과도?', all(l1[c][m] == lk[c][m] for c in CITY for m in l1[c]))
print('  20시 여는 어린이', collections.Counter(key(r) for r in K3 if r['LBRRY_SE'] == '어린이도서관' and open20(r)), '정리 전', sum(r['LBRRY_SE'] == '어린이도서관' and open20(r) for r in KID),
      '부천 줄', collections.Counter(r['LBRRY_SE'] for r in ALL if key(r) == ('경기도', '부천시')))

# ---------- C049-08
bycode = {}
for i, p in enumerate(gp): bycode.setdefault(p['adm_cd'], []).append(i)
ln = {}; how = collections.Counter(); byn = collections.defaultdict(list)
for i, p in enumerate(gp): byn[p['adm_cd'][:2], last[i]].append(i)
print('\n## C049-08 동', len(SG), 'SGIS 시도', sorted({r['시도코드'] for r in SG}), '경계 시도', sorted({p['adm_cd'][:2] for p in gp}))
for a, r in enumerate(SG):
    h = [i for i in bycode.get(r['행정구역코드'], []) if last[i] == r['행정구역명']]
    if h: ln[a] = h[0]; how['1'] += 1
amb = []
for a, r in enumerate(SG):
    if a in ln: continue
    c = byn[r['행정구역코드'][:2], r['행정구역명']]
    h = [i for i in c if gp[i]['sggnm'][:2] == r['시군구'][:2]]
    if len(h) > 1: amb.append((r['시군구'], r['행정구역명'], [gp[i]['adm_nm'] for i in h]))
    if h: ln[a] = h[0]; how['2'] += 1
    elif len(c) == 1: ln[a] = c[0]; how['3'] += 1
    else: print('  못 이음', r['시도'], r['시군구'], r['행정구역명'], len(c))
print('이음', len(ln), how, '애매', amb, '경계 겹쳐 씀', len(ln) - len(set(ln.values())))
unit = lambda r: (r['시도'], r['시군구'].split()[0] if r['시군구'].split() else '')
U = collections.defaultdict(list)
for a, r in enumerate(SG):
    U[unit(r)]
    if a in ln: U[unit(r)].append(a)
city = [u for u, v in U.items() if v and all(SG[a]['행정구역명'][-1] in '동가' for a in v)]
print('단위', len(U), '읍면 없는', len(city))
def national(rows, title):
    L, pt = pts(rows); order = list(ln); pol = ge[[ln[a] for a in order]]
    ii, jj = shapely.STRtree(pol).query_nearest(pt, all_matches=False)
    where = {i: unit(SG[order[j]]) for i, j in zip(ii, jj)}
    d1, d2, d3 = {}, {}, {}
    for u in city:
        q = ge[[ln[a] for a in U[u]]]; pp = np.array([int(SG[a]['인구']) for a in U[u]]); idx = [i for i in where if where[i] == u]
        own = gaps(q, pp, [L[i] for i in idx], nearmat(q, pt[idx])) if idx else [int(pp.sum())] * 30
        al = gaps(q, pp, L, nearmat(q, pt)); t = pp.sum()
        d1[u], d2[u], d3[u] = max(own[:5]) / t, max(al[:5]) / t, max(own[5:]) / t
    me = ('경기도', '부천시')
    for n, d in (('본', d1), ('전국 관', d2), ('25칸', d3)):
        print(title, len(L), n, f'부천 {100*d[me]:.2f}% (낮은,같은,높은)={rank(d, me)} 자리 {1+rank(d, me)[0]} 가운데 {100*np.median(list(d.values())):.2f}%')
national(P3, '공공'); national(K3, '어린이 넣음')
