"""P133 문지기: 퀸즐랜드 분관의 다음 해 여는 시간 줄어듦. 정의는 출품/시연/여는-시간-줄-분관/시험.md
쓰기: python3 code/P133_문지기_1223_1321.py [자료 폴더]"""
import csv, gzip, re, sys, hashlib, math
from collections import Counter, defaultdict
D = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data/data/intl/au-queensland-libraries-2010-2025'
YS = [f'{y}-{(y+1)%100:02d}' for y in range(2010, 2025)]
ALIAS = len(sys.argv) > 3 and sys.argv[3] == '이름맞춤'   # 결과를 본 뒤 손으로 이은 이름(타운즈빌·Ormeau), 판정에는 안 씀
COVID = {'2019-20', '2020-21', '2021-22'}

def num(s):
    s = s.strip().rstrip('.')
    m = re.fullmatch(r'(\d+):(\d\d)(?::\d\d)?', s)
    if m: v = int(m[1]) + int(m[2]) / 60
    else:
        try: v = float(s)
        except ValueError: return None
    return v if v > 0 else None

def ckey(s):
    return ''.join(w for w in re.findall(r'[a-z0-9]+', s.lower())
                   if w not in {'council','shire','regional','city','town','aboriginal','island'})
def bkey(s):
    if ALIAS: s = re.sub(r'(?i)citylibraries', '', s); s = re.sub(r'(?i)ormeau.*', 'ormeau', s)
    return ''.join(w for w in re.findall(r'[a-z0-9]+', s.lower())
                   if w not in {'library','libraries','branch','the'})

T, info = {}, {}
for y in YS:
    r = list(csv.reader(gzip.open(f'{D}/branch_{y}.csv.gz', 'rt', encoding='utf-8-sig')))
    h = [x.strip().lower() for x in r[0]]
    ih = next(i for i, x in enumerate(h) if x in ('hours open per week', 'branch opening hours per week'))
    mob = [i for i, x in enumerate(h) if x.startswith('mobile')]
    d, nm, dup, blank = {}, 0, 0, 0
    for x in r[1:]:
        if 'mobile' in x[2].lower() or any(num(x[i]) for i in mob): nm += 1; continue
        k = (ckey(x[0]), bkey(x[2])); v = num(x[ih])
        if k in d: dup += 1; continue
        d[k] = (v, x[0].strip(), x[2].strip(), x[1].strip()); blank += v is None
    T[y] = d; info[y] = (len(r)-1, nm, dup, blank, len(d))
print('해 | 줄 | 이동 | 열쇠 겹침 | 시간 없음 | 고정 분관')
for y in YS: print(y, *info[y])

def link(a, b):
    A, B = T[a], T[b]
    L = {k: k for k in A if k in B}
    ca, cb = Counter(k[1] for k in A), Counter(k[1] for k in B)
    left = {k[1]: k for k in B if k not in A}
    for k in A:
        if k not in L and k[1] in left and ca[k[1]] == 1 == cb[k[1]]: L[k] = left[k[1]]
    return L

L = {}; P = {}   # P[i]: 앞 해 열쇠 -> (앞, 뒤, 뒤 열쇠)
for i in range(14):
    L[i] = link(YS[i], YS[i+1])
    P[i] = {k: (T[YS[i]][k][0], T[YS[i+1]][m][0], m) for k, m in L[i].items()
            if T[YS[i]][k][0] and T[YS[i+1]][m][0]}
# 둘째 인자(결과를 본 뒤 더한 흔들어 보기, 판정에는 안 씀): 기본 / 작아짐 / 1시간이상 / 10%이상
MODE = sys.argv[2] if len(sys.argv) > 2 else '기본'
cut = {'기본': lambda a, b: a - b > 1 + 1e-9, '작아짐': lambda a, b: a - b > 1e-9,
       '1시간이상': lambda a, b: a - b >= 1 - 1e-9, '10%이상': lambda a, b: a - b >= .1*a - 1e-9}[MODE]
Dn = {i: {k for k, (a, b, _) in P[i].items() if cut(a, b)} for i in P}
print('\n넘김 | 앞 고정·시간있음 | 안 이어짐 | 이어졌으나 뒤 시간 없음 | 짝 | 준 것 | % | 지자체 수 | 는 것 | 같음 || 조금이라도/1시간이상/10%이상 | 다음해 되돌아옴')
for i in P:
    base = [k for k in T[YS[i]] if T[YS[i]][k][0]]
    un = [k for k in base if k not in L[i]]
    al = [sum(f(a, b) for a, b, _ in P[i].values()) for f in
          (lambda a, b: a - b > 1e-9, lambda a, b: a - b >= 1 - 1e-9, lambda a, b: a - b >= .1*a - 1e-9)]
    back = sum(1 for k in Dn[i] if i+1 in P and P[i][k][2] in P[i+1] and abs(P[i+1][P[i][k][2]][1]-P[i][k][0]) < .01)
    c = 'C' if {YS[i], YS[i+1]} & COVID else ' '
    print(c, YS[i], '→', YS[i+1], len(base), len(un), len(base)-len(un)-len(P[i]), len(P[i]), len(Dn[i]),
          f'{100*len(Dn[i])/len(P[i]):.1f}', len({k[0] for k in Dn[i]}),
          sum(b-a > 1e-9 for a, b, _ in P[i].values()), sum(abs(a-b) < 1e-9 for a, b, _ in P[i].values()), '||', *al, '|', back)

def scores(i):
    """넘김 i 의 후보마다 다섯 점수. i-1 넘김까지만 본다."""
    prev = {}      # i 해 열쇠 -> 앞 넘김의 (앞, 뒤)
    if i: prev = {m: (a, b) for a, b, m in P[i-1].values()}
    dn, n = Counter(), Counter()
    for j in range(i):
        for k, (a, b, m) in P[j].items(): n[m[0]] += 1; dn[m[0]] += cut(a, b)
    r0 = sum(dn.values())/max(1, sum(n.values()))
    S = {}
    for k, (a, b, m) in P[i].items():
        oth = [cut(*x) for q, x in prev.items() if q[0] == k[0] and q != k]
        S[k] = (max(0, prev[k][0]-prev[k][1]) if k in prev else 0, sum(oth)/len(oth) if oth else 0, a, -a, (dn[k[0]]+10*r0)/(n[k[0]]+10))
    return S
NM = ['①지난해 준 곳', '②같은 지자체', '③오래 여는 곳', '④짧게 여는 곳', '⑤지자체 버릇']
def run(idx, title):
    N = sum(len(P[i]) for i in idx); A = sum(len(Dn[i]) for i in idx)
    pick = sum(math.ceil(len(P[i])/10-1e-9) for i in idx); best = sum(min(len(Dn[i]), math.ceil(len(P[i])/10-1e-9)) for i in idx)
    dec = len({(i, k[0]) for i in idx for k in Dn[i]})
    print(f'\n[{title}] 짝 {N} 정답 {A} ({100*A/N:.1f}%) 결정(지자체×해) {dec} 짚음 {pick} 가장 좋을 때 {best} ({100*best/pick:.1f}%)')
    for s in range(5):
        hit = []; pos = 0
        for i in idx:
            S = scores(i); n = math.ceil(len(P[i])/10-1e-9)
            o = sorted(S, key=lambda k: (-S[k][s], hashlib.sha256(f'P133|{YS[i]}|{k[0]}|{k[1]}'.encode()).hexdigest()))[:n]
            hit.append(sum(k in Dn[i] for k in o)); pos += sum(S[k][s] > 0 for k in o)
        print('  ', NM[s], sum(hit), f'{100*sum(hit)/pick:.1f}%', hit, '점수>0', pos)
    c = Counter((YS[i+1], k[0]) for i in idx for k in Dn[i]); print('   큰 묶음', c.most_common(6))
run([12, 13], '시험 몫'); run(range(1, 8), '익히는 몫(첫 넘김은 앞 값이 없어 뺌)'); run([8, 9, 10, 11], '코로나 해')
print('\n시험 몫에서 안 이어진 앞 해 분관과, 다음 해에만 있는 분관')
for i in (12, 13):
    used = set(L[i].values())
    print(YS[i], [T[YS[i]][k][1:3] for k in T[YS[i]] if T[YS[i]][k][0] and k not in L[i]], '\n   새:', [T[YS[i+1]][k][1:3] for k in T[YS[i+1]] if k not in used])
print('\n시험 몫에서 준 분관')
for i in (12, 13):
    for k in sorted(Dn[i]): print(YS[i+1], T[YS[i]][k][1], '|', T[YS[i]][k][2], P[i][k][:2])
print('\n끝 0 이 사라진 꼴(앞 해 값 = 뒤 해 값 × 10)과 그다음 해 되돌아온 수')
for i in P:
    z = [k for k, (a, b, m) in P[i].items() if abs(a - 10*b) < 1e-9]
    r = sum(1 for k in z if i+1 in P and P[i][k][2] in P[i+1] and abs(P[i+1][P[i][k][2]][1] - P[i][k][0]) < 1e-9)
    if z: print(YS[i], '→', YS[i+1], len(z), '그 가운데 준 것으로 센', sum(k in Dn[i] for k in z), '다음 해 앞 값 그대로', r)
print('시간 값(고정 분관)이 10의 배수(10~90)인 분관 수와 1~9 인 분관 수')
for y in YS:
    v = [x[0] for x in T[y].values() if x[0]]
    print(y, sum(a in range(10, 100, 10) for a in v), sum(a < 10 for a in v))
print('분관 이름이 빈 줄 / 그 가운데 나머지 칸(4째부터)도 모두 빈 줄')
for y in YS:
    r = list(csv.reader(gzip.open(f'{D}/branch_{y}.csv.gz', 'rt', encoding='utf-8-sig')))[1:]
    e = [x for x in r if not x[2].strip()]
    if e: print(y, len(e), sum(not any(c.strip() for c in x[3:]) for x in e), '빼면', len(r)-len(e))
