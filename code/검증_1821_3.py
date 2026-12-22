# 검증원 3 (2026-12-22 18:21) C073-16·17·18 독립 재계산. 원천은 모두 공개.
import csv, gzip, io, re, unicodedata, collections, os
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
CF = os.environ.get('CF', '/home/claude/culture-files/data'); GL = os.environ.get('GL', '/home/claude/gov-lib-data/data')
def rows(n):
    with gzip.open(f'{CF}/{n}/latest.csv.gz', 'rt', encoding='utf-8-sig', newline='') as f:
        return [{k: (v or '') for k, v in r.items() if k} for r in csv.DictReader(f)]
def pc(a, b):
    f = Fraction(a, b) * 1000; s = -1 if f < 0 else 1
    return s * int(abs(f) + Fraction(1, 2)) / 10
def pd(f): return pc(f.numerator, f.denominator)

print('== C073-16')
norm = lambda s: re.sub(r'[\W_]', '', unicodedata.normalize('NFKC', s).lower())
disc = re.compile(r'[(\[](CD|CD-ROM|DVD)[)\]]', re.I)
def yr(s):
    m = re.search(r'(19|20)\d\d', s); y = int(m[0]) if m else None
    return y if y and y <= 2025 else None
def books(rs, bk):
    n = 0; S = set(); drop = collections.Counter()
    for r in rs:
        if bk and r['자료유형코드'] != 'BK': drop['유형'] += 1; continue
        if disc.search(r['도서명']): drop['CD'] += 1; continue
        y = yr(r['출판연도'])
        if y is None: drop['해 ' + r['출판연도']] += 1; continue
        t = norm(r['도서명'])
        if not t: drop['서명'] += 1; continue
        n += 1; S.add((r['도서관명'].strip(), t, norm(r['출판사']), y))
    return n, S, drop
nr, nl = rows('3080743'), rows('15078121')
n, N, d = books(nr, True); m, L, d2 = books(nl, False)
print('새 책 줄', len(nr), '->', n, '책', len(N), dict(d.most_common(8)))
print('대출 줄', len(nl), '->', m, '책', len(L), dict(d2.most_common(8)), '관', len({x[0] for x in L}), {x[0] for x in L} == {x[0] for x in N})
names = '석수 만안 삼덕 박달 큰샘어린이 평촌 관양 비산 호계 안양어린이 벌말'.split()
with open(f'{GL}/chongram-lib/list.csv', encoding='utf-8-sig', newline='') as f:
    A = [r for r in csv.DictReader(f) if '안양시' in r['instAddr']]
hit = [r for r in A if any(k + '도서관' in r['lbrryNm'].replace(' ', '') for k in names)]
T = sum(int(r['clctnBkDataCnt']) for r in hit)
print('총람', len(A), len(hit), {r['crtrYr'] for r in hit}, T, '장서 몫', pc(n, T))
Nw = {x[:2] for x in N}
a, b = len(L & N), sum(x[:2] in Nw for x in L)
print('좁은', a, pc(a, len(L)), '넓은', b, pc(b, len(L)))

def pub(s, base):
    s = s.strip(); y = None
    k = re.search(r'실은\s*(\d{4})', s)
    if k: y = int(k[1])
    if y is None:
        for t in re.findall(r'(?<!\d)\d{4}(?!\d)', s):
            if 1500 <= int(t) <= 2099: y = int(t); break
    if y is None:
        k = re.search(r'단기\s*(4\d{3})', s)
        if k: y = int(k[1]) - 2333
    if y is None and re.fullmatch(r'\d{8}', s) and 1500 <= int(s[:4]) <= 2099: y = int(s[:4])
    return None if y is None or (base and y > base + 1) else y
YC = {'15077187': '출판년', '15004487': '출판년', '15108841': '발행년도', '15108868': '출판연도', '15108875': '출판연도'}
def load(i):
    rs = rows(i)
    if '데이터기준일자' in rs[0]:
        v = {r['데이터기준일자'] for r in rs}; base = 2026 if v == {'46356'} else int(collections.Counter(x[:4] for x in v).most_common(1)[0][0])
        print(i, '기준일', v)
    else:
        c = collections.Counter(pub(r[YC[i]], None) for r in rs); base = max(y for y, k in c.items() if y and y <= 2026 and k >= 10)
    if i == '15004487': rs = [r for r in rs if r['소장처'] == '가오도서관']
    if '등록번호' in rs[0]:
        seen = set(); o = []
        for r in rs:
            g = r['등록번호'].strip()
            if g and g in seen: continue
            seen.add(g); o.append(r)
        rs = o
    for r in rs:
        y = pub(r[YC[i]], base); r['age'] = None if y is None else max(0, base - y)
        r['room'] = r.get('자료실', r.get('자료실명', '')); r['k'] = kind(i, r)
    return rs, base
def kind(i, r):
    b = r.get('별치기호', '').strip(); room = r['room']
    if i == '15077187': return '어' if b in ('아', '유', '초등', 'FJ', '오') else '일'
    if i == '15004487':
        if b in ('아', '유', '빅', '스(아)', '아(참)'): return '어'
        if re.search('아동|유아', r['서가']) or '어린이' in room: return '어'
        return None if not room.strip() and not b else '일'
    c = r['청구기호'].strip()
    if c.startswith('종') or '(종)' in c: return '일'
    if c.startswith(('아', '유', '그림', '특화그림', '특화큰책')) or '(아)' in c: return '어'
    if re.search('어린이|아동', room): return '어'
    return '일' if '종합자료실' in room else None
def st(rs):
    a = sorted(r['age'] for r in rs if r['age'] is not None); n = len(a)
    return dict(줄=len(rs), n=n, o10=Fraction(sum(x > 10 for x in a), n), y5=Fraction(sum(x <= 5 for x in a), n), med=a[(n - 1) // 2]) if n else None
BAD = re.compile('폐기|제적|분실|전자책|DVD|비도서')
def clean(i, rs):
    o = [r for r in rs if not any(BAD.search(r.get(c, '')) for c in ('자료실', '자료실명', '서가', '자료상태'))]
    if i == '15004487': o = [r for r in o if r['서가'].strip() != '딸림자료' and r['별치기호'].strip() not in ('D', 'C', 'V')]
    return o
def rk(r):
    if re.search('어린이|아동|유아', r['room']): return '어'
    return '일' if re.search('종합자료실|도서정보실', r['room']) else None
def forn(i, r):
    if i == '15077187': return r['별치기호'].strip() in ('FJ', 'FL')
    return i.startswith('15108') and r['청구기호'].strip().startswith(('W', '영'))
print('== C073-17'); res = {}
for i in YC:
    raw, base = load(i); cl = clean(i, raw)
    if i == '15077187': W = raw
    V = {'본': [(r, r['k']) for r in cl], '방': [(r, rk(r)) for r in cl],
         '서고뺌': [(r, r['k']) for r in cl if not re.search('서고|보존', r['room'])],
         '외국어뺌': [(r, r['k']) for r in cl if not forn(i, r)]}
    out = {}
    for v, l in V.items():
        k, g = st([r for r, x in l if x == '어']), st([r for r, x in l if x == '일'])
        out[v] = pd(k['o10'] - g['o10'])
        if v == '본': main = (k['o10'] - g['o10'], pd(k['o10']), pd(g['o10']), k['줄'], g['줄'], sum(x is None for _, x in l), len(l))
    res[i] = (main, out, base)
for h, (i, (mn, o, base)) in zip('가나다라마', sorted(res.items(), key=lambda t: -t[1][0][0])):
    print('관', h, '기준해', base, '어/일 10년넘음', mn[1:3], '줄', mn[3:5], '못가름', mn[5], pc(mn[5], mn[6]), o)
print('== C073-18')
out_ = [r for r in W if r['대출상태'].strip() == '대출중']
inn = [r for r in W if r['대출상태'].strip() == '대출가능' and r['자료상태'].strip() == '이용가능']
for nm, f in (('본', lambda r: 1), ('새 책 서가 뺌', lambda r: r['서가'].strip() not in ('신착도서', '새로 들어온 책'))):
    for k in '어일':
        x, y = (st([r for r in s if r['k'] == k and f(r)]) for s in (out_, inn))
        print(nm, k, '나간', x['줄'], pd(x['y5']), '꽂힌', y['줄'], pd(y['y5']))
        t = []
        for lo, hi in ((0, 2), (3, 5), (6, 10), (11, 20), (21, 9999)):
            p, q = (sum(1 for r in s if r['k'] == k and f(r) and r['age'] is not None and lo <= r['age'] <= hi) for s in (out_, inn))
            t.append(pc(p, p + q))
        print('   띠마다 나가 있는 몫', t)
