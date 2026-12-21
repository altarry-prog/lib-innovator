"""P040 둘째 바퀴 — 같은 9시간을 옮기거나 쪼개면 평일 열차 정차와의 겹침이 얼마나 느나 + 점검.

사용: python3 code/P040_둘째바퀴.py <bucheon.json 경로> <lbrry latest.csv.gz 경로>
정차 정의·도서관 3곳은 code/P040_역정차.py 와 같다. 평일('1') 양방향.
본 추정(계산 전에 적음): 쪼개기 상한은 지금보다 +12%p 안팎.
 가. 통째 옮기기  : [b, b+9h), b = 05:00~16:00 30분씩 (C040-03 그대로)
 나. 쪼개기 상한  : 05:00~25:00 을 30분 칸 40개로 나누고 정차가 많은 칸 18개(=9시간)를 고름(이어지지 않아도 됨 — 실제 근무표가 아닌 이론 상한)
 다. 두 토막      : 05:00~25:00 안, 30분 눈금, 토막마다 2시간 이상, 합 9시간, 사이 1시간 이상 빔
 라. 요일 옮기기  : 평일 하루를 쉬고 토요일 같은 시각(11~20시)에 열 때 한 주 정차 수(그 주에 공휴일 없음)
"""
import csv, gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P040_역정차 import LIBS, f, hm, stops  # noqa: E402

D = json.load(open(sys.argv[1], encoding='utf-8'))
R = {r['LBRRY_NM']: r for r in csv.DictReader(gzip.open(sys.argv[2], 'rt', encoding='utf-8-sig')) if r['SIGNGU_NM'] == '부천시'}
print('점검: 토("2")·휴일("3") 열차 목록이 똑같은가', {L['name']: L['days']['2'] == L['days']['3'] for L in D['lines'].values()})
for ref, L in D['lines'].items():
    print(' ', L['name'], '역별 평일 상행/하행', {n: (len(stops(L, '1', '1', i)), len(stops(L, '1', '2', i))) for i, n in enumerate(L['stations'])})
H = 1800
for name, (ref, st) in LIBS.items():
    L = D['lines'][ref]; si = L['stations'].index(st); r = R[name]
    o, c = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])
    s = stops(L, '1', '12', si); sat = stops(L, '2', '12', si); N = len(s)
    bins = [sum(b <= t < b + H for t in s) for b in range(5 * 3600, 25 * 3600, H)]
    n = (c - o) // H
    cum = [0]
    for x in bins: cum.append(cum[-1] + x)
    now = sum(o <= t < c for t in s)
    w1 = max(((cum[i + n] - cum[i], -i) for i in range(41 - n)))
    top = sum(sorted(bins, reverse=True)[:n])
    w2 = max((cum[i + a] - cum[i] + cum[j + n - a] - cum[j], -i, -j, a) for a in range(4, n - 3) for i in range(41 - a) for j in range(i + a + 2, 41 - (n - a)))
    T = lambda i: f(5 * 3600 + i * H)
    pp = lambda x: f'{x} ({x / N * 100:.1f}%, 지금보다 {x - now:+d} = {(x - now) / N * 100:+.1f}%p)'
    print(f'\n{name} ({L["name"]} {st}) 평일 정차 {N}, 05~25시 밖 {N - cum[-1]} | 지금 {f(o)}~{f(c)} {now} ({now / N * 100:.1f}%) | 고르게 섰을 때 9시간 몫 {n / 40 * N:.0f}')
    print('  가 통째', T(-w1[1]), '부터', pp(w1[0]))
    i, j, a = -w2[1], -w2[2], w2[3]
    print('  다 두 토막', f'{T(i)}~{T(i + a)} + {T(j)}~{T(j + n - a)}', pp(w2[0]))
    print('  나 쪼개기 상한', pp(top))
    ks = sum(o <= t < c for t in sat); W = 5 * N + 2 * len(sat)
    print(f'  라 한 주: 지금 {5 * now}/{W} = {5 * now / W * 100:.1f}% → 평일 하루 대신 토요일 {4 * now + ks}/{W} = {(4 * now + ks) / W * 100:.1f}% (토요일 {f(o)}~{f(c)} 정차 {ks})')
    print('  한 시간마다 정차', {f"{h}시": bins[2 * (h - 5)] + bins[2 * (h - 5) + 1] for h in range(5, 25)})
