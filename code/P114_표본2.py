#!/usr/bin/env python3
"""P114 표본 2 — 뽑기와 채점. 정의: 출품/시연/조례-속-법-조항/시험-표본2.md
뽑기: python3 code/P114_표본2.py <gov-lib-data> 뽑기 <읽을 표.csv>   (갈래·시행일·번호표 답은 안 적음)
가림: python3 code/P114_표본2.py <gov-lib-data> 가림 <둘째 읽기 표.csv>   (다른 열쇠로 다시 섞고 표본 번호를 뺌)
훑기: python3 code/P114_표본2.py <gov-lib-data> 훑기   (번호표가 안 짚은 것 가운데 목적 조의 제4·27·44조, 없는 항·호)
채점: python3 code/P114_표본2.py <gov-lib-data> 채점 <정답-2.csv>
"""
import csv, hashlib, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P114_인용 as A  # noqa: E402  (첫 인자 <gov-lib-data> 를 그대로 씀)
COL = ['광역', '기초', '법규', '조', '조제목', '법영', '번호', '항호', '문장', '원천주소']


def draw():
    rows, _, _ = A.collect()
    rest = rows[120:]
    for r in rest:
        r['열쇠2'] = hashlib.sha256('|'.join(['P114L2-20261223', r['원천주소'], r['조'], r['법영'], r['번호']]).encode()).hexdigest()
        r['짚음'] = A.table(r)
    rest.sort(key=lambda r: r['열쇠2'])
    hit, no = [r for r in rest if r['짚음']], [r for r in rest if not r['짚음']]
    s = sorted(hit[:60] + no[:60], key=lambda r: r['열쇠2'])
    return s, len(rows), len(hit), len(no)


s, total, nh, nn = draw()
if sys.argv[2] == '뽑기':
    print('인용', total, '표본 1 뺀 것', nh + nn)
    with open(sys.argv[3], 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['표본'] + COL)
        for i, r in enumerate(s, 1):
            w.writerow([f'S{i:03d}'] + [r[c] for c in COL])
elif sys.argv[2] == '가림':
    b = sorted(s, key=lambda r: hashlib.sha256(('P114L2-blind|' + r['열쇠2']).encode()).hexdigest())
    with open(sys.argv[3], 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['차례'] + COL + ['정답', '지금번호', '까닭'])
        for i, r in enumerate(b, 1):
            w.writerow([i] + [r[c] for c in COL] + ['', '', ''])
elif sys.argv[2] == '훑기':
    for r in A.collect()[0]:
        a = r['법영'] == '법' and r['번호'] == '4' and '제27조' in r['문장'] and '제44조' in r['문장']
        b = r['법영'] == '법' and ((r['번호'] == '3' and '제3조제2항' in r['문장']) or (r['번호'] == '4' and r['항호'].startswith('제3호')))
        if (a or b) and not A.table(r):
            print('목적 조' if a else '없는 항·호', r['법규'], r['조'], r['번호'], r['항호'], r['시행일'], r['원천주소'])
else:
    gold = {g['표본']: g for g in csv.DictReader(open(sys.argv[3], encoding='utf-8-sig'))}
    for i, r in enumerate(s, 1):
        r['g'] = gold[f'S{i:03d}']
        assert r['g']['원천주소'] == r['원천주소'] and r['g']['조'] == r['조'] and r['g']['번호'] == r['번호']
    print('갈래 크기: 짚음', nh, '안 짚음', nn, '| 못 가름', [(r['g']['표본'], bool(r['짚음'])) for r in s if r['g']['정답'] == '못 가름'])
    H = [r for r in s if r['짚음'] and r['g']['정답'] != '못 가름']
    N = [r for r in s if not r['짚음'] and r['g']['정답'] != '못 가름']
    bad = lambda r: r['g']['정답'] == '어긋남'
    print('정답 어긋남: 짚은 갈래', sum(map(bad, H)), '/', len(H), '| 안 짚은 갈래', sum(map(bad, N)), '/', len(N))
    for name, f in {'번호표': lambda r: bool(r['짚음']), '날짜': lambda r: r['시행일'] < A.CUT, '다 맞음': lambda r: False}.items():
        ok = lambda r: f(r) == bad(r)
        a, b = [ok(r) for r in H], [ok(r) for r in N]
        est = lambda x, y: (nh * sum(x) / len(x) + nn * sum(y) / len(y)) / (nh + nn)
        rnd = random.Random(114)
        bs = sorted(est(rnd.choices(a, k=len(a)), rnd.choices(b, k=len(b))) for _ in range(10000))
        print(f'{name}: 무게 준 맞힌 몫 {est(a, b):.2%} (95% {bs[250]:.1%}~{bs[9749]:.1%}) | 짚은 갈래 {sum(a)}/{len(a)}, 안 짚은 갈래 {sum(b)}/{len(b)} | 무게 없이 {(sum(a) + sum(b)) / (len(a) + len(b)):.1%}',
              '| 놓침', [r['g']['표본'] for r in H + N if bad(r) and not f(r)], '| 헛짚음', [r['g']['표본'] for r in H + N if not bad(r) and f(r)])
    d = [(r['g']['표본'], r['짚음'][0], r['g']['지금번호']) for r in H if bad(r) and r['짚음'][0] != r['g']['지금번호']]
    print('지금 번호 같음', sum(map(bad, H)) - len(d), '/', sum(map(bad, H)), '다름', d)
