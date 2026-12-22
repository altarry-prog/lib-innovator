#!/usr/bin/env python3
"""P049: 같은 도서관의 평일 닫는 시각을 자료 네 벌(표준·경기·열람실자료·법규)이 어떻게 말하나. 정의: lab/board/P049/네벌비교_정의_1321.md
쓰는 법: python3 code/P049_네벌비교_1321.py [자료 저장소 폴더=/home/claude]. 합계만 찍고 관 이름은 찍지 않는다."""
import collections, csv, gzip, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import P062_방별시각_1121 as p
import P049_자료실시간_1121 as g
import P041_중복정리_D as D
from P041_표준_열람실_맞대기 import nname, naddr, sido_ok, t_rr, t_std
from P044_휴관일풀기 import sig_key
C = collections.Counter; B = p.B
E24 = lambda v: 1440 if v == 1439 else v
rd = lambda f: list(csv.DictReader(open(os.path.join(B, 'gov-lib-data/data', f), encoding='utf-8-sig')))
ROWS = list(csv.DictReader(gzip.open(os.path.join(B, 'culture-standard/data/lbrry/latest.csv.gz'), 'rt', encoding='utf-8-sig')))
std = D.dedup_D(ROWS); pub = [r for r in std if r['LBRRY_SE'] == '공공도서관']; ok = {id(r) for r in pub}
print('원본', len(ROWS), '→ 규칙 D 뒤 공공도서관', f'{len(pub):,}', '| 모든 종류', len(std))
S = {id(r): t_std(r['WEEKDAY_OPER_COLSE_HHMM']) for r in pub}

# ② 경기 (C049-12 잇기)
x = [(i, r) for i, r in enumerate(ROWS) if r['LBRRY_SE'] in ('공공도서관', '어린이도서관')]
for f in (D.nm, lambda r: ('교', D.HD.sub('', D.nm(r))) if D.HD.match(D.nm(r)) else ('', D.nm(r)), lambda r: (D.core(r), D.tail(r))): x = D.keep_latest(x, f)
gs = [r for _, r in x if sig_key(r)[0] == '경기도']; GG = rd('gg/TBGGIBLLBR/list.csv'); L2 = {}; used = set()
cs = [sig_key(r)[1] for r in gs]; cg = [q['시군구'].split()[0] for q in GG]
def inc(a, b): return min(len(a), len(b)) >= 2 and (a in b or b in a)
for eq in (lambda a, b, c: g.n1(a) == g.n1(b), lambda a, b, c: g.n2(a, c) == g.n2(b, c), lambda a, b, c: inc(g.n2(a, c), g.n2(b, c))):
    P = [(i, j) for i, r in enumerate(gs) if i not in L2 for j, q in enumerate(GG) if j not in used and cs[i] == cg[j] and eq(r['LBRRY_NM'], q['LIBRRY_NM'], cs[i])]
    ci, cj = C(i for i, _ in P), C(j for _, j in P)
    for i, j in P:
        if ci[i] == cj[j] == 1: L2[i] = j; used.add(j)
print('① – ② 이은 줄(어린이도서관 넣어)', len(L2), end=' ')
R2, Y2 = {}, {}
for i, j in L2.items():
    if id(gs[i]) not in ok: continue
    a = g.read(GG[j]['RECSROOM_OPEN_TM_INFO']); R2[id(gs[i])] = E24(a[1]) if a and a[1] else None
    Y2[id(gs[i])] = E24(g.yread(GG[j]['READROOM_OPEN_TM_INFO']))
print('| 1,318줄 안', len(R2), '| 자료실 끝 읽음', sum(v is not None for v in R2.values()))

# ③ 열람실자료 (P041 정의 2절)
res = {}
for i, r in enumerate(rd('reading-rooms/list.csv')):
    ss = {r['sggNm'], *r['lclgvNm'].split()[1:2]}
    base = [s for s in std if sido_ok(r['ctpvNm'], s['CTPRVN_NM']) and s['SIGNGU_NM'] in ss]
    n, a = nname(r['pblibNm']), naddr(r['pblibRoadNmAddr'])
    c = [s for s in base if nname(s['LBRRY_NM']) == n]
    if len(c) != 1: c = [s for s in base if a and naddr(s['RDNMADR']) == a]
    if len(c) != 1: c = [s for s in base if min(len(n), len(nname(s['LBRRY_NM']))) >= 3 and (n in nname(s['LBRRY_NM']) or nname(s['LBRRY_NM']) in n)]
    if len(c) == 1: res[i] = (id(c[0]), E24(t_rr(r['wkdyOperEndTm'])))
dup = C(k for k, _ in res.values()); R3 = {k: v for k, v in res.values() if dup[k] == 1 and k in ok}
print('① – ③ 붙음', sum(dup[k] == 1 for k, _ in res.values()), '| 1,318줄 안', len(R3), '| 시각 읽음', sum(v is not None for v in R3.values()))

# ④ 법규 (C062-04)
Q = collections.defaultdict(list)
for y in p.laws(): Q[y[0]].append(y)
J = {k: p.judge(v) for k, v in Q.items()}
E = {k: ({E24(b) for _, b in j[1]}, {E24(b) for _, b in j[2]}) for k, j in J.items() if '닫는' in j[0]}
R4 = {}; key = {}
for r in pub:
    k = (p.GJ if r['CTPRVN_NM'] in ('전라남도', '광주광역시') else r['CTPRVN_NM'], r['SIGNGU_NM']); key[id(r)] = sig_key(r)
    if k in E and '교육' not in r['OPER_INSTITUTION_NM'] and S[id(r)] is not None: R4[id(r)] = E[k]
print('① – ④ 다르게 적은 곳', len(E), '| 붙은 관', len(R4), '곳', len({key[i] for i in R4}))


def run(name, e24):
    s = {i: (E24(v) if e24 else v) for i, v in S.items() if v is not None}
    d2 = {i: v for i, v in R2.items() if v is not None and i in s}; d3 = {i: v for i, v in R3.items() if v is not None and i in s}
    grp = collections.defaultdict(list)
    for i in s:
        h = '①' + '②' * (i in d2) + '③' * (i in d3) + '④' * (i in R4)
        grp[h].append(i)
    print(f'\n== {name} ==', {k: len(v) for k, v in sorted(grp.items())})
    pc = lambda a, b: f'{a}/{b} ({a/b:.1%})' if b else '0/0'
    sg = lambda L: len({key[i] for i in L})
    side = lambda i: '④열' if s[i] in R4[i][1] else '④자' if s[i] in R4[i][0] else '어느쪽도'
    def same(i, h, tol=0):
        v = [s[i]] + ([d2[i]] if '②' in h else []) + ([d3[i]] if '③' in h else [])
        return max(v) - min(v) <= tol and ('④' not in h or side(i) != '어느쪽도')
    T3 = T3s = 0
    for h in ('①②③④', '①②③', '①②④', '①③④'):
        L = grp[h]; a = [i for i in L if same(i, h)]; T3 += len(L); T3s += len(a)
        print(h, '관', len(L), '시군', sg(L), '| 모두 같음', pc(len(a), len(L)), C(side(i) for i in a) if '④' in h else '', '| 30분 허용', sum(same(i, h, 30) for i in L))
    print('셋 표본', T3, '시군', len({key[i] for h in grp if len(h) >= 3 for i in grp[h]}), '모두 같음', pc(T3s, T3))
    def shape(i):
        a, b, c = s[i], d2[i], d3[i]
        return 'ㄱ 셋 같음' if a == b == c else 'ㄴ ①=②' if a == b else 'ㄷ ①=③' if a == c else 'ㄹ ②=③' if b == c else 'ㅁ 다 다름'
    L4 = grp['①②③④']; T = L4 + grp['①②③']
    print('①②③ 이어진', len(T), '시군', sg(T), sorted(C(map(shape, T)).items()))
    print('넷 표본 꼴', sorted(C(map(shape, L4)).items()), '\n   ④와', sorted(C((shape(i), side(i)) for i in L4).items()), '\n   ①④', C(map(side, L4)))
    top = C(key[i] for i in L4).most_common(); print('   시군별 관 수(큰 차례)', [n for _, n in top], '| 시군마다 꼴 가짓수', C(len({shape(i) for i in L4 if key[i] == k}) for k, _ in top))
    print('방 맞춤(넷 표본): 자료실끼리 ②∈④자', pc(sum(d2[i] in R4[i][0] for i in L4), len(L4)), '| 열람실끼리 ③∈④열', pc(sum(d3[i] in R4[i][1] for i in L4), len(L4)),
          '| ②열=③', pc(sum(Y2[i] == d3[i] for i in L4 if Y2[i]), sum(bool(Y2[i]) for i in L4)), '| 섞음 ②=③', pc(sum(d2[i] == d3[i] for i in L4), len(L4)))
    print('   ②가 ④자보다 늦음/이름', sum(d2[i] > max(R4[i][0]) for i in L4), sum(d2[i] < min(R4[i][0]) for i in L4), '| ②와 ③: ②가 이름', sum(d2[i] < d3[i] for i in L4), '늦음', sum(d2[i] > d3[i] for i in L4))
    M = [i for i in T if Y2[i]]; print('   ①②③ 전체에서 ②열=③', pc(sum(Y2[i] == d3[i] for i in M), len(M)), '②=③', pc(sum(d2[i] == d3[i] for i in T), len(T)))
    print('   같은 관 위에서(②열 있음)', len(M), '②열=③', sum(Y2[i] == d3[i] for i in M), '②=③', sum(d2[i] == d3[i] for i in M), '| ②열≠③ 의 차이(분)', sorted(C(d3[i] - Y2[i] for i in M if d3[i] != Y2[i]).items()))
    # 센 뒤에 더한 곁표(정의 글 8절): 경기 자료 스스로 두 방 끝이 다르다고 한 관에서 ③과 ①은 어느 방과 같은가
    W = [i for i in M if d2[i] != Y2[i]]; w = lambda v, i: '열람실' if v == Y2[i] else '자료실' if v == d2[i] else '둘 다 아님'
    print('   ②의 두 방이 다른 관', len(W), '시군', sg(W), '③은', C(w(d3[i], i) for i in W), '①은', C(w(s[i], i) for i in W), '| 두 방이 같은 관', len(M) - len(W), '| M 시군', sg(M), sorted(C(key[i] for i in M).values())[::-1])
    print('   ①=③ 시군', sg([i for i in T if shape(i)[0] == 'ㄷ']), '①=② 시군', sg([i for i in T if shape(i)[0] == 'ㄴ']), sorted(C(key[i] for i in T if shape(i)[0] == 'ㄴ').values()), '| ㄷ 에서 ②−① (분)', sorted(C(d2[i] - s[i] for i in T if shape(i)[0] == 'ㄷ').items()), 'ㄴ 에서 ③−①', sorted(C(d3[i] - s[i] for i in T if shape(i)[0] == 'ㄴ').items()))
    print('   ②열 없는 관', len(T) - len(M), '꼴', C(shape(i) for i in T if not Y2[i]))
    f = lambda v: f'{v//60}' + (f':{v%60:02d}' if v % 60 else '')
    print('   넷 표본 (①,②,③,④자,④열)', C((f(s[i]), f(d2[i]), f(d3[i]), '/'.join(map(f, sorted(R4[i][0]))), '/'.join(map(f, sorted(R4[i][1])))) for i in L4).most_common())


run('본 값(23:59=24:00)', True); run('23:59 를 따로', False)
