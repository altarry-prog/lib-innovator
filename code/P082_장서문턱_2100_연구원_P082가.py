"""P082 별표 6 장서 문턱 — 정의 lab/board/P082/정의_2100_연구원_P082가.md
쓰는 법: python3 -I 이파일 <gov-lib-data 경로>. 관·시도 이름은 찍지 않는다."""
import csv, io, subprocess, sys
from collections import Counter, defaultdict
from statistics import median
REPO = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data'
LIB = '5daeb51fb58412cd68fb0178560600bc48d33626'
POP = '0d26e237'
def rd(c, p):
    t = subprocess.run(['git', '-C', REPO, 'show', f'{c}:{p}'], capture_output=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(t.decode('utf-8-sig'))))
def pop(ym):
    r = rd(POP, f'data/population/by_sigungu_{ym}.csv')
    d, gu, si = defaultdict(int), defaultdict(int), {}
    for x in r:
        n = int(x['총인구'])
        if ' ' in x['시군구'].strip(): gu[x['행정기관코드'][:2], x['시군구'].split()[0]] += n
        else:
            d[x['행정기관코드'][:2]] += n; si[x['행정기관코드'][:2], x['시군구']] = n
    bad = [(k, v - si.get(k, 0)) for k, v in gu.items() if si.get(k) != v]
    print(ym, '줄', len(r), '구 줄', sum(' ' in x['시군구'].strip() for x in r), '전국', sum(d.values()), '시 줄≠구 합', bad)
    return d
def cut(v): return 10000 if v < 20000 else 15000 if v < 50000 else 30000
L = rd(LIB, 'data/chongram-lib/list.csv')
T = [x for x in L if x['lbrryFndnMnbdNm'] in ('지자체', '교육청')]
B = lambda x: int(float(x['clctnBkDataCnt'] or 0))
sd = lambda x: x['sggCd'][:2]
print('줄', len(L), '국공립', len(T), Counter(x['lbrryFndnMnbdNm'] for x in L), '장서 0·빈칸(국공립)', sum(B(x) == 0 for x in T), '장서 합', sum(map(B, L)))
def run(nm, P, denom, show=False):
    n = Counter(map(sd, denom)); v = {k: P[k] / n[k] for k in n}; h = {k: cut(q) for k, q in v.items()}
    assert set(P) == set(n)
    low = [x for x in T if B(x) < h[sd(x)]]; a3 = [x for x in T if B(x) < 30000]; a15 = [x for x in T if B(x) < 15000]
    print(f'[{nm}] 시도 구간', dict(Counter(h.values())), '구간별 관', dict(Counter(h[sd(x)] for x in T)),
          '| 아래', len(low), round(100*len(low)/len(T), 2), dict(Counter(h[sd(x)] for x in low)), dict(Counter(x['lbrryFndnMnbdNm'] for x in low)),
          '| 3만', len(a3), round(100*len(a3)/len(T), 2), dict(Counter(x['lbrryFndnMnbdNm'] for x in a3)), '1.5만', len(a15), '갈림', len(a3)-len(a15),
          '갈림 중 실제 안/밖', sum(15000 <= B(x) < 30000 and h[sd(x)] == 15000 for x in T), sum(15000 <= B(x) < 30000 and h[sd(x)] == 30000 for x in T))
    if show:
        print('  1관당 최소·최대', round(min(v.values())), round(max(v.values())), '전국', round(sum(P.values())/len(denom)), '정렬', [round(q) for q in sorted(v.values())])
        # 관이 k곳 늘면/줄면 5만 금을 넘는 시도
        print('  5만 이상 시도에서 금 아래로 가는 데 더 필요한 관 수', sorted(next(k for k in range(1, 999) if P[s]/(n[s]+k) < 50000) for s in v if v[s] >= 50000))
        print('  5만 미만 시도에서 금 위로 가는 데 줄어야 하는 관 수', sorted(next(k for k in range(1, n[s]) if P[s]/(n[s]-k) >= 50000) for s in v if v[s] < 50000)[:5])
        f = lambda s: float(s or 0)
        print('  면적 가운데값 아래/전체', median(f(x['fcar']) for x in low), median(f(x['fcar']) for x in T), '아래 가운데 장서', median(map(B, low)), '1.2배까지', sum(h[sd(x)] <= B(x) < 1.2*h[sd(x)] for x in T))
        print("  아래 중 이름 '어린이'", sum('어린이' in x['lbrryNm'] for x in low), '330㎡ 미만', sum(f(x['fcar']) < 330 for x in low), '딱 문턱', sum(B(x) == h[sd(x)] for x in T), '장서<1000', sum(B(x)<1000 for x in T))
        print('  주체 모수', Counter(x['lbrryFndnMnbdNm'] for x in T))
P25, P24 = pop('202512'), pop('202412')
kid = [x for x in L if '어린이' not in x['lbrryNm']]
run('바탕: 2025-12, 총람 전체 1,296', P25, L, True)
run('분모 국공립만', P25, T)
run("분모에서 '어린이' 뺌 %d" % len(kid), P25, kid, True)
run('2024-12 인구', P24, L)
run("2024-12 인구, '어린이' 뺌", P24, kid)
