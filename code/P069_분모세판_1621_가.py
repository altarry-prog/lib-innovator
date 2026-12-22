#!/usr/bin/env python3
"""*** Actions 에서 돌리지 말 것 *** — 비공개로 옮긴 국가도서관통계의 관 수를 찍는다. 찍힌 값을 저장소에 옮기지 않는다(어림말만).
P069 (가) 겹친 줄 합치기·C069-08·09 다시 셈·분모 세 판 — lab/board/P069/정의_1621_가.md 를 옮긴 것.
쓰는 법: python3 -I code/P069_분모세판_1621_가.py <국가도서관통계를 푼 data/libsta 폴더>"""
import collections, csv, glob, os, sys
if os.environ.get('GITHUB_ACTIONS'): sys.exit('Actions 에서는 돌리지 않는다')
LS = sys.argv[1]
B, W = '소장자료_도서자료수_', '소장자료_연간 증가 및 제적 자료 수_연간'


def num(s):
    s = (s or '').replace(',', '').strip()
    return int(float(s)) if s else None


def load(y, once=False):
    """once=True 는 앞 규칙(정확히 한 번 나온 번호만)"""
    by = collections.defaultdict(list)
    for f in sorted(glob.glob(f'{LS}/{y}/*.csv')):
        for r in csv.DictReader(open(f, encoding='utf-8-sig')): by[r['libCode'].strip()].append(r)
    out, bad = {}, 0
    s = '' if y == 2025 else '수'
    for k, v in by.items():
        if once and len(v) > 1: continue
        if any((a.get(c) or '').strip() != (v[0].get(c) or '').strip() for a in v[1:] for c in set(a) | set(v[0])): bad += 1; continue
        r = v[0]; h, w = num(r[B + '국내서_합계']), num(r[B + '국외서_합계'])
        a = [num(r[f'{W}증가자료{s}_도서자료_{x}']) for x in ('구입', '기증')]
        out[k] = (None if h is None else h + (w or 0), num(r[f'{W}제적자료{s}_도서자료']), None if a == [None, None] else sum(z or 0 for z in a))
    print(y, '앞 규칙' if once else '합침', '줄', sum(map(len, by.values())), '번호', len(by), '겹친 번호', sum(len(v) > 1 for v in by.values()), '칸이 달라 뺌', bad, '남음', len(out))
    return out


q = lambda a, b: f'{a}/{b}={a / b:.3f}' if b else '-'
ov = lambda x, d: x * 100 > 7 * d


def show(name, V):
    print(f' [{name}] 관 {len(V)}')
    dn = [v for v in V if v[0] > v[1]]
    print('  08 D≥N', q(sum(v[2] >= v[0] - v[1] for v in dn), len(dn)), 'D<N', sum(v[2] < v[0] - v[1] for v in dn))
    n7 = {i for i, v in enumerate(V) if ov(v[0] - v[1], v[0])}
    S = {'㉮': {i for i, v in enumerate(V) if ov(v[2], v[0])}, '㉯': {i for i, v in enumerate(V) if ov(v[2], v[1])}, '㉰': {i for i, v in enumerate(V) if ov(v[2], v[1] + v[2])}}
    S['셋 다'] = S['㉮'] & S['㉯'] & S['㉰']; S['하나라도'] = S['㉮'] | S['㉯'] | S['㉰']
    print('  순감7%', q(len(n7), len(V)))
    for k, s in S.items():
        print(f'  {k} 몫 {q(len(s), len(V))} | ÷순감 {q(len(s), len(n7))} | ÷㉮ {q(len(s), len(S["㉮"]))} | 순감도 넘음 {q(len(s & n7), len(s))} | 책이 안 줆 {q(sum(V[i][1] >= V[i][0] for i in s), len(s))} | 거꾸로 {q(len(s & n7), len(n7))}')
    print('  ㉮⊄㉯', len(S['㉮'] - S['㉯']), '㉯⊄㉮', len(S['㉯'] - S['㉮']), '㉰⊄㉮', len(S['㉰'] - S['㉮']))
    e = [v for v in V if v[3] is not None]
    print('  셈 딱', q(sum(v[0] + v[3] - v[2] == v[1] for v in e), len(e)), '1%', q(sum(abs(v[0] + v[3] - v[2] - v[1]) * 100 <= v[0] for v in e), len(e)), '제적0', q(sum(v[2] == 0 for v in V), len(V)))


def main():
    for once in (True, False):
        L = {y: load(y, once) for y in range(2022, 2026)}
        for y in (2023, 2024, 2025):
            a, b = L[y - 1], L[y]
            V = [(a[k][0], b[k][0], b[k][1], b[k][2]) for k in sorted(a.keys() & b.keys()) if a[k][0] and b[k][0] and b[k][1] is not None]
            print(f'\n== {y - 1}→{y}', '앞 규칙' if once else '합침'); show('모두', V)
            if once: continue
            show('셈 맞음', [v for v in V if v[3] is not None and abs(v[0] + v[3] - v[2] - v[1]) * 100 <= v[0]])
            show('제적>0', [v for v in V if v[2] > 0])


main()
