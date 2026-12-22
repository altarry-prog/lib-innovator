"""P035 — lab/board/P035/정의_1221.md 의 글만 보고 관 잇기를 처음부터 새로 짠 것(앞 코드의 함수를 부르지 않음. 규칙 D 만 P041 것을 씀).
쓰는 법: python3 code/P035_정의판_1221.py   (자료 폴더 LAB_DATA, 기본 /home/claude). 업체 칸(corpList)은 읽지 않는다."""
import collections, csv, gzip, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P041_중복정리_D import dedup_D
LAB = os.environ.get('LAB_DATA') or '/home/claude'; D = LAB + '/gov-lib-data/data/'
SIDO = dict(x.split(':') for x in '서울특별시:서울 부산광역시:부산 대구광역시:대구 인천광역시:인천 광주광역시:광주 대전광역시:대전 울산광역시:울산 세종특별자치시:세종 경기도:경기 강원도:강원 강원특별자치도:강원 충청북도:충북 충청남도:충남 전라북도:전북 전북특별자치도:전북 전라남도:전남 경상북도:경북 경상남도:경남 제주특별자치도:제주'.split())
UNI = '전남광주통합특별시'; GJ = {'동구', '서구', '남구', '북구', '광산구'}
COMMON = {x + '도서관' for x in '공공 중앙 어린이 시립 군립 구립 도립 교육 영어 기적의 대표 작은 공립 청소년 시민'.split()} | {'평생학습관'}
ns = lambda t: re.sub(r'\s', '', t)


def rd(p, **k):
    o = gzip.open if p.endswith('.gz') else open
    with o(p, 'rt', encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))


# 1. 도서관 목록
raw = rd(LAB + '/culture-standard/data/lbrry/latest.csv.gz')


def place(r):
    g = (r['SIGNGU_NM'].split() or [''])[0]; s = r['CTPRVN_NM']
    s = ('광주' if g in GJ else '전남') if s == UNI else SIDO.get(s, s)
    return s, '세종시' if s == '세종' else g


std = [(*place(r), r['LBRRY_NM']) for r in dedup_D(raw) if r['LBRRY_SE'] == '공공도서관']
print('규칙 D 뒤', f'{len(std):,}')
bd = rd(D + 'building/library_building.csv')


def heads(s):
    fu = [k for k, v in SIDO.items() if v == s] + [UNI]
    return fu


def full(n): return re.sub(r'^(.{4,})\1$', r'\1', ns(n))


def cut(n, L):
    for h in sorted(set(L), key=len, reverse=True):
        if len(h) >= 2 and n.startswith(h): return n[len(h):]
    return n


def core(s, g, n):
    fu = heads(s); n = cut(ns(n), fu + [s, re.sub('(특별|광역)시$', '', fu[0])]); n = re.sub('^교육청', '', n)
    n = cut(n, [g, re.sub('(시|군|구)$', '', g)])
    return re.sub('^(광역시립|특별시립|시립|구립|군립|도립|립)', '', n)


def third(s, n, edu):
    fu = heads(s); n = cut(full(n), fu + [re.sub('(특별|광역)시$', '', x) for x in fu]); n = re.sub('^교육청', '', n)
    n = re.sub('광역시립|시립|구립|군립', '', n); m = n.replace('교육도서관', '도서관'); o = {n, m}
    if edu: o.add(re.sub('(?<!공공)도서관$', '공공도서관', m))
    return {k for k in o if len(k) >= 4 and k not in COMMON}


# 2. 사업의 시군구
P = {(s, g) for s, g, _ in std} | {(r['시도'], r['시군구']) for r in bd} | {('세종', '세종시')}
for r in rd(D + 'unified/by_sigungu.csv'):
    a, g = r['시도'], r['시군구']
    if re.fullmatch(r'\d{4}0', r['시군구코드'] or '') and re.fullmatch('[가-힣]+[시군구]', g or ''):
        if a == UNI: P.add(('광주' if g in GJ else '전남', g))
        elif a in SIDO: P.add((SIDO[a], g))
BY = collections.defaultdict(set)
for s, g in P:
    if g and g not in SIDO and g != UNI: BY[g].add(s)
RX = re.compile('(?<![가-힣])(' + '|'.join(map(re.escape, sorted(BY, key=len, reverse=True))) + ')')
def sidos(t): return {v for k, v in SIDO.items() if k in t} | ({'광주', '전남'} if UNI in t else set())


def find(t):
    S = sidos(t)
    for m in RX.finditer(t):
        c = BY[m[1]]
        if len(c) == 1 and (not S or c <= S): return next(iter(c)), m[1]
        if len(c) > 1 and len(c & S) == 1: return next(iter(c & S)), m[1]


NAMES = collections.defaultdict(set)
for s, g, n in std:
    for k in (full(n), core(s, g, n)):
        if len(k) >= 4 and k not in COMMON: NAMES[k].add((s, g))


def assign(dm, ci, nm):
    for i, t in enumerate((dm, ci, nm), 1):
        f = find(t)
        if f: return i, f
    S = sidos(f'{dm} {ci} {nm}'); t = nm.replace(' ', ''); L = []
    for k, v in NAMES.items():
        if k in t:
            v = [x for x in v if not S or x[0] in S]
            if len(v) == 1: L.append((len(k), k, v[0]))
    return (4, max(L)[2]) if L else (5, None)


# 3. 계약 → 사업
rows = []
with open(D + 'g2b_culture/works.csv', encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f):
        r.pop('corpList', None)
        if r['rgstDt'][:10] <= '2026-12-19': rows.append(r)
cons = collections.defaultdict(dict)
for r in rows:
    u = r['cntrctDtlInfoUrl']; no = re.search('ctrtNo=([^&]+)', u)[1]; ch = int(re.search('ctrtChgOrd=([^&]+)', u)[1])
    cons[no].setdefault(ch, r)
print('줄', len(rows), '쌍', sum(map(len, cons.values())), '계약', len(cons))
SCH = re.compile('학교|대학|교대|캠퍼스|유치원|교육대'); ABB = re.compile(r'[가-힣](?:초|중|고|여중|여고)\s*(?:도서관|체육관|급식|및|,|\s)')
STR = re.compile('리모델링|증축|대수선|개보수|개축|재건축|리뉴얼|환경개선'); NEW = re.compile('건립|신축|조성')


def projects(pan):
    g = {}
    for no in sorted(cons):
        c = cons[no]; r = c[max(c)]; y = int(c[min(c)]['cntrctCnclsDate'][:4])
        m = re.match(r'\[\d+\^[^^]*\^([^^]*)', r['dminsttList'] or ''); dm = m[1] if m else ''; nm, ci = r['cnstwkNm'], r['cntrctInsttNm']
        if any(SCH.search(x) for x in (nm, ci, dm)) or ABB.search(nm) or '작은도서관' in nm: continue
        if pan == '가' and '교육지원청' in ci and '도서관' not in dm: continue
        k = (ci, nm) if r['lngtrmCtnuDivNm'] in ('장기', '계속비') else no
        p = g.setdefault(k, dict(nm=nm, ci=ci, dm=dm, amt=0, y=y, nos=[])); p['amt'] = max(p['amt'], int(float(r['totCntrctAmt'] or 0))); p['y'] = min(p['y'], y); p['nos'].append(no)
    return [p for p in g.values() if 2016 <= p['y'] <= 2026]


# 4. 관 잇기
C = collections.defaultdict(lambda: collections.defaultdict(set))
for s, g, i, n in [(r['시도'], r['시군구'], r['연결id'], r['이름']) for r in bd] + [(s, g, '', n) for s, g, n in std]:
    for k in {full(n), core(s, g, n)}:
        if len(k) >= 4: C[s, g][k].add((i, core(s, g, n)))
T3 = [(k, r['시도'], r['시군구'], r['연결id'][:4] == 'L205', r['연결id'], full(r['이름'])) for r in bd for k in third(r['시도'], r['이름'], r['연결id'][:4] == 'L205')]
cl = lambda t: re.sub(r'[\s()\[\]]', '', t)
TIES = collections.Counter()


def one(e):
    ids = {i for i, _ in e if i}
    return None if len(ids) > 1 or len({c for _, c in e}) > 1 else (ids.pop() if ids else '대장 밖')


def link(p, use3, tie='글자'):
    st, pl = assign(p['dm'], p['ci'], p['nm']); a = cl(p['nm']); al = '|'.join((a, cl(p['dm']), cl(p['ci']))); S = sidos(al); r = None
    if pl:
        E = C[pl]; H = [k for k in E if k in (a if k in COMMON else al)]
    else:
        E = collections.defaultdict(set); pls = collections.defaultdict(set)
        if len(S) == 1:
            for (s, g), d in list(C.items()):
                if s in S:
                    for k, e in d.items():
                        if k not in COMMON and k in al: E[k] |= e; pls[k].add(g)
        H = list(E)
    if H:
        L = max(map(len, H)); B = [k for k in H if len(k) == L]
        if len(B) > 1: TIES[tie] += 1
        k = max(B)
        if len(B) > 1 and tie == '공사명': k = max(B, key=lambda x: (x in a, x))
        if not (len(B) > 1 and tie == '안 이음') and (pl or len(pls[k]) == 1): r = one(E[k])
    if r is None and use3:
        edu = '교육' in al
        H = [(len(k), k, i, f) for k, s, g, e, i, f in T3 if e == edu and k in al and ((s, g) == pl if pl else s in S and (len(S) == 1 or S == {'광주', '전남'}))]
        if H:
            m = max(H)[:2]; X = {(i, f) for *q, i, f in H if tuple(q) == m}
            if len(X) == 1:
                r, f = next(iter(X))
    if use3 and r and r != '대장 밖' and '분관' in p['nm'] and '분관' not in NMF[r]: r = None
    return r


NMF = {r['연결id']: full(r['이름']) for r in bd}
yr = lambda r: int(float(r['사용승인연도'])) if r['사용승인연도'].strip() else 0
OLD = [r for r in bd if 0 < yr(r) <= 1996]; FRESH = [r for r in bd if 2018 <= yr(r) <= 2025 and r['건물 고른 방법'] in ('건물 이름', '주용도')]
W = (('지자체', 'L206'), ('교육청', 'L205'))


def cnt(pop, ids, inn):
    return ' '.join(f"{w} {sum((r['연결id'] in ids) == inn for r in pop if r['연결id'][:4] == c)}/{sum(r['연결id'][:4] == c for r in pop)}" for w, c in W) + f" 합 {sum((r['연결id'] in ids) == inn for r in pop)}/{len(pop)}"


for pan, u3 in (('가', False), ('다', True)):
    Q = projects(pan); big = [p for p in Q if STR.search(p['nm']) and p['amt'] >= 5e8]
    print(f'== {pan}판 사업', len(Q), '큰 고쳐 짓기', len(big), '10억+', sum(p['amt'] >= 1e9 for p in big))
    for tie in ('글자', '공사명', '안 이음'):
        TIES.clear()
        for p in Q: p['b'] = link(p, u3, tie)
        t = TIES[tie]; nb = {p['b'] for p in Q if p['amt'] >= 5e8 and (STR.search(p['nm']) or NEW.search(p['nm']))}; ids = {p['b'] for p in big}
        x = [p for p in big if p['b'] in {r['연결id'] for r in OLD}]
        print(f' [같은 길이면 {tie}] 겹친 사업 {t} | 옛 관 안 이어짐', cnt(OLD, ids, False), f'(이어진 {len(x)}사업·{len({p["b"] for p in x})}관) | 새 관 이어짐', cnt(FRESH, nb, True), '| 아무 계약', cnt(FRESH, {p['b'] for p in Q}, True))
        if pan == '다' and tie == '글자':
            f = {r['계약번호'] for r in rd(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lab/board/P035/P035_옛관_이어진사업.csv'))}
            print('  앞 명단과 차이', f ^ {';'.join(sorted(p['nos'])) for p in x})
