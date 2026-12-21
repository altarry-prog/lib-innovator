"""검증원(2026-12-22 05:21) 독립 재계산: C035-09, C033-10, P044 반론(C044-05), C050-02 부천.
주장 문장과 원천만 보고 씀. 실행: python3 code/검증_0521_1222.py [1|2|3|4 ...]"""
import csv, gzip, re, sys, collections as C
csv.field_size_limit(10**9)
G = '/home/claude/gov-lib-data/data/'
S = '/home/claude/culture-standard/data/'
L = '/home/claude/lib-innovator/lab/board/'

def rows(p):
    op = gzip.open if p.endswith('.gz') else open
    with op(p, 'rt', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

# ---------- 1. C035-09 ----------
def works():
    R = rows(G + 'g2b_culture/works.csv')
    print('줄', len(R))
    by = C.defaultdict(dict); dup = 0; diff = 0; nourl = 0; dupkeys = []
    for r in R:
        u = r['cntrctDtlInfoUrl']
        m, n = re.search(r'ctrtNo=([^&]*)', u), re.search(r'ctrtChgOrd=([^&]*)', u)
        if not m or not m[1]: nourl += 1; continue
        k, o = m[1], int(n[1] or 0) if n else 0
        if o in by[k]:
            dup += 1
            if by[k][o]['thtmCntrctAmt'] != r['thtmCntrctAmt']: diff += 1; dupkeys.append(k)
            by[k][o + 0].setdefault('_dup', []).append(r)
            continue
        by[k][o] = r
    print('계약', len(by), '겹친 쌍 줄', dup, '그중 이번계약액 다름', diff, 'URL 번호 없음', nourl)
    E = '리모델링|증축|대수선|개보수|개축|재건축|리뉴얼|환경개선'
    W = E + '|보수|개선|교체|정비|새단장|공간조성|확장|방수|도장'
    amt = lambda s: int(float(s)) if s.strip() else 0
    def run(pat, sp, pick='first'):
        ks = []; tot = 0; biz = C.defaultdict(int); blank = 0; yrs = C.Counter()
        for k, d in by.items():
            r = d[max(d)]
            if pick == 'last' and '_dup' in r: r = r['_dup'][-1]
            nm, inst = r['cnstwkNm'], r['cntrctInsttNm']
            p = r['dminsttList'].strip('[]').split('^'); dm = p[2] if len(p) > 2 else ''
            if re.search('학교|대학|교대|캠퍼스|유치원|교육대', nm + '\n' + inst + '\n' + dm): continue
            if re.search(r'[가-힣](초|중|고|여중|여고)' + sp, nm): continue
            if '교육지원청' in inst and '도서관' not in dm: continue
            if '작은도서관' in nm: continue
            if not re.search(pat, nm): continue
            if re.search('건립|신축', nm) and not re.search(E, nm): continue
            ks.append(k); a = r['thtmCntrctAmt']
            blank += not a.strip(); tot += amt(a); yrs[d[min(d)]['cntrctCnclsDate'][:4]] += 1
            b = (inst, nm) if re.search('장기|계속', r['lngtrmCtnuDivNm']) else k
            biz[b] = max(biz[b], amt(r['totCntrctAmt']))
        v = list(biz.values())
        return dict(계약=len(ks), 사업=len(v), 억5=sum(x >= 5e8 for x in v), 억10=sum(x >= 1e9 for x in v),
                    합=tot, 억=round(tot / 1e8, 1), 빈금액=blank), ks, yrs
    for lab, sp in [('빈칸=\\s', r'\s*(도서관|체육관|급식|및|,|\s)'), ("빈칸=' ' 한 칸 필요 없음(끝 포함)", r'\s*(도서관|체육관|급식|및|,|\s|$)')]:
        for nme, p in [('엄격', E), ('넓은', W)]:
            for pick in ('first', 'last'):
                print(lab, nme, pick, run(p, sp, pick)[0])
    # 바깥 값이 다를 때 짚어 볼 갈림: 최종 줄 대신 모든 변경 줄을 더하면 / 총액이면
    for nme, p in [('엄격', E), ('넓은', W)]:
        d, ks, y = run(p, r'\s*(도서관|체육관|급식|및|,|\s)')
        dd = [k for k in ks if '_dup' in by[k][max(by[k])]]
        print(nme, '계약 연도', sorted(y.items()))
        print(nme, '변경 줄 모두 더함', sum(amt(r['thtmCntrctAmt']) for k in ks for r in by[k].values()),
              '총계약액', sum(amt(by[k][max(by[k])]['totCntrctAmt']) for k in ks),
              '최종 줄이 겹친 계약', len(dd), '그중 금액 다름', sum(k in dupkeys for k in dd))

# ---------- 시군구 이름 ----------
POP = [r for r in rows(G + 'population/by_sigungu_202512.csv')]
def popmap():
    P = {}
    for r in POP: P[(r['시도'], r['시군구'])] = int(r['총인구'])
    return P

# ---------- 2. C033-10 ----------
def museum(ICN=False):
    R = [r for r in rows(G + 'localdata-museums_and_art_galleries/list.csv') if r['SALS_STTS_NM'] == '영업/정상']
    six = lambda r: r['OPN_ATMY_GRP_CD'].startswith('6')
    print('영업', len(R), '코드6', sum(map(six, R)), '그밖', sum(not six(r) for r in R))
    P = popmap(); cities = {(a, b.split()[0]) for a, b in P if b}
    SD = {'강원도': '강원특별자치도', '전라북도': '전북특별자치도', '제주도': '제주특별자치도', '세종시': '세종특별자치시'}
    G1 = C.defaultdict(list); bad = []
    for r in R:
        a = (r['ROAD_NM_ADDR'].strip() or r['LOTNO_ADDR'].strip()); r['_a'] = a
        t = a.split(); sd = SD.get(t[0], t[0]) if t else ''
        if sd == '전남광주통합특별시': sd = '광주광역시' if t[1] in GJ else '전라남도'   # 주장 문장에 없는 옮김
        if ICN and sd == '인천광역시': t[1] = {'서해구': '서구', '검단구': '서구', '제물포구': '중구+동구', '영종구': '중구+동구', '중구': '중구+동구', '동구': '중구+동구'}.get(t[1], t[1])
        if ICN and t[1:2] == ['중구+동구']: G1[(sd, t[1])].append(r); continue
        if sd == '세종특별자치시': key = (sd, '세종시')
        elif len(t) > 1 and (sd, t[1]) in cities: key = (sd, t[1])
        else: bad.append(' '.join(t[:2])); continue
        G1[key].append(r)
    ga = {k for k, v in G1.items() if len({six(r) for r in v}) == 2}
    gb = {}; ng = extra = 0
    for k, v in G1.items():
        g = C.defaultdict(list)
        for r in v: g[(r['BPLC_NM'].strip(), r['_a'])].append(r)
        m = [x for x in g.values() if len({six(r) for r in x}) == 2]
        if m: gb[k] = len(m); ng += len(m); extra += sum(len(x) - 1 for x in m)
    print('단위', len(G1), '못 붙음', len(bad), C.Counter(bad))
    kg = lambda s: sum(k[0] == '경기도' for k in s)
    print('가', len(ga), '경기', kg(ga), '| 나', len(gb), '경기', kg(gb), '묶음', ng, '여분', extra)
    b = G1[('경기도', '부천시')]
    print('부천', len(b), sum(map(six, b)), gb.get(('경기도', '부천시')))
    c = rows(L + 'P033/P033_함께등록_시군구.csv')
    A = {(r['시도'], r['시군구']) for r in c if r['기준가'] == '1'}; B = {(r['시도'], r['시군구']) for r in c if r['기준나'] == '1'}
    print('명단 차집합 가', ga - A, A - ga, '나', set(gb) - B, B - set(gb))
    for r in c:
        k = (r['시도'], r['시군구']); v = G1[k]
        mine = (sum(map(six, v)), sum(not six(x) for x in v), gb.get(k, 0))
        if mine != (int(r['코드6_줄']), int(r['그밖_줄']), int(r['같은이름주소_두코드_묶음'])): print('줄 수 다름', k, mine, r)
    # 주소 빈칸까지 지우면
    loose = 0
    for k, v in G1.items():
        g = C.defaultdict(set)
        for r in v: g[(re.sub(r'\s', '', r['BPLC_NM']), re.sub(r'\s', '', r['_a']))].add(six(r))
        loose += any(len(x) == 2 for x in g.values())
    print('참고: 이름·주소 안 빈칸까지 지우면 나 =', loose)

# ---------- 3. C044-05 ----------
D = '월화수목금토일'
ORDS = [(r'첫|1째|1번째', {1}), (r'둘째|두\s*번', {2}), (r'셋째|세째|세\s*번', {3}), (r'넷째|네\s*번', {4}), (r'다섯', {5}), (r'마지막', {4, 5}), (r'격주', {1, 2, 3, 4, 5})]
OPEN_ROOM = True   # '(자료실 …)' 처럼 괄호 안이 자료실로 시작해도 풀기(주장의 '자료실 괄호만 풀기'를 넓게 읽음)
def parse(s):
    """(매주 쉬는 요일 집합, {요일: 쉬는 주 집합}) 또는 None(모름)"""
    if re.search(r'임시\s*휴관\s*\(|휴관중|운영중단|공사에', s): return None
    s = re.sub(r'(^|\s)\d\)', r'\1+', s)
    if '제외)' in s and '넷째 월요일 제외' in s: return set(), {'월': {1, 3, 5}}
    s = re.sub(r'(자료실|공부방)\(([^()]*(\([^()]*\))?[^()]*)\)', r'\2', s)
    if OPEN_ROOM: s = re.sub(r'\((자료실[^()]*)\)', r'+\1', s)
    s = re.sub(r'([월화수목금토일])(요일)?\(([^()]*(?:주|주째))\)', r'\3 \1', s)
    for _ in range(3): s = re.sub(r'\([^()]*\)', '', s)
    s = re.sub('「[^」]*」', '', s)
    s = re.sub(r'명절\s*연휴와\s*이어지는\s*토·일|공휴일과\s*겹치는\s*일요일|일요일(은|을|과)?\s*제외(한|하고)?|일\s*제외한?', '', s)
    s = re.sub(r'\d+월\s*\d+일', '', s).replace('주말', '토+일')
    wk, pt, carry = set(), C.defaultdict(set), set()
    for seg in re.split(r'[+,、/]|및|과(?=\s)', s):
        o = set()
        for p, w in ORDS:
            if re.search(p, seg): o |= w
        for x in re.findall(r'(\d)(?=[·,\d]*\s*주)', seg): o.add(int(x))
        ds = set(re.findall(r'([월화수목금토일])요일', seg)) | set(re.findall(r'(?:(?<=^)|(?<=[\s·주째번]))([월화수목금토일])(?=$|[\s·(])', seg))
        if not ds:
            carry |= o; continue
        o |= carry; carry = set()
        for d in ds:
            if o: pt[d] |= o
            else: wk.add(d)
    return wk, {d: w for d, w in pt.items() if d not in wk}

GJ = {'동구', '서구', '남구', '북구', '광산구'}
def sgg(r):
    a, b = r['CTPRVN_NM'].strip(), re.sub(r'\s+', ' ', r['SIGNGU_NM'].replace('\u3000', ' ')).strip()
    b = re.sub('^서울특별시 ', '', b)
    if a == '전남광주통합특별시': a = '광주광역시' if b in GJ else '전라남도'
    if a == '인천광역시':
        b = {'서해구': '서구', '검단구': '서구', '깅화군': '강화군'}.get(b, b)
        if b in ('제물포구', '영종구', '중구', '동구'): b = '중구+동구'
    if b == '하양읍': b = '경산시'
    if a.startswith('세종'): b = '세종시'
    if re.match(r'\S+시 \S+구$', b): b = b.split()[0]
    return a, b
def pop(k, P):
    if k[1] == '중구+동구': return P[(k[0], '중구')] + P[(k[0], '동구')]
    if k in P: return P[k]
    v = [n for (a, b), n in P.items() if a == k[0] and (b.split()[:1] == [k[1]] or k[1] == '세종시')]
    return max(v) if v else None

def lib(verbose=True):
    P = popmap()
    R = [r for r in rows(S + 'lbrry/latest.csv.gz') if r['LBRRY_SE'] == '공공도서관']
    for r in R: r['_k'] = sgg(r); r['_n'] = re.sub(r'\s', '', r['LBRRY_NM']); r['_c'] = parse(r['CLOSE_DAY'])
    def dd(X, f):
        g = C.OrderedDict()
        for r in X: g.setdefault((r['_k'], f(r)), []).append(r)
        out = [max(v, key=lambda r: r['REFERENCE_DATE']) for v in g.values()]   # max 는 같으면 앞 줄
        return out, [v for v in g.values() if len(v) > 1]
    def count(X, tag):
        g = C.defaultdict(list)
        for r in X: g[r['_k']].append(r['_c'])
        g3 = {k: v for k, v in g.items() if len(v) >= 3}
        st = {k: [d for d in D[:5] if all(c and d in c[0] for c in v)] for k, v in g3.items()}
        same = {k: [d for d in D[:5] if any(all(c and (d in c[0] or w in c[1].get(d, ())) for c in v) for w in range(1, 6))] for k, v in g3.items()}
        st = {k: v for k, v in st.items() if v}; same = {k: v for k, v in same.items() if v}
        print(f'[{tag}] 줄 {len(X)} 시군구 {len(g)} 3관이상 {len(g3)}곳 {sum(map(len, g3.values()))}관 | 엄격 {len(st)}곳 {sum(len(g3[k]) for k in st)}관 {sum(pop(k, P) for k in st):,}명 요일 {set(sum(st.values(), []))}'
              f' | 같은주 {len(same)}곳 {sum(len(g3[k]) for k in same)}관 {sum(pop(k, P) for k in same):,}명 요일 {set(sum(same.values(), []))}')
        return set(st), set(same), g3
    miss = {r['_k'] for r in R if not pop(r['_k'], P)}; print('인구표에 안 맞는 시군구', miss)
    ok = [r['_c'] for r in R if r['_c']]
    print('모름', len(R) - len(ok), '요일 없음', sum(not c[0] and not c[1] for c in ok), '매주', C.Counter(d for c in ok for d in c[0]), '일부', C.Counter(d for c in ok for d in c[1]))
    a0, a0s, _ = count(R, '정리 전')
    v1, gr = dd(R, lambda r: r['_n']); print('묶음', len(gr), '빠진 줄', len(R) - len(v1))
    a1, a1s, g1 = count(v1, 'v1d')
    c = rows(L + 'P044/P044_시군구_요일별휴관.csv')
    # 반론 규칙(내 것): 관 이름(빈칸 뺌) 맨 앞에서 '~교육청' 까지(그 뒤 바로 붙는 '교육지원청' 포함)를 떼고, 남은 이름이 '도서관' 만이 아니면 그것을 열쇠로
    def core(n):
        m = re.sub(r'^[가-힣]*?(특별자치도|통합특별시|특별시|광역시|특별자치시|도|시)?교육청(?!소속)', '', n)
        return m if m not in ('', '도서관') else n
    E2 = {id(r): core(r['_n']) for r in R}
    v2, g2 = dd(v1, lambda r: E2[id(r)]); print('더 묶인', len(g2), '줄', len(v1) - len(v2))
    nrm = lambda x: re.sub(r'\s|\(.*?\)|^\S+(특별시|광역시|도|통합특별시)\s', '', x)
    tail = lambda x: ' '.join(re.sub(r'\(.*', '', x).split()[-2:])
    for v in g2: print('   ', v[0]['_k'], [r['_n'] for r in v], '주소 끝', len({tail(r['RDNMADR']) for r in v}), {str(sorted(r['_c'][0]) if r['_c'] else None) for r in v})
    a2, a2s, g22 = count(v2, 'v1d+교육청 이름 뗌')
    v2b, _ = dd(R, lambda r: E2[id(r)]); count(v2b, '원자료에서 바로 교육청 이름 떼고')
    print('엄격 빠짐', a1 - a2, '더해짐', a2 - a1, '같은주 빠짐', a1s - a2s, '더해짐', a2s - a1s)
    # 규칙 A: 앞머리가 통합 전후 세 이름(전라남도·광주광역시·전남광주통합특별시 교육청)일 때만 떼고 그런 줄끼리 묶음
    HD = r'^(전라남도|광주광역시|전남광주통합특별시)교육청(?=.)'
    fA = lambda r: ('교', re.sub(HD, '', r['_n'])) if re.match(HD, r['_n']) else ('', r['_n'])
    fA2 = lambda r: re.sub(HD, '', r['_n'])
    fC = lambda r: (E2[id(r)], tail(r['RDNMADR']))
    for t, f in [('A: 통합 전후 이름끼리만', fA), ("A': 같은 이름의 앞머리 없는 줄도", fA2), ('C: 아무 교육청이나 + 도로명·건물번호 같음', fC)]:
        x, gx = dd(v1, f); print(t, '묶음', len(gx), '빠진 줄', len(v1) - len(x)); a, b_, _ = count(x, t)
        print('   엄격 빠짐', a1 - a, '더해짐', a - a1, '| 같은주 빠짐', a1s - b_, '더해짐', b_ - a1s)
    xa, _ = dd(v1, fA); xd, gd = dd(xa, fC); print('D: A 다음 C, 빠진 줄', len(v1) - len(xd)); a, b_, _ = count(xd, 'D')
    print('   엄격 빠짐', a1 - a, '더해짐', a - a1, '| 같은주 빠짐', a1s - b_, '더해짐', b_ - a1s)
    # 덧: 시군구+주소 끝(도로명+번호)이 같고 매주·일부 휴관이 같은 줄도 하나로
    v3, g3 = dd(v2, lambda r: tail(r['RDNMADR']) or r['_n'])
    print('덧(도로명+건물번호 같음) 묶음', len(g3))
    for v in g3: print('   ', v[0]['_k'], [r['_n'] for r in v])
    a3, a3s, _ = count(v3, '덧: 주소까지 같으면 한 관')
    print('엄격 v2→v3 빠짐', a2 - a3, '더해짐', a3 - a2)
    print('엄격 명단 v1d', sorted(a1)); print('정리 전→v1d 빠짐', a0 - a1, '더해짐', a1 - a0)
    print('P044 표 칸', list(c[0]))
    f = next((x for x in c[0] if '전관휴관평일_엄격' in x), None)
    if f: 
        T = {(r[list(r)[0]], r[list(r)[1]]) for r in c if r[f].strip() not in ('', '0')}
        print('P044 표(정리 전 33곳) 차집합', len(T), T - a0, a0 - T)
    b = [r for r in v1 if r['_k'] == ('경기도', '부천시')]
    print('부천', len(b), C.Counter(d for r in b for d in r['_c'][0]), '일부', C.Counter(d for r in b for d in r['_c'][1]))
    return v1

# ---------- 4. C050-02 부천 ----------
def bucheon():
    t = open(G + 'ordinance/text/경기도/부천시/규칙/부천시 시립도서관 운영 조례 시행규칙.md', encoding='utf-8').read()
    t = t[t.index('제4조 (정기휴관)'):t.index('제5조 (임시휴관)')]
    law = {}
    for ln in re.findall(r'매주 (.*)', t):
        a, b = re.sub('<.*?>', '', ln).split(':', 1); ds = set(re.sub('요일|ㆍ|·|\\s', '', a))
        for n in b.split(','): law[n.strip()] = ds
    lb = {}
    for r in rows(S + 'lbrry/latest.csv.gz'):
        if r['LBRRY_SE'] == '공공도서관' and sgg(r) == ('경기도', '부천시'):
            c = parse(r['CLOSE_DAY']); lb[r['LBRRY_NM'].strip()] = c[0] | set(c[1])
    print('규칙', len(law), '표준', len(lb), '똑같음', sum(law.get(k) == v for k, v in lb.items()), '차집합', set(law) ^ set(lb))

if __name__ == '__main__':
    w = sys.argv[1:] or ['1', '2', '3', '4']
    if '1' in w: works()
    if '2' in w: museum(); print('-- 인천 새 구까지 붙이면'); museum(True)
    if '3' in w: lib()
    if '4' in w: bucheon()
