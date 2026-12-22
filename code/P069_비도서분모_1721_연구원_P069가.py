#!/usr/bin/env python3
"""*** Actions 금지 *** 비공개로 옮긴 국가도서관통계의 관 수를 찍는다. 찍힌 값을 저장소에 옮기지 않는다(어림말만).
P069 비도서까지 넣은 분모 — lab/board/P069/정의_1721_연구원_P069가.md 4절을 옮긴 것.
쓰는 법: python3 -I code/P069_비도서분모_1721_연구원_P069가.py <국가도서관통계를 푼 data/libsta 폴더>"""
import collections, csv, glob, os, sys
if os.environ.get('GITHUB_ACTIONS'): sys.exit('Actions 에서는 돌리지 않는다')
LS = sys.argv[1]; A = '소장자료_비도서 자료 수_'; W = '소장자료_연간 증가 및 제적 자료 수_연간제적자료'; S = '소장자료_도서자료수_'
PRE = {2022: '국내외_', 2023: '국내외_', 2024: '비도서_', 2025: ''}


def num(s):
    s = (s or '').replace(',', '').strip()
    return int(float(s)) if s else None


def load(y):
    by = collections.defaultdict(list); out = {}; t = '' if y == 2025 else '수'; same = [0, 0]
    for f in sorted(glob.glob(f'{LS}/{y}/*.csv')):
        for r in csv.DictReader(open(f, encoding='utf-8-sig')): by[r['libCode'].strip()].append(r)
    for k, v in by.items():
        if any((a.get(c) or '').strip() != (v[0].get(c) or '').strip() for a in v[1:] for c in set(a) | set(v[0])): continue
        r = v[0]; h = num(r[S + '국내서_합계']); w = num(r[S + '국외서_합계']); b = [num(r[A + PRE[y] + x]) for x in ('시청각자료', '기타')]
        B = None if b == [None, None] else sum(z or 0 for z in b)
        if y >= 2024 and B is not None: same[0] += B == num(r[A + PRE[y] + '합계']); same[1] += 1
        out[k] = (None if h is None else h + (w or 0), num(r[f'{W}{t}_도서자료']), B, num(r[f'{W}{t}_비도서']))
    print(y, '번호', len(out), '합계 칸과 같음', same if y >= 2024 else '-')
    return out


L = {y: load(y) for y in range(2022, 2026)}; q = lambda a, b: f'{a}/{b}={a/b:.3f}'
for y in (2023, 2024, 2025):
    a, b = L[y - 1], L[y]; G = [(*a[k], *b[k]) for k in sorted(a.keys() & b.keys()) if a[k][0] and b[k][0] and b[k][1] is not None]
    V = [(s0, b0, s1, d, b1, e) for s0, _, b0, _, s1, d, b1, e in G if None not in (b0, b1, e)]
    print(f'== {y-1}→{y} 앞 묶음', len(G), '이 묶음', len(V), '비도서 몫', q(sum(v[1] for v in V), sum(v[0] + v[1] for v in V)), '제적 중 비도서', q(sum(v[5] for v in V), sum(v[3] + v[5] for v in V)), '앞 묶음 ㉮', sum(g[5] * 100 > 7 * g[0] for g in G))
    for nm, f, g in (('㉮', lambda s0, b0, s1, d, b1, e: d * 100 > 7 * s0, lambda s0, b0, s1, d, b1, e: (d + e) * 100 > 7 * (s0 + b0)),
                     ('㉰', lambda s0, b0, s1, d, b1, e: d * 100 > 7 * (s1 + d), lambda s0, b0, s1, d, b1, e: (d + e) * 100 > 7 * (s1 + b1 + d + e))):
        X = {i for i, v in enumerate(V) if f(*v)}; Z = {i for i, v in enumerate(V) if g(*v)}
        print(' ', nm, '도서판', q(len(X), len(V)), '더한 판', q(len(Z), len(V)), '비', q(len(Z), len(X)), '도서판 중 더한 판도', q(len(X & Z), len(X)), '거꾸로', q(len(X & Z), len(Z)))
