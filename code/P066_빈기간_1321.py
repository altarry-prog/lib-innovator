"""P066 희망도서 신청이 끊기는 기간. 정의: lab/board/P066/정의_1321.md
쓰는 법: python3 code/P066_빈기간_1321.py [culture-files 경로]"""
import csv, gzip, io, sys, datetime as dt
from collections import Counter, defaultdict
from statistics import median
import numpy as np
from scipy.stats import kendalltau, binomtest

CF = sys.argv[1] if len(sys.argv) > 1 else '../culture-files'
D = dt.date; one = dt.timedelta(days=1)
공공41 = '''2·28민주운동기념회관도서관|New평리도서관|북구 구수산도서관|국채보상운동기념도서관|달서구립 가족문화도서관|달서구립 도원도서관|달서구립 본리도서관|달서구립 성서도서관|달서구립 어린이도서관|달서구립 영어도서관|달성군립도서관|동구 신천도서관|대구2·28기념학생도서관|삼국유사군위도서관|대구광역시립남부도서관|대구광역시립달성도서관|대구광역시립동부도서관|대구광역시립두류도서관|대구광역시립북부도서관|대구광역시립서부도서관|대구광역시립수성도서관|북구 대현도서관|북구 태전도서관|대명어울림도서관|동구 안심도서관|서구 비원도서관|서구 비산도서관|서구어린이영어도서관|서구 어린이도서관|서구 영어도서관|수성구립 무학숲도서관|수성구립 물망이도서관|수성구립 수성못그림책도서관|수성구립 용학도서관|수성구립 책숲길도서관|수성구립 파동도서관|수성구립 고산도서관|수성구립 범어도서관|수성구립 황금책문화센터|서구 원고개도서관|이천어울림도서관'''.split('|')

def load(p):
    return list(csv.DictReader(io.TextIOWrapper(gzip.open(f'{CF}/data/{p}/latest.csv.gz'), encoding='utf-8-sig')))
rows = load('15089207'); bad = 0
C = defaultdict(Counter)
for r in rows:
    try: C[r['도서관명']][D.fromisoformat(r['신청일자'])] += 1
    except ValueError: bad += 1
hol = defaultdict(set)
for r in load('15089208'):
    try: hol[r['도서관명']].add(D.fromisoformat(r['휴관일']))
    except ValueError: pass
alld = [d for c in C.values() for d in c]
END = max(alld)
print('줄', len(rows), '관', len(C), '날짜 깨짐', bad, '범위', min(alld), END)
print('해별', dict(sorted(Counter(r['신청일자'][:4] for r in rows).items())))
print('공공판 이름', len(공공41), '자료에 없는 이름', [n for n in 공공41 if n not in C],
      '공공판 줄', sum(sum(C[n].values()) for n in 공공41))

def days(a, b): return [a + one*i for i in range((b-a).days+1)]
def mean(c, a, b): n = (b-a).days+1; return sum(c.get(a+one*i, 0) for i in range(n))/n
def mend(y, m): return (D(y+(m == 12), m % 12+1, 1)-one)
def mm(c, y, m): return mean(c, D(y, m, 1), mend(y, m))
def elig(c, a, b):
    return min(c) < a and max(c) > b and sum(v for d, v in c.items() if a <= d <= b) >= 300

def gaps(c, y, how='날', minlen=14, merge=False):
    ds = days(D(y, 7, 1), D(y+1, 6, 30)); q = {}
    for w in range(7):
        v = [c.get(d, 0) for d in ds if d.weekday() == w and d.month not in (12, 1)]
        q[w] = 1-(sum(x > 0 for x in v)+.5)/(len(v)+1) if how == '날' else np.exp(-np.mean(v))
    runs, cur = [], []
    for d in ds:
        if c.get(d, 0) == 0: cur.append(d)
        elif cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    if merge:
        out = [runs[0]] if runs else []
        for r in runs[1:]:
            btw = days(out[-1][-1]+one, r[0]-one)
            if len(btw) <= 2 and sum(c.get(d, 0) for d in btw) <= 2: out[-1] = out[-1]+r
            else: out.append(r)
        runs = out
    res = []
    for r in runs:
        lp = sum(np.log(max(q[d.weekday()], 1e-300)) for d in r)+np.log(len(ds))
        L = (r[-1]-r[0]).days+1
        if L >= minlen and lp < np.log(.01): res.append((L, r[0], r[-1], r))
    return res
창 = {'7·6': (7, 6), '8-9': (8, 9), '10-11': (10, 11), '12-1': (12, 1), '2-3': (2, 3), '4-5': (4, 5)}
def hit(g, ms): return any(d.month in ms for d in days(g[1], g[2]))
def qs(v): return [round(float(x), 2) for x in np.percentile(v, [25, 50, 75])] if len(v) else None

def run(name, libs):
    print(f'\n######## {name} ({len(libs)}관)')
    for tag, ys in (('철 2021~2025', range(2021, 2026)), ('철 2020', [2020])):
        E = [(n, y) for y in ys for n in libs if elig(C[n], D(y, 7, 1), D(y+1, 6, 30))]
        print('==', tag, '대상 관×철', len(E), '관', len({n for n, _ in E}), dict(Counter(y for _, y in E)))
        for lab, kw in (('본', {}), ('푸아송', dict(how='푸')), ('7일', dict(minlen=7)), ('21일', dict(minlen=21)), ('30일', dict(minlen=30)), ('이음', dict(merge=True))):
            G = {k: gaps(C[k[0]], k[1], **kw) for k in E}
            mx = {k: max(g, key=lambda x: x[0]) for k, g in G.items() if g}
            print(lab, '빈 기간 있음', len(mx), '/', len(E), '| 가장 긴 것 사분위', qs([g[0] for g in mx.values()]),
                  '30일+', sum(g[0] >= 30 for g in mx.values()), '60일+', sum(g[0] >= 60 for g in mx.values()),
                  '| 겨울 걸침', sum(hit(g, (12, 1)) for g in mx.values()),
                  '| 휴관 설명', sum(sum(d in hol[k[0]] for d in g[3])/len(g[3]) >= .8 for k, g in mx.items()))
            if lab != '본': continue
            print('  우연히 겨울에 걸릴 몫(길이만 같고 자리는 고르게)', round(sum(min(1, (62+g[0]-1)/(366-g[0])) for g in mx.values()), 1))
            print('  창별 가장 긴 것', {w: sum(hit(g, m) for g in mx.values()) for w, m in 창.items()})
            print('  창별 모든 빈 기간', {w: sum(any(hit(g, m) for g in gs) for gs in G.values()) for w, m in 창.items()})
            print('  철별', {y: (sum(k[1] == y for k in mx), sum(k[1] == y and hit(g, (12, 1)) for k, g in mx.items()), qs([g[0] for k, g in mx.items() if k[1] == y])) for y in ys})
            W = {k: max((g for g in gs if hit(g, (12, 1))), key=lambda x: x[0]) for k, gs in G.items() if any(hit(g, (12, 1)) for g in gs)}
            print('  겨울 빈 기간 있는 관×철', len(W), '관', len({k[0] for k in W}), '길이', qs([g[0] for g in W.values()]),
                  '시작 달', dict(Counter(g[1].month for g in W.values())), '끝난 다음날 달', dict(Counter((g[2]+one).month for g in W.values())),
                  '해 넘김', sum(g[1].year < (g[2]+one).year for g in W.values()))
            # --- 아래 네 줄은 값을 본 뒤 더한 것(정의 글 7절) ---
            op = [g[2]+one for g in W.values()]
            print('  [뒤] 다시 열린 날이 달의 1~3일', sum(d.day <= 3 for d in op), '1일', sum(d.day == 1 for d in op), '/', len(op),
                  '| 같은 시작일 가장 많은 수', {y: Counter(g[1] for k, g in W.items() if k[1] == y).most_common(1)[0][1] for y in ys}, '서로 다른 시작일', {y: len({g[1] for k, g in W.items() if k[1] == y}) for y in ys})
            ne = Counter(n for n, _ in E); nw = Counter(n for n, _ in W)
            print('  [뒤] 대상 철마다 모두 겨울 빈 기간', sum(nw[n] == ne[n] for n in ne), '한 번도 없음', sum(nw[n] == 0 for n in ne), '/', len(ne))
            z = [sum(C[n].get(d, 0) == 0 for d in days(D(y, 12, 1), D(y+1, 1, 31))) for n, y in E]
            print('  [뒤] 12·1월 62일 중 0건 날', qs(z))
            def reb(c, o):
                if o+one*84 > END: return None
                b = mean(c, o+one*29, o+one*84)
                return mean(c, o+one, o+one*28)/b if b else None
            R = {k: reb(C[k[0]], g[2]+one) for k, g in W.items()}; R = {k: v for k, v in R.items() if v is not None}
            K = {}
            for y in ys:
                o = [g[2]+one for k, g in W.items() if k[1] == y]
                if not o: continue
                o = sorted(o)[len(o)//2]
                for k in E:
                    if k[1] == y and k not in W:
                        v = reb(C[k[0]], o)
                        if v is not None: K[k] = v
            print('  되튐비 끊긴 무리', len(R), qs(list(R.values())), '1 넘음', sum(v > 1 for v in R.values()),
                  '| 안 끊긴 무리', len(K), qs(list(K.values())), '1 넘음', sum(v > 1 for v in K.values()))
            print('  되튐비 철별', {y: (qs([v for k, v in R.items() if k[1] == y]), qs([v for k, v in K.items() if k[1] == y])) for y in ys})
            for lab2, grp in (('끊긴', [k for k in E if k in W]), ('안 끊긴', [k for k in E if k not in W])):
                o = {}
                for m in (1, 2, 3):
                    v = []
                    for n, y in grp:
                        b = median(mm(C[n], y, x) for x in range(2, 12))
                        if min(C[n]) < D(y, 2, 1) and b: v.append(mm(C[n], y+1, m)/b)
                    o[m] = qs(v)
                print('  1~3월 ÷ 앞 해 평달', lab2, len(grp), o)
    for tag, ys in (('달력 2021~2025', range(2021, 2026)),):
        E = [(n, y) for y in ys for n in libs if elig(C[n], D(y, 1, 1), D(y, 12, 31))]
        def ratio(n, y, m):
            b = median(mm(C[n], y, x) for x in range(2, 12) if x != m); return mm(C[n], y, m)/b if b else None
        print('==', tag, '대상 관×해', len(E), '관', len({n for n, _ in E}))
        for m in [12]+list(range(2, 12)):
            v = [x for x in (ratio(n, y, m) for n, y in E) if x is not None]
            print('  ', m, '월 비', len(v), qs(v), '0.5 미만', sum(x < .5 for x in v), '0건', sum(x == 0 for x in v))
        for y in ys:
            L = [n for n, yy in E if yy == y]; t = {m: sum(mm(C[n], y, m) for n in L) for m in range(1, 13)}
            print('  ', y, '관', len(L), '합친 12월 비', round(t[12]/median(t[m] for m in range(2, 12)), 3),
                  '관 가운데 값', qs([x for x in (ratio(n, y, 12) for n in L) if x is not None]))
    P = [n for n in libs if all(elig(C[n], D(y, 1, 1), D(y, 12, 31)) for y in range(2021, 2026))]
    last = {n: [max(d for d in C[n] if d.year == y) for y in range(2021, 2026)] for n in P}
    doy = {n: [d.timetuple().tm_yday-(d.year == 2024) for d in v] for n, v in last.items()}
    print('== 마지막 신청일, 다섯 해 모두 대상', len(P))
    for i, y in enumerate(range(2021, 2026)):
        v = [doy[n][i] for n in P]; print('  ', y, '며칠째(365=12-31)', qs(v), '12-31', sum(x == 365 for x in v), '12-16 전', sum(x < 350 for x in v))
    t = [kendalltau(range(5), doy[n])[0] for n in P]; a = sum(x < 0 for x in t); b = sum(x > 0 for x in t)
    print('   당겨짐', a, '늦어짐', b, '그대로·못 잼', len(P)-a-b, 'p', round(binomtest(a, a+b).pvalue, 4) if a+b else None)
run('공공판', [n for n in 공공41 if n in C])
run('전부판', sorted(C))
