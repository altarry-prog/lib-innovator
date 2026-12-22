#!/usr/bin/env python3
"""P050 넷째 바퀴 — 정의: lab/board/P050/넷째바퀴_정의_1021.md (규칙 v4). 글자 대조이고 법적 판정이 아니다.
쓰는 법: LAB_DATA=/home/claude/pub python3 code/P050_넷째바퀴_1021.py
 1절 '에서 … 까지' 범위를 지우고 C050-07 다시 / 2절 조례+시행규칙 층(204곳) / 3절 층 × 관마다 다른 휴관 요일(시군구 합계만)
"""
import collections, csv, gzip, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv = sys.argv[:1]
os.environ.setdefault('LAB_DATA', '/home/claude/pub')
LAB = os.environ['LAB_DATA']
os.environ['CULTURE_STANDARD'] = LAB + '/culture-standard'; os.environ['GOV_LIB_DATA'] = LAB + '/gov-lib-data'
import P050_조례네갈래_0921 as Q  # noqa: E402
from P044_넷째바퀴 import dedup_D, is_edu  # noqa: E402
from P044_휴관일풀기 import parse, sig_key  # noqa: E402
OUT = os.path.join(HERE, '..', 'lab', 'board', 'P050'); C = collections.Counter
V3 = Q.RANGE
V4 = re.compile(r'[월화수목금토일](?:요일)?\s*(?:부터|에서|~|∼|～|-|–|∽)\s*[월화수목금토일]요일(?:\s*까지)?')
LAYER = ['①조례에 요일', '②시행규칙에 요일', '③조례 별표', '④규칙 별표', '⑤규칙으로 정한다', '⑥장이 정한다', '⑦휴관 낱말만', '⑧휴관 없음']
den, _ = Q.B.load(True); KEYS = sorted(den); A = {k: [a for _, x in den[k] for a in x] for k in KEYS}; R = Q.rules()


def run(rx):
    Q.RANGE = rx
    o = {}
    for k in KEYS:
        g = [a for x in R.get(k, []) for a in x]
        lab, f, d = Q.judge(A[k]); gl, gf, gd = Q.judge(g)
        r = '규칙 없음' if k not in R else '요일 있음' if gd else '요일 없음'
        L = (0 if d else 1 if gd else 2 if '가′ 별표' in f else 3 if '가′ 별표' in gf else 4 if '나 규칙으로' in f or '나 규칙으로' in gf
             else 5 if '다 장이' in f or '다 장이' in gf else 6 if '휴관 낱말만' in lab + gl else 7)
        o[k] = dict(lab=lab, r=r, L=LAYER[L], d=d, gd=gd, gf=gf)
    return o


a, b = run(V3), run(V4)
for n, o in (('v3', a), ('v4', b)):
    no = [v for v in o.values() if v['lab'] != '가 요일']
    print(n, '분모', len(o), dict(C(v['lab'] for v in o.values())), '| 조례에 요일 없음', len(no), '중 규칙에 요일', sum(v['r'] == '요일 있음' for v in no),
          dict(C(v['lab'] for v in no if v['r'] == '요일 있음')), '| 조례 요일 44곳의 규칙', dict(C(v['r'] for v in o.values() if v['lab'] == '가 요일')))
print('v3→v4 바뀐 곳', [(k, a[k]['lab'], a[k]['r'], a[k]['L'], '→', b[k]['lab'], b[k]['r'], b[k]['L']) for k in KEYS if (a[k]['lab'], a[k]['r'], a[k]['L']) != (b[k]['lab'], b[k]['r'], b[k]['L'])])
print('\n2절 층', {x: (c := sum(v['L'] == x for v in b.values()), f'{c/len(b):.1%}') for x in LAYER})
print('경기', dict(C(v['L'] for k, v in b.items() if k[0] == '경기도')), '부천', b[('경기도', '부천시')]['L'])
print('⑤~⑧ 곳', {x: [k[1] for k in KEYS if b[k]['L'] == x] for x in LAYER[4:]})
print('\n고를 범위 꼴 훑기(요일 줄 가운데 "중"·"정한 요일"·"지정"·"협의"가 든 것):')
for k in KEYS:
    for w, x in [('조례', y) for y in b[k]['d']] + [('규칙', y) for y in b[k]['gd']]:
        if re.search(r'요일\s*중|중\s|정한 (?:요일|날)|지정|정하', x[1]): print('  ', k[1], w, x[0], x[1][:170])
# 3절
raw = list(csv.DictReader(gzip.open(LAB + '/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
for i, r in enumerate(raw): r['_i'], r['_k'], r['_p'], r['_n'] = i, sig_key(r), parse(r['CLOSE_DAY']), r['LBRRY_NM'].replace(' ', '')
pub = dedup_D([r for r in raw if r['LBRRY_SE'] == '공공도서관'])[2]
have = {(r['_k'], r['_n']) for r in pub}; ch = {}
for r in raw:
    k = (r['_k'], r['_n'])
    if r['LBRRY_SE'] == '어린이도서관' and k not in have and (k not in ch or r['REFERENCE_DATE'] > ch[k]['REFERENCE_DATE']): ch[k] = r
print('\n3절 규칙 D 뒤', len(pub), '+ 어린이', len(ch))
J = collections.defaultdict(set)
for k in KEYS: J[sig_key({'CTPRVN_NM': k[0], 'SIGNGU_NM': k[1]})].add(k)
print('한 열쇠에 지자체 여럿', {k: [(x[1], b[x]['L']) for x in v] for k, v in J.items() if len(v) > 1})


def sets(rows, empty=False):
    G = collections.defaultdict(list)
    for r in rows:
        if is_edu(r) or r['_p']['모름']: continue
        s = frozenset(r['_p']['매주']) & frozenset('월화수목금')
        if s or empty: G[r['_k']].append(s)
    return {k: v for k, v in G.items() if len(v) >= 2}


differ = lambda v: len(set(v)) > 1
disj = lambda v: any(not (x & y) for x in v for y in v)
kids = pub + list(ch.values()); M = sets(kids)
print('셈에 든 시군구', len(M), '· 층이 붙는 곳', sum(k in J for k in M), '· 층 없음(조례 표본 밖)', [k for k in M if k not in J])
lay = {k: '/'.join(sorted({b[x]['L'] for x in v})) for k, v in J.items()}


def tab(G, f):
    t = collections.defaultdict(lambda: [0, 0])
    for k, v in G.items():
        if k in lay: t[lay[k]][0] += f(v); t[lay[k]][1] += 1
    return {x: f'{p}/{n} ({p/n:.0%})' for x, (p, n) in sorted(t.items())}


print('본', tab(M, differ)); print('(가) 안 겹침', tab(M, disj)); print('(나) 빈 모음도', tab(sets(kids, True), differ)); print('(다) 어린이 뺌', tab(sets(pub), differ))
for nm, lo, hi in (('2~3관', 2, 3), ('4~6관', 4, 6), ('7관 이상', 7, 999)): print(nm, tab({k: v for k, v in M.items() if lo <= len(v) <= hi}, differ))
print('층별 관 수 가운데값', {x: sorted(len(M[k]) for k in M if lay.get(k) == x)[sum(lay.get(k) == x for k in M) // 2] for x in set(lay[k] for k in M if k in lay)})
mon = {(r['시도'], r['시군구']) for r in csv.DictReader(open(OUT + '/P050_규칙D_월요일전관휴관_층.csv', encoding='utf-8-sig'))}
P = sets(pub); print('0 이어야 하는 값: 30곳 중 월 없는 관이 있는 곳', sum(any('월' not in s for s in P.get(k, [])) for k in mon), '· 30곳 중 셈에 든 곳', sum(k in P for k in mon), len(mon))
# 규칙 글 자체가 관별로 요일을 여럿 적었나(②만)
two = lambda L: len({frozenset(x[2] & set('월화수목금')) for x in L if x[2] & set('월화수목금')}) > 1
print('① ② 에서 글의 평일 요일 줄이 두 가지 이상 × 엇갈림', C((lay[k], any(two(b[x]['d'] or b[x]['gd']) for x in J[k]), differ(v)) for k, v in M.items() if lay.get(k) in LAYER[:2]))
with open(OUT + '/P050_층_204곳_1021.csv', 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo); w.writerow(['광역', '기초', '조례_갈래', '시행규칙', '층(조례+시행규칙)'])
    for k in KEYS: w.writerow([*k, b[k]['lab'], b[k]['r'], b[k]['L']])
