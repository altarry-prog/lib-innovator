#!/usr/bin/env python3
"""P067 검증(검증원-6): 정의_1321.md 만 보고 새로 짠 재계산.
쓰기: 검증_1321_067.py <latest.csv.gz> <관갈래.csv> <총람 list.csv> [묶음 표본을 쓸 파일(저장소 밖)]"""
import csv, gzip, html, io, math, random, re, sys, unicodedata
from collections import Counter, defaultdict

def base(s): return unicodedata.normalize('NFKC', html.unescape(s)).lower()
def al(s): return ''.join(c for c in s if c.isalnum())
def strict(s): return al(base(s)) or s.strip()

R1 = re.compile(r'^(\s*\[[^\]]*\])+')
R2 = re.compile(r'[(\[{]\s*(제?\s*\d{1,3}\s*권?|[상중하]권?)\s*[)\]}]')
R3 = re.compile(r'[(\[{][^()\[\]{}]*[)\]}]')
R3b = re.compile(r'[(\[{].*$')
R4 = re.compile(r'(?<!\d):|:(?!\d)|\s[-–—~|=]\s')
R4b = re.compile(r'^\s*\d{1,3}\s*권?\s*$')
R5 = re.compile(r'((전면|최신|완전|수정|증보|확대|개정)\s*)*(개정|증보|수정|확장|보급|양장|특별|리커버|초|제?\s*\d+)\s*(증보)?\s*판|양장본?|hardcover|리커버(\s*에디션)?|스페셜\s*에디션|\d+\s*주년\s*(기념)?\s*(특별)?\s*(판|에디션)|큰\s*글(자|씨)?\s*(도서|책)')
R6 = re.compile(r'(\d+)\s*권')
W = [re.compile(r'[\s.,~\-]*(세트|전집)\s*$'), re.compile(r'[\s.,~\-]*(제\s*)?\d{1,3}\s*(권|편|호|부|집|화)?\s*$'), re.compile(r'[\s.,]+[상중하]권?\s*$')]

def unbr(s):
    while True:
        t = R3.sub(' ', s)
        if t == s: break
        s = t
    return R3b.sub('', s)

def to5(s):
    s = R2.sub(r' \1 ', R1.sub('', base(s)))
    s = unbr(s)
    m = R4.search(s)
    if m and len(al(s[:m.start()])) >= 2:
        a, b = s[:m.start()], s[m.end():]
        s = a + ' ' + re.search(r'\d+', b).group() if R4b.match(b) else a
    return R5.sub('', s)

def mid(s): return al(R6.sub(r'\1', to5(s))) or strict(s)
def mid_vol(s):
    """민감도: 부제와 함께 잘려 나간 권차(뒤토막 맨 앞·맨 끝의 1~3자리 수, 뒤토막 맨 앞·맨 끝에 홀로 선 상중하)를 되붙인다. 정의에 없는 덧셈."""
    t = unbr(R2.sub(r' \1 ', R1.sub('', base(s))))
    m = R4.search(t); k = mid(s)
    if not m or len(al(t[:m.start()])) < 2 or R4b.match(t[m.end():]): return k
    b = t[m.end():].strip()
    v = re.match(r'(\d{1,3})(?=\s*권?(?:[\s.\-:,]|$))', b) or re.search(r'(?:^|[\s.\-:,])(\d{1,3})\s*권?$', b) \
        or re.match(r'([상중하])권?(?=[\s.\-:,]|$)', b) or re.search(r'[\s.\-:,]([상중하])권?$', b)
    return k + v.group(1) if v else k
def wide(s):
    t = to5(s)
    while True:
        u = t
        for r in W: u = r.sub('', u)
        if u == t: break
        t = u
    return al(t) or mid(s)
def pub(s):
    t = al(re.sub('주식회사|도서출판', '', unbr(base(s))))
    return re.sub('출판사$', '', t) or strict(s)

def stat(keys, libs):
    n = len(keys); c = Counter(keys); pr = set(zip(libs, keys)); g = Counter(k for _, k in pr)
    B, M = len(c), len(pr); v = sorted(c.values(), reverse=True)
    top = lambda p: sum(v[:math.ceil(B * p)]) / n * 100
    one = sum(x == 1 for x in v); g2 = sum(x >= 2 for x in g.values()); g5 = sum(x >= 5 for x in g.values())
    return dict(n=n, B=B, g2=g2, p2=g2/B*100, g5=g5, p5=g5/B*100, k1=math.ceil(B*.01), t1=top(.01), t10=top(.1),
                one=one, oneB=one/B*100, oneN=one/n*100, first=B/n*100, cross=M-B, crossP=(M-B)/n*100, rep=n-M, repP=(n-M)/n*100)
def show(d): return ' '.join(f'{k}={v:.2f}' if isinstance(v, float) else f'{k}={v}' for k, v in d.items())

def main():
    raw = gzip.open(sys.argv[1], 'rb').read().decode('utf-8-sig')
    rows = list(csv.DictReader(io.StringIO(raw)))
    days = [r['신청일자'] for r in rows]
    print('줄', len(rows), '관', len({r['도서관명'] for r in rows}), min(days), max(days))
    blank = [r for r in rows if not r['서명'].strip()]
    canc = [r for r in rows if re.match(r'^\s*\[[^\]]*취소[^\]]*\]', r['서명'])]
    print('빈칸', len(blank), '취소', len(canc))
    x = {id(r) for r in blank + canc}
    rows = [r for r in rows if id(r) not in x]; print('대상', len(rows))
    names = list(csv.DictReader(open(sys.argv[2], encoding='utf-8-sig')))
    P = {r['도서관명'] for r in names if r['갈래'] == '공공'}
    print('명단', len(names), '공공', len(P), Counter(r['근거'] for r in names if r['갈래'] == '공공'),
          '이름 차집합', len({r['도서관명'] for r in rows} ^ {r['도서관명'] for r in names}))
    ch = list(csv.reader(open(sys.argv[3], encoding='utf-8-sig')))
    print('총람 줄', len(ch)-1, '대구', sum(r[ch[0].index('sggCd')].startswith('27') for r in ch[1:]))
    pc = {p: pub(p) for p in {r['출판사'] for r in rows}}; ps = {p: strict(p) for p in pc}
    ts = {t: (strict(t), mid(t), wide(t)) for t in {r['서명'] for r in rows}}
    Y = defaultdict(list)
    for r in rows:
        if r['도서관명'] in P:
            a, b, c = ts[r['서명']]
            r['k'] = (a+'\t'+ps[r['출판사']], b+'\t'+pc[r['출판사']], c+'\t'+pc[r['출판사']])
            Y[r['신청일자'][:4]].append(r)
    for y in sorted(Y):
        L = [r['도서관명'] for r in Y[y]]
        print('==', y, '관', len(set(L)))
        for i, nm in enumerate(('엄격', '가운데', '넓은')):
            print('  ', nm, show(stat([r['k'][i] for r in Y[y]], L)))
    yy = [str(y) for y in range(2020, 2026)]
    mv = {t: mid_vol(t) for t in ts}
    for y in yy:
        ks = [mv[r['서명']] + '\t' + pc[r['출판사']] for r in Y[y]]
        print('  권차 되붙인 가운데', y, '바뀐 줄', sum(a != r['k'][1] for a, r in zip(ks, Y[y])), show(stat(ks, [r['도서관명'] for r in Y[y]])))
    S = set.intersection(*[{r['도서관명'] for r in Y[y]} for y in yy]); print('여섯 해 모두', len(S))
    pool = {y: [(r['k'][1], r['도서관명']) for r in Y[y] if r['도서관명'] in S] for y in yy}
    m = min(map(len, pool.values())); print('최소', m, {y: len(p) for y, p in pool.items()})
    for y in yy:
        d = stat(*zip(*pool[y])); print('  안 맞춤', y, f"{d['p2']:.2f} {d['t1']:.2f}")
    for seed in (67, 1, 2, 3) if '--빠르게' not in sys.argv else ():
        rng = random.Random(seed)
        for y in yy:
            q = [stat(*zip(*rng.sample(pool[y], m))) for _ in range(50)]
            a = [d['p2'] for d in q]; b = [d['t1'] for d in q]
            print('  씨앗', seed, y, f'2관+ {sum(a)/50:.5f} ({min(a):.2f}~{max(a):.2f}) 상위1% {sum(b)/50:.5f} ({min(b):.2f}~{max(b):.2f})')
    if len(sys.argv) > 4 and sys.argv[4] != '--빠르게':
        for tag, src in (('공공 2020-2025', [r for y in yy for r in Y[y]]),):
            G = defaultdict(lambda: defaultdict(Counter))
            for r in src: G[r['k'][1]][r['k'][0]][(r['서명'], r['저자'], r['출판사'])] += 1
            multi = sorted(k for k in G if len(G[k]) >= 2)
            print(tag, '엄격 열쇠 둘 이상을 묶은 가운데 묶음', len(multi), '/', len(G))
            with open(sys.argv[4], 'w') as f:
                for j, k in enumerate(random.Random(6701).sample(multi, 40), 1):
                    f.write(f'#{j}\n')
                    for sk in G[k]:
                        (t, c), = G[k][sk].most_common(1); f.write(f'   {sum(G[k][sk].values())} | ' + ' | '.join(t) + '\n')
if __name__ == '__main__': main()
