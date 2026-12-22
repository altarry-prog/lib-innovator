"""P082 덧잇기: 새 판의 빈 관 번호를 도로명 주소·면적·이름으로 옛 판과 잇고, 문턱 아래 관의 새 관 몫을 다시 센다.
정의 lab/board/P082/정의_2121_연구원_P082다.md 8절(첫 계산 뒤에 더한 규칙). 원천은 앞 코드와 같음(모두 공개).
쓰는 법: python3 이파일 <gov-lib-data 경로>. 관 이름은 찍지 않는다(끝에 '보기' 를 붙이면 눈으로 볼 줄을 찍음 — 게시 금지)."""
import contextlib, io, os, re, runpy, sys
from collections import Counter
from statistics import median
from scipy.stats import fisher_exact
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'P082_몰림새관_2121_연구원_P082다.py'))
L, O, T, B, H, sd, I, cn, co = [g[k] for k in ('L', 'O', 'T', 'B', 'H', 'sd', 'I', 'cn', 'co')]
짝, 단계 = {}, {}
for i, x in enumerate(L):
    if I(x) and cn[I(x)] == 1 and co[I(x)] == 1:
        짝[i] = next(j for j, y in enumerate(O) if I(y) == I(x)); 단계[i] = '번호'
def 주소(x):
    m = re.match(r'(.*?(?:로|길)\s*\d+(?:-\d+)?)(?=[^\d가-힣-]|$)', x['instAddr'].split('(')[0].split(',')[0])
    return (x['sggCd'][:2], ''.join(m.group(1).split()[1:])) if m else None
def 면적(x): return (x['sggCd'], float(x['fcar'])) if float(x['fcar'] or 0) > 0 else None
def 이름(x): return (x['sggCd'], ''.join(x['lbrryNm'].split()))
for 표, k in (('주소', 주소), ('이름', 이름), ('면적', 면적)):
    nl = [i for i in range(len(L)) if i not in 짝]; ol = [j for j in range(len(O)) if j not in set(짝.values())]
    a, b = Counter(k(L[i]) for i in nl), Counter(k(O[j]) for j in ol); at = {k(O[j]): j for j in ol}
    for i in nl:
        q = k(L[i])
        if q and a[q] == 1 and b[q] == 1: 짝[i] = at[q]; 단계[i] = 표
print('이음 단계', Counter(단계.values()), '새 판에 남음', len(L) - len(짝), '옛 판에 남음', len(O) - len(짝))
ix = {id(x): i for i, x in enumerate(L)}
이음 = lambda x: ix[id(x)] in 짝
아 = [x for x in T if B(x) < H[sd(x)]]; 위 = [x for x in T if B(x) >= H[sd(x)]]
for 표, s in (('아래', 아), ('위', 위), ('모두', T), ('아래 1.5만', [x for x in 아 if H[sd(x)] == 15000]), ('아래 3만', [x for x in 아 if H[sd(x)] == 30000])):
    z = sum(not 이음(x) for x in s); print(표, len(s), '두 해 다', len(s) - z, '못 찾음', z, f'{100 * z / len(s):.2f}%', Counter(단계.get(ix[id(x)], '-') for x in s))
a, b = sum(not 이음(x) for x in 아), sum(not 이음(x) for x in 위)
print('피셔', fisher_exact([[a, len(아) - a], [b, len(위) - b]]), '새 관 가운데 아래인 몫', a, a + b, round(100 * a / (a + b), 1), '장서 가운데 새/이은', median(B(x) for x in T if not 이음(x)), median(B(x) for x in T if 이음(x)))
for 고름, ss in (('번호만', ('번호',)), ('모두', ('번호', '주소', '이름', '면적'))):
    mv, d = Counter(), []
    for x in T:
        i = ix[id(x)]
        if 단계.get(i) not in ss: continue
        o, y, t = B(O[짝[i]]), B(x), H[sd(x)]
        if not o or not y: mv['값 0', o < t, y < t] += 1; continue
        mv['옛 아래' if o < t else '옛 위', '새 아래' if y < t else '새 위'] += 1
        if o < t and y < t: d.append((y - o, t - y))
    print(고름, dict(mv), '계속 아래: 늚', sum(p > 0 for p, _ in d), '준', sum(p < 0 for p, _ in d), '같음', sum(p == 0 for p, _ in d), '순증 가운데', median(p for p, _ in d))
if '보기' in sys.argv:
    for x in L:
        i = ix[id(x)]
        if i not in 짝: print('못', x['sggCd'], x['lbrryNm'], x['fcar'], B(x), x['instAddr'][:45], '아래' if B(x) < H[sd(x)] else '')
    남 = set(range(len(O))) - set(짝.values())
    for j in sorted(남, key=lambda j: O[j]['sggCd']): print('옛', O[j]['sggCd'], O[j]['lbrryNm'], O[j]['fcar'], B(O[j]), O[j]['instAddr'][:45])
    for i, z in 단계.items():
        if z in ('면적', '주소', '이름'):
            y = O[짝[i]]; p, q = B(L[i]), B(y)
            if z == '면적' or not q or abs(p - q) > .2 * q: print(z, L[i]['lbrryNm'], '|', y['lbrryNm'], p, q, '|', L[i]['instAddr'][:35], '|', y['instAddr'][:35])
