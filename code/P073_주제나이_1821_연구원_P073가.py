"""P073 주제(KDC 큰 갈래)별 발행 나이 — 청구기호가 있는 공개 소장 목록.
정의: lab/board/P073/정의_1821_연구원_P073가.md
쓰는 법: python3 code/P073_주제나이_1821_연구원_P073가.py [자료 저장소들이 있는 폴더, 기본 /home/claude]
원천은 모두 공개(culture-files '제한 없음', 총람 공공누리 1유형)."""
import contextlib, io, os, re, sys
from collections import Counter, defaultdict
from fractions import Fraction as Fr
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__))
P = {'__name__': 'p'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(f'{HERE}/P073_장서나이_1621_가.py', encoding='utf-8').read(), 'p', 'exec'), P)
read, year, KID, OUT = P['read'], P['year'], P['KID'], P['OUT']
RES = {(o['i'], o['name']): o for o in P['res']}
print('앞 바퀴 재현:', dict(Counter(o['k'] for o in P['res'])))
RX = re.compile(r'(?<!\d)(\d)\d\d(?!\d)')
NM = dict(zip('0123456789', '총류 철학 종교 사회 자연 기술 예술 언어 문학 역사'.split()))
OLD, ENG = {'15077187', '15053055'}, {'15112366', '15112422'}


def r1(f, d='0.1'): return str((Decimal(f.numerator) / Decimal(f.denominator)).quantize(Decimal(d), ROUND_HALF_UP))
def mid(v): v = sorted(v); n = len(v); return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def load():
    out = []
    for i, col, mp in P['L']:
        R, m = read(i); ks = list(R[0])
        if '청구기호' not in ks: continue
        yc = [c for c in ks if re.search('발행년|발행연|출판년|출판연', c)][0]
        sc = [c for c in ks if re.match('자료실|서가$|배가상태$|자료상태$', c)]
        kc = [c for c in ks if re.match('자료실', c)]
        tc = [c for c in ks if c in ('서명', '도서명', '자료명')][0]
        for nm, key in (mp.items() if col else [(None, mp)]):
            seen, L = set(), []
            for r in R:
                if col and r[col] != nm: continue
                g = r.get('등록번호')
                if g:
                    if g in seen: continue
                    seen.add(g)
                cut = any(OUT.search(r[c] or '') for c in sc)
                if cut and i not in OLD: continue
                x = RX.search(r['청구기호'] or ''); b = RES[i, key[1]]['base']; y = year(r[yc])
                a = max(0, b - y) if y is not None and y <= b + 1 else None
                L.append((x[1] if x else '-', x[0] if x else '', a, bool(kc and KID.search(r[kc[0]] or '')),
                          bool(re.search('블루레이|DVD', r[tc] or '', re.I)), r if i in OLD else None, cut))
            o = RES[i, key[1]]; every = L if i in OLD else None; L = [x for x in L if not x[6]]; assert len(L) == o['flt']
            out.append(dict(every=every, i=i, name=key[1], sgg=key[0], L=L, q=o['q'], k=o['k'], room=bool(kc)))
    return out


def topics(L, floor=300):
    G = defaultdict(list)
    for x in L:
        if x[2] is not None and x[0] != '-': G[x[0]].append(x[2])
    return {k: dict(n=len(a), med=sorted(a)[(len(a) - 1) // 2], o10=Fr(100 * sum(v > 10 for v in a), len(a))) for k, a in G.items() if len(a) >= floor}


def rank(T, k, s): return 1 + sum(v[s] > T[k][s] for v in T.values()) if k in T else None


def judge(t, LS, floor=300):
    TT = [topics(L, floor) for L in LS]
    for s in ('o10', 'med'):
        c = Counter(rank(T, '7', s) for T in TT); n = len(TT)
        print(f'  [{t}] {s}: 관(묶음) {n}, 언어 1위 {c[1]}, 1·2위 {c[1] + c[2]}, 순위 분포', dict(sorted(c.items(), key=lambda z: (z[0] is None, z[0] or 0))))
    return TT


A = load()
# 알려진 값 재현: 앞 바퀴 월평·서산의 언어 10년 넘은 몫(나간 책 + 꽂힌 책) 21.9 / 78.2
for o in A:
    if o['i'] == '15077187': L = [x for x in o['every'] if x[5]['대출상태'] == '대출중' or (x[5]['대출상태'] == '대출가능' and x[5]['자료상태'] == '이용가능')]
    elif o['i'] == '15053055': L = [x for x in o['every'] if x[5]['배가상태'] in ('관외대출자료', '배가자료(소장자료)')]
    else: continue
    T = topics(L); print('재현', o['i'], {NM[k]: r1(v['o10']) for k, v in sorted(T.items())})
for o in A:
    if o['i'] in OLD: o['g'] = '앞 두 관'
    elif o['i'] in ENG or o['k'] != '전체': o['g'] = '따로'
    else: o['g'] = '본'
N = [o for o in A if o['g'] == '본']; print('본 판 관', len(N), '시군구', len({o['sgg'] for o in N}), '권', sum(len(o['L']) for o in N), '비', r1(Fr(min(o['q'] for o in N)), '0.01'), r1(Fr(max(o['q'] for o in N)), '0.01'))
miss = [Fr(100 * sum(x[0] == '-' for x in o['L']), len(o['L'])) for o in N]; print('갈래 못 읽음 % 가장 큰 관', r1(max(miss), '0.01'))
h = Counter(x[1][:2] for o in N for x in o['L']); print('KDC 확인: 74x', h['74'], '42x', h['42'], '84x', h['84'], '82x', h['82'])
print('\n== 판정'); TT = judge('본', [o['L'] for o in N])
S = defaultdict(list)
for o in N: S[o['sgg']] += o['L']
judge('시군구 한 표', S.values())
judge('비 0.9~1.1', [o['L'] for o in N if .9 <= o['q'] <= 1.1]); judge('1,000권 선', [o['L'] for o in N], 1000)
judge('어린이 방 뺌', [[x for x in o['L'] if not x[3]] for o in N if o['room']]); judge('어린이 방만', [[x for x in o['L'] if x[3]] for o in N if o['room'] and sum(x[3] for x in o['L']) > 1000])
judge('블루레이·DVD 뺌', [[x for x in o['L'] if not x[4]] for o in N])
print('\n== 갈래마다 (관 하나 = 한 표)')
for k in '0123456789':
    V = [T[k] for T in TT if k in T]
    f = lambda s, g: sum(g(T.values(), key=lambda v: v[s])[s] == T[k][s] for T in TT if k in T)
    print(k, NM[k], '관', len(V), '| 가운데 나이', min(v['med'] for v in V), mid([v['med'] for v in V]), max(v['med'] for v in V), '| 10년 넘음', *(r1(Fr(g([v['o10'] for v in V]))) for g in (min, mid, max)), '| 10년 넘음 1위', f('o10', max), '꼴찌', f('o10', min), '| 1·2위', sum(rank(T, k, 'o10') <= 2 for T in TT if k in T))
a = [max(v['o10'] for v in T.values()) - min(v['o10'] for v in T.values()) for T in TT]
b = [max(v) - min(v) for v in ([T[k]['o10'] for T in TT if k in T] for k in '0123456789')]
print('관 안의 갈래 차이(%p)', *(r1(Fr(g(a))) for g in (min, mid, max)), '| 갈래 안의 관 차이(%p)', *(r1(Fr(g(b))) for g in (min, mid, max)))
al = [Fr(100 * sum(x[2] > 10 for x in o['L'] if x[2] is not None), sum(x[2] is not None for x in o['L'])) for o in N]
d = [T['7']['o10'] - q for T, q in zip(TT, al) if '7' in T]; print('언어 − 관 전체(%p)', *(r1(Fr(g(d))) for g in (min, mid, max)), '더 큰 관', sum(x > 0 for x in d), '/', len(d))
print('\n== 언어를 둘로')
both = []
for o, q, T in zip(N, al, TT):
    p = [[x[2] for x in o['L'] if x[0] == '7' and x[2] is not None and (x[1][:2] == '74') == e] for e in (True, False)]
    if min(map(len, p)) >= 300: both.append([Fr(100 * sum(v > 10 for v in z), len(z)) for z in p] + [q])
print('관', len(both), '영어', *(r1(Fr(g([x[0] for x in both]))) for g in (min, mid, max)), '나머지 언어', *(r1(Fr(g([x[1] for x in both]))) for g in (min, mid, max)), '영어가 더 늙은 관', sum(x[0] > x[1] for x in both), '| 관 전체보다 늙은 관: 영어', sum(x[0] > x[2] for x in both), '나머지', sum(x[1] > x[2] for x in both))
print('\n== 관마다(이름 없이)')
for n, (o, T) in enumerate(zip(N, TT)): print('관', '가나다라마바사아자차카타파하거너더'[n], '언어 순위 10년/가운데', rank(T, '7', 'o10'), rank(T, '7', 'med'), '| 큰 차례', ' '.join(f"{NM[k]}{r1(v['o10'])}" for k, v in sorted(T.items(), key=lambda z: -z[1]['o10'])))
print('\n== 곁')
for o in A:
    if o['g'] != '본': T = topics(o['L']); print(o['g'], o['i'], o['k'], r1(Fr(o['q']), '0.01'), '언어 순위', rank(T, '7', 'o10'), rank(T, '7', 'med'), ' '.join(f"{NM[k]}{r1(v['o10'])}/{v['med']}" for k, v in sorted(T.items(), key=lambda z: -z[1]['o10'])))
print('\n== 덧붙임 1: 언어를 영어 뺀 나머지 언어로 바꿔 순위')
judge('영어(74x) 뺌', [[x for x in o['L'] if x[1][:2] != '74'] for o in N])
print('== 덧붙임 2: 관 차이와 갈래 차이를 표준편차로 (열 갈래가 다 있는 관만)')
F = [T for T in TT if len(T) == 10]; import statistics as st
print('관', len(F), '관 평균들의 표준편차', round(st.pstdev([float(sum(v['o10'] for v in T.values()) / 10) for T in F]), 1), '갈래 평균들의 표준편차', round(st.pstdev([float(sum(T[k]['o10'] for T in F) / len(F)) for k in '0123456789']), 1))
print('== 덧붙임 3: 용두 구분 칸')
import csv
R, _ = read('15112366'); o = next(o for o in P['res'] if o['i'] == '15112366')
h24 = o['h']; R = [r for r in R if not any(OUT.search(r[c] or '') for c in ('배가상태', '자료실명'))]; assert len(R) == o['flt']
for t, f in (('모두', lambda r: True), ('부록 뺌', lambda r: r['구분'] != '부록'), ('복본 뺌', lambda r: r['원_복본구분'] != '복본'), ('부록·복본 뺌', lambda r: r['구분'] != '부록' and r['원_복본구분'] != '복본')):
    n = sum(map(f, R)); print(t, n, '총람 2024년 실적', h24, r1(Fr(n, h24), '0.001'))
