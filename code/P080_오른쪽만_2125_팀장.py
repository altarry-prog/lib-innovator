"""P080 심화(2026-12-22 21:25, 팀장) — 문턱 '위'의 넘침을 오른쪽 칸만으로 잰다(아래가 '안 실려서' 비는 것과 가르기).
정의: lab/board/P080/정의_2125_팀장-심화.md. 원천은 공개(전국도서관표준데이터, 공공누리 1유형) — Actions 에서 돌려도 된다.
쓰는 법: python3 code/P080_오른쪽만_2125_팀장.py <culture-standard data/lbrry/latest.csv.gz>
"""
import csv, gzip, io, sys, collections
rows = list(csv.DictReader(io.TextIOWrapper(gzip.open(sys.argv[1]), encoding='utf-8-sig')))
best = {}
for r in rows:
    if r['LBRRY_SE'] != '작은도서관': continue
    k = (r['CTPRVN_NM'].strip(), r['SIGNGU_NM'].strip(), ''.join(r['LBRRY_NM'].split()))
    if k not in best or r['REFERENCE_DATE'] > best[k]['REFERENCE_DATE']: best[k] = r
u = list(best.values())
def f(s):
    try: return float(s.replace(',', ''))
    except Exception: return None
def vals(us, col): return [x for x in (f(r[col]) for r in us) if x is not None and x > 0]
def E(v, T, w, drop_exact=False):
    c = lambda a: sum(a <= x < a + w for x in v)
    top = c(T) - (sum(x == T for x in v) if drop_exact else 0)
    nb = [c(T + w), c(T + 2 * w), c(T + 3 * w)]
    return top, nb, round(top / (sum(nb) / 3), 2)
def report(name, col, T, w, fakes):
    v = vals(u, col)
    print(f'== {name}: 값 있는 곳 {len(v)}')
    print(' E(진짜)', E(v, T, w), ' 딱 문턱값', sum(x == T for x in v), ' 딱 값 뺀 E', E(v, T, w, True))
    fe = {t: E(v, t, w)[2] for t in fakes}; fx = {t: sum(x == t for x in v) for t in fakes}
    print(' E(거짓)', fe, '최대', max(fe.values()), ' 진짜보다 큰 거짓 수', sum(e >= E(v, T, w)[2] for e in fe.values()))
    print(' 딱 그 값인 곳(거짓)', fx)
    sg = sorted({(r['CTPRVN_NM'].strip(), r['SIGNGU_NM'].strip()) for r in u})
    lo = [E(vals([r for r in u if (r['CTPRVN_NM'].strip(), r['SIGNGU_NM'].strip()) != s], col), T, w) [2] for s in sg]
    lo0 = [E(vals([r for r in u if (r['CTPRVN_NM'].strip(), r['SIGNGU_NM'].strip()) != s], col), T, w, True)[2] for s in sg]
    print(' 시군구 하나씩 빼면 E', min(lo), '~', max(lo), ' 딱 값 뺀 E', min(lo0), '~', max(lo0))
report('면적 BULD_AR', 'BULD_AR', 33, 5, (49, 66, 82, 99, 132, 165, 50, 60, 70, 80, 90, 100, 120, 150))
report('장서 BOOK_CO', 'BOOK_CO', 1000, 500, (1500, 2000, 2500, 3000, 4000, 5000, 6000, 7000, 8000, 10000))
# 두 문턱에 함께 앉은 곳
both = [(f(r['BULD_AR']), f(r['BOOK_CO'])) for r in u]; both = [(a, b) for a, b in both if a and b and a > 0 and b > 0]
a1 = [33 <= a < 38 for a, b in both]; b1 = [1000 <= b < 1500 for a, b in both]
n11 = sum(x and y for x, y in zip(a1, b1)); na = sum(a1); nb = sum(b1)
print('== 둘 다 값 있는 곳', len(both), '면적 칸', na, '장서 칸', nb, '둘 다', n11, '따로라면 기대 %.1f' % (na * nb / len(both)))
med = sorted(b for (a, b), x in zip(both, a1) if x); print(' 면적 33~38 곳의 장서 가운데 값', med[len(med) // 2] if len(med) % 2 else (med[len(med) // 2 - 1] + med[len(med) // 2]) / 2)
