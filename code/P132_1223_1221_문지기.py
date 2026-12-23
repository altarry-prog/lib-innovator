"""P132 「이 책은 몇 번 서가」 문지기. 시험 글: 출품/시연/이-책은-몇-번-서가/시험.md
쓰는 법: python3 code/P132_1223_1221_문지기.py <culture-files 사본>  (git show 로 읽음, 개수·비율만 찍음)"""
import csv, gzip, io, math, re, subprocess, sys
from collections import Counter, defaultdict
R = sys.argv[1]
def load(i):
    b = subprocess.run(['git', '-C', R, 'show', f'HEAD:data/{i}/latest.csv.gz'], capture_output=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(gzip.decompress(b).decode('utf-8-sig'))))
NUM = re.compile(r'(?<![\d.])(\d{3})(?:\.\d+)*-')
def title(s):  # 같은 책 열쇠: [자료 꼴]·= 뒤·: 뒤(부제) 떼고 글자만
    s = re.sub(r'\[[^\]]*\]', '', s); s = re.split(r'\s*=\s*', s)[0]
    m = re.split(r'\s:\s', s)[0]
    v = re.search(r'\.\s*(\d+)', m); vol = v.group(1) if v else ''
    ser = re.split(r'\.\s*\d+', m)[0]
    ser = re.sub(r'^\([^)]*\)', '', ser) or ser
    n = lambda t: re.sub(r'[\W_]+', '', t).lower()
    return n(ser), vol
def author(s):
    s = re.split(r'[;,:]', re.sub(r'[\[\(][^\]\)]*[\]\)]', '', s or ''))[0]
    s = re.sub(r'\s*(지음|지은이|글|그림|저|엮음|쓰고.*|원작|글·그림|글\s*그림|편저|공저|지은|감수|옮김)\.?\s*$', '', s.strip())
    return re.sub(r'\s+', '', re.sub(r'\s*(지음|글)\s*$', '', s))
def pub(s): return re.sub(r'\(.*?\)|[\W_]+|주식회사', '', s or '')
def books(i):
    out = []; c = Counter()
    for r in load(i):
        c['줄'] += 1
        g = r['청구기호'] or ''; t = r['서명'] or ''
        if re.search('DVD|비디오|전자자료|CD', g + t): c['자료꼴'] += 1; continue
        m = NUM.search(g)
        if not m: c['번호 못 읽음'] += 1; continue
        if not re.search('[가-힣]', t): c['한글 없음'] += 1; continue
        y = re.search(r'(?:19|20)\d\d', r.get('발행년') or r.get('출판연도') or '')
        if not y: c['해 없음'] += 1; continue
        ser, vol = title(t)
        if not ser: continue
        out.append(dict(ser=ser, vol=vol, au=author(r['저자']), pub=pub(r.get('발행자') or r.get('출판사')), y=int(y.group()), k=m.group(1), t=re.sub(r'\[[^\]]*\]', '', t)))
    print(i, dict(c), '남음', len(out)); return out
H = books('3075601'); O = {i: books(i) for i in ('15099803', '15048864', '15005090', '15061735', '3049536')}
mode = lambda L: min(Counter(L).items(), key=lambda x: (-x[1], x[0]))[0]
# 천장: 같은 책(묶음 이름·권차·첫 지은이·발행년) — 한 묶음 한 번
def idx(B):
    d = defaultdict(list)
    for b in B: d[(b['ser'], b['vol'], b['au'], b['y'])].append(b['k'])
    return {k: mode(v) for k, v in d.items()}
hi = idx(H); allo = [b for L in O.values() for b in L]
def ceil(A, B, f=lambda k: True):
    s = {}
    for k in sorted(A.keys() & B.keys()):
        if f(k): s.setdefault(k[0], (A[k], B[k]))
    n = len(s); a = sum(x == y for x, y in s.values()); a1 = sum(x[0] == y[0] for x, y in s.values())
    return n, a, round(100*a/n, 1) if n else None, '첫 자리', round(100*a1/n, 1) if n else None
print('천장 해운대-다른 곳 모두', ceil(hi, idx(allo)))
print('  2025·26 발행만', ceil(hi, idx(allo), lambda k: k[3] >= 2025))
for i, L in O.items(): print('  해운대-', i, ceil(hi, idx(L)))
print('  강서-대구 넷', ceil(idx(O['15099803']), idx([b for i, L in O.items() if i != '15099803' for b in L])))
# 나눔
tr = [b for b in H + allo if b['y'] <= 2024]
trs = {b['ser'] for b in tr}; os_ = {b['ser'] for b in allo}
te = {}; c = Counter()
for b in sorted((b for b in H if b['y'] >= 2025), key=lambda b: (b['ser'], b['vol'], b['y'], b['au'], b['k'])):
    if b['ser'] in te: continue
    if b['ser'] in trs: c['이어진 묶음 줄'] += 1; continue
    if b['ser'] in os_: c['다른 곳에 있음 줄'] += 1; continue
    te[b['ser']] = b
T = list(te.values()); print('익힘', len(tr), '시험 몫 뺀 것', dict(c), '맡길 책', len(T), Counter(b['y'] for b in T))
print('  맡길 책의 번호 상위', Counter(b['k'] for b in T).most_common(5))
# 쉬운 방법
A = defaultdict(list); P = defaultdict(list)
for b in tr:
    if b['au']: A[b['au']].append(b['k'])
    P[b['pub']].append(b['k'])
G = mode([b['k'] for b in tr])
def m1(b):
    if b['au'] in A: return mode(A[b['au']]), '지은이'
    if b['pub'] in P: return mode(P[b['pub']]), '출판사'
    return G, '전체'
def grams(t): t = re.sub(r'[\W_]+', '', t).lower(); return Counter(t[i:i+2] for i in range(len(t)-1))
df = Counter(g for b in tr for g in grams(b['t'])); N = len(tr)
def vec(t):
    v = {g: n*math.log((N+1)/(df[g]+1)) for g, n in grams(t).items()}; z = math.sqrt(sum(x*x for x in v.values())) or 1
    return {g: x/z for g, x in v.items()}
inv = defaultdict(list)
for j, b in enumerate(tr):
    for g, x in vec(b['t']).items(): inv[g].append((j, x))
def m2(b):
    s = defaultdict(float)
    for g, x in vec(b['t']).items():
        for j, y in inv.get(g, ()): s[j] += x*y
    v = defaultdict(float)
    for j, x in sorted(s.items(), key=lambda q: (-q[1], q[0]))[:5]: v[tr[j]['k']] += x
    return min(v.items(), key=lambda q: (-q[1], q[0]))[0] if v else G
n = len(T); r1 = [m1(b) for b in T]; r2 = [m2(b) for b in T]
pc = lambda a: f'{a}/{n} = {100*a/n:.1f}%'
print('가장 흔한 번호', G, pc(sum(b['k'] == G for b in T)))
print('쉬운1', pc(sum(b['k'] == p for b, (p, _) in zip(T, r1))), {w: (sum(x == w for _, x in r1), sum(x == w and b['k'] == p for b, (p, x) in zip(T, r1))) for w in ('지은이', '출판사', '전체')})
print('쉬운2', pc(sum(b['k'] == p for b, p in zip(T, r2))))
print('첫 자리만: 쉬운1', pc(sum(b['k'][0] == p[0] for b, (p, _) in zip(T, r1))), '쉬운2', pc(sum(b['k'][0] == p[0] for b, p in zip(T, r2))))
both = [(b, p) for b, (p, _), q in zip(T, r1, r2) if p == q]
print('(참고) 두 방법이 같은 책', len(both), '그중 맞음', sum(b['k'] == p for b, p in both))
