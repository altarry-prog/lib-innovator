"""P066 일곱째 바퀴: 끊김 문턱을 10일·45일로 더. 정의: lab/board/P066/정의_1921_연구원_P066.md
쓰는 법: python3 code/P066_문턱_1921_연구원_P066.py [culture-files]  (원천 공개. 구·군·관 이름은 찍지 않음. 앞 바퀴 P066_운영기관_1821 과 같은 셈)"""
import csv, gzip, io, math, os, random, re, sys, datetime as dt
from collections import Counter, defaultdict
from itertools import combinations
import numpy as np
CF = sys.argv[1] if len(sys.argv) > 1 else '../culture-files'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
D, T, YS = dt.date, dt.timedelta, range(2021, 2026)
gz = lambda p: list(csv.DictReader(io.TextIOWrapper(gzip.open(p), encoding='utf-8-sig', newline='')))
tab = lambda p: list(csv.DictReader(open(f'{ROOT}/{p}', encoding='utf-8-sig')))
C = defaultdict(Counter)
for r in gz(f'{CF}/data/15089207/latest.csv.gz'): C[r['도서관명']][D.fromisoformat(r['신청일자'][:10])] += 1
pub = sorted(r['도서관명'] for r in tab('lab/board/P066/공공41.csv'))
갈 = {r['도서관명']: r for r in tab('lab/board/P067/관갈래.csv')}
gu = {n: 갈[n]['구군'] for n in pub}
org = {n: '교육청' if 갈[n]['운영주체'] == '교육청' else '기념사업회' if n.startswith('2·28') else gu[n] for n in pub}
print('줄', sum(sum(c.values()) for c in C.values()), '| 41관', len(pub), '| 기관', len(set(org.values())), '기관마다 관 수', sorted(Counter(org.values()).values()))

철 = {y: [D(y, 7, 1)+T(i) for i in range((D(y+1, 6, 30)-D(y, 7, 1)).days+1)] for y in YS}
def runs(c, y):
    ds = 철[y]; q, out, cur = {}, [], []
    for w in range(7):
        v = [c[d] > 0 for d in ds if d.weekday() == w and d.month not in (12, 1)]; q[w] = 1-(sum(v)+.5)/(len(v)+1)
    for d in ds+[None]:
        if d and c[d] == 0: cur.append(d)
        elif cur:
            if sum(math.log(q[x.weekday()]) for x in cur)+math.log(len(ds)) < math.log(.01): out.append(cur)
            cur = []
    return out
E = [(n, y) for y in YS for n in pub if min(C[n]) < 철[y][0] and max(C[n]) > 철[y][-1] and sum(C[n][d] for d in 철[y]) >= 300]
R = {k: runs(C[k[0]], k[1]) for k in E}
Y = {y: [k for k in E if k[1] == y] for y in YS}
print('대상', len(E), '(165)')

for L in (14, 21, 30, 10, 45):
    S = {k: {d for r in R[k] if len(r) >= L for d in r} for k in E}
    P = {y: [(a, b, len(S[a] & S[b])) for a, b in combinations(Y[y], 2)] for y in YS}
    def 모두(lab):
        o = defaultdict(list)
        for k in E: o[lab[k], k[1]].append(S[k])
        return {c: set.intersection(*v) for c, v in o.items() if len(v) >= 2}
    def 둘씩(lab):
        v = [x for y in YS for a, b, x in P[y] if lab[a] == lab[b]]; return sum(v)/len(v)
    G, O = {k: gu[k[0]] for k in E}, {k: org[k[0]] for k in E}
    print(f'\n==== L={L}')
    참 = {}
    for 이름, lab in (('구·군', G), ('기관', O)):
        M = 모두(lab); v = [len(x) for x in M.values()]; cd = [(c, d) for c, x in M.items() for d in x]
        참[이름] = (sum(v), sum(x > 0 for x in v), 둘씩(lab))
        print(이름, '칸', len(set((lab[k], k[1]) for k in E)), '볼 칸', len(v), '있는 칸', 참[이름][1], '사분위', np.percentile(v, [25, 50, 75]).tolist(), '최대', max(v), '합', sum(v),
              '12·1월', sum(d.month in (12, 1) for _, d in cd), '있는 기관·구 수', len({c[0] for c, _ in cd}), '/', len({c[0] for c in M}), '둘씩 평균', f'{참[이름][2]:.4f}')
    ed = [len(x) for c, x in 모두(O).items() if c[0] == '교육청']; print('  구를 넘는 기관: 칸', len(ed), '있는 칸', sum(x > 0 for x in ed), '합', sum(ed))
    네 = defaultdict(list)
    for y in YS:
        for a, b, x in P[y]: 네['같은 기관' if O[a] == O[b] else '다른 기관', '같은 구' if G[a] == G[b] else '다른 구'].append(x)
    for k, v in sorted(네.items()): print('  둘씩', *k, '짝', len(v), '평균', f'{np.mean(v):.4f}', '가운데', np.median(v), '0일인 짝', sum(x == 0 for x in v))
    for 섞기, 묶음 in (('구·군 재현', None), ('ㄱ', None), ('ㄴ', 1)):
        base = G if 섞기 == '구·군 재현' else O; key = '구·군' if base is G else '기관'
        rd = random.Random(66); z = []
        for _ in range(1000):
            lb = {}
            for y in YS:
                for ks in ([Y[y]] if not 묶음 else [[k for k in Y[y] if G[k] == g] for g in sorted({G[k] for k in Y[y]})]):
                    g = [base[k] for k in ks]; rd.shuffle(g); lb.update(zip(ks, g))
            v = [len(x) for x in 모두(lb).values()]; z.append((sum(v), sum(x > 0 for x in v), 둘씩(lb)))
        for i, nmz in enumerate(('합', '칸 수', '둘씩 평균')):
            s = sorted(q[i] for q in z); print(f'  섞기 {섞기} {nmz}: 참 {참[key][i]:.4f} | 평균 {np.mean(s):.4f} ({s[24]:.4f}~{s[974]:.4f}) 참 이상 {sum(x >= 참[key][i]-1e-9 for x in s)}')


# ==== 값을 본 뒤 더한 셈(정의 글 4절): 문턱마다 끊긴 구간이 있는 관×철 수, 14일 아래에서 새로 잡힌 구간 수
print()
for L in (10, 14, 45):
    for 이름, K in (('교육청', [k for k in E if org[k[0]] == '교육청']), ('그 밖', [k for k in E if org[k[0]] != '교육청'])):
        print(f'L={L}', 이름, '관×철', len(K), '끊긴 구간 있음', sum(any(len(r) >= L for r in R[k]) for k in K))
print('10~13일 구간', sum(10 <= len(r) < 14 for k in E for r in R[k]), '14일 이상', sum(len(r) >= 14 for k in E for r in R[k]))
