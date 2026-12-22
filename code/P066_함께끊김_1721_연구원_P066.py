"""P066 다섯째 바퀴: 알려진 값 재현 + 같은 구·군이 함께 끊긴 날. 정의: lab/board/P066/정의_1721_연구원_P066.md 1·4절
쓰는 법: python3 code/P066_함께끊김_1721_연구원_P066.py [culture-files 경로]  (원천 공개, "제한 없음". 구·군·관 이름은 찍지 않음)"""
import csv, gzip, hashlib, io, json, math, os, random, sys, datetime as dt
from collections import Counter, defaultdict
import numpy as np
CF = sys.argv[1] if len(sys.argv) > 1 else '../culture-files'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
D, T = dt.date, dt.timedelta
rows = list(csv.DictReader(io.TextIOWrapper(gzip.open(f'{CF}/data/15089207/latest.csv.gz'), encoding='utf-8-sig', newline='')))
meta = json.load(open(f'{CF}/data/15089207/meta.json', encoding='utf-8'))
C = defaultdict(Counter)
for r in rows: C[r['도서관명']][D.fromisoformat(r['신청일자'])] += 1
print('== 1. 재현: 줄', len(rows), 'meta 건수', meta['건수'], '| 칸', list(rows[0]) == meta['남긴 칸'], '| 관', len(C),
      '| 신청일', min(map(min, C.values())), max(map(max, C.values())), '| meta 기준일', meta['기준일'],
      '| 기준일 뒤 줄', sum(v for c in C.values() for d, v in c.items() if d.isoformat() > meta['기준일']))
cols = meta['남긴 칸']
for enc in ('cp949', 'utf-8', 'utf-8-sig'):
    for eol in ('\r\n', '\n'):
        for q in (csv.QUOTE_MINIMAL, csv.QUOTE_ALL):
            b = io.StringIO(); w = csv.writer(b, lineterminator=eol, quoting=q); w.writerow(cols); w.writerows([r[c] for c in cols] for r in rows)
            try: x = b.getvalue().encode(enc)
            except UnicodeEncodeError: x = b.getvalue().encode(enc, 'replace')
            print('   원본 꼴', enc, repr(eol), '모두 따옴표' if q else '필요할 때만', len(x), '차', len(x)-meta['크기'], '지문 같음', hashlib.sha256(x).hexdigest()[:16] == meta['지문'])

tab = lambda p: list(csv.DictReader(open(f'{ROOT}/{p}', encoding='utf-8-sig')))
pub = [r['도서관명'] for r in tab('lab/board/P066/공공41.csv')]
갈 = [r for r in tab('lab/board/P067/관갈래.csv') if r['갈래'] == '공공']; gu = {r['도서관명']: r['구군'] for r in 갈}
YS = range(2021, 2026)
rng = lambda a, b: [a+T(i) for i in range((b-a).days+1)]
철 = {y: rng(D(y, 7, 1), D(y+1, 6, 30)) for y in YS}
def ok(c, a, b): return min(c) < a and max(c) > b and sum(v for d, v in c.items() if a <= d <= b) >= 300
def runs(c, y):
    ds = 철[y]; q = {}
    for w in range(7):
        v = [c[d] > 0 for d in ds if d.weekday() == w and d.month not in (12, 1)]
        q[w] = 1-(sum(v)+.5)/(len(v)+1)
    out, cur = [], []
    for d in ds+[None]:
        if d and c[d] == 0: cur.append(d)
        elif cur:
            if sum(math.log(q[x.weekday()]) for x in cur)+math.log(len(ds)) < math.log(.01): out.append(cur)
            cur = []
    return out
E = [(n, y) for y in YS for n in sorted(pub) if ok(C[n], D(y, 7, 1), D(y+1, 6, 30))]
R = {k: runs(C[k[0]], k[1]) for k in E}
g14 = [r for k in E for r in R[k] if len(r) >= 14]
print('C066-01·06 재현: 대상', len(E), '관', len({n for n, _ in E}), '끊긴', sum(any(len(r) >= 14 for r in R[k]) for k in E), '구간', len(g14), '날', sum(map(len, g14)), '(확인 값 165·37·139·184·8,991)')
P30 = {n for n in pub if all(ok(C[n], D(y, 1, 1), D(y, 12, 31)) for y in YS)}; print('온전 관', len(P30), '(30)')

def cells(E, lab):
    o = defaultdict(list)
    for n, y in E: o[lab[n, y], y].append(n)
    return o
def meas(E, lab, S):
    return {k: set.intersection(*(S[n, k[1]] for n in v)) for k, v in cells(E, lab).items() if len(v) >= 2}
for 판, EE in (('본', E), ('온전 30관', [k for k in E if k[0] in P30])):
    lab = {k: gu[k[0]] for k in EE}; cc = cells(EE, lab)
    print(f'\n== {판}: 구·군×철', len(cc), '1관뿐', sum(len(v) == 1 for v in cc.values()), '볼 칸', sum(len(v) >= 2 for v in cc.values()), '구·군', len({k[0] for k, v in cc.items() if len(v) >= 2}), '대상 관 수 분포', sorted(Counter(len(v) for v in cc.values()).items()))
    for L in (14, 21, 30):
        S = {k: {d for r in R[k] if len(r) >= L for d in r} for k in EE}
        M = meas(EE, lab, S); v = [len(x) for x in M.values()]; tot = sum(v); cd = [(k, d) for k, x in M.items() for d in x]
        out = sum(any(C[n][d] for n, y in EE if y == k[1] and gu[n] != k[0]) for k, d in cd)
        zero = sum(not any(C[n][d] for n in gu if gu[n] == k[0]) for k, d in cd)
        print(f'L={L} 있는 칸', sum(x > 0 for x in v), '/', len(v), '사분위', np.percentile(v, [25, 50, 75]).tolist(), '있는 칸만', np.percentile([x for x in v if x], [25, 50, 75]).tolist(), '최대', max(v), '합', tot,
              '12·1월', sum(d.month in (12, 1) for _, d in cd), '달', sorted(Counter(d.month for _, d in cd).items()), '서로 다른 날', len({d for _, d in cd}), '구·군', len({k[0] for k, _ in cd}),
              '| 바깥 신청 있음', out, f'{100*out/tot:.4f}', '| 공공45 모두 0', zero, f'{100*zero/tot:.4f}')
        print('    철별 (칸, 있는 칸, 날)', {y: (sum(k[1] == y for k in M), sum(k[1] == y and len(x) > 0 for k, x in M.items()), sum(len(x) for k, x in M.items() if k[1] == y)) for y in YS},
              '| 관 수별 (칸, 있는 칸, 날)', {m: (len(a), sum(x > 0 for x in a), sum(a)) for m in sorted({len(cc[k]) for k in M}) for a in [[len(x) for k, x in M.items() if len(cc[k]) == m]]},
              '| 다섯 철 다 있는 구·군', sum(c == 5 for c in Counter(k[0] for k, x in M.items() if x).values()))
        rd = random.Random(66); z, zc = [], []
        for _ in range(1000):
            lb = {}
            for y in YS:
                ns = [k for k in EE if k[1] == y]; g = [gu[k[0]] for k in ns]; rd.shuffle(g); lb.update(zip(ns, g))
            m = [len(x) for x in meas(EE, lb, S).values()]; z.append(sum(m)); zc.append(sum(x > 0 for x in m))
        z.sort(); s2 = sorted(zc)
        print('    섞기 합: 평균', np.mean(z), z[24], z[974], '참 이상', sum(x >= tot for x in z), '| 있는 칸: 평균', np.mean(zc), s2[24], s2[974], '참 이상', sum(x >= sum(i > 0 for i in v) for x in zc))
