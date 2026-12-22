"""P066 여섯째 바퀴: 운영 기관으로 다시 묶은 함께 끊긴 날. 정의: lab/board/P066/정의_1821_연구원_P066.md
쓰는 법: python3 code/P066_운영기관_1821_연구원_P066.py [culture-files] [culture-standard]  (원천 공개. 구·군·관 이름은 찍지 않음)"""
import csv, gzip, io, math, os, random, re, sys, datetime as dt
from collections import Counter, defaultdict
from itertools import combinations
import numpy as np
CF = sys.argv[1] if len(sys.argv) > 1 else '../culture-files'
CS = sys.argv[2] if len(sys.argv) > 2 else '../culture-standard'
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

# 표준데이터 운영기관명과 맞대기: 이름의 글자만 남기고 지역·구립 말을 덜어 이음
def nm(s): return re.sub('대구광역시교육청|대구광역시|대구|시립|구립|^(달서|수성|북|동|서|남|중)구|기념사업회|도서관|공공', '', re.sub(r'[\W_]|\(.*?\)', '', s))
별칭 = {'달서구립 가족문화도서관': '달서가족문화도서관', '달서구립 어린이도서관': '달서어린이도서관', '달서구립 영어도서관': '달서영어도서관', '대구2·28기념학생도서관': '대구광역시립2.28학생도서관'}   # 이름 꼴이 달라 손으로 이음
std = defaultdict(set)
for r in gz(f'{CS}/data/lbrry/latest.csv.gz'):
    if '대구' in (r['CTPRVN_NM'] or '') and r['LBRRY_SE'] == '공공도서관': std[r['SIGNGU_NM'], nm(r['LBRRY_NM'])].add('교육청' if '교육청' in (r['OPER_INSTITUTION_NM'] or '') else r['OPER_INSTITUTION_NM'] or '(빈칸)')
못, 다 = [], []
기관명 = defaultdict(set)
for n in pub:
    s = std.get((gu[n], nm(별칭.get(n, n))))
    if not s: 못.append(n); continue
    기관명[org[n]] |= s
    if ('교육청' in s) != (org[n] == '교육청'): 다.append(n)
print('표준데이터에 이은 관', len(pub)-len(못), '못 이은 이름', 못, '교육청 가름이 다른 관', len(다), '| 기관마다 표준데이터 운영기관명 가짓수', sorted(len(v) for v in 기관명.values()))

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

for L in (14, 21, 30):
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

# ==== 값을 본 뒤 더한 셈(정의 글 6절), L=14: 끊긴 날이 긴 관끼리 많이 겹치는 것을 덜고, 한 기관씩 빼 봄
S = {k: {d for r in R[k] if len(r) >= 14 for d in r} for k in E}; O = {k: org[k[0]] for k in E}; G = {k: gu[k[0]] for k in E}
print('\n==== 더한 셈 L=14. 끊긴 날 수의 평균: 교육청', f"{np.mean([len(S[k]) for k in E if O[k] == '교육청']):.2f}", '그 밖', f"{np.mean([len(S[k]) for k in E if O[k] != '교육청']):.2f}")
def 겹몫(a, b): m = min(len(S[a]), len(S[b])); return len(S[a] & S[b])/m if m else None   # 둘 가운데 짧은 쪽의 날 가운데 함께 끊긴 몫
네 = defaultdict(list)
for y in YS:
    for a, b in combinations(Y[y], 2):
        w = 겹몫(a, b)
        if w is not None: 네['같은 기관' if O[a] == O[b] else '다른 기관', '같은 구' if G[a] == G[b] else '다른 구'].append(w)
for k, v in sorted(네.items()): print('  겹친 몫', *k, '짝', len(v), '평균', f'{100*np.mean(v):.4f}%')
def 시험(EE, 안, 재):
    YY = {y: [k for k in EE if k[1] == y] for y in YS}
    PP = {y: [(a, b, x) for a, b in combinations(YY[y], 2) for x in [재(a, b)] if x is not None] for y in YS}
    def f(lab): v = [x for y in YS for a, b, x in PP[y] if lab[a] == lab[b]]; return sum(v)/len(v)
    t = f(O); rd = random.Random(66); z = []
    for _ in range(1000):
        lb = {}
        for y in YS:
            for ks in ([[k for k in YY[y] if G[k] == g] for g in sorted({G[k] for k in YY[y]})] if 안 else [YY[y]]):
                g = [O[k] for k in ks]; rd.shuffle(g); lb.update(zip(ks, g))
        z.append(f(lb))
    z.sort(); return f'참 {t:.4f} 평균 {np.mean(z):.4f} ({z[24]:.4f}~{z[974]:.4f}) 참 이상 {sum(x >= t-1e-9 for x in z)}'
날 = lambda a, b: len(S[a] & S[b])
print('겹친 몫 섞기 ㄱ', 시험(E, 0, 겹몫)); print('겹친 몫 섞기 ㄴ', 시험(E, 1, 겹몫))
print('교육청 관을 뺀 판 ㄱ: 날', 시험([k for k in E if O[k] != '교육청'], 0, 날), '| 몫', 시험([k for k in E if O[k] != '교육청'], 0, 겹몫))
for i, o in enumerate(sorted(set(O.values()), key=lambda o: -sum(v == o for v in O.values()))):   # 이름은 찍지 않음
    EE = [k for k in E if O[k] != o]; print(f'  한 기관 빼기 {i+1}: ㄱ', 시험(EE, 0, 날), '| ㄴ', 시험(EE, 1, 날) if o != '교육청' else '-', '| 몫 ㄱ', 시험(EE, 0, 겹몫), '| 몫 ㄴ', 시험(EE, 1, 겹몫) if o != '교육청' else '-')
