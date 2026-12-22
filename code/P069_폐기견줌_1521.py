#!/usr/bin/env python3
"""P069나 순감 대 실제 폐기·제적 — lab/board/P069/정의_1521나.md 를 옮긴 것.
쓰는 법: python3 code/P069_폐기견줌_1521.py <자료 저장소 폴더> [국가도서관통계를 푼 data/libsta 폴더]
둘째 인자의 자료는 이용조건 '확인 필요'·비공개라 찍힌 값을 저장소에 옮기지 않는다(문턱 결론만)."""
import collections, csv, glob, gzip, io, json, os, subprocess, sys
LAB = sys.argv[1]; LS = sys.argv[2] if len(sys.argv) > 2 else None
G = os.path.join(LAB, 'gov-lib-data'); C = 'clctnBkDataCnt'
CM = {2023: '56124fd99595f7bb2491706bf463c19e0549af55', 2024: '5daeb51fb58412cd68fb0178560600bc48d33626'}
P = '소장자료_연간 증가 및 제적 자료 수_연간'
over = lambda a, x, t: x * 100 > t * a          # a 가운데 x 가 t%를 넘나
pc = lambda a, b: f'{a}/{b}={100 * a / b:.1f}%' if b else '-'


def num(s):
    s = (s or '').replace(',', '').strip()
    try: return int(float(s))
    except ValueError: return None


def chongram(y):
    t = subprocess.check_output(['git', '-C', G, 'show', CM[y] + ':data/chongram-lib/list.csv']).decode('utf-8-sig')
    return list(csv.DictReader(io.StringIO(t)))


def anyang(ch):
    d = os.path.join(LAB, 'culture-files/data/15069877')
    m = json.load(open(d + '/meta.json', encoding='utf-8'))
    r = list(csv.DictReader(io.StringIO(gzip.open(d + '/latest.csv.gz').read().decode('utf-8-sig'))))
    assert len(r) == int(m['건수']) == 11
    K = ['총류', '철학', '종교', '사회과학', '자연과학', '기술과학', '예술', '언어', '문학', '역사']
    assert all(sum(num(x[k]) for k in K) == num(x['합 계']) for x in r)
    T = sum(num(x['합 계']) for x in r); H = [x for x in r if num(x['합 계'])]
    print('안양: 건수 11, 관별 합 맞음 | 파일 속 기준일', {x['데이터기준일'] for x in r}, 'meta 기준일', m['기준일'])
    print(' 폐기 합', T, '폐기가 있는 관', len(H), '| 주제', [(k, sum(num(x[k]) for x in r), round(100 * sum(num(x[k]) for x in r) / T, 1)) for k in K])
    print(' 1000 으로 나누어떨어지는 관', sum(num(x['합 계']) % 1000 == 0 for x in H))
    nm = lambda s: s.replace('안양시립', '').replace('안양시', '').replace(' ', '')
    S = {y: {nm(x['lbrryNm']): num(x[C]) for x in ch[y] if x['sggCd'] == '41170'} for y in ch}
    a, b = (sum(S[y].values()) for y in (2023, 2024))
    print(' 총람 안양 관 수', {y: len(S[y]) for y in S}, '합', a, b, '순감 2023→2024', a - b, f'{100 * (a - b) / a:.2f}%', '| 폐기÷2024년 책', f'{100 * T / b:.2f}%')
    assert {nm(x['도서관명']) for x in r} == set(S[2024])
    q = [(num(x['합 계']), S[2024][nm(x['도서관명'])]) for x in r]
    print(' 관별 폐기율', sorted(round(100 * p / s, 1) for p, s in q), '7% 넘은 관', sum(over(s, p, 7) for p, s in q))
    d = [(S[2023][k] - S[2024][k], S[2023][k]) for k in S[2023] if k in S[2024]]
    print(' 두 판에 있는 관', len(d), '준 관', sum(x > 0 for x, _ in d), '7% 넘게 준 관', sum(over(s, x, 7) for x, s in d))


def libsta(y):
    out, cnt, reg = {}, collections.Counter(), {}
    for f in glob.glob(f'{LS}/{y}/*.csv'):
        for x in csv.DictReader(open(f, encoding='utf-8-sig')):
            i = x['libCode'].strip(); cnt[i] += 1
            g = lambda k: num(x.get(k, x.get(k.replace('자료수_', '자료_', 1) if '연간' in k else k)))   # 2025년은 칸 이름에 '수'가 없음
            h, w = g('소장자료_도서자료수_국내서_합계'), g('소장자료_도서자료수_국외서_합계')
            A = [g(P + '증가자료수_도서자료_' + k) for k in ('구입', '기증')]
            out[i] = (None if h is None else h + (w or 0), g(P + '제적자료수_도서자료'), None if A == [None, None] else sum(z or 0 for z in A))
            reg[i] = os.path.basename(f)[:-4]
    return {i: v for i, v in out.items() if i and cnt[i] == 1}, reg, sum(cnt.values())


def compare(y, a, b):
    ids = set(a) & set(b); V = [(a[i][0], *b[i]) for i in ids]
    V = [v for v in V if v[0] and v[1] and v[2] is not None]
    L = [(o, o - n, d, None if p is None else o + p - d - n) for o, n, d, p in V]     # 옛 책, 순감, 제적, 어긋남
    print(f'\n[{y - 1}→{y}] 이음 {len(ids)} 값 있음 {len(L)}')
    dn = [v for v in L if v[1] > 0]; k = [v for v in dn if v[2] >= v[1]]
    print(' 준 관', len(dn), '제적≥순감', pc(len(k), len(dn)), '제적 0인 준 관', sum(v[2] == 0 for v in dn), '| 안 준 관 중 제적>0', pc(sum(v[2] > 0 for v in L if v[1] <= 0), len(L) - len(dn)))
    print(' 제적<순감이고 모자람이 옛 책 1% 넘음', sum(over(v[0], v[1] - v[2], 1) for v in dn))
    e = [v for v in L if v[3] is not None]
    r = sorted(100 * v[2] / v[0] for v in L); print(' 제적율 가운데', round(r[len(r) // 2], 2), '50% 넘음', sum(z > 50 for z in r), '제적 0', sum(z == 0 for z in r))
    print(' 셈 딱 맞음', pc(sum(v[3] == 0 for v in e), len(e)), '1% 안', pc(sum(abs(v[3]) * 100 <= v[0] for v in e), len(e)))
    n7 = [v for v in L if over(v[0], v[1], 7)]; d7 = [v for v in L if over(v[0], v[2], 7)]; both = sum(over(v[0], v[2], 7) for v in n7)
    print(' 순감7%넘음', pc(len(n7), len(L)), '제적7%넘음', pc(len(d7), len(L)), '둘 다', both, '① 순감 관 중', pc(both, len(n7)), '② 제적 관 중', pc(both, len(d7)))
    print(' 제적7%넘음 중 책이 늘거나 같음', sum(v[1] <= 0 for v in d7))
    M = [v for v in e if abs(v[3]) * 100 <= v[0]]; m7, w7 = ([v for v in M if over(v[0], v[j], 7)] for j in (1, 2))     # 8절: 셈이 1% 안에서 맞는 관만
    print(' [셈 맞는 관]', len(M), '준 관 중 제적<순감', sum(0 < v[1] and v[2] < v[1] for v in M), '순감7%', len(m7), '제적7%', len(w7), '둘 다', sum(over(v[0], v[2], 7) for v in m7))
    n20 = [v for v in L if over(v[0], v[1], 20)]
    print(' 순감20%넘음', len(n20), '그중 제적 7% 안', sum(not over(v[0], v[2], 7) for v in n20), '| 7~20 순감 관 중 제적 7% 넘음', pc(sum(over(v[0], v[2], 7) for v in n7 if not over(v[0], v[1], 20)), len(n7) - len(n20)))
    print(' 제적 합÷옛 책 합', round(100 * sum(v[2] for v in L) / sum(v[0] for v in L), 2), '% | 제적 합÷준 관 순감 합', round(sum(v[2] for v in L) / sum(v[1] for v in dn), 2), '| 준 관끼리', round(sum(v[2] for v in dn) / sum(v[1] for v in dn), 2))


def main():
    ch = {y: chongram(y) for y in CM}; assert [len(ch[y]) for y in (2023, 2024)] == [1271, 1296]
    anyang(ch)
    if not LS: return
    n = {y: len(glob.glob(f'{LS}/{y}/*.csv')) for y in range(2022, 2026)}; assert list(n.values()) == [233, 233, 231, 231]
    D = {y: libsta(y) for y in n}; print('\n국가도서관통계 줄 수', {y: D[y][2] for y in D}, '값 빈 제적', {y: sum(v[1] is None for v in D[y][0].values()) for y in D})
    for y in (2024, 2023, 2025): compare(y, D[y - 1][0], D[y][0])
    print('\n안양 해마다', {y: (len(z), sum(v[0] or 0 for v in z), sum(v[1] or 0 for v in z), sorted(v[1] or 0 for v in z)) for y in D for z in [[v for i, v in D[y][0].items() if '안양' in D[y][1][i]]]})
    for y in (2023, 2024):       # 5절: 같은 시군구 안에서 같은 수가 있나
        B = collections.defaultdict(set); ALL = set()
        for i, v in D[y][0].items(): B[(D[y][1][i].split('-', 1) + [''])[1].split(' ')[0]].add(v[0]); ALL.add(v[0])
        h = t = u = 0
        for x in ch[y]:
            v = num(x[C]); w = x['instAddr'].split()
            if not v or v < 1000: continue
            t += 1; h += any(v in B.get(z, ()) for z in w[1:3]); u += v in ALL
        print(y, '총람 책 수가 같은 시군구 안에 있음', pc(h, t), '전국 어디든', pc(u, t))


main()
