"""P045 도서관 공간 개방 — 공공시설개방 표준데이터(15013117) x 도서관표준데이터(15013109).
규칙은 lab/board/P045/2026-12-22-0621-연구원.md 머리(계산 전에 적음).
쓰는 법: python3 code/P045_도서관공간.py [자료 폴더=/home/claude]"""
import csv, gzip, re, sys, random, collections as C, os
_a = [x for x in sys.argv[1:] if x != '-v']; BASE = _a[0] if _a else '/home/claude'
S = BASE + '/culture-standard/data/'; G = BASE + '/gov-lib-data/data/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../lab/board/P045/')
GJ = {'동구', '서구', '남구', '북구', '광산구'}
def rd(p):
    o = gzip.open if p.endswith('gz') else open
    with o(p, 'rt', encoding='utf-8-sig') as f: return [{k: (v or '').strip() for k, v in r.items()} for r in csv.DictReader(f)]
sp = lambda x: re.sub(r'\s', '', x)
nm = lambda x: re.sub(r'[^0-9A-Za-z가-힣]', '', x)
def key(a, b):
    """(시도, 시군구) 를 2025-12 인구표 이름으로. 인천 새 구 → 옛 구(중구·동구는 합침)"""
    b = re.sub(r'\s+', ' ', b).strip()
    b = re.sub('^서울특별시 ', '', b)
    if a == '전남광주통합특별시': a = '광주광역시' if b in GJ else '전라남도'
    if a.startswith('세종'): return '세종특별자치시', '세종시'
    if a == '인천광역시':
        b = {'서해구': '서구', '검단구': '서구', '깅화군': '강화군'}.get(b, b)
        if b in ('제물포구', '영종구', '중구', '동구'): b = '중구+동구'
    if b == '하양읍': b = '경산시'
    if re.match(r'\S+시 \S+구$', b): b = b.split()[0]
    return {'강원도': '강원특별자치도', '전라북도': '전북특별자치도'}.get(a, a), b
def addrkey(r):
    t = (r['RDNMADR'] or r['LNMADR']).split()
    return key(t[0], t[1]) if len(t) > 1 else ('', '')

# 인구표의 시군구(일반구는 시로 합침)
SGG = C.Counter()
for r in rd(G + 'population/by_sigungu_202512.csv'):
    k = key(r['시도'], r['시군구'] or '세종시')
    if r['시군구'] or r['시도'].startswith('세종'): SGG[k] = SGG[k] + int(r['총인구']) if k[1] == '중구+동구' else max(SGG[k], int(r['총인구']))

# ---- 도서관 표준데이터: 중복 지우기 규칙 D (0521 검증원) ----
def core_edu(n):
    m = re.sub(r'^[가-힣]*?(특별자치도|통합특별시|특별시|광역시|특별자치시|도|시)?교육청(?!소속)', '', n)
    return m if m not in ('', '도서관') else n
tail = lambda x: ' '.join(re.sub(r'\(.*', '', x).split()[-2:])
def dd(X, f):
    g = C.OrderedDict()
    for r in X: g.setdefault((r['_k'], f(r)), []).append(r)
    return [max(v, key=lambda r: r['REFERENCE_DATE']) for v in g.values()]
def ruleD(X):
    HD = r'^(전라남도|광주광역시|전남광주통합특별시)교육청(?=.)'
    X = dd(X, lambda r: r['_n'])
    X = dd(X, lambda r: ('교', re.sub(HD, '', r['_n'])) if re.match(HD, r['_n']) else ('', r['_n']))
    return dd(X, lambda r: (core_edu(r['_n']), tail(r['RDNMADR'])))
LB = rd(S + 'lbrry/latest.csv.gz')
for r in LB: r['_k'] = key(r['CTPRVN_NM'], r['SIGNGU_NM'].replace('\u3000', ' ')); r['_n'] = sp(r['LBRRY_NM'])
PUB = ruleD([r for r in LB if r['LBRRY_SE'] == '공공도서관'])
OTH = ruleD([r for r in LB if r['LBRRY_SE'] not in ('공공도서관', '학교도서관')])
print('도서관 규칙 D: 공공', len(PUB), '(알려진 값 1,318) / 그 밖(어린이·작은 등, 학교 뺌)', len(OTH))
def lcore(r):
    """시군구 이름 앞머리(부천시립·부천시·부천 등)를 뗀 이름"""
    n = nm(core_edu(r['_n'])); s = re.sub(r'[시군구]$', '', r['_k'][1])
    m = re.sub(rf'^({s}[시군구]?립?|[시군구]립)', '', n) if len(s) > 1 else re.sub(rf'^({r["_k"][1]}립?|[시군구]립)', '', n)
    return m if len(re.sub('도서관|작은', '', m)) >= 2 or '도서관' not in m else n   # '작은도서관'만 남으면 앞머리를 떼지 않음(첫 계산 뒤 고침)
IDX = C.defaultdict(list)
for r in PUB + OTH: IDX[r['_k']].append((lcore(r), r))

# ---- 공공시설개방 ----
F = rd(S + 'facility-open/latest.csv.gz')
print('전체 줄', len(F), '(meta 건수 7,390) 올린 기관', len({r['INSTT_CODE'] for r in F}))
def mins(s):
    m = re.match(r'^(\d{1,2}):(\d\d)$', s); return int(m[1]) * 60 + int(m[2]) if m else None
def span(o, c):
    """(시작, 끝) 분. 모름 None. 끝 00:00 은 24:00"""
    o, c = mins(o), mins(c)
    if o is None or c is None or (o == 0 and c == 0): return None
    return o, (1440 if c == 0 else c)
wd = lambda r: span(r['WEEKDAY_OPER_OPEN_HHMM'], r['WEEKDAY_OPER_COLSE_HHMM'])
we = lambda r: span(r['WKEND_OPER_OPEN_HHMM'], r['WKEND_OPER_CLOSE_HHMM'])
bad = [r for r in F if wd(r) and wd(r)[0] >= wd(r)[1]]; bade = [r for r in F if we(r) and we(r)[0] >= we(r)[1]]
print('평일 시작>=끝', len(bad), f'{len(bad)/len(F):.2%}', '| 주말 시작>=끝', len(bade), f'{len(bade)/len(F):.2%}',
      '| 평일 모름', sum(wd(r) is None for r in F), '| 주말 모름(둘 다 00:00·빈칸)', sum(we(r) is None for r in F))
for r in F: r['_k'] = addrkey(r)
print('인구표에 없는 시군구 줄', C.Counter(r['_k'] for r in F if r['_k'] not in SGG))
u = list({tuple(r.items()): r for r in F}.values()); print('똑같은 줄 뺌', len(F) - len(u))
g = C.OrderedDict()
for r in u: g.setdefault((r['_k'], nm(r['OPEN_LC_NM']), nm(r['OPEN_FCLTY_NM'])), []).append(r)
X = []
for v in g.values():
    if len({r['INSTT_CODE'] for r in v}) > 1:
        code = max(v, key=lambda r: r['REFERENCE_DATE'])['INSTT_CODE']; v = [r for r in v if r['INSTT_CODE'] == code]
    X += v
print('기관 코드만 다른 같은 공간 뺌', len(u) - len(X), '→', len(X))
isL = lambda r: '도서관' in r['OPEN_FCLTY_NM'] or '도서관' in r['OPEN_LC_NM']
W0 = [r for r in F if isL(r)]; W = [r for r in X if isL(r)]
def match(r):
    t = nm(r['OPEN_LC_NM']) + '|' + nm(r['OPEN_FCLTY_NM'])
    c = [(len(n), l) for n, l in IDX[r['_k']] if n and n in t]
    return max(c, key=lambda x: x[0])[1] if c else None
E, D = [], []
for r in W:
    r['_l'] = match(r)
    out = re.search('주차장|마당', r['OPEN_FCLTY_NM'])
    r['_왜'] = '주차장·마당' if out else ('' if r['_l'] else '도서관 이름 못 맞춤')
    (D if r['_왜'] else E).append(r)
print('넓은 판: 정리 전', len(W0), '정리 뒤', len(W), '| 엄격 판', len(E), '| 뺀 것', C.Counter(r['_왜'] for r in D))
def rest(r):
    t = re.split(r'[+,·/\s]+', re.sub(r'명절\s*연휴와\s*이어지는\s*토·일', '', r['RSTDE']))   # 명절에만 쉬는 토·일은 뺌(첫 계산 뒤 고침)
    sat = any(x in ('토', '토요일') or x.startswith('주말') for x in t); sun = any(x in ('일', '일요일') or x.startswith('주말') for x in t)
    return sat and sun
late = lambda r, h=18: bool(wd(r)) and wd(r)[0] < wd(r)[1] and wd(r)[1] > h * 60
late20 = lambda r: bool(wd(r)) and wd(r)[0] < wd(r)[1] and wd(r)[1] >= 1200
wkd = lambda r: bool(we(r)) and we(r)[0] < we(r)[1] and not rest(r)
free = lambda r: r['PCHRG_USE_YN'] == 'N'
small = lambda r: r['_l'] is not None and (r['_l']['LBRRY_SE'] == '작은도서관' or '작은도서관' in r['_l']['_n'])
def show(t, Y):
    n = len(Y); f = lambda p: f'{sum(map(p, Y))}({sum(map(p, Y))/n:.1%})'
    print(f'[{t}] 공간 {n} 시군구 {len({r["_k"] for r in Y})} | 18시 넘어 {f(late)} 20시 이후 {f(late20)} | 주말 {f(wkd)} | 무료 {f(free)} | 셋 다 {f(lambda r: late(r) and wkd(r) and free(r))} | 평일모름 {sum(wd(r) is None for r in Y)} 주말모름 {sum(we(r) is None for r in Y)}')
show('엄격', E); show('넓은', W); show('엄격 공공·어린이', [r for r in E if not small(r)]); show('엄격 작은', [r for r in E if small(r)])
show('엄격 2025년 이후', [r for r in E if r['REFERENCE_DATE'] >= '2025']); whole = lambda r: bool(re.search('자료실|열람실|학습실|컴퓨터실', r['OPEN_FCLTY_NM'])) or nm(r['OPEN_FCLTY_NM']).endswith('도서관')
show('엄격 중 방 하나를 가리키는 줄(관 전체·자료실·열람실 뺌)', [r for r in E if not whole(r)]); show('엄격 중 관 전체·자료실·열람실', [r for r in E if whole(r)])
print('주말 모름 중 토·일 모두 쉼으로 적힌 줄', sum(we(r) is None and rest(r) for r in E), '| 주말 시각이 있는데 토·일 모두 쉼', sum(we(r) is not None and rest(r) for r in E))
fee = lambda r: bool(re.search('[1-9]', r['RNTFEE']))
print('유료인데 요금 빈칸·0', sum(not free(r) and not fee(r) for r in E), '| 무료인데 요금 숫자', sum(free(r) and fee(r) for r in E))
def cmp(r):
    a, b = wd(r), wd(r['_l'])
    if not a or not b: return '도서관 시각 모름'
    return '끝 시각 같음' if a[1] == b[1] else ('공간이 더 늦게 끝남' if a[1] > b[1] else '공간이 더 일찍 끝남')
print('도서관 평일 끝 시각과 견줌', C.Counter(cmp(r) for r in E), '| 늦게 끝나는 공간의 차이(분)', sorted(wd(r)[1] - wd(r['_l'])[1] for r in E if cmp(r) == '공간이 더 늦게 끝남'))
O = {key(r['광역'], r['기초']): r['사용료·감면'] for r in rd(OUT + '../P023/P023_지자체별_판정.csv')}
for a in ('1', '0', None):
    Y = [r for r in E if O.get(r['_k']) == a]; print('P023 사용료·감면 조항', a, '| 지자체', sum(v == a for v in O.values()), '| 도서관 공간 올린 곳', len({r['_k'] for r in Y}), '| 공간', len(Y), '무료', sum(map(free, Y)))
print('부천 조항', O.get(('경기도', '부천시')))
show('도서관 아닌 나머지', [r for r in X if not isL(r)])
print('엄격 관 수', len({id(r['_l']) for r in E}), '종류', C.Counter(r['OPEN_FCLTY_TYPE'] for r in E).most_common(6), '쉬는날', C.Counter(r['RSTDE'] for r in E).most_common(60))
print('시군구별 엄격', C.Counter(r['_k'] for r in E).most_common(12))
# 상위 1곳씩 빼 보기
tot = C.Counter(r['_k'] for r in E)
for p, t in ((late, '18시'), (wkd, '주말'), (free, '무료')):
    v = [sum(p(r) for r in E if r['_k'] != k) / sum(r['_k'] != k for r in E) for k in tot]; print('시군구 하나씩 빼면', t, f'{min(v):.1%}~{max(v):.1%}')
# 덮는 정도
pubid = {id(r) for r in PUB}; hit = {id(r['_l']) for r in E if id(r['_l']) in pubid}
hk = C.Counter(r['_k'][0] for r in PUB if id(r) in hit); pk = C.Counter(r['_k'][0] for r in PUB)
anyk = {r['_k'] for r in X}; ek = {r['_k'] for r in E}; dos = C.Counter(k[0] for k in SGG)
rows = [['시도', '시군구수', '공간을_하나라도_올린_시군구', '도서관공간_엄격_올린_시군구', '공공도서관수_규칙D', '방을_올린_공공도서관수', '엄격공간수']]
for d in dos: rows.append([d, dos[d], sum(k[0] == d for k in anyk & set(SGG)), sum(k[0] == d for k in ek), pk[d], hk[d], sum(r['_k'][0] == d for r in E)])
rows.append(['전국'] + [sum(r[i] for r in rows[1:]) for i in range(1, 7)])
for r in rows: print(*r)
with open(OUT + 'P045_시도별_덮는정도.csv', 'w', encoding='utf-8-sig', newline='') as f: csv.writer(f).writerows(rows)
print('도서관 공간 올린 시군구의 인구', sum(SGG[k] for k in ek), '/', sum(SGG.values()))
b = [r for r in X if r['_k'] == ('경기도', '부천시') or '부천' in r['INSTT_NM']]
print('부천', len(b), '도서관', sum(map(isL, b)), C.Counter((r['OPEN_LC_NM'], r['REFERENCE_DATE'], r['CHRG_DEPT_NM']) for r in b), '공공도서관', sum(r['_k'] == ('경기도', '부천시') for r in PUB))
if '-v' in sys.argv:
    print('\n뺀 것'); [print(r['_왜'], r['_k'], r['OPEN_LC_NM'], '|', r['OPEN_FCLTY_NM']) for r in D]
    print('\n표본 30'); [print(i, r['_k'][1], r['OPEN_LC_NM'], '|', r['OPEN_FCLTY_NM'], '→', r['_왜'] or r['_l']['LBRRY_NM'] + '/' + r['_l']['LBRRY_SE']) for i, r in enumerate(random.Random(45).sample(W, 30), 1)]
    print('\n맞춘 짝(이름이 다른 것)'); [print(*x) for x in sorted({(r['_k'][1], r['OPEN_LC_NM'], r['_l']['LBRRY_NM']) for r in E if nm(r['OPEN_LC_NM']) != nm(r['_l']['LBRRY_NM'])})]
# 지자체 단위: 공간을 많이 올린 곳에 끌리는지
Q = [['시도', '시군구', '엄격공간수', '평일18시넘어', '주말', '무료']]
for k in sorted(tot):
    Y = [r for r in E if r['_k'] == k]; Q.append([*k, len(Y), sum(map(late, Y)), sum(map(wkd, Y)), sum(map(free, Y))])
with open(OUT + 'P045_시군구별_엄격판.csv', 'w', encoding='utf-8-sig', newline='') as f: csv.writer(f).writerows(Q)
for i in (3, 4, 5): print('지자체 단순평균', Q[0][i], f'{sum(q[i]/q[2] for q in Q[1:])/len(Q[1:]):.1%}', '| 전부', sum(q[i] == q[2] for q in Q[1:]), '하나도 없음', sum(q[i] == 0 for q in Q[1:]), '섞임', sum(0 < q[i] < q[2] for q in Q[1:]), '| 하나라도', sum(q[i] > 0 for q in Q[1:]))
