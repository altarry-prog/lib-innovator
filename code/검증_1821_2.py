#!/usr/bin/env python3
"""검증원 2 (1821 바퀴): C073-13·14·15 를 정의 글(정의_1621_가 1~5절, 정의_1721_가 5절, 정의_1821_연구원_P073가)만 보고 다시 셈.
원천은 모두 공개(culture-files 소장 목록, gov-lib-data chongram-lib). 관 이름은 찍지 않는다."""
import csv, gzip, re, sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'
# 번호: (시군구 코드, 관 칸, {목록 이름: 총람 이름})  — 이음표는 정의가 가리킨 1621 표
SRC = {
 '15091295': ('51760', '관리도서관', {'대화도서관': '평창군립대화도서관', '봉평도서관': '평창군립봉평도서관',
                                  '진부도서관': '평창군립진부도서관', '대관령도서관': '평창군립대관령도서관'}),
 '15004487': ('30110', '소장처', {'가오도서관': '대전광역시 동구 가오도서관'}),
 '15048957': ('48220', '도서관명', {'통영시립충무도서관': '통영시립충무도서관'}),
 '15061579': ('27200', '소장도서관', {'이천어울림도서관': '이천 어울림 도서관', '대명어울림도서관': '대명어울림도서관'}),
 '15086772': ('44810', '분관', {'삽교공공도서관': '삽교공공도서관', '예산군립도서관': '예산군립도서관'}),
 '15088655': ('26500', '도서관명', {'수영구도서관': '수영구도서관', '망미도서관': '망미도서관', '수영구어린이도서관': '수영구어린이도서관'}),
 '15108841': ('29200', '소장도서관', {'이야기꽃도서관': '이야기꽃도서관'}),
 '15108868': ('29200', '소장도서관', {'장덕도서관': '장덕도서관'}),
 '15108875': ('29200', '소장도서관', {'첨단도서관': '첨단도서관'}),
 '15116828': ('48250', '소장처', {'장유도서관': '장유도서관'}),
}
YCOL = ('발행년', '발행연', '출판년', '출판연')
DROP = ('폐기', '제적', '분실', '전자책', 'DVD', '비도서')
RUN = re.compile(r'[0-9]+')
CLS = re.compile(r'(?<!\d)(\d)\d\d(?!\d)')

def pub(t):
    t = (t or '').strip()
    m = re.search(r'실은\s*([0-9]{4})(?![0-9])', t)
    if m: return int(m.group(1))
    runs = RUN.findall(t)
    for x in runs:
        if len(x) == 4 and 1500 <= int(x) <= 2099: return int(x)
    m = re.search(r'단기\s*(4[0-9]{3})(?![0-9])', t)
    if m: return int(m.group(1)) - 2333
    if len(t) == 8 and runs == [t] and 1500 <= int(t[:4]) <= 2099: return int(t[:4])
    return None

def r1(x): return str((Decimal(x.numerator) / Decimal(x.denominator)).quantize(Decimal('0.1'), ROUND_HALF_UP))
def lowmed(cnt):
    n = sum(cnt.values()); k = (n + 1) // 2; c = 0
    for a in sorted(cnt):
        c += cnt[a]
        if c >= k: return a
def share(cnt): return F(100 * sum(v for a, v in cnt.items() if a >= 11), sum(cnt.values()))
def mid(v): return sorted(v)[(len(v) - 1) // 2]
def rank(d, k): return None if k not in d else 1 + sum(v > d[k] for v in d.values())

book = {}
for r in csv.DictReader(open(f'{ROOT}/gov-lib-data/data/chongram-lib/list.csv', encoding='utf-8-sig')):
    book.setdefault((r['sggCd'], r['lbrryNm']), []).append(int(r['clctnBkDataCnt']))

libs = []
kdc = Counter()
for no, (sgg, col, names) in SRC.items():
    rows = list(csv.DictReader(gzip.open(f'{ROOT}/culture-files/data/{no}/latest.csv.gz', 'rt', encoding='utf-8-sig')))
    cols = list(rows[0])
    yc = [c for c in cols if c.startswith(YCOL)]; assert len(yc) == 1
    dc = [c for c in cols if c.replace(' ', '') == '데이터기준일자']
    place = [c for c in cols if c.startswith(('자료실', '서가', '배가상태', '자료상태'))]
    if dc:
        v = Counter(r[dc[0]] for r in rows).most_common(1)[0][0]
        base = 2026 if v == '46356' else int(v[:4])
    else:
        c = Counter(pub(r[yc[0]]) for r in rows)
        base = max(y for y, n in c.items() if y and y <= 2026 and n >= 10)
    for nm, cn in names.items():
        seen = set(); kept = []
        for r in rows:
            if r[col] != nm: continue
            k = r.get('등록번호') or ''
            if k:
                if k in seen: continue
                seen.add(k)
            if any(w in (r[p] or '') for p in place for w in DROP): continue
            kept.append(r)
        ref, = book[sgg, cn]
        q = F(len(kept), ref)
        cat = defaultdict(Counter); tot = Counter(); bad = 0
        for r in kept:
            m = CLS.search(r['청구기호'] or '')
            if m: kdc[m.group(0)[:2]] += 1
            y = pub(r[yc[0]])
            if y is None or y > base + 1: bad += 1; continue
            a = max(0, base - y); tot[a] += 1
            if m:
                cat[m.group(1)][a] += 1
                if m.group(1) == '7': cat['영' if m.group(0)[1] == '4' else '남'][a] += 1
        libs.append(dict(no=no, base=base, q=q, cat=cat, tot=tot))
        print(f'관{len(libs):2d} {no} 기준 {base} 줄 {len(kept)} 비 {float(q):.2f} 못읽음 {bad} 언어 {sum(cat["7"].values())}권')
        assert F(8, 10) <= q <= F(12, 10)
print('관', len(libs), '| 74', kdc['74'], '84', kdc['84'], '42', kdc['42'], '82', kdc['82'])

ok = lambda c: sum(c.values()) >= 300
S, M, X = [], [], []
for l in libs:
    g = {k: v for k, v in l['cat'].items() if k in '0123456789' and ok(v)}
    S.append({k: share(v) for k, v in g.items()}); M.append({k: lowmed(v) for k, v in g.items()})
    x = {k: v for k, v in S[-1].items() if k != '7'}
    if ok(l['cat']['남']): x['7'] = share(l['cat']['남'])
    X.append(x)
def tally(D):
    k = [rank(d, '7') for d in D]
    return '1위', k.count(1), '1·2위', sum(1 for r in k if r and r <= 2), '순위없음', k.count(None), k
print('13 몫', *tally(S)); print('13 가운데나이', *tally(M))
for c in '75':
    m = [d[c] for d in M if c in d]; s = [d[c] for d in S if c in d]
    print('14 갈래', c, len(m), '나이', min(m), max(m), '가운데', mid(m), '| 몫', r1(min(s)), r1(max(s)), '가운데', r1(mid(s)),
          '| 꼴찌', sum(1 for d in S if c in d and all(v >= d[c] for v in d.values())))
print('14 언어>전체', sum(d['7'] > share(l['tot']) for d, l in zip(S, libs)))
P = [(share(l['cat']['영']), share(l['cat']['남'])) for l in libs if ok(l['cat']['영']) and ok(l['cat']['남'])]
print('15 두 쪽', len(P), '영어 큼', sum(a > b for a, b in P), '가운데', r1(mid([a for a, _ in P])), r1(mid([b for _, b in P])))
print('15 영어 뺀', *tally(X))
