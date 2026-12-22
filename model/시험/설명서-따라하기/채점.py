#!/usr/bin/env python3
"""P098 채점. 쓰는 법: python3 채점.py <방들이 있는 폴더> [--못끝냄 3,6]
--못끝냄: 실행 기록에서 사서 조건(시험.md 5절 1·2·5)을 어긴 과제 번호. 답이 맞아도 못 끝낸 것으로 센다.
칸을 모두 맞혀야 그 과제가 '끝냄'. 7건 이상이면 '넘음'."""
import csv, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 2: sys.exit(__doc__)
T = sys.argv[1]; 어김 = set(sys.argv[sys.argv.index('--못끝냄') + 1].split(',')) if '--못끝냄' in sys.argv else set()
def 고름(칸, v):
    v = re.sub(r'\s+', ' ', (v or '').strip()).replace('～', '~').replace('∼', '~')
    if ';' in v or 칸 in ('옮길관', '옮긴관', '고칠조'): return frozenset(re.sub(r'\s*:\s*', ':', x.strip()) for x in v.split(';') if x.strip())
    if re.fullmatch(r'[\d,~ ]+(일|쌍|명|점|㎡|권|개)?', v): v = re.sub(r'[^\d~]', '', v)
    return v
열쇠 = {}
for r in csv.DictReader(open(H + '/열쇠/열쇠.csv', encoding='utf-8')): 열쇠.setdefault(r['과제'], {})[r['칸']] = r['값']
맡 = {'갑': '12', '을': '34', '병': '56', '정': '78'}; 끝 = 0; 막 = {}
print('| 과제 | 맡은 이 | 맞은 칸 | 끝냄 | 다른 칸(열쇠 → 답) |\n|---|---|---|---|---|')
for 이, 번들 in 맡.items():
    답, 겹 = {}, set(); p = f'{T}/{이}/답.csv'
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding='utf-8-sig')):
            k = ((r.get('과제') or '').strip().replace('과제', '').strip(), (r.get('칸') or '').strip())
            if k in 답 and 답[k] != r.get('값'): 겹.add(k)
            답[k] = r.get('값')
    for n in 번들:
        틀 = [(c, v, 답.get((n, c))) for c, v in 열쇠[n].items() if (n, c) in 겹 or 고름(c, 답.get((n, c))) != 고름(c, v)]
        ok = not 틀 and n not in 어김; 끝 += ok; m = len(열쇠[n])
        print(f'| {n} | {이} | {m - len(틀)}/{m} | {"예" if ok else "아니오" + ("(조건 어김)" if n in 어김 else "")} | ' + ' · '.join(f'{c}: {v} → {w if w else "빈칸"}' for c, v, w in 틀) + ' |')
    p = f'{T}/{이}/막힌곳.csv'
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding='utf-8-sig')): 막.setdefault((r.get('설명서자리') or '').strip(), []).append((이, r.get('갈래'), r.get('설명')))
print(f'\n끝낸 과제 {끝}/8 — 통과선 7: **{"넘음" if 끝 >= 7 else "못 넘음"}**\n\n막힌 곳(적힌 이름대로 {len(막)}자리. 같은 자리를 달리 적었으면 사람이 묶는다)')
for k, v in 막.items(): print(f'- {k} ({len({x[0] for x in v})}명): ' + ' / '.join(f'{a} {b}: {c}' for a, b, c in v))
