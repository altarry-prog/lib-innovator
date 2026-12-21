"""P033 인허가 '건수'를 '장소 수'로 — 둘째 판 (2026-12-22 02:21 연구원-P033). 첫 판 code/P033_장소수.py 에 R3' 잇기판과 R8 박물관 점검을 더함.
사용: python3 -I code/P033_장소수_v2.py <gov-lib-data/data 경로> [<출력 폴더>]
  출력 폴더를 주면 업종별_비율_v2.csv · 비교군14_순위_v2.csv · 비교군14_명단.csv 를 쓴다.

[규칙 — 주장 문장과 같은 정의]
R1 영업 거르기: SALS_STTS_NM(영업상태 대분류) == '영업/정상' 인 줄만. (세부상태 DTL 이 비어 있는 줄도 포함.
   P003 연구원판은 DTL in {영업,영업중} 만 써서 공연장 13·영화 14줄이 빠졌다 → 민감도로 함께 낸다)
R2 주소 고르기: ROAD_NM_ADDR(도로명)가 비어 있지 않으면 도로명, 비면 LOTNO_ADDR(지번). 둘 다 비면 '주소 없음'으로 따로 센다
   (장소 수에는 넣지 않음). 도로명 열쇠와 지번 열쇠는 섞이지 않게 앞에 R:/J: 를 붙인다.
   정리: 유니코드 NFC, 앞뒤 공백 제거.
R3 장소 열쇠
   넓은판(건물) = 고른 주소에서 첫 쉼표(,)·여는 괄호( 앞까지 자른 뒤, 도로명이면 '…로/…길' 다음의 건물번호(숫자 또는 숫자-숫자,
                  앞에 '지하' 가능)까지만, 지번이면 셋째 낱말부터 처음 나오는 번지(숫자·숫자-숫자, 앞에 '산' 가능)까지만 남기고
                  모든 공백을 지운 것.
   엄격판(호실) = 고른 주소 전체(층·호·괄호 포함)에서 모든 공백을 지운 것.
   C003-05판(참고) = 쉼표·여는 괄호 앞까지, 공백은 하나로 (12-21 21시 검증원 열쇠, 비교용).
   장소 수 = 단위(시군구)별 서로 다른 열쇠 수.
R3' 잇기판(셋째 판, 좌표판 대신) — 좌표(CRD_INFO_X/Y)는 수집기가 버려(meta.json '버린칸') 좌표 열쇠를 만들 수 없다.
   대신 한 줄에 도로명·지번이 둘 다 있으면 그 둘을 같은 장소로 잇는다(합집합-찾기, 시군구 안에서).
   마디 = 도로명 넓은 열쇠(R3 와 같음) 와 지번 정규 열쇠. 지번 정규 열쇠 = 지번 주소를 첫 쉼표·여는 괄호 앞까지 자르고,
   셋째 낱말부터 처음 나오는 번지 낱말(산? 숫자(-숫자)? '번지'?)까지 남기되 'N번지 M호' 는 'N-M'('M호' 가 0호면 'N'),
   'N번지' 는 'N' 으로 바꾸고 공백을 모두 지운 것. 장소 수 = 줄이 하나 이상 든 연결 덩이 수.
   (같은 번지에 건물이 여럿이면 더 묶이므로 가장 적게 세는 쪽이다.)
R4 시군구 붙이기(주소 첫 두 낱말):
   첫 낱말 별칭 강원도→강원특별자치도, 전라북도→전북특별자치도, 제주도→제주특별자치도, 세종시→세종특별자치시.
   '전남광주통합특별시'·'광주광역시'·'전라남도' 는 둘째 낱말이 동구·서구·남구·북구·광산구면 광주광역시, 아니면 전라남도.
   세종특별자치시는 둘째 낱말과 상관없이 세종 하나. 나머지는 (시도, 둘째 낱말) 이 인구 단위에 있어야 붙는다
   (일반시의 구는 주소 둘째 낱말이 '○○시' 라 시로 붙는다). 못 붙은 줄은 따로 센다(인천 2026 새 구 등).
R5 인구 단위: population/by_sigungu_202512.csv 에서 시군구 칸에 공백이 있는 줄(일반시의 구) 빼고, 시군구가 빈 줄은 세종만 남김 → 229.
R6 지수: 6종 = 총람 공공도서관·박물관·미술관·문예회관(sggCd 5자리 → 인구 행정기관코드 앞 5자리, 구 코드는 앞4+'0' 으로 시에 올림)
   + 인허가 공연장·영화상영관. 종류별 인구 10만 명당 값을 229곳 안에서 중간순위 백분위(낮은 곳 수 + 0.5×같은 곳 수)/229×100,
   같은 값 판정은 차이 1e-12 이하. idx6 = 6종 평균, idx5 = 영화상영관 뺀 5종 평균.
R7 비교군: 시도 이름에 '특별시'·'광역시'가 없고, 이름이 '시'로 끝나며, 제주 행정시가 아니고, 인구 50만 이상 100만 미만 → 14곳.
   순위는 큰 값이 1위, 범위 = [1+더 큰 곳 수, 더 큰 곳 수+같은 곳 수].
"""
import csv, sys, re, os, json, unicodedata, collections
D = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else None
rd = lambda p: list(csv.DictReader(open(os.path.join(D, p), encoding='utf-8-sig')))
nfc = lambda s: unicodedata.normalize('NFC', (s or '')).strip()

# R5
P = rd('population/by_sigungu_202512.csv')
U = {}
code = {}
for r in P:
    g = r['시군구']
    if g and ' ' in g: continue
    if not g and not r['시도'].startswith('세종'): continue
    key = (r['시도'], g or r['시도'])
    U[key] = int(r['총인구']); code[r['행정기관코드'][:5]] = key
print('인구 단위', len(U), '합', sum(U.values()))

ALIAS = {'강원도': '강원특별자치도', '전라북도': '전북특별자치도', '제주도': '제주특별자치도', '세종시': '세종특별자치시'}
GJ = {'동구', '서구', '남구', '북구', '광산구'}
def unit(addr):
    t = addr.split()
    if len(t) < 2: return None
    s = ALIAS.get(t[0], t[0])
    if s.startswith('세종'): return ('세종특별자치시', '세종특별자치시')
    if s in ('전남광주통합특별시', '광주광역시', '전라남도'):
        s = '광주광역시' if t[1] in GJ else '전라남도'
    return (s, t[1]) if (s, t[1]) in U else None

NUM = re.compile(r'^(지하)?\d+(-\d+)?$'); JNUM = re.compile(r'^산?\d+(-\d+)?(번지)?$')
def key_broad(a, kind):
    h = re.split(r'[,(]', a)[0].split()
    if kind == 'R':
        for i in range(1, len(h)):
            if NUM.match(h[i]) and re.search(r'(로|길)$', h[i-1]): h = h[:i+1]; break
            if h[i] == '지하' and i+1 < len(h) and NUM.match(h[i+1]) and re.search(r'(로|길)$', h[i-1]): h = h[:i+2]; break
    else:
        for i in range(2, len(h)):
            if JNUM.match(h[i]): h = h[:i+1]; break
    return kind + ':' + ''.join(h)
JN2 = re.compile(r'^(산)?(\d+)(-(\d+))?(번지)?$'); HO = re.compile(r'^(\d+)호$')
def key_lot(a):
    h = re.split(r'[,(]', a)[0].split()
    for i in range(2, len(h)):
        m = JN2.match(h[i])
        if m:
            num = (m.group(1) or '') + m.group(2) + (('-' + m.group(4)) if m.group(4) else '')
            if m.group(5) and not m.group(4) and i + 1 < len(h) and HO.match(h[i+1]) and HO.match(h[i+1]).group(1) != '0':
                num += '-' + HO.match(h[i+1]).group(1)
            return 'J:' + ''.join(h[:i]) + num
    return 'J:' + ''.join(h)
def key_strict(a, kind): return kind + ':' + re.sub(r'\s+', '', a)
def key_c5(a, kind): return re.sub(r'\s+', ' ', re.split(r'[,(]', a)[0]).strip()

LD = [('공연장', 'localdata-performance_halls'), ('영화상영관', 'localdata-movie_theaters'),
      ('박물관및미술관', 'localdata-museums_and_art_galleries'), ('지방문화원', 'localdata-local_culture_centers')]
def count_ld(d, status='sals'):
    rows = rd(d + '/list.csv'); meta = json.load(open(os.path.join(D, d, 'meta.json'), encoding='utf-8'))
    ok = (lambda r: r['SALS_STTS_NM'] == '영업/정상') if status == 'sals' else (lambda r: r['DTL_SALS_STTS_NM'] in ('영업', '영업중'))
    n = collections.Counter(); K = {k: collections.defaultdict(set) for k in ('넓은', '엄격', 'C5')}
    st = collections.Counter(); PAR = {}; NODES = collections.defaultdict(set)
    def find(x):
        while PAR.setdefault(x, x) != x: PAR[x] = PAR[PAR[x]]; x = PAR[x]
        return x
    for r in rows:
        if not ok(r): continue
        st['영업'] += 1
        road, lot = nfc(r['ROAD_NM_ADDR']), nfc(r['LOTNO_ADDR'])
        a, kind = (road, 'R') if road else (lot, 'J')
        if not a: st['주소없음'] += 1; continue
        if kind == 'J': st['지번으로'] += 1
        u = unit(a)
        if not u: st['못붙음'] += 1; st['못붙음:' + ' '.join(a.split()[:2])] += 1; continue
        n[u] += 1
        K['넓은'][u].add(key_broad(a, kind)); K['엄격'][u].add(key_strict(a, kind)); K['C5'][u].add(key_c5(a, kind))
        ns = ([(u, key_broad(road, 'R'))] if road else []) + ([(u, key_lot(lot))] if lot else [])
        for x in ns: find(x)
        if len(ns) == 2:
            a1, b1 = find(ns[0]), find(ns[1])
            if a1 != b1: PAR[a1] = b1; st['잇기'] += 1
        NODES[u].add(ns[0])
    out = {'건수': n}
    out['잇기'] = collections.Counter({u: len({find(x) for x in v}) for u, v in NODES.items()})
    for k, v in K.items(): out[k] = collections.Counter({u: len(s) for u, s in v.items()})
    return out, st, meta.get('수집일')

def count_cg(d):
    c = collections.Counter(); miss = 0
    for r in rd(d + '/list.csv'):
        sc = r['sggCd'].strip()[:5]; u = code.get(sc) or code.get(sc[:4] + '0')
        if u: c[u] += 1
        else: miss += 1
    return c, miss

C = {}; ST = {}
for nm, d in [('공공도서관', 'chongram-lib'), ('박물관', 'chongram-museum'), ('미술관', 'chongram-gallery'), ('문예회관', 'chongram-arts-hall')]:
    C[nm], m = count_cg(d); print(f'총람 {nm}: {sum(C[nm].values())} 붙음, 못붙음 {m}')
LDC = {}
for nm, d in LD:
    LDC[nm], ST[nm], day = count_ld(d)
    print(f'\n인허가 {nm} (수집 {day}):', {k: v for k, v in ST[nm].items() if not k.startswith('못붙음:')}, [k for k in ST[nm] if k.startswith('못붙음:')][:8])

BU = ('경기도', '부천시')
print('\n== 2. 업종별 전국(붙은 줄) 건수÷장소 ==')
rows2 = []
for nm, _ in LD:
    c = LDC[nm]; tot = {k: sum(c[k].values()) for k in c}
    b = {k: c[k][BU] for k in c}
    r = dict(업종=nm, 전국_건수=tot['건수'], 전국_장소_넓은=tot['넓은'], 전국_장소_엄격=tot['엄격'], 전국_장소_잇기=tot['잇기'], 전국_장소_C003_05=tot['C5'],
             전국_건수나누기잇기=round(tot['건수'] / tot['잇기'], 3), 부천_장소_잇기=b['잇기'],
             전국_건수나누기넓은=round(tot['건수'] / tot['넓은'], 3), 전국_건수나누기엄격=round(tot['건수'] / tot['엄격'], 3),
             부천_건수=b['건수'], 부천_장소_넓은=b['넓은'], 부천_장소_엄격=b['엄격'], 부천_장소_C003_05=b['C5'],
             부천_건수나누기넓은=round(b['건수'] / b['넓은'], 3) if b['넓은'] else '', 영업줄=ST[nm]['영업'], 못붙은줄=ST[nm]['못붙음'], 지번으로센줄=ST[nm]['지번으로'])
    rows2.append(r); print(r)
# 시군구별 건수÷넓은 의 최댓값(업종별 상위 3)
for nm, _ in LD:
    c = LDC[nm]; top = sorted([(c['건수'][u] / c['넓은'][u], u, c['건수'][u], c['넓은'][u]) for u in c['넓은'] if c['넓은'][u]], reverse=True)[:3]
    print(' ', nm, '시군구별 배수 상위', [(u[1], round(x, 1), n, p) for x, u, n, p in top])

# R6/R7
N = len(U)
G = sorted([u for u in U if not re.search('특별시|광역시', u[0]) and u[1].endswith('시') and not u[0].startswith('제주') and 500000 <= U[u] < 1000000], key=lambda u: -U[u])
print('\n비교군', len(G), [g[1] for g in G])
def pctmap(cnt):
    dens = {u: cnt.get(u, 0) / U[u] * 1e5 for u in U}; vals = list(dens.values())
    return dens, {u: 100 * (sum(x < v - 1e-12 for x in vals) + 0.5 * sum(abs(x - v) <= 1e-12 for x in vals)) / N for u, v in dens.items()}
CGP = {nm: pctmap(C[nm]) for nm in C}
def rng(m, b=BU):
    gt = sum(m[g] > m[b] + 1e-9 for g in G); eq = sum(abs(m[g] - m[b]) <= 1e-9 for g in G)
    return (gt + 1, gt + eq)
fmt = lambda r: f'{r[0]}' if r[0] == r[1] else f'{r[0]}~{r[1]}'
VARS = [('건수', 'sals'), ('넓은', 'sals'), ('엄격', 'sals'), ('잇기', 'sals'), ('C5', 'sals'), ('건수', 'dtl'), ('넓은', 'dtl'), ('엄격', 'dtl'), ('잇기', 'dtl')]
LDdtl = {nm: count_ld(d, 'dtl')[0] for nm, d in LD[:2]}
rows3 = []; RES = {}
for var, stt in VARS:
    src = LDC if stt == 'sals' else LDdtl
    pm = dict(CGP); pm['공연장'] = pctmap(src['공연장'][var]); pm['영화상영관'] = pctmap(src['영화상영관'][var])
    idx6 = {u: sum(pm[k][1][u] for k in pm) / 6 for u in U}; idx5 = {u: sum(pm[k][1][u] for k in pm if k != '영화상영관') / 5 for u in U}
    RES[(var, stt)] = (pm, idx6, idx5)
    tag = f'{var}/{"영업정상" if stt=="sals" else "세부영업중"}'
    ranks = {k: fmt(rng(pm[k][0])) for k in pm}
    print(f'\n[{tag}] 부천 공연장 {src["공연장"][var][BU]}건/곳 {pm["공연장"][0][BU]:.3f} {ranks["공연장"]}위 · 영화 {src["영화상영관"][var][BU]} {pm["영화상영관"][0][BU]:.3f} {ranks["영화상영관"]}위'
          f' · idx6 {idx6[BU]:.2f} {fmt(rng(idx6))}위 · idx5 {idx5[BU]:.2f} {fmt(rng(idx5))}위')
    near = sorted(G, key=lambda g: -idx6[g]); print('  idx6 순서', [(g[1], round(idx6[g], 2)) for g in near])
    print('  부천과 idx6 1점 안', [(g[1], round(idx6[g] - idx6[BU], 2)) for g in G if g != BU and abs(idx6[g] - idx6[BU]) < 1])
    print('  부천과 idx5 1점 안', [(g[1], round(idx5[g] - idx5[BU], 2)) for g in G if g != BU and abs(idx5[g] - idx5[BU]) < 1])
    for g in G:
        rows3.append(dict(판=tag, 시도=g[0], 시=g[1], 인구=U[g], 공연장=src['공연장'][var].get(g, 0), 영화상영관=src['영화상영관'][var].get(g, 0),
                          공연장_10만명당=round(pm['공연장'][0][g], 3), 영화_10만명당=round(pm['영화상영관'][0][g], 3),
                          idx6=round(idx6[g], 2), idx6_순위=fmt(rng(idx6, g)), idx5=round(idx5[g], 2), idx5_순위=fmt(rng(idx5, g))))
for k in ['공공도서관', '박물관', '미술관', '문예회관']:
    print(k, '부천', C[k][BU], f'{CGP[k][0][BU]:.3f}', fmt(rng(CGP[k][0])), '위')
# 순위 범위 종합(주된 세 판: 건수·넓은·엄격, R1 영업/정상)
for lab, ix in [('idx6', 1), ('idx5', 2)]:
    rs = {v: rng(RES[(v, 'sals')][ix]) for v in ('건수', '넓은', '엄격', '잇기')}
    print(lab, '세 판 순위', {v: fmt(r) for v, r in rs.items()})

# R8 박물관및미술관 인허가 점검: 시도별 줄 수(전체·영업), 등록 기관(OPN_ATMY_GRP_CD 첫 자리 6 = 시도청으로 봄),
#    같은 이름(BPLC_NM)·같은 고른 주소 줄 묶음, 묶음 안 등록 기관이 다른 것, 총람 박물관·미술관 서울 수와 대조.
M = rd('localdata-museums_and_art_galleries/list.csv'); MR = [r for r in M if r['SALS_STTS_NM'] == '영업/정상']
sd = lambda r: (nfc(r['ROAD_NM_ADDR']) or nfc(r['LOTNO_ADDR']) or '(없음)').split()[0]
print('\n== R8 박물관및미술관 ==  전체', len(M), '영업', len(MR))
print(' 시도별 전체', collections.Counter(sd(r) for r in M).most_common())
print(' 시도별 영업', collections.Counter(sd(r) for r in MR).most_common())
print(' 서울 줄 등록기관', [r['OPN_ATMY_GRP_CD'] for r in M if sd(r).startswith('서울')], ' 6110000(서울시청으로 보임) 등록 줄', sum(r['OPN_ATMY_GRP_CD'] == '6110000' for r in M))
print(' 영업 줄 등록기관 첫 자리 6(시도청)', sum(r['OPN_ATMY_GRP_CD'].startswith('6') for r in MR), '/ 그 밖', sum(not r['OPN_ATMY_GRP_CD'].startswith('6') for r in MR))
grp = collections.defaultdict(list)
for r in MR: grp[(nfc(r['BPLC_NM']), nfc(r['ROAD_NM_ADDR']) or nfc(r['LOTNO_ADDR']))].append(r)
dg = [v for v in grp.values() if len(v) > 1]
mix = [v for v in dg if any(x['OPN_ATMY_GRP_CD'].startswith('6') for x in v) and any(not x['OPN_ATMY_GRP_CD'].startswith('6') for x in v)]
print(' 같은 이름·주소 묶음', len(dg), '덤 줄', sum(len(v) - 1 for v in dg), '그중 시도청+시군구 함께 등록 묶음', len(mix), '덤 줄', sum(len(v) - 1 for v in mix))
print(' 이름·주소로 한 번만 세면 영업', len(grp), '(서울 뺀 시도)')
cgs = {f: sum(r['sggCd'].startswith('11') for r in rd(f + '/list.csv')) for f in ('chongram-museum', 'chongram-gallery')}
print(' 총람 서울(sggCd 11) 박물관·미술관', cgs)
bu = [v for v in dg if unit(nfc(v[0]['ROAD_NM_ADDR']) or nfc(v[0]['LOTNO_ADDR'])) == BU]
print(' 부천 같은 이름·주소 묶음', len(bu), '덤 줄', sum(len(v) - 1 for v in bu))

if OUT:
    os.makedirs(OUT, exist_ok=True)
    for fn, rows in [('업종별_비율_v2.csv', rows2), ('비교군14_순위_v2.csv', rows3)]:
        with open(os.path.join(OUT, fn), 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(os.path.join(OUT, '비교군14_명단.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['시도', '시', '인구_202512'])
        for g in G: w.writerow([g[0], g[1], U[g]])
    print('썼음', OUT)
