"""C069-10·11·12 독립 재계산 (검증원 1, 2026-12-22 16시 바퀴).

Actions 에서 돌리지 말 것 — 비공개로 옮긴 자료의 수를 화면에 찍는다.
쓰는 법: python3 -I <이 파일> <data/libsta 폴더>
정의: lab/board/P069/정의_1621_가.md 2~6절. 연구원 코드는 보지 않고 짬.
"""
import collections
import csv
import glob
import os
import sys

BASE = sys.argv[1]
B = '소장자료_도서자료수_'
G = '소장자료_연간 증가 및 제적 자료 수_'
odd = collections.Counter()


def num(s, tag):
    s = (s or '').strip().replace(',', '')
    if not s:
        return None
    try:
        v = float(s)
    except ValueError:
        odd[tag, '숫자 아님'] += 1
        return None
    if v < 0 or v != int(v):
        odd[tag, '음수·소수'] += 1
    return int(v) if v == int(v) else v


def load(y):
    rows = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(BASE, str(y), '*.csv'))):
        with open(f, encoding='utf-8-sig', newline='') as fp:
            for r in csv.DictReader(fp):
                r = {(k or '').strip(): (v or '') if not isinstance(v, list) else '|'.join(v) for k, v in r.items()}
                rows[r['libCode'].strip()].append(r)
    dup = diff = 0
    out = {}
    s = '' if y == 2025 else '수'
    for c, rs in rows.items():
        if not c:
            odd[y, '번호 빈칸'] += len(rs)
            continue
        if len(rs) > 1:
            dup += 1
            keys = set().union(*rs)
            if any(len({r.get(k, '') for r in rs}) > 1 for k in keys):
                diff += 1
                continue
        r = rs[0]
        dom = num(r[B + '국내서_합계'], y)
        fo = num(r[B + '국외서_합계'], y)
        buy = num(r[G + f'연간증가자료{s}_도서자료_구입'], y)
        gift = num(r[G + f'연간증가자료{s}_도서자료_기증'], y)
        out[c] = (None if dom is None else dom + (fo or 0),
                  num(r[G + f'연간제적자료{s}_도서자료'], y),
                  None if buy is None and gift is None else (buy or 0) + (gift or 0))
    print(y, '번호', len(rows), '겹침', dup, '달라서 뺌', diff, '남음', len(out))
    return out


def over(x, d, t=7):
    return x * 100 > t * d


def q(a, b):
    return f'{a}/{b}={a / b:.3f}' if b else f'{a}/0'


def show(name, L, t=7):
    dn = [r for r in L if r[0] > r[1]]
    ge = [r for r in dn if r[2] >= r[0] - r[1]]
    print(f' [{name}] n={len(L)}  준 관 중 제적>=순감 {q(len(ge), len(dn))}  어긋남 {len(dn) - len(ge)}')
    N = {r[4] for r in L if over(r[0] - r[1], r[0], t)}
    D = {}
    for k, den in (('전년말', lambda r: r[0]), ('당해말', lambda r: r[1]), ('당해말+제적', lambda r: r[1] + r[2])):
        D[k] = {r[4] for r in L if over(r[2], den(r), t)}
        d = D[k]
        nn = sum(1 for r in L if r[4] in d and r[0] <= r[1])
        print(f'   {k}: 제적넘음/순감넘음 {q(len(d), len(N))}  순감도 {q(len(d & N), len(d))}'
              f'  늘거나 같음 {nn}  순감넘음 중 제적도 {q(len(d & N), len(N))}  전년말 대비 {q(len(d), len(D["전년말"]))}')
    al = D['전년말'] & D['당해말'] & D['당해말+제적']
    print('   셋 다/전년말', q(len(al), len(D['전년말'])), ' 하나라도', len(set().union(*D.values())),
          ' 당해+제적 ⊂ 당해', D['당해말+제적'] <= D['당해말'], ' ⊂ 전년말 아닌 관', len(D['당해말+제적'] - D['전년말']))


Y = {y: load(y) for y in range(2022, 2026)}
print('이상한 값', dict(odd))
for y in range(2022, 2025):
    a, b = Y[y], Y[y + 1]
    L = [(a[c][0], b[c][0], b[c][1], b[c][2], c) for c in a.keys() & b.keys()
         if a[c][0] and b[c][0] and b[c][1] is not None]
    print(f'\n== {y}->{y + 1}  이은 번호 {len(a.keys() & b.keys())}')
    show('기본', L)
    show('셈 맞는 관', [r for r in L if r[3] is not None and abs(r[0] + r[3] - r[2] - r[1]) * 100 <= r[0]])
    show('제적>0', [r for r in L if r[2] > 0])
