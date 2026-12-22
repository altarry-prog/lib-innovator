# 검증원 5 — C046-25·26·27 을 정의_1621.md 만 보고 다시 셈 (2026-12-22). 원천 공개.
# 쓰는 법: python3 code/검증_P046_1621_검증원5.py <옛 판 csv> <새 판 csv> <인구 csv>
import csv, re, sys, statistics as st
from collections import Counter, defaultdict
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))
old, new, pop = map(rd, sys.argv[1:4])
F = lambda r, k: float((r[k] or '0').replace(',', ''))
S = lambda r: F(r, 'lbrjCnnmCnt')
print('줄', len(old), len(new), Counter(r['crtrYr'] for r in old), Counter(r['crtrYr'] for r in new))
# ---- C046-25
co, cn = Counter(r['instId'] for r in old), Counter(r['instId'] for r in new)
io = {r['instId']: i for i, r in enumerate(old)}
p1 = [(io[r['instId']], j) for j, r in enumerate(new) if cn[r['instId']] == 1 and co[r['instId']] == 1]
R1 = re.compile(r'([가-힣A-Za-z0-9·.]+?(?:로|길|거리)(?:\s*\d+번?길)?)\s*(?:지하\s*)?(\d+(?:-\d+)?)(?!\d|\s*번?길)')
R2 = re.compile(r'([가-힣0-9]+(?:동|리|가))\s*(산?\s*\d+(?:-\d+)?)')
def key(r):
    a = re.sub(r'\([^)]*\)', ' ', r['instAddr'])
    m = R1.search(a) or R2.search(a)
    return m and (r['sggCd'][:4],) + tuple(re.sub(r'\s', '', g) for g in m.groups())
ko, kn = [key(r) for r in old], [key(r) for r in new]
Ko, Kn = Counter(ko), Counter(kn)
so, sn = {a for a, _ in p1}, {b for _, b in p1}
pos = {k: i for i, k in enumerate(ko)}
p2 = [(pos[k], j) for j, k in enumerate(kn) if k and j not in sn and Kn[k] == 1 and Ko[k] == 1 and pos[k] not in so]
al = p1 + p2
print('이음', len(p1), len(p2), len(al), '못 이음', len(old) - len(al), len(new) - len(al), '잇기2 전', len(old)-len(p1), len(new)-len(p1))
def ch(ps, t):
    d = [S(new[b]) - S(old[a]) for a, b in ps]; n = len(d)
    v = [sum(x < 0 for x in d), sum(x > 0 for x in d), sum(x == 0 for x in d), sum(abs(x) >= 2 for x in d), sum(x <= -2 for x in d)]
    print(t, n, v, [round(100 * x / n, 2) for x in v], sum(S(old[a]) for a, _ in ps), sum(S(new[b]) for _, b in ps), sum(d))
ch(al, '전체'); ch(p1, '번호만'); ch(p2, '주소로 더한')
for w in ('교육청', '지자체'): ch([p for p in al if new[p[1]]['lbrryFndnMnbdNm'] == w], w)
print('사립', len(al) - sum(new[b]['lbrryFndnMnbdNm'] in ('교육청', '지자체') for _, b in al), '전체 증가', sum(map(S, new)) - sum(map(S, old)))
# ---- 기준
P = defaultdict(int)
for r in pop:
    if ' ' not in r['시군구'].strip(): P[r['행정기관코드'][:2]] += int(r['총인구'])
N = Counter(r['sggCd'][:2] for r in new)
print('인구', sum(P.values()), set(N) ^ set(P))
T = [r for r in new if r['lbrryFndnMnbdNm'] in ('지자체', '교육청')]
cut = lambda x, c: sum(x >= t for t in c)
for r in T:
    s = r['sggCd'][:2]; q = P[s] / N[s]; f = F(r, 'fcar')
    r['g0'] = 4 + (int((q - 20000) // 20000) if q >= 20000 else 0)
    r['g1'] = r['g0'] + (int((f - 330) // 330) if f >= 330 else 0)
    r['f'], r['b'] = cut(f, (660, 1500, 3000, 5000)), cut(F(r, 'clctnBkDataCnt'), (2e4, 5e4, 1e5, 2e5))
E = [r for r in T if r['lbrryFndnMnbdNm'] == '교육청']; J = [r for r in T if r['lbrryFndnMnbdNm'] == '지자체']
ss = lambda x: sum(map(S, x))
print('재현', len(T), len(J), len(E), ss(T), sum(r['g1'] for r in T), 100*ss(T)/sum(r['g1'] for r in T), 100*ss(T)/sum(r['g0'] for r in T), sum(S(r) < 4 for r in T))
# ---- C046-26
val = {'연면적': lambda x: 100*ss(x)/sum(r['g1'] for r in x), '몫0': lambda x: 100*ss(x)/sum(r['g0'] for r in x), '4미만': lambda x: 100*sum(S(r) < 4 for r in x)/len(x)}
wt = {'연면적': lambda x: sum(r['g1'] for r in x), '몫0': lambda x: sum(r['g0'] for r in x), '4미만': len}
for m, v in val.items():
    print(m, '전: 교', round(v(E), 3), '지', round(v(J), 3), '차', round(v(E)-v(J), 3))
    for nm, k in (('면적', lambda r: r['f']), ('장서', lambda r: r['b']), ('겹침', lambda r: (r['f'], r['b']))):
        ce, cj = defaultdict(list), defaultdict(list)
        for r in E: ce[k(r)].append(r)
        for r in J: cj[k(r)].append(r)
        c = set(ce) & set(cj); W = sum(wt[m](ce[x]) for x in c)
        a = sum(v(cj[x]) * wt[m](ce[x]) for x in c) / W; e = v([r for x in c for r in ce[x]])
        out = [r for x in cj if x not in c for r in cj[x]]
        print('  ', nm, '지 맞춤', round(a, 3), '차', round(e - a, 3), '칸', len(c), '버림 교', len(E) - sum(len(ce[x]) for x in c), '지', len(out), Counter(r['b'] for r in out) if m == '연면적' else '')
        if m == '4미만' and nm != '겹침': print('      칸별', [(x, len(ce[x]), sum(S(r) < 4 for r in ce[x]), len(ce[x]) and round(val[m](ce[x]), 1), len(cj[x]), round(val[m](cj[x]), 1)) for x in range(5)])
# ---- C046-27
def pc(x, p):
    x = sorted(x); i = (len(x)-1)*p; a = int(i); return x[a] + (x[min(a+1, len(x)-1)] - x[a])*(i-a)
for g in ('g1', 'g0'):
    R = lambda x: [100*S(r)/r[g] for r in x]
    for nm, x in (('전체', T), ('지', J), ('교', E)): print(g, nm, [round(pc(R(x), p), 3) for p in (.25, .5, .75)])
    D = defaultdict(list)
    for r in T: D[r['sggCd'][:2]].append(r)
    if g == 'g1': print('20곳 미만', [(k, len(x)) for k, x in D.items() if len(x) < 20], '시도', sum(len(x) >= 20 for x in D.values()), {k: Counter(r['instAddr'].split()[0] for r in x).most_common(1)[0][0] for k, x in D.items()})
    print(g, sorted((round(st.median(R(x)), 2), k) for k, x in D.items() if len(x) >= 20))
print('4명 미만', sorted((round(val['4미만'](x), 2), k) for k, x in D.items() if len(x) >= 20))
