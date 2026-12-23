"""검증원 6 (2026-12-23 12:21): C100-03·04, C110-04, C088-28, C093-08 을 문장과 원천만 보고 다시 셈한다.
쓰는 법: python3 -I 검증_1223_1221_6.py <gov-lib-data> <작업 폴더> [--값]
작업 폴더: bs_a.csv(시군구 한 표 a55f6eb)·bs_c.csv(c2c1036)·lb_old.gz(도서관표준 9632840)·
priv/(culture-research Release from-public 묶음 셋을 푼 곳)·cf/(culture-files). 이용조건이 "확인 필요"인 값은 --값 일 때만 화면에 찍는다."""
import collections, csv, glob, gzip, io, itertools, math, os, re, sys
A = [a for a in sys.argv[1:] if a != '--값']; 값 = '--값' in sys.argv
G, S = A
csv.field_size_limit(10**9)


def 읽기(p):
    f = io.TextIOWrapper(gzip.open(p), 'utf-8-sig') if p.endswith('gz') else open(p, encoding='utf-8-sig', newline='')
    return list(csv.DictReader(f))


전체 = {'서울특별시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천', '광주광역시': '광주', '대전광역시': '대전', '울산광역시': '울산',
      '세종특별자치시': '세종', '경기도': '경기', '강원특별자치도': '강원', '강원도': '강원', '충청북도': '충북', '충청남도': '충남', '전북특별자치도': '전북',
      '전라북도': '전북', '전라남도': '전남', '경상북도': '경북', '경상남도': '경남', '제주특별자치도': '제주', '전남광주통합특별시': '통합', '전남광주': '통합'}
광주구 = {'동구', '서구', '남구', '북구', '광산구'}


def 시도(s, g):
    a = 전체.get(s)
    return ('광주' if g in 광주구 else '전남') if a == '통합' else a


def 첫(s):
    return (s.split() or [''])[0]


비공개 = S + '/priv/'
lb = 읽기(S + '/lb_old.gz')


def c100(시도이름_뺌):
    print('[ㄱ 에서도 시도 이름 자체를 뺌]' if 시도이름_뺌 else '[문장 글자 그대로]')
    꼴 = re.compile('[가-힣]+[시군구]')
    표 = set()
    for r in lb:
        g = 첫(r['SIGNGU_NM'])
        if r['LBRRY_SE'] != '공공도서관': continue
        a = 시도(r['CTPRVN_NM'], g)
        if a == '세종': 표.add(('세종', '세종시')); continue
        if 시도이름_뺌 and g in 전체: continue
        if a and 꼴.fullmatch(g) and g != '깅화군': 표.add((a, g))
    ㄱ이름 = {g for _, g in 표}
    겹 = {'중구', '동구', '서구', '남구', '북구', '강서구', '고성군'}
    for r in 읽기(S + '/bs_a.csv'):
        g, c = r['시군구'], r['시군구코드']
        if not (re.fullmatch(r'\d{5}', c) and c[-1] == '0' and 꼴.fullmatch(g)) or g in 전체: continue
        a = 시도(r['시도'], g)
        if a is None: continue
        if a == '세종': 표.add(('세종', '세종시')); continue
        if g not in ㄱ이름 or g in 겹: 표.add((a, g))

    def 묶(k):
        if k[0] == '인천' and k[1] in ('중구', '동구', '제물포구', '영종구'): return ('인천', '중동')
        if k[0] == '인천' and k[1] in ('서구', '서해구', '검단구'): return ('인천', '서')
        return k
    모두 = {묶(k) for k in 표}
    곳 = collections.defaultdict(set)
    for a, g in 표: 곳[g].add(a)
    rx = re.compile('(?<![가-힣])(?:' + '|'.join(sorted(곳, key=lambda x: (-len(x), x))) + ')')

    def 찾기(글들):
        for t in 글들:
            있 = set()
            for k, v in 전체.items():
                if k != '전남광주' and k in t: 있 |= {'광주', '전남'} if v == '통합' else {v}
            for m in rx.finditer(t):
                g = m.group(); 후 = 곳[g]
                if len(후) == 1:
                    if not 있 or 후 <= 있: return 묶((next(iter(후)), g))
                elif len(후 & 있) == 1: return 묶((next(iter(후 & 있)), g))
        return None
    가, 나 = set(), set(); 나줄 = 0
    for r in 읽기(G + '/data/g2b_culture/works.csv'):
        d = r['cntrctDate']; n = r['cnstwkNm']
        if not d or d[:10] > '2022-12-31' or not ('건립' in n or '신축' in n): continue
        기관 = ' '.join((m.split('^') + ['', '', ''])[2] for m in re.findall(r'\[([^\]]*)\]', r['dminsttList']))
        k = 찾기([기관, r['cntrctInsttNm'], n])
        if not k: continue
        가.add(k)
        x = re.sub(r'\s', '', n + '|' + 기관)
        if r['ttalCcmpltDate'][:10] > '2022-12-31' and not re.search('작은도서관|학교|대학', x): 나.add(k); 나줄 += 1
    답 = set()
    for r in 읽기(비공개 + 'data_library_facility/data/library_facility/facilities.csv'):
        if r['실적연도'] == '2025' and r['개관년도'].strip()[:4] in ('2023', '2024', '2025') and r['설립주체'].strip() != '사립':
            g = 첫(r['시군구']); a = 시도(r['시도'], g)
            답.add(('세종', '세종시') if a == '세종' else 묶((a, g)))
    print('C100-04 이름표', len(모두), '| C100-03 가', len(가), '나', len(나), '나 줄', 나줄, '| 정답이 모두 이름표 안', 답 <= 모두)
    P = {n: (len(s & 답) / len(s), len(s & 답) / len(답), len(s & 답)) for n, s in (('가', 가), ('나', 나), ('모두', 모두))}
    print('  맞게 짚음 나>가>모두', P['나'][0] > P['가'][0] > P['모두'][0], '| 찾음 모두>가>나', P['모두'][1] > P['가'][1] > P['나'][1])
    if 값: print('  [가림]', len(답), P)


def c110():
    칸 = {('libsta', '공공도서관 수(국가도서관통계)', '2025년 실적'): '가', ('facility_space', '공공도서관(총람) 수', '2023년'): '나', ('library_facility', '공공도서관 수', '2025년 실적'): '다'}
    v = collections.defaultdict(lambda: collections.defaultdict(list)); 이름 = {}
    for r in 읽기(S + '/bs_c.csv'):
        k = 칸.get((r['자료id'], r['항목'], r['기준일']))
        if k and r['시군구코드']:
            v[r['시군구코드']][k].append(float(r['값'])); 이름.setdefault(r['시군구코드'], set()).add((r['시도'], r['시군구']))
    셋 = {c: x for c, x in v.items() if len(x) == 3 and all(len(y) == 1 for y in x.values())}
    갈 = [c for c, x in 셋.items() if len({y[0] for y in x.values()}) > 1]
    print('C110-01 되짚기', len(셋), len(갈))
    ref = {}
    for y in ('2023', '2025'):
        d = collections.defaultdict(dict)
        for r in 읽기(비공개 + f'data_libsta_ref/data/libsta_ref/tables/{y}_원자료_분석용.csv.gz'):
            c = (r['도서관코드'] or '').strip()
            if c: d[((r['지역'] or '')[:2], 첫(r['시군구'] or ''))][c] = r['구분']
        ref[y] = d
    for 이음 in (True, False):
        셈 = collections.Counter(); 걸 = {}
        for c in 갈:
            s, g = sorted(이름[c])[0]; g1 = 첫(g); a = 시도(s, g1)
            키 = (a, g1); f = f'{a}-{g1}.csv'; rk = 키
            if 이음 and a == '세종':
                f = '세종-.csv'
                r3, r5 = ({k: v for q, w in ref[y].items() if q[0] == '세종' for k, v in w.items()} for y in ('2023', '2025'))
            else:
                if 이음 and 키 == ('인천', '서해구'): rk = ('인천', '서구')
                r3, r5 = ref['2023'].get(rk, {}), ref['2025'].get(rk, {})
            p = 비공개 + 'data_libsta/data/libsta/2025/' + f
            L = {r['libCode'].strip() for r in 읽기(p)} if os.path.exists(p) else set()
            if not L: 셈['파일없음'] += 1
            if not r5: 셈['결과표없음'] += 1
            빠 = set(r5) - L
            t = ''.join(n for n, q in (('1', len(r3) != len(r5)), ('2', any('어린이' in r5[x] for x in 빠)), ('3', any('어린이' not in r5[x] for x in 빠)), ('4', bool(L - set(r5)))) if q)
            걸[c] = t
        n1 = sum('1' in t for t in 걸.values()); n2 = sum('2' in t for t in 걸.values()); only = sum(t == '1' for t in 걸.values())
        print('C110-04', '이음' if 이음 else '그대로', '| ①만 < 80%', only / len(갈) < .8, '| ②>①>①만', n2 > n1 > only)
        if 값: print('  [가림] ①②③④', n1, n2, *(sum(q in t for t in 걸.values()) for q in '34'), '①만', only, dict(셈))


def 거리(a, b):
    p, q, r, s = map(math.radians, (*a, *b))
    h = math.sin((r - p) / 2) ** 2 + math.cos(p) * math.cos(r) * math.sin((s - q) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def 요일(t):
    """매주 쉬는 요일 모음. 일부 주만·무휴·빈칸·요일 없음이면 None"""
    t = t.replace(' ', '')
    if not t or '무휴' in t and '열람실은연중무휴' not in t: return None
    앞 = re.split('국가지정공휴일|법정공휴일', t)[0]
    앞 = re.sub(r'제외|\d+월\d*일?|공휴일|휴일|매월', lambda m: '매월' if m.group() == '매월' else '', 앞)
    if re.search('매월|첫|둘|셋|넷|다섯|째|격주|[1-5],[1-5]|번', 앞): return None
    앞 = 앞.replace('매주', '')
    d = set()
    for x in re.split(r'[+,·/및()\s]', 앞):
        m = re.fullmatch('([월화수목금토일]+)(요일)?', x)
        if m: d |= set(m.group(1))
        elif x == '주말': d |= {'토', '일'}
        else:
            m = re.match('([월화수목금토일])요일', x)
            if m: d.add(m.group(1))
    return d or None


def c088():
    관 = collections.defaultdict(dict); 줄 = collections.Counter()
    for r in lb:
        w = r['RDNMADR'].split()
        if r['LBRRY_SE'] == '공공도서관' and len(w) > 1:
            줄[w[0], w[1]] += 1; 관[w[0], w[1]].setdefault((r['LBRRY_NM'], r['RDNMADR']), r)
    인구 = {(r['시도'], r['시군구']): int(r['총인구']) for r in 읽기(G + '/data/population/by_sigungu.csv')}
    뽑 = []
    for k, d in sorted(관.items()):
        if len(d) < 5: continue
        if not (k[1].endswith('군') or k[1].endswith('시') and 인구.get(k, 10**9) < 300000): continue
        ds = [요일(r['CLOSE_DAY']) for r in d.values()]
        평 = [frozenset(x & set('월화수목금')) if x else None for x in ds]
        같 = None not in 평 and len(set(평)) == 1 and len(평[0]) == 1
        조 = [f for f in glob.glob(G + f'/data/ordinance/text/{k[0]}/{k[1]}/조례/*') if '도서관' in os.path.basename(f)]
        if 같 and 조: 뽑.append((k, len(d), 줄[k]))
        elif 조 and None in 평 and len({x for x in 평 if x}) <= 1: print('   모름이 낀 곳(뺌):', k, len(d), [r['CLOSE_DAY'][:30] for r, x in zip(d.values(), 평) if x is None][:3])
        elif 같: print('   조례 없음(뺌):', k, len(d))
    print('C088-28 뽑힌 곳', len(뽑), sorted(뽑, key=lambda x: -x[1]))
    R = {r['LBRRY_NM']: (float(r['LATITUDE']), float(r['LONGITUDE'])) for r in 관['경상북도', '경주시'].values()}
    N = sorted(R); 외 = next(n for n in N if '외동' in n)
    D = {(a, b): 거리(R[a], R[b]) for a in N for b in N if a != b}
    쌍 = {tuple(sorted((a, min((b for b in N if b != a), key=lambda b: D[a, b])))) for a in N}

    def 잼(옮):
        z = [min((D[a, b] for b in N if (b in 옮) != (a in 옮)), default=math.inf) for a in N]
        return max(z), sum(z) / len(z), sum((a in 옮) == (b in 옮) for a, b in 쌍)
    print('  관', len(N), '쌍', len(쌍), '지금', 잼(set()))
    시 = [n for n in N if n != 외]
    for i in (1, 2, 3, 4, 5, 6):
        x = min(itertools.combinations(시, i), key=lambda c: (round(잼(set(c))[0], 9), 잼(set(c))[1])); print('  짝', i, x, '%.2f %.2f %d' % 잼(set(x)))
    옮 = set()
    while len(옮) < 4:
        n = min((x for x in 시 if x not in 옮), key=lambda x: (잼(옮 | {x})[2], x)); 옮.add(n); print('  차례 +', n, '%.2f %.2f %d' % 잼(옮))
    print('  감포-외동', [round(D[k], 2) for k in D if '감포' in k[0] and k[1] == 외], '감포 가장 가까운', round(min(v for k, v in D.items() if '감포' in k[0]), 2))


def c093():
    F = 읽기(S + '/cf/data/15072352/latest.csv.gz'); K = []; 봄 = set(); 책 = {}
    공 = lambda s: re.sub(r'\s', '', s)
    for l in ('초등', '중학교', '고등학교'):
        for r in 읽기(G + f'/data/schoollib/2025/{l}_자료보유.csv'): 책.setdefault(r['SCHUL_CODE'], r['SUMCNT'])
        for r in 읽기(G + f'/data/schoollib/2025/{l}_운영현황.csv'):
            if r['SCHUL_CODE'] not in 봄: 봄.add(r['SCHUL_CODE']); r['급'] = l[0]; K.append(r)

    def 교육(r):
        o = r['ATPT_OFCDC_ORG_NM']; g = (r['ADRCD_NM'].split() + ['', ''])[1]
        for k, v in 전체.items():
            if o.startswith(k): return 시도(k, g)
        return o[:2]
    for r in K: r['도'] = 교육(r)
    for r in F:
        r['도'] = 전체.get(r['행정구역'], r['행정구역'])
        if r['도'] == '통합' : r['도'] = 시도('전남광주통합특별시', 첫(r['시군구']))
    print('C093-08 줄', len(F), len(K), {r['도'] for r in F} ^ {r['도'] for r in K})
    짝 = []; Fl, Kl = F, K
    for fk, kk in ((lambda r: (r['도'], 첫(r['시군구']), 공(r['도서관명'])), lambda r: (r['도'], (r['ADRCD_NM'].split() + ['', ''])[1], 공(r['SCHUL_NM']))),
                   (lambda r: (r['도'], 공(r['도서관명'])), lambda r: (r['도'], 공(r['SCHUL_NM'])))):
        f, k = collections.defaultdict(list), collections.defaultdict(list)
        for r in Fl: f[fk(r)].append(r)
        for r in Kl: k[kk(r)].append(r)
        새 = [(f[x][0], k[x][0]) for x in f if len(f[x]) == 1 and len(k.get(x, [])) == 1]
        짝 += 새; a = {id(p) for p, _ in 새}; b = {id(q) for _, q in 새}
        Fl = [r for r in Fl if id(r) not in a]; Kl = [r for r in Kl if id(r) not in b]
    수 = lambda s: float((s or '0').replace(',', '') or 0)
    사 = lambda p: 수(p[0]['사서수']) >= 1
    자 = lambda p: 수(p[1]['LBRRY_CRQFC_RET_STAFF_FGR']) >= 1
    print('  이음', len(짝), '사서수', sum(map(사, 짝)), '자격', sum(map(자, 짝)), '둘 다', sum(사(p) and 자(p) for p in 짝), '| 이음과 상관없이', sum(수(r['사서수']) >= 1 for r in F), sum(수(r['LBRRY_CRQFC_RET_STAFF_FGR']) >= 1 for r in K))
    ok = 0
    for f, k in 짝:
        a, b = f['장서수'].strip(), (책.get(k['SCHUL_CODE']) or '').strip()
        if a and b: ok += abs(수(b) - 수(a)) <= .1 * 수(b)
    print('  장서 10% 안', ok, round(100 * ok / len(짝), 2))
    T = collections.defaultdict(lambda: [0, 0])
    서 = collections.Counter()
    for f, k in 짝:
        if k['FOND_SC_CODE'] == '공립':
            T[k['도']][0] += 수(f['사서수']); T[k['도']][1] += 1
            if k['도'] == '서울': 서[k['급'], '사서수'] += 수(f['사서수']); 서[k['급'], '자격'] += 수(k['LBRRY_CRQFC_RET_STAFF_FGR'])
    print('  서울', dict(서)); print('  공립 비율', len(T), {k: round(100 * a / b, 1) for k, (a, b) in sorted(T.items())})


c100(False); c100(True)
for f in (c110, c088, c093): f()
