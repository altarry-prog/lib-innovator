#!/usr/bin/env python3
"""P062 둘째: 우연 몫(닫힌 식)과 '어느 쪽도 아님' 관 가르기. 정의: lab/board/P062/정의_1221.md
쓰는 법: python3 code/P062_어느쪽도아님_1221.py [자료 저장소 폴더=/home/claude]. 합계와 분포만 찍는다."""
import collections, csv, gzip, math, os, re, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import P062_방별시각_1121 as p
from P041_중복정리_D import dedup_D
C = collections.Counter


def null(m):
    """줄 a, 칸 b 의 수 → 모든 바꿔 붙이기의 합 평균·표준편차, 제자리 뺀 평균"""
    n = len(m); r = [sum(x) / n for x in m]; c = [sum(x[j] for x in m) / n for j in range(n)]; g = sum(r) / n
    v = sum((m[i][j] - r[i] - c[j] + g) ** 2 for i in range(n) for j in range(n)) / (n - 1)
    return g * n, math.sqrt(v), (sum(map(sum, m)) - sum(m[i][i] for i in range(n))) / (n - 1)


std = dedup_D(list(csv.DictReader(gzip.open(os.path.join(p.B, 'culture-standard/data/lbrry/latest.csv.gz'), 'rt', encoding='utf-8-sig'))))
print('규칙 D 뒤', f"{sum(r['LBRRY_SE'] == '공공도서관' for r in std):,}")
eff = {r['경로']: r['시행일자'] for r in csv.DictReader(open(os.path.join(p.ORD, 'index.csv'), encoding='utf-8-sig'))}
P = collections.defaultdict(list)
for x in p.laws(): P[x[0]].append(x)
J = {k: p.judge(v) for k, v in P.items()}
E = {k: ({b for _, b in j[1]}, {b for _, b in j[2]}) for k, j in J.items() if '닫는' in j[0]}
V = collections.defaultdict(list)
for r in std:
    k = (p.GJ if r['CTPRVN_NM'] in ('전라남도', '광주광역시') else r['CTPRVN_NM'], r['SIGNGU_NM'])
    m = re.fullmatch(r'(\d{1,2}):(\d{2})(?::\d{2})?', r['WEEKDAY_OPER_COLSE_HHMM'].strip())
    if k in E and r['LBRRY_SE'] == '공공도서관' and '교육' not in r['OPER_INSTITUTION_NM'] and m and int(m[1]) * 60 + int(m[2]):
        V[k].append((int(m[1]) * 60 + int(m[2]), r['REFERENCE_DATE']))
K = sorted(V); N = sum(map(len, V.values()))
print('법규', sum(map(len, P.values())), '지자체', len(P), '| 다름', len(E), '| 붙은 곳', len(K), '관', N)
for i, t in ((1, '열람실'), (0, '자료실')):
    M = [[sum(v in E[b][i] for v, _ in V[a]) for b in K] for a in K]
    a, s, o = null(M); real = sum(M[x][x] for x in range(len(K)))
    print(f'{t} 쪽 실제 {real} {real/N:.1%} | 바꿔 붙임 평균 {a:.2f}관 {a/N:.2%} 표준편차 {s/N:.2%} | 차이 {(real-a)/N*100:.1f}%p = {(real-a)/s:.2f}배 | 제자리 뺀 평균 {o/N:.2%} | 칸 합 {sum(map(sum, M))}')
pos, near, where, when, xt, cnt, gap = C(), 0, C(), C(), C(), C(), C()
allt = re.compile(p.T)
for k in K:
    R, Y = E[k]; ex = [x for *_, t in P[k] for x in p.extract(t)]
    o1 = {x[2] for x in ex if x[0] & {'R', 'Y'} and not (x[3] and x[4])}; o2 = {x[2] for x in ex if 'S' in x[0]}
    o3 = {p.tm(m.groups()) for *_, t in P[k] for m in allt.finditer(t)}
    for v, d in V[k]:
        if v in R | Y: continue
        q = '1 더 이름' if v < min(R) else '2 자료실 틈' if v < max(R) else '3 사이' if v < min(Y) else '4 열람실 틈' if v < max(Y) else '5 더 늦음'
        w = '가' if v in o1 else '나' if v in o2 else '다' if v in o3 else '라'
        pos[q] += 1; where[w] += 1; xt[q, w] += 1; when[q, p.fmt(v)] += 1; cnt[k] += 1
        near += min(abs(v - e) for e in R | Y) <= 10
        if q[0] == '3': gap['자료실에 가까움' if v - max(R) < min(Y) - v else '열람실에 가까움' if v - max(R) > min(Y) - v else '한가운데'] += 1
n0 = sum(cnt.values())
print('어느 쪽도 아님', n0, dict(sorted(pos.items())), '| 10분 안', near, '| 사이:', dict(gap))
print('시각', dict(sorted(when.items()))); print('글 어디에', dict(sorted(where.items())), dict(sorted(xt.items())))
top = [c for _, c in cnt.most_common()]
print('몰림: 있는 곳', len(cnt), '| 1·3·5·10곳', [f'{sum(top[:i])} {sum(top[:i])/n0:.1%}' for i in (1, 3, 5, 10)], '| 분포', sorted(C(top).items()),
      '| 모두 아님인 곳', sum(cnt[k] == len(V[k]) for k in K), '그 관', sum(cnt[k] for k in K if cnt[k] == len(V[k])), '| 1곳 크기', len(V[cnt.most_common(1)[0][0]]))
A = {k: max(eff[x[2]] for x in P[k] if any(p.sets(x[3])[:2])) for k in K}; mid = sorted(A.values())[len(K) // 2]
G = {g: [k for k in K if (A[k] < mid) == (g == '옛')] for g in ('옛', '새')}; sh = {k: cnt[k] / len(V[k]) for k in K}
for g, L in G.items(): print(g, len(L), '곳', sum(cnt[k] for k in L), '/', sum(len(V[k]) for k in L), f'{sum(cnt[k] for k in L)/sum(len(V[k]) for k in L):.1%}', '지자체 평균', f'{st.mean(sh[k] for k in L):.1%}')
d = st.mean(sh[k] for k in G['옛']) - st.mean(sh[k] for k in G['새'])
print('가운데 시행일', mid, min(A.values()), max(A.values()), '| 차이', f'{d:.1%}', f"{d/(st.stdev(sh.values())*math.sqrt(1/len(G['옛'])+1/len(G['새']))):.2f}배")
# 값을 본 뒤 더한 곁표(주장 아님): 가장 많은 한 곳을 뺀 꼴, '가' 갈래의 속, 아직 시행 전인 법규
t1 = cnt.most_common(1)[0][0]
def side(ks):
    c = C()
    for k in ks:
        R, Y = E[k]
        for v, _ in V[k]:
            if v not in R | Y: c['더 이름' if v < min(R) else '자료실 틈' if v < max(R) else '사이' if v < min(Y) else '더 늦음'] += 1
    return dict(c)
print('가장 많은 한 곳', side([t1]), '| 나머지', side([k for k in K if k != t1]), '나머지 몫', f'{(n0-cnt[t1])/(N-len(V[t1])):.1%}')
z = C(); zk = collections.defaultdict(set)
for k in K:
    R, Y = E[k]; ex = [x for *_, t in P[k] for x in p.extract(t)]
    for v, _ in V[k]:
        if v in R | Y: continue
        for x in {(''.join(sorted(x[0] & {'R', 'Y'})), '평일' if x[3] else '평일 아님', '하절기' if x[4] else '하절기 아님') for x in ex if x[2] == v and x[0] & {'R', 'Y'} and not (x[3] and x[4])}: z[x] += 1; zk[x].add(k)
print("'가' 의 속(겹쳐 셈)", dict(z), {x: len(s) for x, s in zk.items()}, '| 시행일이 2026-12-22 뒤인 곳', sum(a > '2026-12-22' for a in A.values()))
print('가장 많은 한 곳은', '옛' if t1 in G['옛'] else '새', '쪽')
