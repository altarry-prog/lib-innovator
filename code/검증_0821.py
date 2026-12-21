#!/usr/bin/env python3
"""검증원 0821 독립 재계산: C023-22·23·24, C035-12, C054-04.
주장 문장과 원천만 보고 새로 씀(연구원 스크립트를 가져오지 않음).
쓰는 법: python3 code/검증_0821.py [자료 저장소들이 있는 폴더=이 저장소의 윗폴더] [행정동 경계 geojson(없으면 C054-04 건너뜀)]
"""
import collections, csv, gzip, itertools, json, os, re, statistics, sys

BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
GEO = sys.argv[2] if len(sys.argv) > 2 else None
GLD = os.path.join(BASE, 'gov-lib-data')


def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))


# ---------- C023 ----------
def c023():
    root = os.path.join(GLD, 'data/ordinance')
    idx = rd(os.path.join(root, 'index.csv'))
    no = '작은 장난감 사립 기증 위탁 이동 학교 점자 장애 사용료 수수료 대출 명예 재활용 사람책 일부개정조례'.split()
    ok = '명칭 위치 휴관 개관 대출 이용 열람 기능 업무 설치 직무 사무 관장'.split()

    def arts(r, head):
        t = open(os.path.join(root, 'text', r['경로'] + '.md'), encoding='utf-8').read()
        t = re.sub(r'\A\ufeff?---\n.*?\n---\n', '', t, flags=re.S)
        out, cur = [], None
        for ln in t.split('\n'):
            if ln.startswith('## 부칙'):
                break
            m = re.match(head, ln)
            if m:
                cur = [m.group(1) or '', ln[m.end():]]
                out.append(cur)
            elif cur:
                cur[1] += '\n' + ln
        return out

    heads = {'#있든 없든': r'#*\s*제\s*\d+\s*조(?:의\s*\d+)?\s*(?:\(([^)]*)\))?',
             '#제목줄만': r'#+\s*제\s*\d+\s*조(?:의\s*\d+)?\s*(?:\(([^)]*)\))?',
             '제목 있는 조만': r'#*\s*제\d+조(?:의\d+)?\s*\(([^)]*)\)'}
    for hn, h in heads.items():
        g = collections.defaultdict(list)
        ncand = 0
        for r in idx:
            n = re.sub(r'\s', '', r['자치법규명'])
            if r['종류'] != '조례' or r['기초'].startswith('_') or '도서관' not in n or any(w in n for w in no):
                continue
            ncand += 1
            a = arts(r, h)
            if any(w in t for t, _ in a for w in ok):
                g[(r['광역'], r['기초'])].append((r['자치법규명'], a))
        old = {('인천광역시', '중구'), ('인천광역시', '동구')}
        now = {k: v for k, v in g.items() if k not in old}
        print(f'C023 [{hn}] 후보 조례 {ncand}, 그대로 {len(g)}, 옛 두 구 들어 있나 {old <= set(g)}, 지금 {len(now)}, '
              f'경기 {sum(k[0] == "경기도" for k in now)}, 시 {sum(k[1].endswith("시") for k in now)}, 부천 {("경기도", "부천시") in now}, '
              f'제물포·영종 {[("인천광역시", x) in now for x in ("제물포구", "영종구")]}')

        def full(v):
            return '\n'.join(t + ' ' + b for _, a in v for t, b in a)
        sq = lambda s: re.sub(r'\s', '', s)
        three = ('상호대차', '책이음', '책바다')
        tests = {'상호대차(공백 지움)': lambda v: '상호대차' in sq(full(v)),
                 '상호대차(원문)': lambda v: '상호대차' in full(v),
                 '셋 중 하나(공백 지움)': lambda v: any(w in sq(full(v)) for w in three),
                 '조 제목 봉사': lambda v: any('봉사' in t for _, a in v for t, _ in a),
                 '조 제목 기증·기부': lambda v: any('기증' in t or '기부' in t for _, a in v for t, _ in a)}
        for tn, f in tests.items():
            A = {k for k, v in g.items() if f(v)}
            B = A - old
            print(f'   {tn}: 전 {len(A)} → {len(B)} ({100 * len(B) / len(now):.1f}%), 경기 {sum(k[0] == "경기도" for k in B)}, '
                  f'부천 {("경기도", "부천시") in B}, 빠진 곳 {sorted(k[1] for k in A - B)}')
        print('   부천 조 제목(봉사·기증·기부):', [(n, t) for n, a in now[('경기도', '부천시')] for t, _ in a if re.search('봉사|기증|기부', t)])
    # 시군구 목록과 견줌
    j = json.load(open(os.path.join(GLD, 'catalog/schoolinfo_sgg.json'), encoding='utf-8'))
    print('  schoolinfo 키:', list(j), '시도코드', list(j['시도']))
    names = collections.defaultdict(set)
    for sd, m in j['시도'].items():
        for c, n in m.items():
            names[sd].add(n.split()[0])
    CODE = {'서울특별시': '11', '부산광역시': '26', '대구광역시': '27', '인천광역시': '28', '대전광역시': '30', '울산광역시': '31',
            '세종특별자치시': '36', '경기도': '41', '충청북도': '43', '충청남도': '44', '경상북도': '47', '경상남도': '48',
            '제주특별자치도': '50', '강원특별자치도': '51', '전북특별자치도': '52'}
    jn = [c for c in j['시도'] if c not in CODE.values()]
    for o in ('전라남도', '광주광역시', '전남광주통합특별시'):
        CODE[o] = jn[0] if len(jn) == 1 else '?'
    print('  남은 시도 코드(전남광주):', jn)
    miss = lambda ks: sorted({k for k in ks if k[1] not in names.get(CODE.get(k[0], '?'), ())})
    print('  204 가운데 목록에 없는 곳:', miss(now))
    print('  index 전체(기초 _ 아님)에서 목록에 없는 곳:', miss({(r['광역'], r['기초']) for r in idx if not r['기초'].startswith('_')}))
    print('  기초 "_" 값:', collections.Counter(r['기초'] for r in idx if r['기초'].startswith('_')))
    print('  옛 이름·새 이름 겹침:', [x for x, n in collections.Counter((CODE[k[0]], k[1]) for k in now).items() if n > 1])


# ---------- C035-12 ----------
def c035():
    use = ('cnstwkNm', 'cntrctCnclsDate', 'cntrctDtlInfoUrl', 'cntrctInsttNm', 'dminsttList', 'lngtrmCtnuDivNm', 'totCntrctAmt', 'thtmCntrctAmt')
    by = collections.defaultdict(dict)
    n = 0
    with open(os.path.join(GLD, 'data/g2b_culture/works.csv'), encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            n += 1
            r = {k: r[k] or '' for k in use}
            u = r['cntrctDtlInfoUrl']
            no, od = re.search(r'ctrtNo=([^&]*)', u).group(1), int(re.search(r'ctrtChgOrd=(\d+)', u).group(1))
            by[no].setdefault(od, []).append(r)
    print('C035 줄', n, '계약', len(by), '쌍', sum(map(len, by.values())))
    ST = re.compile('리모델링|증축|대수선|개보수|개축|재건축|리뉴얼|환경개선')
    AB = re.compile(r'[가-힣](초|중|고|여중|여고)\s*(도서관|체육관|급식|및|,| )')
    AB2 = re.compile(r'[가-힣](초|중|고|여중|여고)\s*(도서관|체육관|급식|및|,|\s)')
    num = lambda s: float(s) if s.strip() else 0.0

    def run(loose, pick, ab=AB):
        """pick: 겹친 쌍에서 남길 줄(0 처음, -1 마지막)"""
        P = collections.defaultdict(list)
        nc = amt = 0
        for no, o in by.items():
            last, first = o[max(o)][pick], o[min(o)][pick]
            y = int(first['cntrctCnclsDate'][:4] or 0)
            if not 2016 <= y <= 2026:
                continue
            dm = last['dminsttList'].split('^')
            dm = dm[2] if len(dm) > 2 else ''
            nm, ci = last['cnstwkNm'], last['cntrctInsttNm']
            if any(re.search('학교|대학|교대|캠퍼스|유치원|교육대', x) for x in (nm, ci, dm)) or ab.search(nm) or '작은도서관' in nm:
                continue
            edu = '교육지원청' in ci and '도서관' not in dm
            if (edu and not loose) or not ST.search(nm):
                continue
            nc += 1
            amt += num(last['thtmCntrctAmt'])
            key = (ci, nm) if re.search('장기|계속비', last['lngtrmCtnuDivNm']) else no
            P[key].append((num(last['totCntrctAmt']), nm, no, edu, y))
        return nc, amt, {k: (max(x[0] for x in v), v) for k, v in P.items()}

    for pick in (0, -1):
        for ab in (AB, AB2):
            r = {}
            for loose in (0, 1):
                nc, amt, P = run(loose, pick, ab)
                r[loose] = P
                print(f'  겹침줄{pick} 푼판{loose}: 계약 {nc} 사업 {len(P)} 5억+ {sum(v[0] >= 5e8 for v in P.values())} 10억+ {sum(v[0] >= 1e9 for v in P.values())} 합 {amt:.0f}')
            a, b = ({k for k, v in r[i].items() if v[0] >= 5e8} for i in (0, 1))
            print('   늘어난 사업', len(b - a), '없어진', len(a - b), '규모 합', int(sum(r[1][k][0] for k in b - a)))
    for k in sorted(b - a, key=str):
        v = r[1][k]
        print('    ', int(v[0]), v[1][0][1], [x[2] for x in v[1]], sorted({x[4] for x in v[1]}))
    return b - a


# ---------- C054-04 ----------
def c054():
    import pyproj
    from shapely.geometry import Point, shape
    from shapely.ops import transform
    T = pyproj.Transformer.from_crs(4326, 5179, always_xy=True).transform
    L = [r for r in csv.DictReader(gzip.open(os.path.join(BASE, 'culture-standard/data/lbrry/latest.csv.gz'), 'rt', encoding='utf-8-sig', newline=''))
         if r['LBRRY_SE'] == '공공도서관' and r['RDNMADR'].startswith('경기도 부천시')]
    pop = {r['행정구역명']: int(r['인구']) for r in rd(os.path.join(GLD, 'data/sgis/emd_2025.csv')) if '부천시' in r['시군구']}
    D = {}
    for f in json.load(open(GEO, encoding='utf-8'))['features']:
        nm = f['properties'].get('adm_nm', '')
        if '부천시' in nm:
            D[nm.split()[-1]] = transform(T, shape(f['geometry']))
    norm = lambda s: re.sub(r'[·ㆍ.,\s]', '', s)
    pop = {norm(k): v for k, v in pop.items()}
    D = {norm(k): v for k, v in D.items()}
    print('C054 관', len(L), '동', len(D), '인구표 동', len(pop), '안 맞는 동', set(D) ^ set(pop), '인구', sum(pop.values()))
    lab = []
    for r in L:
        h = r['CLOSE_DAY'].split('국가지정공휴일')[0]
        lab.append(''.join(d for d in '월화수목금토일' if d in h))
    print('  이름표', collections.Counter(lab), [(r['LBRRY_NM'], l) for r, l in zip(L, lab) if l not in '월금'])
    n = len(L)
    wk = [''.join(d for d in x if d in '월화수목금') for x in lab]
    near = []
    for k, g in D.items():
        m = 0
        for i, r in enumerate(L):
            if g.distance(Point(*T(float(r['LONGITUDE']), float(r['LATITUDE'])))) <= 1500:
                m |= 1 << i
        near.append((m, pop[k]))
    A = sum(1 << i for i, r in enumerate(L) if r['WEEKDAY_OPER_OPEN_HHMM'] <= '20:00' < r['WEEKDAY_OPER_COLSE_HHMM'])
    names8 = '상동 원미 한울빛 송내 오정 별빛마루 수주 꿈여울'.split()
    hit = {x: [i for i, r in enumerate(L) if x in r['LBRRY_NM']] for x in names8}
    print('  8관 이름 맞음', {k: len(v) for k, v in hit.items()})
    B = sum(1 << v[0] for v in hit.values())
    idx = [i for i in range(n) if wk[i]]
    free = [i for i in range(n) if not wk[i]]

    def dayout(openm):
        return sum(p for m, p in near if not m & openm)
    for tag, O in (('① 표준데이터', A), ('② 종합자료실', B)):
        memo = {}

        def W(mon, fri):
            k = (mon & O, fri & O)
            if k not in memo:
                memo[k] = max(dayout(O), dayout(O & ~mon), dayout(O & ~fri))
            return memo[k]

        def ev(cs, nowf):
            now = W(sum(1 << i for i in range(n) if wk[i] == '월'), sum(1 << i for i in nowf))
            v = [(W(m, f), c) for m, f, c in cs]
            w = [x[0] for x in v]
            lo = min(w)
            nl, ne = sum(x < now for x in w), sum(x == now for x in w)
            print(f'  {tag} (20시 {bin(O).count("1")}관) 가짓수 {len(w)} 지금 {now} 작은 {nl} ({100 * nl / len(w):.2f}%) 같은 {ne} ({100 * ne / len(w):.2f}%) '
                  f'중앙 {statistics.median(w)} 최소 {lo} ({w.count(lo)}가지) 가장 적게 바뀐 관 {min(c for x, c in v if x == lo)}')
        nowf = {i for i in range(n) if wk[i] == '금'}
        cur = {i: wk[i] for i in range(n)}

        def cases(fixfree):
            for fr in ([free[0]] if fixfree else range(n)):
                rest = [i for i in range(n) if i != fr]
                for fs in itertools.combinations(rest, len(nowf)):
                    s = set(fs)
                    ch = sum(cur[i] != ('' if i == fr else '금' if i in s else '월') for i in range(n))
                    fm = sum(1 << i for i in fs)
                    yield sum(1 << i for i in rest) & ~fm, fm, ch
        print('  [C054-04]', end='')
        ev(list(cases(True)), nowf)
        print('  [맞춰 보기: 48,048가지]', end='')
        ev(list(cases(False)), nowf)


if __name__ == '__main__':
    c023()
    c035()
    if GEO:
        c054()
