#!/usr/bin/env python3
"""P049 — 표준데이터만으로 운영시간의 '방'을 가를 수 있는 관은 몇 관인가. 정의: lab/board/P049/방실마리_정의.md
쓰는 법: python3 code/P049_방실마리_1021.py [공개 자료 폴더=/home/claude/pub]   (화면으로만 낸다. 관 이름은 '묶음 보기'에만 찍는다)"""
import collections, csv, gzip, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from P044_휴관일풀기 import sig_key
import P041_중복정리_D as D
PUB = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/pub'
B41 = os.path.join(HERE, '..', 'lab', 'board', 'P041')
ROWS = list(csv.DictReader(gzip.open(f'{PUB}/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
NARROW = re.compile('열람실|자료실|어린이실'); WIDE = re.compile('열람실|자료실|어린이실|공부방|학습실|독서실|유아실|디지털실|스터디')
STEM = re.compile(r'(?:종합|일반|어린이|디지털|임시|제\d)*(?:열람실|자료실|어린이실|공부방|학습실|독서실|유아실|디지털실|스터디)')
CLOCK = re.compile(r'\d{1,2}:\d{2}|\d{1,2}시')
sq = lambda s: re.sub(r'\s', '', s or '')

def steps(kinds):
    x = [(i, r) for i, r in enumerate(ROWS) if r['LBRRY_SE'] in kinds]; n = [len(x)]; raw = [r for _, r in x]
    for f in (D.nm, lambda r: ('교', D.HD.sub('', D.nm(r))) if D.HD.match(D.nm(r)) else ('', D.nm(r)), lambda r: (D.core(r), D.tail(r))):
        x = D.keep_latest(x, f); n.append(len(x))
    return raw, [r for _, r in x], n
_, PUBONLY, na = steps({'공공도서관'}); RAW, S, nb = steps({'공공도서관', '어린이도서관'})
print('규칙 D 뒤: 공공도서관', na, '· 공공+어린이', nb); assert na[-1] == 1318 and nb[-1] == 1350

print('\n① 방 두 줄')
for lab, rows in (('규칙 D 앞', RAW), ('규칙 D 뒤', S)):
    g = collections.defaultdict(list)
    for r in rows: g[(sig_key(r), STEM.sub('', sq(re.sub(r'\([^)]*\)', '', r['LBRRY_NM']))))].append(r)
    p = {k: v for k, v in g.items() if len(v) > 1 and any(WIDE.search(sq(r['LBRRY_NM'])) for r in v)}
    full = [k for k, v in p.items() if any('자료실' in sq(r['LBRRY_NM']) for r in v) and any('열람실' in sq(r['LBRRY_NM']) for r in v)]
    print(lab, '묶음', len(p), '· 온전한 묶음', len(full))
    for k, v in p.items(): print('   ', k[0], [(r['LBRRY_NM'], r['WEEKDAY_OPER_OPEN_HHMM'] + '-' + r['WEEKDAY_OPER_COLSE_HHMM']) for r in v])

print('\n② 낱말 · ③ 가를 수 있는 관')
def flags(r, rx):
    n, c = bool(rx.search(sq(r['LBRRY_NM']))), bool(rx.search(sq(r['CLOSE_DAY'])))
    return n, c, n or c, n or (c and bool(CLOCK.search(sq(r['CLOSE_DAY']))))
for lab, rows in (('공공+어린이', S), ('공공만', PUBONLY)):
    for nme, rx in (('좁은판', NARROW), ('넓은판', WIDE)):
        f = [sum(x) for x in zip(*(flags(r, rx) for r in rows))]
        print(lab, nme, len(rows), '관: 이름', f[0], '· 휴관일', f[1], '· 둘 중 하나', f[2], f'({100*f[2]/len(rows):.2f}%) · ③ 가름', f[3], f'({100*f[3]/len(rows):.2f}%)')
print('이름에 든 관:', [(sig_key(r)[1], r['LBRRY_NM'], r['WEEKDAY_OPER_OPEN_HHMM'] + '-' + r['WEEKDAY_OPER_COLSE_HHMM']) for r in S if flags(r, WIDE)[0]])
print('휴관일 꼴:', collections.Counter(r['CLOSE_DAY'] for r in S if flags(r, WIDE)[1]).most_common(60))
t = collections.defaultdict(lambda: [0] * 4)
for r in S:
    f = flags(r, NARROW); x = t[sig_key(r)[0]]; x[0] += 1; x[1] += f[0]; x[2] += f[1]; x[3] += f[2]
print('시도: 관/이름/휴관일/하나라도'); [print('  ', k, *v) for k, v in sorted(t.items())]

print('\n④ 다른 자료를 더함')
sd = lambda s: '전남광주' if s in ('전라남도', '광주광역시', '전남광주통합특별시') else s
hm = lambda r: r['WEEKDAY_OPER_OPEN_HHMM'] + '-' + r['WEEKDAY_OPER_COLSE_HHMM']
def lst(name, keep):
    m = collections.defaultdict(list)
    for r in csv.DictReader(open(f'{B41}/{name}', encoding='utf-8-sig')):
        if keep(r): m[(sd(r['시도']), r['표준_이름'], r['표준_평일'])].append(r)
    return m
ORD = lst('P041_조례_맞대기_명단_D.csv', lambda r: True); ROOM = lst('P041_맞대기_명단_D.csv', lambda r: r['판'] == '느슨')
def mins(s):
    m = re.fullmatch(r'(\d{1,2}):(\d{2})', s or ''); return int(m[1]) * 60 + int(m[2]) if m else None
def info(r):
    k = (sd(r['CTPRVN_NM']), r['LBRRY_NM'], hm(r)); o = [x['판정'] for x in ORD.get(k, [])]; y = ROOM.get(k, [])
    c = r['WEEKDAY_OPER_COLSE_HHMM'].replace(':', '')
    en = [x['열람실자료_평일'].split('-')[1][:4] for x in y]
    known = flags(r, NARROW)[3] or any(j in ('열람실과 같음', '폐관만 열람실', '자료실과 같음', '폐관만 자료실') for j in o) or c in en
    short = [x for x in y if x['판정_0분'] == '표준이 짧음']
    a, b = mins(r['WEEKDAY_OPER_OPEN_HHMM']), mins(r['WEEKDAY_OPER_COLSE_HHMM'])
    night = a is not None and b not in (None, 0) and a <= 1200 < b
    return dict(k=sig_key(r), known=known, short=bool(short), early=bool(short) and all(e > c for e in en), night=night, dup=len(o) > 1 or len(y) > 1, J=any('자료실' in j for j in o))
I = [info(r) for r in S]
print('앎', sum(i['known'] for i in I), f"({100*sum(i['known'] for i in I)/len(I):.1f}%) · 20시 여는 관", sum(i['night'] for i in I), '그중 앎', sum(i['night'] and i['known'] for i in I), '· 한 관에 두 줄 붙음', sum(i['dup'] for i in I))
A14 = '창원시 화성시 성남시 청주시 부천시 남양주시 천안시 전주시 안산시 평택시 안양시 김해시 파주시 시흥시'.split()
print("'표준이 짧음'", sum(i['short'] for i in I), '· 폐관까지 이름', sum(i['early'] for i in I), '· 그중 조례·③ 로도 앎', sum(i['early'] and i['known'] for i in I), '· 조례가 자료실 쪽', sum(i['early'] and i['J'] for i in I), '· 폐관까지 이른 관 중 20시 여는 관', sum(i['early'] and i['night'] for i in I))
print('   14개 시:', {c: (sum(i['short'] for i in I if i['k'][1] == c), sum(i['early'] for i in I if i['k'][1] == c), sum(i['early'] and i['night'] for i in I if i['k'][1] == c)) for c in A14}, '(짧음, 폐관까지, 그중 20시에 엶)')
G = collections.defaultdict(list)
for i in I: G[i['k']].append(i)
ga = [k for k, v in G.items() if all(i['known'] for i in v)]
N = {k: [i for i in v if i['night']] for k, v in G.items()}; N = {k: v for k, v in N.items() if v}
na_ = [k for k, v in N.items() if all(i['known'] for i in v)]
da = [k for k, v in N.items() if len(v) >= 3 and sum(i['known'] for i in v) >= .8 * len(v)]
print('시군구', len(G), '· 20시 관 있는 시군구', len(N), '· 20시 관 3관 이상', sum(len(v) >= 3 for v in N.values()))
print('가', len(ga), '· 3관 이상', len([k for k in ga if len(G[k]) >= 3]), [(k[1], len(G[k])) for k in ga if len(G[k]) >= 3])
print('나', len(na_), '· 20시 관 3관 이상', len([k for k in na_ if len(N[k]) >= 3]), [(k[1], len(N[k])) for k in na_ if len(N[k]) >= 3])
print('다', len(da), [(k[1], sum(i['known'] for i in N[k]), len(N[k])) for k in da])
b = ('경기도', '부천시'); print('부천: 관', len(G[b]), '앎', sum(i['known'] for i in G[b]), '· 20시 관', len(N[b]), '앎', sum(i['known'] for i in N[b]))
print('14개 시 20시 관 (앎/모두):', {k[1]: (sum(i['known'] for i in v), len(v)) for k, v in N.items() if k[1] in A14})
