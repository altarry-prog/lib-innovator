#!/usr/bin/env python3
"""C069-13·14·15 독립 재계산(검증원 2). Actions 에서 돌리지 말 것 — 비공개 자료의 정확한 수를 화면에 찍는다.
쓰는 법: python3 -I 이파일 <libsta 폴더> <총람 56124fd.csv> <총람 5daeb51.csv>
정의: lab/board/P069/정의_1621_나.md. 연구원 코드는 보지 않고 새로 짰다."""
import csv, glob, os, sys
from collections import Counter, defaultdict
from statistics import quantiles
import unicodedata

LIB, CH23, CH24 = sys.argv[1:4]
Y = [2022, 2023, 2024, 2025]
CODE = {'11': '서울', '26': '부산', '27': '대구', '28': '인천', '29': '광주', '30': '대전', '31': '울산', '36': '세종',
        '41': '경기', '43': '충북', '44': '충남', '46': '전남', '47': '경북', '48': '경남', '50': '제주', '51': '강원', '52': '전북'}
P = '소장자료_연간 증가 및 제적 자료 수_'


def num(v):
    v = (v or '').replace(',', '').strip()
    return None if v == '' else float(v)


def load(y):
    m = '' if y == 2025 else '수'
    d0, a0 = f'{P}연간제적자료{m}_', f'{P}연간증가자료{m}_도서자료_'
    note = {2024: P + '비고', 2025: P + '연간증가및제적자료수_비고'}.get(y)
    g, files = defaultdict(list), set()
    for f in sorted(glob.glob(f'{LIB}/{y}/*.csv')):
        fn = unicodedata.normalize('NFC', os.path.basename(f)[:-4])
        files.add(fn)
        for r in csv.DictReader(open(f, encoding='utf-8-sig')):
            s = sum(num(r[f'소장자료_도서자료수_{k}_합계']) or 0 for k in ('국내서', '국외서'))
            d = num(r[d0 + '도서자료'])
            a = sum(num(r[a0 + k]) or 0 for k in ('구입', '기증'))
            oth = [num(r[d0 + k]) for k in ('비도서', '연속간행물', '전자자료')]
            g[r['libCode'].strip()].append((s, d, a, oth, fn, (r[note] or '').strip() if note else ''))
    out, bad = {}, 0
    for c, rows in g.items():
        if len({x[:3] for x in rows}) > 1:
            bad += 1
            continue
        s, d, a, oth, _, n = rows[0]
        out[c] = dict(S=s, D=d, A=a, oth=oth, files={x[4] for x in rows}, note=n)
    print(y, '관', len(out), '겹친 번호', sum(len(v) > 1 for v in g.values()), '어긋나 뺌', bad, 'D 빈칸', sum(v['D'] is None for v in out.values()))
    return out, files


ALL = {y: load(y) for y in Y}
T = {y: ALL[y][0] for y in Y}
F = {y: ALL[y][1] for y in Y}
print('시도', {y: sorted({f.split('-')[0] for f in F[y]}) for y in (2025,)})


def link(path, y):
    R = list(csv.DictReader(open(path, encoding='utf-8-sig')))
    cc = Counter(num(r['clctnBkDataCnt']) for r in R)
    cs = Counter(v['S'] for v in T[y].values())
    bys = {v['S']: c for c, v in T[y].items()}
    out = {}
    for r in R:
        n = num(r['clctnBkDataCnt'])
        if n and n >= 1000 and cc[n] == 1 and cs[n] == 1:
            c = bys[n]
            if CODE[r['sggCd'][:2]] in {f.split('-')[0] for f in T[y][c]['files']}:
                out[c] = r['lbrryFndnMnbdNm']
    print('이음', y, len(R), len(out), Counter(out.values()))
    return out


L23, L24 = link(CH23, 2023), link(CH24, 2024)
OWN = {c: L23.get(c, L24.get(c)) for c in {**L23, **L24} if not (c in L23 and c in L24 and L23[c] != L24[c])}
print('주체', len(OWN), Counter(OWN.values()))


def rate(xs):
    xs = list(xs)
    return (round(sum(xs) / len(xs), 4), len(xs)) if xs else (None, 0)


def ok(c, t):
    a, b = T[t - 1].get(c), T[t].get(c)
    return bool(a and b and a['S'] > 0 and b['S'] > 0 and b['D'] is not None)


BASE = {t: {c for c in T[t] if ok(c, t)} for t in Y[1:]}


def over(c, t, k=7, fix=False):
    return T[t][c]['D'] * 100 > k * T[2022 if fix else t - 1][c]['S']


def book(c, t):
    a, b = T[t - 1][c], T[t][c]
    return abs(b['S'] - a['S'] - b['A'] + b['D']) * 100 <= a['S']


def cuts(vals):
    return quantiles(vals, n=4, method='inclusive')


def qof(v, q):
    return sum(v > x for x in q)


print('\n== C13')
Q = {t: cuts([T[t - 1][c]['S'] for c in BASE[t]]) for t in Y[1:]}
SIZ = {t: {c: qof(T[t - 1][c]['S'], Q[t]) for c in BASE[t]} for t in Y[1:]}
for t in (2023, 2024):
    for name, k, fix, bk in (('7', 7, 0, 0), ('5', 5, 0, 0), ('10', 10, 0, 0), ('장부', 7, 0, 1), ('고정', 7, 1, 0)):
        C = [c for c in BASE[t] & BASE[t + 1] if (not bk or (book(c, t) and book(c, t + 1))) and (not fix or T[2022].get(c, {'S': 0})['S'] > 0)]
        R, n = rate(over(c, t + 1, k, fix) for c in C if over(c, t, k, fix))
        P2, N = rate(over(c, t + 1, k, fix) for c in C)
        print(t, name, 'R', R, n, 'P2', P2, N, '배수', round(R / P2, 2))
    # 주체·크기로 나올 몫 — 뒤 해의 두 주체 관으로 다시 낸 사분위
    u = t + 1
    C = [c for c in BASE[t] & BASE[u] if OWN.get(c) in ('지자체', '교육청')]
    U = [c for c in BASE[u] if OWN.get(c) in ('지자체', '교육청')]
    q = cuts([T[u - 1][c]['S'] for c in U])
    cell = defaultdict(list)
    for c in C:
        cell[OWN[c], qof(T[u - 1][c]['S'], q)].append(over(c, u))
    prev = [c for c in C if over(c, t)]
    e = sum(rate(cell[OWN[c], qof(T[u - 1][c]['S'], q)])[0] for c in prev) / len(prev)
    r = rate(over(c, u) for c in prev)
    print('  칸 맞춤 R', r, '기대', round(e, 4), '배수', round(r[0] / e, 2))
C = BASE[2023] & BASE[2024] & BASE[2025]
k = Counter(sum(over(c, t) for t in Y[1:]) for c in C)
pr = 1
for t in Y[1:]:
    pr *= rate(over(c, t) for c in C)[0]
print('세 해', len(C), k, '내리', k[3] / len(C), '우연', pr, '배수', k[3] / len(C) / pr, '딱 한 번/한 번이라도', k[1] / (k[1] + k[2] + k[3]))

print('\n== C14')
first = {}
for t in Y[1:]:
    first[t] = {c for c, v in T[t].items() if c not in T[t - 1] and v['files'] & F[t - 1]}
for t in Y:
    z = {c: v['D'] == 0 for c, v in T[t].items() if v['D'] is not None}
    print(t, '0 몫', rate(z.values()), '주체', {o: rate(z[c] for c in z if OWN.get(c) == o) for o in ('지자체', '교육청', '사립')})
    if t == 2022:
        continue
    print('  처음', rate(z[c] for c in z if c in first[t]), '둘째', rate(z[c] for c in z if c in first.get(t - 1, ())),
          '크기', [rate(z[c] for c in BASE[t] if SIZ[t][c] == i) for i in range(4)])
    new = first[t] | first.get(t - 1, set())
    print('  0 가운데 새 관', rate(c in new for c in z if z[c]), '새 관 뺀 0', rate(z[c] for c in z if c not in new))
    for lab, want in (('0', True), ('적음', False)):
        G = [(T[t - 1][c]['S'] + T[t][c]['A'] - T[t][c]['S'] - T[t][c]['D'], T[t - 1][c]['S'], T[t - 1][c]['S'] + T[t][c]['A'] - T[t][c]['S']) for c in BASE[t] if z[c] == want]
        print('  장부', lab, '딱', rate(g[0] == 0 for g in G), '1%넘게 남는 틈(제적 뺀 뒤)', rate(g[0] * 100 > g[1] for g in G),
              '제적 뺀 틈 딱 맞거나 사라짐(제적 안 뺌)', rate(g[2] * 100 > g[1] for g in G),
              '다른 제적', rate(any(T[t][c]['oth'][i] for i in range(3)) for c in BASE[t] if z[c] == want), '비고', rate(bool(T[t][c]['note']) for c in BASE[t] if z[c] == want))
C = [c for c in T[2022] if all(c in T[y] and T[y][c]['D'] is not None for y in Y)]
pr = 1
for y in Y:
    pr *= rate(T[y][c]['D'] == 0 for c in C)[0]
Z = {c for c in C if all(T[y][c]['D'] == 0 for y in Y)}
print('내리 0', len(Z) / len(C), len(C), '우연', pr)
CB = [c for c in C if all(ok(c, t) for t in Y[1:])]
for lab, G in (('내리0', [c for c in CB if c in Z]), ('그밖', [c for c in CB if c not in Z])):
    ex = lambda c, t: T[t - 1][c]['S'] + T[t][c]['A'] - T[t][c]['S'] - T[t][c]['D'] == 0
    print(lab, len(G), '해마다 딱', [rate(ex(c, t) for c in G) for t in Y[1:]], '세 번 다 딱', rate(all(ex(c, t) for t in Y[1:]) for c in G))

print('\n== C15')
for nz in (False, True):
    for t in Y[1:]:
        U = [c for c in BASE[t] if OWN.get(c) in ('지자체', '교육청') and not (nz and T[t][c]['D'] == 0)]
        q = cuts([T[t - 1][c]['S'] for c in U])
        for nm, fn in (('넘음', lambda c: over(c, t)), ('0', lambda c: T[t][c]['D'] == 0)):
            if nz and nm == '0':
                continue
            cell = {(o, i): rate(fn(c) for c in U if OWN[c] == o and qof(T[t - 1][c]['S'], q) == i) for o in ('지자체', '교육청') for i in range(4)}
            e, l = (rate(fn(c) for c in U if OWN[c] == o) for o in ('교육청', '지자체'))
            adj = sum((cell['지자체', i][0] or 0) * cell['교육청', i][1] for i in range(4)) / e[1]
            print('0뺌' if nz else '전체', t, nm, '교육청', e, '지자체', l, '맞춘 지자체', round(adj, 4), '배수', round(e[0] / adj, 2))
            print('    묶음(교육청|지자체)', [(cell['교육청', i], cell['지자체', i]) for i in range(4)])

print('\n== 덧봄')
for t in (2024, 2025):  # 칸 몫을 뒤 해의 모든 관에서 낸 판
    U = [c for c in BASE[t] if OWN.get(c) in ('지자체', '교육청')]
    q = cuts([T[t - 1][c]['S'] for c in U])
    kk = lambda c: (OWN[c], qof(T[t - 1][c]['S'], q))
    cell = defaultdict(list)
    for c in U:
        cell[kk(c)].append(over(c, t))
    prev = [c for c in U if c in BASE[t - 1] and over(c, t - 1)]
    e = sum(rate(cell[kk(c)])[0] for c in prev) / len(prev)
    r = rate(over(c, t) for c in prev)[0]
    print('칸 몫을 모든 관에서', t, r, round(e, 4), round(r / e, 2))
for t in Y[1:]:  # ㉯ 실마리를 크기 묶음마다
    print('다른 제적 있음', t, [[rate(any(T[t][c]['oth']) for c in BASE[t] if SIZ[t][c] == i and (T[t][c]['D'] == 0) == w) for w in (True, False)] for i in range(4)])
print('내리 0 가운데 네 해 다른 제적도 모두 0', rate(not any(any(T[y][c]['oth']) for y in Y) for c in Z))
