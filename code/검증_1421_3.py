# 검증원 3 (2026-12-22 14:21) — C069-01·02·03 을 정의 글만 보고 따로 계산. 쓰는 법: python3 code/검증_1421_3.py 옛판.csv 새판.csv
import csv, sys
from collections import Counter, defaultdict
def rd(p): return list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))
O, N = rd(sys.argv[1]), rd(sys.argv[2])
B, F = 'clctnBkDataCnt', 'lbrryFndnMnbdNm'
def num(r):
    try: return int(r[B].strip())
    except ValueError: return None
def pct(a, b): return f'{a}/{b} {int(a*1000/b+.5)/10}%'
print('줄', len(O), len(N), Counter(r['crtrYr'] for r in O), Counter(r['crtrYr'] for r in N), '옛 사서', sum(float(r['lbrjCnnmCnt'] or 0) for r in O))
print('값 못 읽음', sum(num(r) is None for r in O), sum(num(r) is None for r in N))
co, cn = (Counter(r['instId'].strip() for r in X) for X in (O, N))
link = {i for i in co if i and co[i] == 1 and cn.get(i) == 1}
print('이음', len(link))
def why(X, me, other):
    c, f = Counter(), Counter()
    for r in X:
        i = r['instId'].strip()
        if i in link: continue
        f[r[F]] += 1
        c['빈' if not i else '겹침' if me[i] > 1 or other[i] > 1 else '없음'] += 1
    return dict(c), dict(f)
print('못이음 옛', why(O, co, cn)); print('못이음 새', why(N, cn, co))
o = {r['instId'].strip(): r for r in O if r['instId'].strip() in link}
n = {r['instId'].strip(): r for r in N if r['instId'].strip() in link}
ok = [i for i in link if num(o[i]) and num(n[i])]
print('값 있음', len(ok))
def rep(ids, tag):
    d = [(num(o[i]), num(n[i])) for i in ids]; T = len(d)
    ov = {t: sum((a-b)*100 > t*a for a, b in d) for t in (3, 5, 7, 20)}
    print(tag, T, '준', pct(sum(b < a for a, b in d), T), '는', pct(sum(b > a for a, b in d), T), '같', sum(a == b for a, b in d),
          {t: pct(v, T) for t, v in ov.items()}, '7~20', ov[7]-ov[20], '20넘게 는', sum((b-a)*100 > 20*a for a, b in d))
rep(ok, '모두')
for f in ('지자체', '교육청', '사립'): rep([i for i in ok if n[i][F] == f], f)
rep([i for i in ok if n[i][F] != '사립'], '국공립')
sq = lambda s: ''.join(s.split())
diff = [i for i in ok if sq(o[i]['lbrryNm']) != sq(n[i]['lbrryNm'])]
print('이름 다름', len(diff), '주체 다름', sum(o[i][F] != n[i][F] for i in link), '시군구코드 다름', sum(o[i]['sggCd'] != n[i]['sggCd'] for i in link))
rep([i for i in ok if i not in diff], '이름 같은 관')
for lo, hi in ((0, 5e4), (5e4, 1e5), (1e5, 2e5), (2e5, 9e9)): rep([i for i in ok if lo <= num(o[i]) < hi], f'크기 {lo:.0f}')
# 8절 묶음
def grp(X):
    s, c = defaultdict(int), Counter()
    for r in X: k = (r['sggCd'].strip(), r[F]); s[k] += num(r) or 0; c[k] += 1
    return s, c
so, ko = grp(O); sn, kn = grp(N)
both = set(so) & set(sn)
big = lambda a, b: (a-b)*100 > 7*a
print('묶음', len(both), '한 판만', len(set(so) ^ set(sn)), '7%넘게 준 묶음', sum(big(so[k], sn[k]) for k in both), '합 0', sum(not so[k] or not sn[k] for k in both))
for keyname, src in (('새 판 코드', n), ('옛 판 코드', o)):
    c = Counter()
    for i in ok:
        if not big(num(o[i]), num(n[i])): continue
        k = (src[i]['sggCd'].strip(), src[i][F])
        if k not in both: c['묶음 한 판만'] += 1; continue
        a, b = so[k], sn[k]; single = ko[k] == 1 == kn[k]
        c[('1) 7%넘게' if big(a, b) else '2) 7%안' if b < a else '3) 늘거나 같음') + (' 한 관뿐' if single else '')] += 1
    print(keyname, dict(sorted(c.items())))
# 묶음에 새로 잡힌/사라진 줄(못 이은 줄)이 든 것
g = [i for i in ok if big(num(o[i]), num(n[i]))]
print('74관 중 묶음의 관 수가 두 판에서 다른 관', sum(ko[(n[i]['sggCd'], n[i][F])] != kn[(n[i]['sggCd'], n[i][F])] for i in g))
