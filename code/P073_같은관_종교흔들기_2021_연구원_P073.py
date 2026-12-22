"""P073 같은 관 집합으로 맞춘 갈래 비교 · 종교 갈래 흔들기.
정의: lab/board/P073/정의_2021_연구원_P073.md
쓰는 법: python3 code/P073_같은관_종교흔들기_2021_연구원_P073.py [자료 저장소들이 있는 폴더, 기본 /home/claude]
원천은 모두 공개(culture-files '제한 없음', 총람 공공누리 1유형)."""
import contextlib, io, os, subprocess, sys
from collections import Counter, defaultdict
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
# 총람은 판마다 다르다: 5daeb51(2024년 실적)과 글자까지 같은지 먼저 본다
D = (sys.argv[1] if len(sys.argv) > 1 else '/home/claude') + '/gov-lib-data'
F = 'data/chongram-lib/list.csv'
git = lambda *a: subprocess.run(['git', '-C', D, *a], capture_output=True, text=True).stdout.strip()
판id = git('rev-parse', '5daeb51fb58412cd68fb0178560600bc48d33626:' + F)
assert 판id and 판id == git('hash-object', F), '총람 판이 다르거나 5daeb51 을 못 읽음'
g = {'__name__': 'p', '__file__': f'{HERE}/x'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(f'{HERE}/P073_주제나이_1821_연구원_P073가.py', encoding='utf-8').read(), 'p', 'exec'), g)
N, topics, rank, mid, r1 = g['N'], g['topics'], g['rank'], g['mid'], g['r1']
NM = dict(g['NM'], E='영어'); NM['7'] = '남은언어'
assert len(N) == 17
영 = lambda x: x[1][:2] == '74'
# 앞 값 재현: C073-13(1위 10·1·2위 14)
c = Counter(rank(topics(o['L']), '7', 'o10') for o in N); assert (c[1], c[1] + c[2]) == (10, 14)

print('== 2절 같은 관 집합')
따 = [topics([(('E',) + tuple(x[1:])) if 영(x) else x for x in o['L']]) for o in N]
def 가운데(S, ks): return {NM[k]: r1(Fr(mid([T[k]['o10'] for T in S]))) for k in ks}
def 견주기(t, S):
    a, b = (mid([T[k]['o10'] for T in S]) for k in '79')
    print(f'  [{t}] 관 {len(S)} | 남은 언어 {r1(Fr(a))} 역사 {r1(Fr(b))} 차이 {r1(Fr(a - b))} | 남은 언어가 큰 관 {sum(T["7"]["o10"] > T["9"]["o10"] for T in S)}')
본 = [T for T in 따 if len(T) == 11]
print('  맞춘 관', len(본), 가운데(본, '0123456789E')); 견주기('맞춘 관', 본)
print('  영어가 남은 언어보다 큰 관', sum(T['E']['o10'] > T['7']['o10'] for T in 본), '| 영어가 1위', sum(rank(T, 'E', 'o10') == 1 for T in 본))
견주기('넓은 관', [T for T in 따 if '7' in T and '9' in T])
print('  17관에서 300 미만인 갈래', dict(Counter(NM[k] for T in 따 for k in '0123456789E' if k not in T)))

print('== 3절 종교 흔들기 (영어 뺌)')
S = defaultdict(list)
for o in N: S[o['sgg']] += o['L']
관, 구 = [o['L'] for o in N], list(S.values()); assert len(구) == 8
뺌 = {}
for 판, LS, 선 in (('ㄱ', 관, 300), ('ㄴ', 관, 1000), ('ㄷ', 구, 300), ('ㄹ', 구, 1000)):
    TT = 뺌[판] = [topics([x for x in L if not 영(x)], 선) for L in LS]
    for s in ('o10', 'med'):
        일 = Counter(k for T in TT for k in T if rank(T, k, s) == 1); 둘 = Counter(k for T in TT for k in T if rank(T, k, s) <= 2)
        다음 = max(v for k, v in 일.items() if k != '2')
        print(판, 선, s, '| 묶음', len(TT), '종교 순위 있는', sum('2' in T for T in TT), '| 1위', {NM[k]: v for k, v in 일.most_common()}, '| 종교 1·2위', 둘['2'], '| 종교가 가장 많다', 일['2'] > 다음)
    print('    종교 순위', sorted((rank(T, '2', 'o10') or 99) for T in TT), '남은 갈래 수', sorted(len(T) for T in TT))
가 = [i for i, T in enumerate(뺌['ㄱ']) if rank(T, '2', 'o10') == 1]
print('ㄱ 종교 1위 관', len(가), '시군구', len({N[i]['sgg'] for i in 가}), '| ㄴ 에서: 선 미달', sum('2' not in 뺌['ㄴ'][i] for i in 가), '그대로 1위', sum(rank(뺌['ㄴ'][i], '2', 'o10') == 1 for i in 가), '| ㄴ 에서 새로 1위', sum(rank(T, '2', 'o10') == 1 for i, T in enumerate(뺌['ㄴ']) if i not in 가))
print('ㄱ 종교 1위 관의 종교 권수', sorted(뺌['ㄱ'][i]['2']['n'] for i in 가), '| 2위와의 차이(%p)', sorted(float(r1(뺌['ㄱ'][i]['2']['o10'] - max(v['o10'] for k, v in 뺌['ㄱ'][i].items() if k != '2'))) for i in 가))

print('== 덧붙임')
열 = [T for T in 뺌['ㄴ'] if len(T) == 10]
print('열 갈래가 모두 1,000권 이상인 관', len(열), '1위', dict(Counter(NM[k] for T in 열 for k in T if rank(T, k, 'o10') == 1)))
있 = [i for i, T in enumerate(뺌['ㄴ']) if '2' in T]
for 판 in 'ㄱㄴ': print(판, '종교 1,000권 이상인 관만', len(있), dict(Counter(NM[k] for i in 있 for T in [뺌[판][i]] for k in T if rank(T, k, 'o10') == 1)))
