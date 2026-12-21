"""P040 셋째 바퀴 — 하루 9시간을 아침·저녁 두 토막으로 나눌 때 평일 열차 정차와의 겹침(주장 C040-04).

사용: python3 code/P040_두토막.py [bucheon.json] [lbrry latest.csv.gz]
정차 정의·도서관 3곳은 code/P040_역정차.py 와 같다. 평일('1') 상행+하행.
규칙: 토막 [i, i+a) 와 [j, j+9h-a). 시작·끝은 05:00~25:00 안 30분 눈금, a 와 9h-a 는 2시간 이상(30분 단위), j >= i+a+1시간.
      정차 수가 가장 큰 것. 같으면 i 이른 쪽 → j 이른 쪽 → 첫 토막이 긴 쪽.
계산 전에 적은 추정(점검용): 고르게 선 가짜 열차에서는 두 토막 이득이 2대 이하, 7호선은 상행·하행 따로 봐도 +15%p 이상.
0 이어야 하는 값: (1) 열차가 안 서는 새벽 창의 정차 0  (2) 같은 수의 열차가 05~25시에 똑같은 간격으로 설 때 옮기기·나누기 이득은 0 근처
"""
import csv, gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P040_역정차 import LIBS, f, hm, stops  # noqa: E402

TT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data/data/subway_timetable/bucheon.json'
LB = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/culture-standard/data/lbrry/latest.csv.gz'
M, S0, S1 = 60, 5 * 3600, 25 * 3600


def cnt(s, b, e):
    return sum(b <= t < e for t in s)


def one(s, w, g=30):
    G = g * M
    return max((cnt(s, b, b + w), -b) for b in range(S0, S1 - w + 1, G))


def two(s, w, g=30, mn=120, gap=60):
    """(정차 수, 첫 토막 시작, 첫 토막 끝, 둘째 시작, 둘째 끝, 동점 수)"""
    G = g * M; n = (S1 - S0) // G; W = w // G; m = mn // g; k = gap // g
    c = [cnt(s, S0, S0 + i * G) for i in range(n + 1)]
    al = [(c[i + a] - c[i] + c[j + W - a] - c[j], -i, -j, a)
          for a in range(m, W - m + 1) for i in range(n - W + 1) for j in range(i + a + k, n - (W - a) + 1)]
    v, i, j, a = max(al); T = lambda x: S0 + x * G
    return v, T(-i), T(-i + a), T(-j), T(-j + W - a), sum(x[0] == v for x in al)


def main():
    D = json.load(open(TT, encoding='utf-8'))
    R = {r['LBRRY_NM']: r for r in csv.DictReader(gzip.open(LB, 'rt', encoding='utf-8-sig')) if r['SIGNGU_NM'] == '부천시'}
    for name, (ref, st) in LIBS.items():
        L = D['lines'][ref]; si = L['stations'].index(st); r = R[name]
        o, c = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM']); w = c - o
        print(f"\n{name} {L['name']} {st} 평일 {f(o)}~{f(c)} 표준 기준일 {r['REFERENCE_DATE']}")
        for lab, dirs in (('양방향', '12'), ('상행', '1'), ('하행', '2')):
            s = sorted(stops(L, '1', dirs, si)); N = len(s); now = cnt(s, o, c)
            p = lambda x: f'{x}/{N}={x / N * 100:.1f}% ({x - now:+d}, {(x - now) / N * 100:+.1f}%p)'
            v = two(s, w); u = one(s, w)
            print(f'  {lab}: 지금 {p(now)} | 한 덩어리 {p(u[0])} {f(-u[1])}부터 | 두 토막 {p(v[0])} {f(v[1])}~{f(v[2])} + {f(v[3])}~{f(v[4])} (같은 값 {v[5]}가지)')
            if lab == '양방향':
                for q, kw in (('토막 3시간 이상', dict(mn=180)), ('사이 2시간 이상', dict(gap=120)), ('10분 눈금', dict(g=10))):
                    x = two(s, w, **kw); print(f'    민감도 {q}: {p(x[0])} {f(x[1])}~{f(x[2])} + {f(x[3])}~{f(x[4])}')
                print(f'    한 시각표로 셋 다(06:30~10:30 + 16:00~21:00): {p(cnt(s, 23400, 37800) + cnt(s, 57600, 75600))}')
                g = max((b - a, a, b) for a, b in zip(s, s[1:] + [s[0] + 86400]))
                print(f'    영점1 막차 {f(g[1])} 뒤 첫차 {f(g[2] - 86400)} 까지 빔: 01:00~05:00 정차 {cnt(s, 3600, 18000) + cnt(s, 90000, 104400)}')
                e = [S0 + (i + .5) * (S1 - S0) / N for i in range(N)]; b0 = cnt(e, o, c)
                print(f'    영점2 고르게 선 가짜 열차 {N}대: 지금 창 {b0}, 한 덩어리 {one(e, w)[0] - b0:+d}, 두 토막 {two(e, w)[0] - b0:+d}')


if __name__ == '__main__':
    main()
