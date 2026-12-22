# 검증원 5 — C072-04·05·06 을 정의_1521·1621.md, P067 정의_1321.md 만 보고 다시 셈 (2026-12-22). 원천 공개.
# 쓰는 법: python3 code/검증_P072_1621_검증원5.py <culture-files/data> [--표본]  (표본은 책 제목이 찍히므로 화면으로만)
import csv, gzip, io, re, sys, html, statistics as st, unicodedata as U
from collections import defaultdict
from scipy.stats import beta
D = sys.argv[1]
G = ['3049536', '15061735', '15073975', '15005090', '15074536', '15073852', '3049525']
GN = dict(zip(G, ['대구광역시립%s도서관' % x for x in '북부 두류 달성 수성 남부 동부 서부'.split()]))
rd = lambda n: list(csv.DictReader(io.TextIOWrapper(gzip.open(f'{D}/{n}/latest.csv.gz'), encoding='utf-8-sig', newline='')))
al = lambda s: ''.join(c for c in s if c.isalnum())
base = lambda s: U.normalize('NFKC', html.unescape(s)).lower()
strict = lambda s: al(base(s)) or s.strip()
def paren(s):
    while True:
        t = re.sub(r'[(\[{][^()\[\]{}]*[)\]}]', ' ', s)
        if t == s: return re.sub(r'[(\[{].*$', '', s)
        s = t
ED = re.compile(r'((전면|최신|완전|수정|증보|확대|개정)\s*)*(개정|증보|수정|확장|보급|양장|특별|리커버|초|제?\s*\d+)\s*(증보)?\s*판|양장본?|hardcover|리커버(\s*에디션)?|스페셜\s*에디션|\d+\s*주년\s*(기념)?\s*(특별)?\s*(판|에디션)|큰\s*글(자|씨)?\s*(도서|책)')
def tkey(s):
    t = re.sub(r'^(\s*\[[^\]]*\])+', '', base(s))
    t = re.sub(r'[(\[{]\s*(제?\s*\d{1,3}\s*권?|[상중하]권?)\s*[)\]}]', r' \1 ', t)
    t = paren(t)
    m = re.search(r'(?<!\d):|:(?!\d)|\s[-–—~|=]\s', t)
    if m and len(al(t[:m.start()])) >= 2:
        q = re.match(r'^\s*(\d{1,3})\s*권?\s*$', t[m.end():]); t = t[:m.start()] + (' ' + q[1] if q else '')
    t = ED.sub(' ', t)
    return al(re.sub(r'(\d+)\s*권', r'\1', t)) or strict(s)
def pkey(s):
    t = al(re.sub(r'주식회사|도서출판', '', paren(base(s))))
    return re.sub(r'출판사$', '', t) or strict(s)
VOL = re.compile(r'\.\s*(?:제|v\.?|vol\.?|part\.?)?\s*(\d{1,3}|[상중하])\s*(?:권)?\s*(?:[,:].*)?$', re.I)
def trim(s):
    m = VOL.search(s); v = ''
    if m: s, v = s[:m.start()], m[1]
    return re.sub(r'=.*?(?= : )|=.*$', '', s), v
def nkey(s):
    t, v = trim(s); k = tkey(t)
    if v:
        v = v.lstrip('0') or '0'
        if not (re.search(r'(\d+)$', k)[1].lstrip('0') == v if v.isdigit() and re.search(r'\d+$', k) else k.endswith(v)): k += v
    return k
req = [r for r in rd('15089207') if r['서명'].strip() and not re.match(r'^\s*\[[^\]]*취소[^\]]*\]', r['서명'])]
for r in req: r['k'] = (tkey(r['서명']), pkey(r['출판사']))
byl = defaultdict(list)
for r in req: byl[r['도서관명']].append(r)
RK = {g: {r['k'] for r in byl[GN[g]]} for g in G}
new = []
for gi, g in enumerate(G):
    for i, r in enumerate(rd(g)):
        if not r['서명'].strip() or re.search('녹화자료|녹음자료|전자자료', r['서명']): continue
        r.update(g=g, gi=gi, i=i, k=(nkey(r['서명']), pkey(r['발행자']))); r['x'] = r['k'] in RK[g]; new.append(r)
NK = {g: {r['k'] for r in new if r['g'] == g} for g in G}
print('신청 줄', len(req), '신착', len(new), '이음', sum(r['x'] for r in new))
# ---- C072-06
yr = lambda r: (lambda m: int(m[0]) if m and 1900 <= int(m[0]) <= 2026 else None)(re.search(r'\d{4}', r['발행년']))
ok = [(yr(r), r) for r in new if yr(r)]; print('못 읽음', len(new) - len(ok))
def yy(x): a = [y for y, _ in x]; return len(a), st.median(a), sum(y >= 2025 for y in a), 100*sum(y >= 2025 for y in a)/len(a), sum(y == 2026 for y in a), 100*sum(y == 2026 for y in a)/len(a)
A, B = [z for z in ok if z[1]['x']], [z for z in ok if not z[1]['x']]
print('이어짐', yy(A)); print('안 이어짐', yy(B))
print('관마다 차', sorted(round(yy([z for z in A if z[1]['g'] == g])[3] - yy([z for z in B if z[1]['g'] == g])[3], 2) for g in G))
print('관마다 차(2026만)', sorted(round(yy([z for z in A if z[1]['g'] == g])[5] - yy([z for z in B if z[1]['g'] == g])[5], 2) for g in G))
# ---- C072-05
def back(ms, t):
    n = h = 0; fl = 0.; c42 = []; own = []
    for g in G:
        q = {r['k'] for r in byl[GN[g]] if r['신청일자'][:7] in ms}
        if not q: continue
        a = len(q & NK[g]); o = [100*len(q & NK[x])/len(q) for x in G if x != g]
        n += len(q); h += a; fl += len(q)*sum(o)/6; c42 += o; own.append((round(100*a/len(q), 2), round(100*a/len(q) - st.median(o), 2)))
    print(t, f'{h}/{n}', round(100*h/n, 2), '바닥 합', round(fl/n, 2), '쌍', len(c42), round(min(c42), 2), round(st.median(c42), 2), round(max(c42), 2), '관마다 (자기, 자기-다른 여섯 가운데)', sorted(own))
back({'2026-07'}, '7월'); back({'2026-03', '2026-04', '2026-05', '2026-06'}, '3~6월')
for m in '3456 8 9'.replace(' ', ''): back({'2026-0' + m}, m + '월')
for m in ('2025-06', '2025-07', '2025-08', '2025-12'): back({m}, m)
# ---- C072-04
un = sorted((r for r in new if not r['x']), key=lambda r: (r['gi'], r['등록번호'], r['i']))
def au(s):
    s = re.sub(r'\([^)]*\)|\[[^\]]*\]', ' ', re.split(r'[;,/·]', s)[0])
    # 대괄호도 지우고 소문자로 해야 911(소문자 안 하면 910) — 정의 글에는 안 적힘
    a = al(re.sub(r'지은이|글쓴이|저자|원작|지음|글|저|그림|엮음|편|:', '', s)).lower(); return a if len(a) >= 2 else ''
big = lambda s: (lambda t: {t[i:i+2] for i in range(len(t)-1)})(al(U.normalize('NFKC', s).lower()))
def sim(a, b):
    if not a or not b: return (0, 0)
    c = len(a & b); return c/min(len(a), len(b)), 2*c/(len(a)+len(b))
IX = defaultdict(lambda: defaultdict(list))
for g in G:
    for r in byl[GN[g]]: r['B'] = big(r['서명']); IX[g][au(r['저자'])].append(r)
def cand(r):
    a = au(r['저자'])
    if not a: return []
    v = (big(r['서명']), big(trim(r['서명'])[0]))
    o = [(max(sim(x, q['B']) for x in v), q) for q in IX[r['g']].get(a, [])]
    return sorted((z for z in o if z[0][0] >= .8), key=lambda z: z[0], reverse=True)
C = [r for r in un if cand(r)]; M, N = len(C), len(un); print('모집단', N, '후보', M)
def cp(k, n): return (beta.ppf(.025, k, n-k+1) if k else 0, beta.ppf(.975, k+1, n-k))
for k in (19, 22, 23, 26): l, h = cp(k, 50); print('표본 나', k, [round(x, 1) for x in (M*k/50, M*l, M*h)], [round(100*(len(new)-N+x)/len(new), 2) for x in (M*k/50, M*l, M*h)])
print('표본 가 1/50', [round(100*x, 2) for x in cp(1, 50)])
if '--표본' in sys.argv:
    for i in range(50):
        r = C[int((i+.5)*M/50)]; print(f"\n[나{i+1}] {r['서명']} | {r['저자']} | {r['발행자']} | {r['발행년']}")
        seen = set()
        for z, q in cand(r):
            t = (q['서명'], q['저자'], q['출판사'])
            if t not in seen and (len(seen) < 6 or set(re.findall(r'\d+', trim(r['서명'])[1])) & set(re.findall(r'\d+', q['서명']))): seen.add(t); print('    ', round(z[0], 2), ' | '.join(t), q['신청일자'])
    for i in range(50):
        r = un[int((i+.5)*N/50)]; v = (big(r['서명']), big(trim(r['서명'])[0]))
        print(f"\n[가{i+1}]{'*' if cand(r) else ''} {r['서명']} | {r['저자']} | {r['발행자']} | {r['발행년']}")
        o = sorted(((max(sim(x, q['B']) for x in v), j) for j, q in enumerate(byl[GN[r['g']]])), reverse=True); seen = set()
        for z, j in o:
            q = byl[GN[r['g']]][j]; t = (q['서명'], q['저자'], q['출판사'])
            if t not in seen: seen.add(t); print('    ', round(z[0], 2), ' | '.join(t))
            if len(seen) == 3: break
    # 후보 표본에서 저자 칸을 안 보고, 같은 관 신청 가운데 서명이 비슷하고(0.7) 권차 숫자가 같은 것 — 저자 표기가 달라 후보 짝에 안 뜬 같은 책 찾기
    for i in range(50):
        r = C[int((i+.5)*M/50)]; t, vv = trim(r['서명'])
        if vv.isdigit():
            b = [big(t), big(re.sub(r'\([^)]*\)', '', t))]
            s = {(q['서명'], q['저자'], q['출판사']) for q in byl[GN[r['g']]] if max(sim(x, q['B'])[0] for x in b) >= .7 and vv.lstrip('0') in [x.lstrip('0') for x in re.findall(r'\d+', q['서명'])]}
            if s: print(f'[권차 나{i+1}]', r['서명'], '→', sorted(s)[:4])
