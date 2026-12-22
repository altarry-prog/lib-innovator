"""검증원-5: C066-01·02·03 을 원천에서 따로 다시 계산한다.
쓰는 법: python3 검증_1321_C066.py <15089207/latest.csv.gz> <chongram list.csv> <공공41.csv>
"""
import sys, csv, gzip, re, datetime as dt
from collections import Counter, defaultdict
from math import comb
import numpy as np
D = dt.date
src, chong, names = sys.argv[1:4]
rows = list(csv.DictReader(gzip.open(src, 'rt', encoding='utf-8-sig')))
pub = [r['도서관명'] for r in csv.DictReader(open(names, encoding='utf-8-sig'))]
print('줄', len(rows), '명단', len(pub), len(set(pub)), '자료 관 이름', len({r['도서관명'] for r in rows}),
      '날짜', min(r['신청일자'] for r in rows), max(r['신청일자'] for r in rows))
ch = list(csv.DictReader(open(chong, encoding='utf-8-sig')))
dg = [r for r in ch if r['instAddr'].strip().startswith('대구')]
print('총람 줄', len(ch), Counter(r['crtrYr'] for r in ch), '대구', Counter(r['lbrryFndnMnbdNm'] for r in dg))
gong = sorted(r['lbrryNm'] for r in dg if r['lbrryFndnMnbdNm'] in ('지자체', '교육청'))
print('총람 공공', len(gong), gong)
print('총람 그밖', sorted(r['lbrryNm'] for r in dg if r['lbrryFndnMnbdNm'] not in ('지자체', '교육청')))
nm = Counter(r['도서관명'] for r in rows)
print('명단에 있고 자료에 없음', set(pub) - set(nm))
print('명단 밖 자료 이름', [(k, v) for k, v in nm.most_common() if k not in pub])
print('대괄호 앞머리/꼬리표', Counter(t for r in rows for t in re.findall(r'\[[^\]]{0,12}\]', r['서명']) if re.search('취소|거절|반려|보류|불가|중복|완료', t)).most_common(20))
print('취소 글자 든 줄', sum('취소' in r['서명'] for r in rows), '공공41', sum('취소' in r['서명'] and r['도서관명'] in pub for r in rows))

def q(a): return [round(float(x), 4) for x in np.percentile(a, [25, 50, 75])]

def run(rows, tag):
    print('\n=====', tag, len(rows))
    c = defaultdict(Counter)
    for r in rows:
        if r['도서관명'] in P: c[r['도서관명']][D.fromisoformat(r['신청일자'])] += 1
    f = {k: min(v) for k, v in c.items()}; l = {k: max(v) for k, v in c.items()}
    one = dt.timedelta(1)
    def target(k, a, b):
        return k in c and f[k] < a and l[k] > b and sum(v for d, v in c[k].items() if a <= d <= b) >= 300
    # 01
    wins = {'12·1': (12, 1), '10·11': (10, 11), '2·3': (2, 3), '8·9': (8, 9), '7·6': (7, 6), '4·5': (4, 5)}
    n = 0; ks = set(); L = []; wi = 0; exp = 0; allw = Counter(); tie = 0; longw = Counter()
    for y in range(2021, 2026):
        a, b = D(y, 7, 1), D(y + 1, 6, 30)
        days = [a + one * i for i in range((b - a).days + 1)]
        for k in sorted(P):
            if not target(k, a, b): continue
            n += 1; ks.add(k)
            pr = {}
            for w in range(7):
                dd = [d for d in days if d.weekday() == w and d.month not in (12, 1)]
                pr[w] = (sum(d in c[k] for d in dd) + .5) / (len(dd) + 1)
            runs = []; cur = []
            for d in days + [None]:
                if d is not None and d not in c[k]: cur.append(d); continue
                if len(cur) >= 14 and np.prod([1 - pr[x.weekday()] for x in cur]) * len(days) < .01: runs.append(cur)
                cur = []
            if not runs: continue
            m = max(map(len, runs)); top = [r for r in runs if len(r) == m]; tie += len(top) > 1
            L.append(m); wi += any(d.month in (12, 1) for d in top[0]); exp += min(1, (62 + m - 1) / (366 - m))
            for w, ms in wins.items():
                allw[w] += any(d.month in ms for r in runs for d in r)
                longw[w] += any(d.month in ms for d in top[0])
    print('01 대상', n, '관', len(ks), '있음', len(L), round(100 * len(L) / n, 1), q(L), '30+', sum(x >= 30 for x in L), '60+', sum(x >= 60 for x in L),
          '겨울', wi, round(100 * wi / len(L), 1), '기대', round(exp, 2), dict(allw), '동률', tie, '가장 긴 것 창', dict(longw))
    # 02
    def ml(y, m): return ((D(y + (m == 12), m % 12 + 1, 1)) - D(y, m, 1)).days
    R = []; z = 0; fake = defaultdict(list); summ = {}; ks = set(); zero = 0
    for y in range(2021, 2026):
        tot = np.zeros(13)
        for k in sorted(P):
            if not target(k, D(y, 1, 1), D(y, 12, 31)): continue
            ks.add(k); v = np.zeros(13)
            for d, x in c[k].items():
                if d.year == y: v[d.month] += x
            z += v[12] == 0
            v = np.array([0] + [v[m] / ml(y, m) for m in range(1, 13)]); tot += v
            den = np.median(v[2:12]); zero += den == 0
            R.append(v[12] / den if den else np.nan)
            for m in range(2, 12):
                den = np.median([v[j] for j in range(2, 12) if j != m]); fake[m].append(v[m] / den if den else np.nan)
        summ[y] = round(tot[12] / np.median(tot[2:12]), 4)
    R = np.array(R)
    print('02 대상', len(R), '관', len(ks), q(R), '<0.5', (R < .5).sum(), round(100 * (R < .5).mean(), 1), '0건', int(z), round(100 * z / len(R), 1), summ, '분모0', zero)
    print('   가짜달', {m: (round(float(np.median(v)), 3), int((np.array(v) < .5).sum())) for m, v in fake.items()})
    # 03
    ys = range(2021, 2026)
    G = [k for k in sorted(P) if all(target(k, D(y, 1, 1), D(y, 12, 31)) for y in ys)]
    last = {k: [max(d for d in c[k] if d.year == y) for y in ys] for k in G}
    doy = {k: [d.timetuple().tm_yday - (d.year % 4 == 0) for d in v] for k, v in last.items()}
    S = [np.sign(sum(np.sign(v[j] - v[i]) for i in range(5) for j in range(i + 1, 5))) for v in doy.values()]
    neg, pos = S.count(-1), S.count(1); N = neg + pos
    p = min(1, 2 * sum(comb(N, i) for i in range(min(neg, pos) + 1)) / 2 ** N)
    print('03 관', len(G), '가운데', [float(np.median([v[i] for v in doy.values()])) for i in range(5)], '음', neg, '양', pos, '0', S.count(0), 'p', round(p, 4),
          '12/16 앞', [sum(v[i] < D(v[i].year, 12, 16) for v in last.values()) for i in range(5)],
          '12월 신청 0', [sum(v[i].month < 12 for v in last.values()) for i in range(5)])
P = set(pub)
run(rows, '전부')
run([r for r in rows if not re.search(r'\[\s*취소\s*\]', r['서명'])], '[취소] 꼬리표 뺌')
run([r for r in rows if '취소' not in re.sub(r'\s', '', r['서명'][-8:]) and not re.search(r'\[[^\]]*취소[^\]]*\]', r['서명'])], '넓게 취소 뺌')

# ---- 덧붙임: 명단 따로 잇기, 취소 줄의 쏠림, 같은 관만으로 본 해별 12월 비
print('\n===== 덧붙임')
def key(s):
    s = re.sub(r'[\s·.()]', '', s)
    s = re.sub(r'^대구(광역시)?(교육청)?(시립|립)?', '', s)
    s = re.sub(r'^(동구|북구|서구|달서구|수성구|달성군)(구립|립)?', '', s) if not re.search('영어|어린이', s) else s.replace('구립', '')
    return s.replace('달서구', '달서').replace('도서관', '')
A, B = defaultdict(list), defaultdict(list)
for s in gong: A[key(s)].append(s)
for s in nm: B[key(s)].append(s)
hit = {k for k in A if k in B}
print('기계로 이은 총람 관', sum(len(A[k]) for k in hit), '못 이음', [A[k] for k in A if k not in hit], '여럿', [(A[k], B[k]) for k in hit if len(A[k]) > 1 or len(B[k]) > 1])
got = {s for k in hit for s in B[k]}
print('이은 것−명단', got - P, '명단−이은 것', P - got)
can = Counter(r['도서관명'] for r in rows if '취소' in r['서명'])
print('취소 글자 줄의 관 수', len(can), '많은 순 몫', [round(v / sum(can.values()), 2) for _, v in can.most_common(5)], '해', sorted(Counter(r['신청일자'][:4] for r in rows if '취소' in r['서명']).items()))
c = defaultdict(Counter)
for r in rows:
    if r['도서관명'] in P: c[r['도서관명']][D.fromisoformat(r['신청일자'])] += 1
def ok(k, a, b): return min(c[k]) < a and max(c[k]) > b and sum(v for d, v in c[k].items() if a <= d <= b) >= 300
G = [k for k in c if all(ok(k, D(y, 1, 1), D(y, 12, 31)) for y in range(2021, 2026))]
for y in range(2021, 2026):
    t = np.zeros(13)
    for k in G:
        for d, x in c[k].items():
            if d.year == y: t[d.month] += x
    m = [t[i] / ((D(y + i // 12, i % 12 + 1, 1) - D(y, i, 1)).days) for i in range(1, 13)]
    print('같은', len(G), '관', y, round(m[11] / float(np.median(m[1:11])), 3))
T = [r for r in rows if re.search(r'[\[(][^\])]*취소[^\])]*[\])]', r['서명']) or r['서명'].strip() == '이용자취소']
k = Counter(r['도서관명'] for r in T)
print('꼬리표 줄', len(T), '공공41', sum(v for a, v in k.items() if a in P), '관', len(k), '위 둘 몫', round(sum(v for _, v in k.most_common(2)) / len(T), 3), '해', sorted(Counter(r['신청일자'][:4] for r in T).items()))
