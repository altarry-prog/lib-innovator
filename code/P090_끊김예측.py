"""P090 희망도서 신청이 끊기는 첫날·끝날 예측. 정의와 시험: lab/board/P090/2026-12-22-2321-정의와-시험.md
쓰는 법: python3 code/P090_끊김예측.py 만들기|시험 [culture-files 경로]
만들기 = 2025-06-30 뒤 줄을 버리고 후보를 가짜 철 2024 로 고름 → lab/board/P090/고른규칙.json
시험 = 고른규칙.json 을 읽어 철 2025 에 댐(관 이름은 찍지 않음)"""
import csv, gzip, io, json, math, os, sys, datetime as dt
from collections import Counter, defaultdict
from statistics import median, mean
import numpy as np
단계 = sys.argv[1]; assert 단계 in ('만들기', '시험')
CF = sys.argv[2] if len(sys.argv) > 2 else '../culture-files'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
고른 = f'{ROOT}/lab/board/P090/고른규칙.json'
D, one = dt.date, dt.timedelta(days=1)
tab = lambda p: list(csv.DictReader(open(f'{ROOT}/{p}', encoding='utf-8-sig')))
pub = [r['도서관명'] for r in tab('lab/board/P066/공공41.csv')]
갈 = {r['도서관명']: r for r in tab('lab/board/P067/관갈래.csv')}
org = {n: '교육청' if 갈[n]['운영주체'] == '교육청' else '기념사업회' if n.startswith('2·28') else 갈[n]['구군'] for n in pub}
C = {n: Counter() for n in pub}
with gzip.open(f'{CF}/data/15089207/latest.csv.gz') as f:
    for r in csv.DictReader(io.TextIOWrapper(f, encoding='utf-8-sig', newline='')):
        s = r['신청일자'][:10]
        if 단계 == '만들기' and s > '2025-06-30': continue
        if r['도서관명'] in C: C[r['도서관명']][D.fromisoformat(s)] += 1

def 자리(d):
    y = 2021 if d.month >= 7 else 2022
    return (D(y, d.month, 28 if (d.month, d.day) == (2, 29) else d.day)-D(2021, 7, 1)).days
def 대상(c, y, 원래):
    a, b = D(y, 7, 1), D(y+1, 6, 30)
    if not c or min(c) >= a or sum(v for d, v in c.items() if a <= d <= b) < 300: return False
    return max(c) > b if 원래 else any(D(y+1, 6, 1) <= d <= b for d in c)
def 긴빈(c, y):
    a = D(y, 7, 1); ds = [a+one*i for i in range((D(y+1, 6, 30)-a).days+1)]; q = {}
    for w in range(7):
        v = [c[d] > 0 for d in ds if d.weekday() == w and d.month not in (12, 1)]
        q[w] = 1-(sum(v)+.5)/(len(v)+1)
    best, cur = None, []
    for d in ds+[None]:
        if d and c[d] == 0: cur.append(d); continue
        if len(cur) >= 14 and sum(math.log(q[x.weekday()]) for x in cur)+math.log(len(ds)) < math.log(.01) and (not best or len(cur) > best[0]):
            best = (len(cur), 자리(cur[0]), 자리(cur[-1]))
        cur = []
    return best

def 방법들(P, y, k):
    """P = {(관, 철): 날 자리}, 철 < y. 돌려줌 {방법: {관: 자리}}"""
    P = {q: v for q, v in P.items() if q[1] < y}
    모두 = int(median(P.values())); out = defaultdict(dict)
    for n in pub:
        h = sorted((s, v) for (m, s), v in P.items() if m == n)
        g = [(m, s, v) for (m, s), v in P.items() if org[m] == org[n]]
        out['③모든관'][n] = 모두
        if not h:
            for x in ('①작년', '②그관', *'가나다라마바사'): out[x][n] = 모두
            continue
        b1 = h[-1][1]; b2 = int(median(v for _, v in h)); out['①작년'][n], out['②그관'][n] = b1, b2
        w = sorted((v, s-2020) for s, v in h); t = 0
        for v, x in w:
            t += x
            if t*2 >= sum(x for _, x in w): out['가'][n] = v; break
        out['나'][n] = max(h, key=lambda q: (sum(abs(q[1]-v) <= 7 for _, v in h), q[0]))[1]
        last = [v for _, s, v in g if s == y-1]
        out['다'][n] = int(median(last)) if last else b1
        out['라'][n] = (b1+out['다'][n])//2
        out['마'][n] = int((median(v for _, v in h)+median(v for *_, v in g))/2)
        for 이름, 배 in (('바', 1), ('사', 2)):
            pt = [(v, (1 if m == n else .5)*(배 if s == y-1 else 1)) for m, s, v in g]
            out[이름][n] = min({v for v, _ in pt}, key=lambda q: (-sum(x for v, x in pt if abs(q-v) <= 7), abs(q-b1), q))
    return out
def 잼(pred, 참): 
    e = [abs(pred[n]-v) for n, v in 참.items()]
    return median(e), sum(x <= 7 for x in e), len(e), round(mean(e), 1)

칸 = {'첫날': 1, '끝날': 2}
if 단계 == '만들기':
    E = [(n, y) for y in range(2021, 2025) for n in pub if 대상(C[n], y, False)]
    G = {k: g for k in E if (g := 긴빈(C[k[0]], k[1]))}
    print('읽은 마지막 날', max(max(c) for c in C.values() if c), '| 철별 (대상, 빈 기간 있음)', {y: (sum(k[1] == y for k in E), sum(k[1] == y for k in G)) for y in range(2021, 2025)})
    답 = {}
    for 이름, i in 칸.items():
        P = {k: g[i] for k, g in G.items()}; 참 = {n: v for (n, y), v in P.items() if y == 2024}
        M = 방법들(P, 2024, 이름); print(f'== 가짜 철 2024 {이름}: 방법 (가운데 값, 7일 안 관 수, 관 수, 평균)')
        S = {m: 잼(p, 참) for m, p in M.items()}
        for m in sorted(S): print('  ', m, S[m])
        답[이름] = min('가나다라마바사', key=lambda m: (-S[m][1], S[m][0], mean(abs(M[m][n]-v) for n, v in 참.items())))
    json.dump(답, open(고른, 'w'), ensure_ascii=False); print('고름', 답)
else:
    답 = json.load(open(고른)); print('고른 규칙', 답)
    E0 = [(n, y) for y in range(2021, 2026) for n in pub if 대상(C[n], y, True)]
    G0 = {k: g for k in E0 if (g := 긴빈(C[k[0]], k[1]))}
    print('알려진 값 재현: 대상', len(E0), '(165) 빈 기간', len(G0), '(139) 사분위', np.percentile([g[0] for g in G0.values()], [25, 50, 75]).tolist(), '(32·44·69)')
    자른 = {n: Counter({d: v for d, v in C[n].items() if d <= D(2025, 6, 30)}) for n in pub}   # 만들기 단계와 같은 자료
    G = {(n, y): g for y in range(2021, 2025) for n in pub if 대상(자른[n], y, False) and (g := 긴빈(자른[n], y))}
    T = [n for n, y in E0 if y == 2025]; 참G = {n: G0[n, 2025] for n in T if (n, 2025) in G0}
    print('철 2025 대상', len(T), '채점', len(참G), '빈 기간 없음', len(T)-len(참G), '앞선 빈 기간 없는 채점 관', sum(not any((n, y) in G for y in range(2021, 2025)) for n in 참G))
    모두통과 = True
    for 이름, i in 칸.items():
        M = 방법들({k: g[i] for k, g in G.items()}, 2025, 이름); 참 = {n: g[i] for n, g in 참G.items()}
        S = {m: 잼(M[m], 참) for m in ('①작년', '②그관', '③모든관')}; s = 잼(M[답[이름]], 참)
        print(f'== 철 2025 {이름}: (가운데 값, 7일 안 관 수, 관 수, 평균)'); [print('  ', m, v) for m, v in S.items()]; print('   해법', 답[이름], s)
        a, b = s[0] < min(v[0] for v in S.values()), s[1] > max(v[1] for v in S.values()); 모두통과 &= a and b
        d = [abs(M[답[이름]][n]-v)-abs(M['①작년'][n]-v) for n, v in 참.items()]
        print('   가운데 값 통과', a, '7일 몫 통과', b, '| ①보다 가까움·멂·같음', sum(x < 0 for x in d), sum(x > 0 for x in d), sum(x == 0 for x in d))
    print('통과' if 모두통과 else '통과 아님')
