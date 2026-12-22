# Actions 에서 돌리지 말 것 — 비공개로 옮긴 국가도서관통계에서 나온 수를 화면에 찍는다.
"""검증원 3 — C069-16·17·18 을 정의 글과 원천만 보고 다시 계산 (2026-12-22 16:21 바퀴)
쓰기: python3 code/검증_P069_1621_검증원3.py <총람 사본 폴더> <libsta 폴더> [gov-lib-data 폴더]
"""
import csv, glob, os, random, re, sys
from collections import Counter, defaultdict
CH, LS = sys.argv[1], sys.argv[2]
GOV = sys.argv[3] if len(sys.argv) > 3 else '/home/claude/gov-lib-data'
LAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lab', 'board', 'P069')
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))

# ---- 자치법규: 204곳과 한도 78곳
BAN = '작은 장난감 사립 기증 위탁 이동 학교 점자 장애 사용료 수수료 대출 명예 재활용 사람책 일부개정조례'.split()
TIT = re.compile('명칭|위치|휴관|개관|대출|이용|열람|기능|업무|설치|직무|사무|관장')
P = re.compile(r'폐기|제적(?!\s*(?:위원|인원|과반))')
B = re.compile(r'자료|장서|도서(?!관)')
N = re.compile(r'(?:100|１００|일?백)\s*분의\s*(?:\d+(?:\.\d+)?|[일이삼사오육칠팔구십]+)|\d+(?:\.\d+)?\s*(?:퍼센트|프로|%|％)')
H = re.compile('초과|넘|이내|이하|범위|한도|미만|까지')
ART = re.compile(r'^[#\s]*제\d+조(?:의\s*\d+)?\s*\(([^)]*)\)', re.M)

def articles(path):
    t = open(f'{GOV}/data/ordinance/text/{path}.md', encoding='utf-8').read()
    t = re.sub(r'\A---\n.*?\n---\n', '', t, flags=re.S)
    m = re.search(r'^## 부칙', t, re.M)
    t = t[:m.start()] if m else t
    ms = list(ART.finditer(t))
    for i, a in enumerate(ms):
        body = t[a.end(): ms[i+1].start() if i+1 < len(ms) else len(t)]
        body = re.sub(r'\[[^\]]*\]', '', re.sub(r'<[^>]*>', '', body))
        yield a.group(1), re.sub(r'\s+', ' ', body)

def limited(title, body):
    if not (P.search(title+' '+body) and B.search(title+' '+body)): return False
    for s in re.split(r'(?<=다\.)|(?=[①-⑳])', body):
        if P.search(s) and any(H.search(s[m.end():m.end()+40]) for m in N.finditer(s)): return True
    return False

denom, limit = set(), set()
for r in rd(f'{GOV}/data/ordinance/index.csv'):
    nm = re.sub(r'\s', '', r['자치법규명'])
    if r['기초'].startswith('_') or not r['기초'] or '도서관' not in nm or any(b in nm for b in BAN): continue
    if r['종류'] not in ('조례', '규칙'): continue
    k = (r['광역'], r['기초'])
    if k in {('인천광역시', '중구'), ('인천광역시', '동구')}: continue
    if k[0] in ('전라남도', '광주광역시'): k = ('전남광주통합특별시', k[1])
    arts = list(articles(r['경로']))
    if r['종류'] == '조례' and any(TIT.search(a) for a, _ in arts): denom.add(k)
    if any(limited(*a) for a in arts): limit.add(k)
limit &= denom
print('분모', len(denom), '한도', len(limit), '부천', ('경기도', '부천시') in limit)

# ---- 총람 두 판 잇기
old, new = rd(f'{CH}/56124fd.csv'), rd(f'{CH}/5daeb51.csv')
for r in old+new: r['instId'] = r['instId'].strip()
co, cn = Counter(r['instId'] for r in old), Counter(r['instId'] for r in new)
O = {r['instId']: r for r in old if r['instId'] and co[r['instId']] == 1}
W = {r['instId']: r for r in new if r['instId'] and cn[r['instId']] == 1}
ids = [i for i in O if i in W]
num = [(O[i], W[i]) for i in ids]
def pick(rows, i, n, s):
    c = [r for r in rows if r['instId'] == i.strip() and r['lbrryNm'].strip() == n.strip() and r['sggCd'] == s]
    if len(c) != 1: print('주소 잇기 짝이 하나가 아님', len(c))
    return c[0]
# 주소잇기: 연구실 명단 대신 정의_1521 1·2절 규칙으로도 다시 만들어 견준다
def key(r):
    a = re.sub(r'\s+', ' ', re.sub(r'\([^()]*\)', ' ', r['instAddr'])).replace('지하', '')
    m = re.search(r'(?:^|\s)([^\s]*?(?:로|길))\s*(\d+번?[가-하]?길)?\s*(\d+(?:-\d+)?)(?![\d가-힣]*(?:로|길))', a)
    return (r['sggCd'], m.group(1)+(m.group(2) or ''), m.group(3)) if m else None
short = lambda r: re.sub(r'\([^)]*\)|\s', '', r['lbrryNm'])
s_ids = set(ids)
lo = [r for r in old if r['instId'] not in s_ids]; ln = [r for r in new if r['instId'] not in s_ids]
ko, kn = defaultdict(list), defaultdict(list)
for r in lo: ko[key(r)].append(r)
for r in ln: kn[key(r)].append(r)
mine = []
for k in ko:
    if k is None or k not in kn: continue
    a, b = ko[k], kn[k]
    if len(a) == len(b) == 1:
        if a[0]['lbrryFndnMnbdNm'] == b[0]['lbrryFndnMnbdNm']: mine.append((a[0], b[0]))
    else:
        f = lambda r: (short(r), r['lbrryFndnMnbdNm'])
        ca, cb = Counter(map(f, a)), Counter(map(f, b))
        for r in a:
            if ca[f(r)] == 1 and cb[f(r)] == 1: mine.append((r, next(x for x in b if f(x) == f(r))))
lst = [r for r in rd(f'{LAB}/주소잇기표_1521.csv') if r['이음갈래'] in '가나']
adr = [(pick(old, r['옛_instId'], r['옛_이름'], r['sggCd']), pick(new, r['새_instId'], r['새_이름'], r['sggCd'])) for r in lst]
ident = lambda ps: {(id(a), id(b)) for a, b in ps}
print('번호', len(num), '주소 명단', len(adr), '내 주소', len(mine), '겹침', len(ident(adr) & ident(mine)))

V = lambda r: int(r['clctnBkDataCnt'] or 0)
val = lambda ps: [(a, b) for a, b in ps if V(a) > 0 and V(b) > 0]
drop = lambda a, b, t: (V(a)-V(b))*100 > t*V(a)
full = val(num+adr)
gov = [p for p in full if p[1]['lbrryFndnMnbdNm'] == '지자체']
print('더 이은 판', len(full), '7%', sum(drop(*p, 7) for p in full), '지자체', len(gov), sum(drop(*p, 7) for p in gov))

SI = {'서울': '서울특별시', '부산': '부산광역시', '대구': '대구광역시', '인천': '인천광역시', '대전': '대전광역시', '울산': '울산광역시',
      '세종': '세종특별자치시', '경기': '경기도', '강원': '강원특별자치도', '강원도': '강원특별자치도', '충북': '충청북도', '충남': '충청남도',
      '전북': '전북특별자치도', '전라북도': '전북특별자치도', '경북': '경상북도', '경남': '경상남도', '제주': '제주특별자치도', '제주도': '제주특별자치도',
      '전남': '전남광주통합특별시', '전라남도': '전남광주통합특별시', '광주': '전남광주통합특별시', '광주광역시': '전남광주통합특별시', '서울시': '서울특별시'}
def place(r):
    w = r['instAddr'].split()
    s = SI.get(w[0], w[0])
    return (s, '세종시') if s == '세종특별자치시' else (s, w[1])
miss = Counter(place(b) for a, b in gov if place(b) not in denom)
print('맞댈 수 없음', sum(miss.values()), dict(miss))

def test(items, name, strata=False, n=10000):
    """items: (곳, 걸림)"""
    d = defaultdict(lambda: [0, 0])
    for k, h in items: d[k][0] += 1; d[k][1] += h
    ks = sorted(d); T = sum(v[0] for v in d.values()); Hh = sum(v[1] for v in d.values())
    lab = [k in limit for k in ks]; m = sum(lab)
    def diff(l):
        a = sum(d[k][0] for k, x in zip(ks, l) if x); h = sum(d[k][1] for k, x in zip(ks, l) if x)
        return h/a-(Hh-h)/(T-a), a, h
    r0, a, h = diff(lab); rng = random.Random(1621); ds = []
    groups = defaultdict(list)
    for i, k in enumerate(ks): groups[k[0] if strata else 0].append(i)
    for _ in range(n):
        l = lab[:]
        for g in groups.values():
            x = [lab[i] for i in g]; rng.shuffle(x)
            for i, y in zip(g, x): l[i] = y
        ds.append(diff(l)[0])
    ds.sort(); p = sum(abs(x) >= abs(r0)-1e-12 for x in ds)/n
    print(f'{name}: 있음 {m}곳 {h}/{a}={h/a:.2%} · 없음 {len(ks)-m}곳 {Hh-h}/{T-a}={(Hh-h)/(T-a):.2%} · 차 {r0*100:.2f}%p p={p:.3f} [{ds[int(.025*n)]*100:.1f},{ds[int(.975*n)-1]*100:.1f}]')
    return p

use = [p for p in gov if place(p[1]) in denom]
print('붙는 관', len(use))
for t in (7, 5, 3): test([(place(b), drop(a, b, t)) for a, b in use], f'C16 {t}%')
test([(place(b), drop(a, b, 7) and not drop(a, b, 20)) for a, b in use], 'C16 20% 분자에서 뺌')
nv = [p for p in val(num) if p[1]['lbrryFndnMnbdNm'] == '지자체' and place(p[1]) in denom]
test([(place(b), drop(a, b, 7)) for a, b in nv], 'C16 번호로만')
hit = {place(b) for a, b in nv if drop(a, b, 7)}; allp = {place(b) for a, b in nv}
print('곳 단위(번호로만)', len(hit & limit), len(allp & limit), len(hit-limit), len(allp-limit))

# ---- 통계(비공개): 어림말로만
def stat(y):
    d, bad = {}, set()
    out = '소장자료_연간 증가 및 제적 자료 수_연간제적자료' + ('_' if y == 2025 else '수_') + '도서자료'
    for f in sorted(glob.glob(f'{LS}/{y}/*.csv')):
        for r in rd(f):
            g = lambda c: int(float((r[c] or '0').replace(',', '')))
            bk = g('소장자료_도서자료수_국내서_합계')+g('소장자료_도서자료수_국외서_합계')
            up = [r[c] for c in r if '연간증가자료' in c and ('도서자료_구입' in c or '도서자료_기증' in c)]
            x = (bk, g(out) if r[out].strip() else None, sum(int(float(u or 0)) for u in up))
            if d.setdefault(r['libCode'], x) != x: bad.add(r['libCode'])
    for b in bad: del d[b]
    return d
s3, s4, s5 = stat(2023), stat(2024), stat(2025)
print('통계 관', len(s3), len(s4), len(s5))
cp = Counter((V(a), V(b)) for a, b in full)
sp = defaultdict(list)
for c in s3:
    if c in s4 and s3[c][0] > 0 and s4[c][0] > 0: sp[(s3[c][0], s4[c][0])].append(c)
link = [(a, b, sp[(V(a), V(b))][0]) for a, b in full if cp[(V(a), V(b))] == 1 and len(sp.get((V(a), V(b)), [])) == 1]
L = [(place(b), c) for a, b, c in link if b['lbrryFndnMnbdNm'] == '지자체' and place(b) in denom]
print('이은 관', len(link), '쓰는 관', len(L))
A = [(k, *s4[c][:2], s3[c][0]) for k, c in L if s4[c][1] is not None]
C = [(k, *s5[c][:2], s4[c][0]) for k, c in L if c in s5 and s5[c][1] is not None and s5[c][0] > 0]
for nm, X in (('2024', A), ('2025', C)):
    for sub, Y in (('', X), (' 0뺌', [x for x in X if x[2] > 0])):
        for st in (False, True):
            test([(k, d*100 > 7*o) for k, n, d, o in Y], f'C17 {nm} 앞해{sub}{" 시도안" if st else ""}', st)
            test([(k, d*100 > 7*(n+d)) for k, n, d, o in Y], f'C17 {nm} 새+제적{sub}{" 시도안" if st else ""}', st)

# ---- 부천
bo = [r for r in old if r['sggCd'] == '41190']; bn = [r for r in new if r['sggCd'] == '41190']
x, y = sum(map(V, bo)), sum(map(V, bn))
bl = [p for p in full if p[1]['sggCd'] == '41190']
print('부천', len(bo), len(bn), Counter(r['lbrryFndnMnbdNm'] for r in bn), x, y, y-x, f'{(y-x)/x:.4%}', '이음', len(bl), '번호만', sum(p[1]['sggCd'] == '41190' for p in num), '7%', sum(drop(*p, 7) for p in bl))
bc = [(a, b, c) for a, b, c in link if b['sggCd'] == '41190']
print('부천 통계로 이은 관', len(bc), '제적 합/옛', sum(s4[c][1] or 0 for *_, c in bc)/sum(s3[c][0] for *_, c in bc))
print('7% 넘게 준 부천 관의 주체', [b['lbrryFndnMnbdNm'] for a, b in bl if drop(a, b, 7)],
      '지자체만 합', sum(V(a) for a, b in bl if b['lbrryFndnMnbdNm'] == '지자체'), sum(V(b) for a, b in bl if b['lbrryFndnMnbdNm'] == '지자체'))
