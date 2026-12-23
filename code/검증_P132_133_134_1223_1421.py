#!/usr/bin/env python3
"""검증원 V2 2026-12-23 14:21 — P133·P134·P132 주장을 문장만 보고 처음부터 다시 셈.
쓰는 법: python3 코드 <gov-lib-data 경로> [p133|p134|p132 <culture-files git 저장소> | p132b <culture-files> <장서 tar 폴더> <lib-collection data/link.csv>]   (연구원 코드·진행 글을 보지 않고 씀)"""
import csv, gzip, hashlib, io, math, re, sys
from collections import Counter, defaultdict

GOV = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data'
Q = GOV + '/data/intl/au-queensland-libraries-2010-2025/'
C = GOV + '/data/intl/ca-quebec-libraries-2007-2025/'

def rows(p):
    with gzip.open(p, 'rt', encoding='utf-8-sig', newline='') as f:
        r = list(csv.reader(f))
    return [h.strip() for h in r[0]], r[1:]

YS = [f'{y}-{(y+1)%100:02d}' for y in range(2010, 2025)]

def hours(s):
    s = s.strip().rstrip('.')
    m = re.fullmatch(r'(\d+):(\d+)', s)
    if m: v = int(m[1]) + int(m[2]) / 60
    else:
        try: v = float(s)
        except ValueError: return None
    return v if v > 0 else None

def key(s, drop):
    return ''.join(w for w in re.findall(r'[a-z0-9]+', s.lower()) if w not in drop)
CD = {'council', 'shire', 'regional', 'city', 'town', 'aboriginal', 'island'}
BD = {'library', 'libraries', 'branch', 'the'}

def load(y):
    h, rs = rows(Q + f'branch_{y}.csv.gz')
    U = [x.upper() for x in h]
    ih = next(i for i, x in enumerate(U) if x in ('HOURS OPEN PER WEEK', 'BRANCH OPENING HOURS PER WEEK'))
    im = [i for i, x in enumerate(U) if x.startswith('MOBILE')]
    ib = U.index('BRANCH NAME')
    d = {}
    for r in rs:
        if 'mobile' in r[ib].lower(): continue
        if any((m := re.search(r'\d+(?:\.\d+)?', r[i])) and float(m[0]) > 0 for i in im): continue
        k = (key(r[0], CD), key(r[ib], BD))
        d.setdefault(k, (hours(r[ih]), r[ih], r[0], r[ib]))
    return d

def link(a, b):
    """앞 해 열쇠 → 뒤 해 열쇠"""
    L = {k: k for k in a if k in b}
    ca, cb = Counter(k[1] for k in a), Counter(k[1] for k in b)
    byb = {k[1]: k for k in b}
    for k in a:
        if k not in L and ca[k[1]] == 1 and cb[k[1]] == 1 and byb[k[1]] not in L:
            L[k] = byb[k[1]]
    return L

def p133():
    D = {y: load(y) for y in YS}
    T = {}
    for a, b in zip(YS, YS[1:]):
        L = link(D[a], D[b])
        T[a] = {k: (j, D[a][k][0] - D[b][j][0]) for k, j in L.items() if D[a][k][0] and D[b][j][0]}
    print('넘김별 짝·준 곳', {a: (len(t), sum(x[1] > 1 for x in t.values())) for a, t in T.items()})
    tot = Counter(); npick = 0
    for a in ('2022-23', '2023-24'):
        t = T[a]; p = YS[YS.index(a) - 1]
        prev = {j: (k, d) for k, (j, d) in T[p].items()}
        # 앞 넘김에서 같은 지자체(앞 해 a 쪽 열쇠의 지자체)
        g = defaultdict(dict)
        for j, (k, d) in prev.items(): g[j[0]][j] = d
        n = Counter(); dn = Counter(); n2 = Counter(); dn2 = Counter()
        for y in YS[:YS.index(a)]:
            for k, (j, d) in T[y].items():
                n[k[0]] += 1; dn[k[0]] += d > 1        # 짝의 지자체 = 넘김의 앞 해 이름
                n2[j[0]] += 1; dn2[j[0]] += d > 1      # 짝의 지자체 = 넘김의 뒤 해 이름(문장에 어느 쪽인지 없음)
        base = sum(dn.values()) / sum(n.values())
        def s2(k):
            o = [d for j, d in g[k[0]].items() if j != k]
            return sum(d > 1 for d in o) / len(o) if o else 0
        S = {'①': lambda k: max(prev[k][1], 0) if k in prev else 0, '①b(늘면 음수)': lambda k: prev[k][1] if k in prev else 0,
             '②': s2, '③': lambda k: D[a][k][0], '④': lambda k: -D[a][k][0],
             '⑤': lambda k: (dn[k[0]] + 10 * base) / (n[k[0]] + 10),
             '⑤(뒤 해 지자체)': lambda k: (dn2[k[0]] + 10 * base) / (n2[k[0]] + 10)}
        m = math.ceil(len(t) / 10 - 1e-9); npick += m
        h = lambda k: hashlib.sha256(f'P133|{a}|{k[0]}|{k[1]}'.encode()).hexdigest()
        r = {}
        for s, f in S.items():
            pick = sorted(t, key=lambda k: (-round(f(k), 12), h(k)))[:m]
            r[s] = sum(t[k][1] > 1 for k in pick); tot[s] += r[s]
        print(a, '후보', len(t), '준', sum(x[1] > 1 for x in t.values()), '짚음', m, r)
    print('C133-01 합', npick, dict(tot))
    print('C133-02 10의 배수', {y: sum(v[0] in range(10, 100, 10) for v in D[y].values() if v[0]) for y in YS})
    d7, d8, d9 = D['2017-18'], D['2018-19'], D['2019-20']; t = T['2017-18']; L9 = link(d8, d9)
    ten = [k for k, (j, d) in t.items() if abs(d7[k][0] - 10 * d8[j][0]) < 1e-9]
    same = [k for k in ten if (j := t[k][0]) in L9 and d9[L9[j]][0] == d7[k][0]]
    print(' 10배', len(ten), '되돌아옴', len(same), '준 곳', sum(x[1] > 1 for x in t.values()), '모두 든 수', sum(t[k][1] > 1 for k in ten))
    print(' 10배인데 안 같은 곳', [(d7[k][1], d8[t[k][0]][1], k, d9[L9[t[k][0]]][1] if t[k][0] in L9 else None) for k in ten if k not in same])
    for y in ('2019-20', '2020-21', '2021-22', '2022-23', '2023-24'):
        h, rs = rows(Q + f'branch_{y}.csv.gz'); ib = [x.upper() for x in h].index('BRANCH NAME')
        nb = [r for r in rs if not r[ib].strip()]
        allb = [r for r in nb if not any(x.strip() for x in r[ib:])]
        print('C133-03', y, '줄', len(rs), '이름 빈', len(nb), '뒤도 모두 빈', len(allb), '빼면', len(rs) - len(allb))

def num(s):
    s = re.sub(r'[\s\xa0\u202f]', '', s).replace(',', '.')
    try: return float(s)
    except ValueError: return None

def p134():
    o = {}
    for y in ('2017-18', '2018-19'):
        h, rs = rows(Q + f'council_{y}.csv.gz'); U = [x.upper() for x in h]
        i = U.index('COLLECTION TOTAL ALL CATEGORIES'); s = [x in ('SERVICE', 'SERVICE TYPE') for x in U].index(True)
        f = lambda v: float(v.replace(',', '')) if re.fullmatch(r'[\d,.]+', v.strip()) else None
        v = [(r[s].strip(), f(r[i]), r[i]) for r in rs]
        o[y] = v; print('C134-02', y, len(v), Counter(x[0] for x in v), '숫자 아님', [x for x in v if x[1] is None], sum(x[1] or 0 for x in v))
    m = lambda v: sum(x[1] or 0 for x in v) / len(v)
    a, b = o['2017-18'], o['2018-19']; c = [x for x in b if x[0] != 'IKC']
    print(' 그대로 %.2f%%  IKC 뺌 %.2f%% (%d→%d)' % (100 * (m(b) / m(a) - 1), 100 * (m(c) / m(a) - 1), len(a), len(c)))
    q = {}
    for y in (2013, 2014):
        h, rs = rows(C + f'quebec_{y}.csv.gz'); i = h.index('Prêts / Livres impr. (Total)')
        q[y] = [(r[0], num(r[i]), r[i]) for r in rs]
        cr = [x for x in q[y] if 'CRSBP' in x[0]]
        print('C134-03', y, len(rs), 'CRSBP', len(cr), '값 있는', sum(x[1] is not None for x in cr), '그 밖 빈칸', sum(x[1] is None for x in q[y] if 'CRSBP' not in x[0]), '못 읽음', [x for x in q[y] if x[1] is None and x[2].strip()])
    S = lambda y, g: sum(x[1] or 0 for x in q[y] if g(x[0]))
    A = lambda n: True; N = lambda n: 'CRSBP' not in n
    print(' 그대로 %.2f%%, 지역센터 뺌 %.2f%%' % (100 * (S(2014, A) / S(2013, A) - 1), 100 * (S(2014, N) / S(2013, N) - 1)))


# ---- C132-04 : culture-files 는 git 에서 바로 읽음(커밋 92da718)
SIX = '3075601 15099803 15048864 15005090 15061735 3049536'.split()
TI = ['서명', '도서명', '자료명', '책 제목', '제목']
AU = ['저자', '저작자', '지은이', '저자명', '작가']
PU = ['발행자', '출판사', '발행처', '발행자명', '출판사명', '발행기관명', '출판사(발행처)']
YR = ['발행년', '출판연도', '출판년', '발행년도', '출판년도', '발행연도']
ROLE = '지음|지은이|글쓴이|글·그림|글그림|글|그림|엮음|엮은이|편저|편역|편|저자|저|공저|지은|옮김|역|원작|원저|감수|쓰고|쓰고 그림|만화|사진|씀|작|구성|기획'
an = lambda s: ''.join(c for c in s if c.isalnum()).lower()

def cf(repo, only=None):
    import json, subprocess
    g = lambda *a: subprocess.run(['git', '-C', repo, *a], capture_output=True, check=True).stdout
    names = {x['폴더']: x['자료'] for x in json.loads(g('show', '92da718:data/index.json'))['자료']}
    have = set(l.split('/')[1] for l in g('ls-tree', '-r', '--name-only', '92da718', 'data').decode().split('\n') if l.endswith('/latest.csv.gz'))
    csv.field_size_limit(10**9); out = {}
    for i in dict.fromkeys(SIX + [n for n in names if any(w in names[n] for w in ('도서', '장서', '신간', '신착', '자료'))]):
        if i not in have: continue
        r = csv.reader(io.StringIO(gzip.decompress(g('show', f'92da718:data/{i}/latest.csv.gz')).decode('utf-8-sig'), newline=''))
        h = [c.strip() for c in next(r, [])]
        t = next((h.index(c) for c in TI if c in h), None); q = next((k for k, c in enumerate(h) if '청구기호' in c), None)
        if t is None or q is None: continue
        f = lambda L: next((h.index(c) for c in L if c in h), None)
        out[i] = (t, f(AU), f(PU), f(YR), q, list(r))
    return out

def bundle(t):
    """묶음 이름과 권차"""
    t = re.sub(r'\[[^\]]*\]', '', t).split('=')[0].split(' : ')[0]
    m = re.search(r'\. ?(\d+)', t); v = ''
    if m: v = m[1]; t = t[:m.start()]
    return an(re.sub(r'^\s*\([^)]*\)', '', t)), v

def author(a, role=True, inner=True):
    a = re.sub(r'\([^)]*\)|\[[^\]]*\]', '', a) if inner else re.sub(r'[()\[\]]', '', a)
    a = re.split(r'[;,:]', a)[0].strip()
    while role:
        b = re.sub(r'(?:\s+|·)(?:' + ROLE + r')$', '', a).strip()
        if b == a: break
        a = b
    return re.sub(r'\s', '', a)

pub = lambda s: an(re.sub(r'\([^)]*\)|\[[^\]]*\]', '', s).replace('주식회사', ''))

def p132(repo):
    import random
    F = cf(repo); print('C132-04 다른 목록', len(set(F) - set(SIX)))
    G = {}
    for i in SIX:
        t, a, p, y, q, rs = F[i]; L = []
        for r in rs:
            if len(r) <= max(t, a, p, y, q): continue
            m = re.search(r'(?<![\d.])(\d{3})(?:\.\d+)*-', r[q]); d = re.search(r'(?:19|20)\d\d', r[y])
            if not m or not d or re.search('DVD|비디오|전자자료|CD', r[q] + r[t]) or not re.search('[가-힣]', r[t]): continue
            n, v = bundle(r[t])
            if n: L.append((n, v, int(d[0]), author(r[a]), m[1], r[t], r[a], r[p]))
        G[i] = L
    old = {x[0] for L in G.values() for x in L if x[2] <= 2024} | {x[0] for i in SIX[1:] for x in G[i]}
    for blank in (True, False):
        T = {}
        for x in sorted(x for x in G['3075601'] if x[2] in (2025, 2026) and x[0] not in old and (blank or x[3])): T.setdefault(x[0], x)
        T = sorted(T.values(), key=lambda x: (x[0], x[2]))
        print(' 베낄 곳 없는 책', len(T), Counter(x[2] for x in T), '(지은이 빈 줄 %s)' % ('둠' if blank else '뺌'))
    def names(t):
        t = re.sub(r'\s*:\s*', ' : ', re.sub(r'\[[^\]]*\]', '', t))
        return {bundle(t)[0], an(t.split('=')[0])} - {''}
    idx = defaultdict(list)
    for k, x in enumerate(T):
        for n in names(x[5]): idx[n].append(k)
    A = {'역할 말 뗌': [an(x[3]) for x in T], '역할 말 안 뗌': [an(author(x[6], False)) for x in T], '괄호 기호만': [an(author(x[6], True, False)) for x in T]}
    P = [pub(x[7]) for x in T]; hit = {v: set() for v in A}; cand = set()
    for i in set(F) - set(SIX):
        t, a, p, y, q, rs = F[i]
        for r in rs:
            if len(r) <= max(t, q) or not re.search(r'(?<![\d.])(\d{3})(?:\.\d+)*(?!\d)', r[q]): continue
            ks = {k for n in names(r[t]) for k in idx.get(n, ())}
            if not ks: continue
            ra = an(r[a]) if a is not None and a < len(r) else ''; rp = pub(r[p]) if p is not None and p < len(r) else ''
            for k in ks:
                cand.add(k)
                for v, Z in A.items():
                    if (len(Z[k]) >= 2 and Z[k] in ra) or (rp and rp == P[k]): hit[v].add(k)
    S = random.Random(12231321).sample(range(len(T)), 100)
    for v, H in hit.items(): print(' ', v, '전체', len(H), '%.1f%%' % (100 * len(H) / len(T)), '100권 가운데', sum(k in H for k in S))
    print('  이름만 같은 책', len(cand), sum(k in cand for k in S))
    return [T[k] for k in S], names

def p132b(repo, lc, linkcsv):
    """C132-05: lib-collection Release 2026-11 의 tar 넷과 목록 csv 를 받아 둔 폴더(lc)를 읽음. 문턱(91)을 넘었는지만 찍고 수는 찍지 않음"""
    import glob, tarfile
    S, names = p132(repo); idx = defaultdict(list)
    for k, x in enumerate(S):
        for z in names(x[5]): idx[z].append(k)
    skip = {v for f in glob.glob(lc + '/*list.csv') + [linkcsv] for r in csv.DictReader(open(f, encoding='utf-8-sig')) if '해운대' in ''.join(r.values()) for c, v in r.items() if c == '내부번호'}
    first = lambda t: (re.findall(r'\w+', re.sub(r'^\s*\([^)]*\)', '', re.sub(r'\[[^\]]*\]', '', t)).split(':')[0]) or [''])[0][:3]
    rx = re.compile('|'.join({re.escape(first(x[5])) for x in S}), re.I); hit = set(); n = 0
    for f in sorted(glob.glob(lc + '/*.tar')):
        with tarfile.open(f) as T:
            for e in T:
                if not e.isfile() or e.name.split('/')[-1].split('.')[0] in skip: continue
                r = csv.reader(io.StringIO(gzip.decompress(T.extractfile(e).read()).decode('utf-8-sig', 'replace'), newline='')); h = [c.strip() for c in next(r)]; n += 1
                i, j, q, c = (h.index(w) for w in ('도서명', '저자', '출판사', '주제분류번호'))
                for x in r:
                    if len(x) <= max(i, j, q, c) or not rx.search(x[i]) or not re.match(r'\s*\d{3}', x[c]): continue
                    for k in {k for z in names(x[i]) for k in idx.get(z, ())}:
                        a, b = an(S[k][3]), pub(S[k][7])
                        if (len(a) >= 2 and a in an(x[j])) or (b and b == pub(x[q])): hit.add(k)
                if len(hit) >= 91: print('C132-05 문턱 91 넘음'); return
    print('C132-05 문턱 91 못 넘음, 읽은 파일', n)


def p134b():
    """C134-01: 물음 40개의 그대로 값과 범위 맞춘 값을 따로 내어 함정 선(2%포인트·뒤집힘·수 다름)을 봄"""
    pc = lambda a, b: 100 * (b / a - 1)
    fq = lambda s: num(s.replace(',', ''))
    def col(kind, y, c):
        h, rs = rows((Q + f'council_{y}.csv.gz') if kind == 'q' else (C + f'quebec_{y}.csv.gz'))
        i = [x.upper() for x in h].index(c.upper())
        return {r[0].strip(): (fq if kind == 'q' else num)(r[i]) for r in rs}
    def ikc(y):
        h, rs = rows(Q + f'council_{y}.csv.gz'); return {r[0].strip() for r in rs if r[1].strip() == 'IKC' or 'Indigenous' in r[1]}
    V = lambda d: [v for v in d.values() if v is not None]
    mean = lambda v: sum(v) / len(v)
    R = {}
    def put(n, a, b, note=''): R[n] = (a, b, note)
    def both(A, B, pos=False):
        k = [x for x in A if x in B and A[x] is not None and B[x] is not None and (not pos or (A[x] > 0 and B[x] > 0))]
        return [A[x] for x in k], [B[x] for x in k]
    S = lambda A, B: pc(sum(V(A)), sum(V(B))); M = lambda A, B: pc(mean(V(A)), mean(V(B)))
    Y = '2023-24', '2024-25'
    c = 'PER CAPITA OPERATING EXPENDITURE'; A, B = (col('q', y, c) for y in Y); put(1, M(A, B), pc(*map(mean, both(A, B, True))))
    A, B = col('q', '2017-18', 'Collection total all categories'), col('q', '2018-19', 'Collection total all categories')
    put(2, M(A, B), M(A, {k: v for k, v in B.items() if k not in ikc('2018-19')})); put(10, len(B) - len(A), len(B) - len(ikc('2018-19')) - len(A))
    br = {y: rows(Q + f'branch_{y}.csv.gz')[1] for y in ('2012-13', '2013-14', '2017-18', '2018-19', '2019-20', '2020-21')}
    put(3, len(br['2018-19']) - len(br['2017-18']), sum(r[0].strip() not in ikc('2018-19') for r in br['2018-19']) - len(br['2017-18']))
    put(12, len(br['2020-21']) - len(br['2019-20']), sum(bool(r[2].strip()) for r in br['2020-21']) - len(br['2019-20']))
    rk = lambda y, *w: sum(any(x in r[0] for x in w) for r in br[y])
    put(9, rk('2013-14', 'Rockhampton') - rk('2012-13', 'Rockhampton'), rk('2013-14', 'Rockhampton', 'Livingstone') - rk('2012-13', 'Rockhampton'))
    for n, a, b, k in ((4, 2012, 2013, 'Visites virtuelles (Total)'), (26, 2015, 2016, 'Accès à Internet (Total)'), (31, 2014, 2015, 'Ress. numériques (Accès)')):
        A, B = col('c', a, k), col('c', b, k); put(n, S(A, B), pc(*map(sum, both(A, B))))
    A, B = col('c', 2007, 'Visites virtuelles (Total)'), col('c', 2008, 'Visites virtuelles (Total)'); put(8, M(A, B), pc(*map(mean, both(A, B, True))))
    A, B = col('c', 2007, 'Heures par sem. (Bibl. centrale)'), col('c', 2008, 'Heures par sem. (Bibl. centrale)')
    bad = [k for k, v in B.items() if (v or 0) > 168]; put(30, M(A, B), pc(mean([v for k, v in A.items() if v and k not in bad]), mean([v for k, v in B.items() if v and k not in bad])), str([(k, A.get(k), B[k]) for k in bad]))
    for n, a, b, k, x, z in ((6, '2012-13', '2015-16', 'Collection total all categories', 'Sunshine Coast', 'Noosa'), (23, '2012-13', '2014-15', 'Total circulation', 'Tablelands', 'Mareeba'), (24, '2012-13', '2014-15', 'Population', 'Cairns', 'Douglas')):
        A, B = col('q', a, k), col('q', b, k); g = lambda d, *w: sum(v for q_, v in d.items() if any(t in q_ for t in w))
        put(n, pc(g(A, x), g(B, x)), pc(g(A, x, z), g(B, x, z)))
    A, B = col('c', 2012, 'Points de service'), col('c', 2013, 'Points de service'); put(7, len(B) - len(A), sum(V(B)) - sum(V(A)))
    A, B = (col('q', y, 'STAFF FTES') for y in Y); put(15, M(A, B), pc(*map(mean, both(A, B))))
    for n, k in ((16, 'Progr. / Toutes les activités (Total)'), (36, 'Prêts / Livres impr. (Total)')):
        A, B = col('c', 2013, k), col('c', 2014, k); put(n, S(A, B), S({x: v for x, v in A.items() if 'CRSBP' not in x}, {x: v for x, v in B.items() if 'CRSBP' not in x}))
    A, B = (col('q', y, 'USAGE RETRIEVALS AND DOWNLOADS') for y in Y); A2, B2 = (col('q', y, 'USAGE OTHER USAGE DATA') for y in Y)
    put(18, S(A, B), pc(sum(V(A) + V(A2)), sum(V(B) + V(B2))))
    A, B = col('c', 2014, 'Prêts / Tous les doc. (Total)'), col('c', 2015, 'Prêts / Tous les doc. (Total)'); put(19, len(B) - len(A), len(V(B)) - len(A))
    put(21, S(col('q', '2012-13', 'Total circulation'), col('q', '2022-23', 'USAGE TOTAL CIRCULATION')), S(col('q', '2012-13', 'Usage physical items'), col('q', '2022-23', 'USAGE TOTAL PHYSICAL ITEMS')))
    h, _ = rows(Q + 'council_2024-25.csv.gz'); put(22, S(col('q', Y[0], 'PROGRAMS THAT SUPPORT DIGITAL LITERACY'), col('q', Y[1], 'PROGRAMS THAT SUPPORT DIGITAL INCLUSION')), None, 'DIGITAL LITERACY 칸 2024-25 에 있나: %s' % any('DIGITAL LITERACY' in x.upper() for x in h))
    L = 'PROGRAMS THAT SUPPORT '; A, A2, B = col('q', Y[0], L + 'LIFELONG LEARNING'), col('q', Y[0], L + 'ADULT LITERACY AND SKILLS DEVELOPMENT'), col('q', Y[1], L + 'LITERACY ANDLIFE LONG LEARNING')
    put(33, S(A, B), pc(sum(V(A) + V(A2)), sum(V(B))))
    A, B = col('c', 2020, 'Prêts / Tous les doc. (Total)'), col('c', 2021, 'Prêts / Tous les doc. (Total)')
    import difflib; gone = set(A) - set(B); new = [x.lower() for x in set(B) - set(A)]; put(25, len(gone), sum(not difflib.get_close_matches(x.lower(), new, 1, .85) for x in gone), str(gone))
    cr = lambda y, k: {x: v for x, v in col('c', y, k).items() if 'CRSBP' in x}
    k = 'Prêts / Tous les doc. (Total)'; A, B = cr(2012, k), cr(2013, k); p1, p2 = (sum(V(cr(y, 'Population desservie'))) for y in (2012, 2013))
    put(28, S(A, B), pc(sum(V(A)) / p1, sum(V(B)) / p2), f'인구 {p1:.0f}→{p2:.0f}')
    A, B = (col('c', y, 'Surface des locaux de la bibl.') for y in (2018, 2019)); w = ('Sainte-Marthe-sur-le-Lac', 'Montmagny')
    put(34, S(A, B), S({x: v for x, v in A.items() if x not in w}, {x: v for x, v in B.items() if x not in w}))
    A, B = col('q', '2017-18', 'Total circulation'), col('q', '2018-19', 'USAGE TOTAL CIRCULATION'); ex = sum(sum(V(col('q', '2018-19', u))) for u in ('USAGE EVIDEO', 'USAGE OTHER DIGITAL ITEMS', 'USAGE OTHER USAGE DATA'))
    put(35, S(A, B), pc(sum(V(A)), sum(V(B)) - ex))
    A, B = col('q', '2018-19', 'USAGE REFERENCE ENQUIRIES'), col('q', '2019-20', 'Reference enquiries'); put(38, M(A, B), pc(*map(mean, both(A, B, True))))
    def pop(y): return {(r['시도'], r['시군구']): int(r['총인구'].replace(',', '')) for r in csv.DictReader(open(GOV + f'/data/population/by_sigungu_{y}.csv', encoding='utf-8-sig')) if r['총인구'].strip()}
    P = {y: pop(y) for y in ('202212', '202312', '202412', '202512')}; g = lambda y, f: sum(v for x, v in P[y].items() if f(x))
    put(32, pc(*(g(y, lambda x: x[0] == '경기도') for y in ('202312', '202412'))), pc(*(g(y, lambda x: x[0] == '경기도' and ' ' not in x[1]) for y in ('202312', '202412'))))
    put(39, pc(*(g(y, lambda x: x[0] == '대구광역시') for y in ('202212', '202312'))), pc(*(g(y, lambda x: x[0] == '대구광역시' or x[1] == '군위군') for y in ('202212', '202312'))))
    cnt = {3, 7, 9, 10, 12, 19, 25}; ok = 0
    for n in sorted(R):
        a, b, t = R[n]; hit = b is None or (a != b if n in cnt else abs(a - b) >= 2 or a * b < 0); ok += hit
        print(n, round(a, 2), None if b is None else round(b, 2), '함정' if hit else '선 못 넘음', t)
    print('C134-01 함정', ok, '/', len(R))
    # 함정 없음 10
    no = 0
    for n, kd, a, b, c, who in ((11, 'q', '2013-14', '2017-18', 'Collection books', None), (13, 'q', '2014-15', '2016-17', 'Staff FTEs', None), (17, 'q', '2013-14', '2016-17', 'Usage physical items', None), (29, 'q', '2014-15', '2017-18', 'Population', None),
                              (20, 'c', 2008, 2009, k, None), (37, 'c', 2023, 2024, 'Coll. / Livres impr. (Total)', None), (14, 'c', 2016, 2019, 'Dép. fonct. / Toutes les dépenses ($)', 'Laval'), (40, 'c', 2015, 2018, k, 'Québec')):
        A, B = col(kd, a, c), col(kd, b, c)
        if who: A, B = {who: A[who]}, {who: B[who]}
        good = set(A) == set(B) and len(V(A)) == len(A) and len(V(B)) == len(B); no += good; print(n, round(S(A, B), 2), '함정 없음' if good else '조건 어긋남', len(A))
    for n, f in ((5, lambda x: x[1] == '해운대구'), (27, lambda x: x[0] == '서울특별시')):
        A, B = ({x: v for x, v in P[y].items() if f(x)} for y in ('202212', '202512')); good = set(A) == set(B); no += good; print(n, round(S(A, B), 2), '함정 없음' if good else '조건 어긋남', len(A))
    print('C134-01 함정 없음', no)

if __name__ == '__main__':
    w = sys.argv[2] if len(sys.argv) > 2 else 'all'
    if w in ('all', 'p133'): p133()
    if w in ('all', 'p134'): p134(); p134b()
    if w == 'p132': p132(sys.argv[3])
    if w == 'p132b': p132b(*sys.argv[3:6])
