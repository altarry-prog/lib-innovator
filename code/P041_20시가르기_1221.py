#!/usr/bin/env python3
"""C041-15 를 169관 판(C041-17 의 34개 지자체)으로 다시 셈. 명단 파일을 거치지 않고 원천에서 바로, 표준 줄 번호로 잇는다.
정의: lab/board/P041/P041_정의_D판.md 1·2·3·6절 + C041-16·17 문장.  쓰는 법: python3 code/P041_20시가르기_1221.py (관 이름은 찍지 않음)"""
import collections, csv, gzip, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LAB = os.environ.get('LAB_DATA') or '/home/claude'
sys.argv = [sys.argv[0], LAB + '/gov-lib-data', '-']
import P041_조례_이용시간 as m  # noqa: E402
from P041_중복정리_D import dedup_D  # noqa: E402
C = collections.Counter; GJ = '전남광주통합특별시'
sd = lambda s: GJ if s.strip() in ('전라남도', '광주광역시') else s.strip()


def hm(s):
    s = (s or '').strip(); x = re.fullmatch(r'(\d{1,2}):(\d{2})', s)
    v = int(x[1]) * 60 + int(x[2]) if x else None
    return v or None


std = dedup_D(list(csv.DictReader(gzip.open(LAB + '/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig'))))
for r in std: r['o'], r['c'] = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])
pub = [i for i, r in enumerate(std) if r['LBRRY_SE'] == '공공도서관']; print('규칙 D 뒤', f'{len(pub):,}')
읽음 = [i for i in pub if std[i]['c']]; 밤 = [i for i in 읽음 if std[i]['c'] > 1200]; 밤집 = set(밤)

# Y: 열람실자료
빈 = lambda s: re.sub(r'\s', '', re.sub(r'\([^)]*\)', '', s or ''))
def 이름(s):
    s = 빈(s); return s[:-3] if len(s) >= 4 and s.endswith('도서관') else s
붙 = collections.defaultdict(list)
for q in csv.DictReader(open(LAB + '/gov-lib-data/data/reading-rooms/list.csv', encoding='utf-8-sig')):
    둘째 = (q['lclgvNm'].split() + ['', ''])[1]
    후 = [i for i, r in enumerate(std) if sd(r['CTPRVN_NM']) == sd(q['ctpvNm']) and r['SIGNGU_NM'] and r['SIGNGU_NM'] in (q['sggNm'], 둘째)]
    n, a = 이름(q['pblibNm']), 빈(q['pblibRoadNmAddr'])
    for f in (lambda r: 이름(r['LBRRY_NM']) == n, lambda r: a and 빈(r['RDNMADR']) == a,
              lambda r: min(len(이름(r['LBRRY_NM'])), len(n)) >= 3 and (이름(r['LBRRY_NM']) in n or n in 이름(r['LBRRY_NM']))):
        h = [i for i in 후 if f(std[i])]
        if len(h) == 1: 붙[h[0]].append(q); break
붙 = {i: q[0] for i, q in 붙.items() if len(q) == 1}
Y = {}
for i in 밤집 & set(붙):
    e = 붙[i]['wkdyOperEndTm']; Y[i] = '같음' if e[:4].isdigit() and int(e[:2]) * 60 + int(e[2:4]) == std[i]['c'] else '다름'

# O: 자치법규 (C041-16·17)
P = collections.defaultdict(lambda: (set(), set()))
for r in csv.DictReader(open(m.ORD + '/index.csv', encoding='utf-8-sig')):
    if r['기초'].startswith('_') or '도서관' not in r['자치법규명'] or m.EXCL.search(r['자치법규명']): continue
    if (r['광역'], r['기초']) in (('인천광역시', '중구'), ('인천광역시', '동구')): continue
    a, b = m.extract(open(os.path.join(m.ORD, 'text', r['경로'] + '.md'), encoding='utf-8').read())
    d = P[(sd(r['광역']), r['기초'])]; d[0].update(a); d[1].update(b)
sep = {k: d for k, d in P.items() if d[0] and d[1] and not d[0] & d[1]}
관 = [i for i in pub if '교육' not in std[i]['OPER_INSTITUTION_NM'] and (sd(std[i]['CTPRVN_NM']), std[i]['SIGNGU_NM']) in sep]


def 가르기(뺄=('순천시',)):
    O = {}
    for i in 밤집 & set(관):
        r = std[i]; R, L = sep[(sd(r['CTPRVN_NM']), r['SIGNGU_NM'])]; rc, lc = {x[1] for x in R}, {x[1] for x in L}
        assert not (r['c'] in rc and r['c'] in lc)
        O[i] = '없음' if r['SIGNGU_NM'] in 뺄 else '열람실' if r['c'] in lc else '자료실' if r['c'] in rc else '없음'
    T = {i: '②자료실' if O.get(i) == '자료실' and Y.get(i) != '같음' else '①열람실' if O.get(i) != '자료실' and (O.get(i) == '열람실' or Y.get(i) == '같음') else '③못가름' for i in set(O) | set(Y)}
    return O, T


print('붙은 관', len(붙), C(std[i]['LBRRY_SE'] for i in 붙), '| 자치법규: 지자체', len(P), '따로', len(sep), '관', len(관))
O, T = 가르기(); n = len(T)
print(f'밤 {len(밤)}/{len(읽음)} = {len(밤)/len(읽음):.1%} | 맞댐 {n} ({n/len(밤):.1%}) = Y {len(Y)} + O {len(O)} - 둘 다 {len(set(O)&set(Y))} | 못 맞댐 {len(밤)-n}')
for k, v in sorted(C(T.values()).items()): print(' ', k, v, f'{v/n:.1%}', C(std[i]['SIGNGU_NM'] for i in T if T[i] == k) if k[0] == '②' else '')
print('Y', C(Y.values()), 'O', C(O.values()), '둘 다', C((O[i], Y[i]) for i in set(O) & set(Y)))
a, b = C(sd(std[i]['CTPRVN_NM']) for i in 밤), C(sd(std[i]['CTPRVN_NM']) for i in T)
print('시도', {k: f'{b[k]}/{a[k]}' for k in a})
for 말, S in (('모두', 밤), ('맞댐', T)): h = sum(std[i]['c'] >= 1320 for i in S); print(말, '22시 이후', h, len(S), f'{h/len(S):.1%}')
print('순천도 넣으면', C(가르기(())[1].values()))
