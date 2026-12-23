"""P132 덧셈(문지기 결과를 본 뒤 더함): 익히는 몫에 큰 소장 목록(평창 15091295, 발행 2022 이하)을 보탠 더 센 쉬운 방법 +
그냥 AI 시험용 문제 300권 만들기.  python3 code/P132_1223_1221_센방법.py <culture-files 사본> [문제파일]"""
import csv, hashlib, os, random, sys, io, contextlib
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, 'P132_1223_1221_문지기.py'), encoding='utf-8').read()
g = {'__name__': 'x'}
a, rest = src.split('# 나눔\n')
with contextlib.redirect_stdout(io.StringIO()): exec(a, g)
# 평창 칸 이름을 맞춤
L0 = g['load']
def load(i):
    r = L0(i)
    if i == '15091295':
        for x in r: x['서명'] = x['도서명']; x['저자'] = x['저작자']; x['발행년'] = x['발행년도']
    return r
g['load'] = load
big = [b for b in g['books']('15091295') if b['y'] <= 2022]
with contextlib.redirect_stdout(io.StringIO()): exec('# 나눔\n' + rest, g)
base = g['T']; print('원래 맡길 책', len(base))
rest2 = rest.replace("tr = [b for b in H + allo if b['y'] <= 2024]", "tr = [b for b in H + allo if b['y'] <= 2024] + BIG")
# 여러 일꾼으로 나눠 셈(값은 같음)
from multiprocessing import get_context
rest2 = rest2.replace("r2 = [m2(b) for b in T]", "r2 = PAR(m2, T)")
def PAR(f, T):
    global _f; _f = f
    with get_context('fork').Pool() as p: return p.map(_call, T, chunksize=20)
def _call(b): return _f(b)
g['BIG'] = big; g['PAR'] = PAR; exec(rest2, g)
if len(sys.argv) > 2:
    T = sorted(g['T'], key=lambda b: (b['ser'], b['y']))
    S = random.Random(1321221).sample(T, 300)
    r = {id(b): (g['m1'](b)[0], g['m2'](b)) for b in S}
    print('문제 300권 쉬운1', sum(b['k'] == r[id(b)][0] for b in S), '쉬운2', sum(b['k'] == r[id(b)][1] for b in S), '813', sum(b['k'] == '813' for b in S))
    w = csv.writer(open(sys.argv[2], 'w', encoding='utf-8', newline='')); w.writerow(['번호', '서명', '지은이', '출판사', '발행년'])
    for j, b in enumerate(S, 1): w.writerow([j, b['t'].strip(), b['au'], b['pub'], b['y']])
    print('정답 지문', hashlib.sha256('\n'.join(f'{j},{b["k"]}' for j, b in enumerate(S, 1)).encode()).hexdigest()[:16])
