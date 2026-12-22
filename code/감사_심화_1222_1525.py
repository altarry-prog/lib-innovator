"""심화 감사 2026-12-22 15:25 — 팀장이 정의 글만 보고 원천에서 다시 계산.
C069-01·02(총람 두 해 잇기·순감), C046-16(별표 5 식, 2024년 실적 판).
쓰는 법: python3 code/감사_심화_1222_1525.py <옛판 list.csv> <새판 list.csv> <by_sigungu_202412.csv>
옛판 = gov-lib-data 커밋 56124fd 의 data/chongram-lib/list.csv, 새판 = 커밋 5daeb51(=ad29c10 과 같은 파일).
"""
import csv, sys, collections, math
def rd(p): return list(csv.DictReader(open(p, encoding='utf-8-sig')))
old, new, pop = rd(sys.argv[1]), rd(sys.argv[2]), rd(sys.argv[3])
print('줄 수', len(old), len(new), {r['crtrYr'] for r in old}, {r['crtrYr'] for r in new})
print('옛 판 사서 합', sum(float(r['lbrjCnnmCnt'] or 0) for r in old))
# --- C069-01
def ids(rows):
    c = collections.Counter(r['instId'].strip() for r in rows); return c
co, cn = ids(old), ids(new)
link = {i for i in co if i and co[i] == 1 and cn.get(i, 0) == 1}
print('이음', len(link))
dup = {i for i in set(co) | set(cn) if i and (co.get(i, 0) > 1 or cn.get(i, 0) > 1)}
print('옛 못이음', len(old) - len(link), '빈', co.get('', 0), '겹', sum(1 for r in old if r['instId'].strip() in dup),
      '없음', sum(1 for r in old if (i := r['instId'].strip()) and i not in dup and i not in cn))
print('새 못이음', len(new) - len(link), '빈', cn.get('', 0), '겹', sum(1 for r in new if r['instId'].strip() in dup),
      '없음', sum(1 for r in new if (i := r['instId'].strip()) and i not in dup and i not in co))
O = {r['instId'].strip(): r for r in old}; N = {r['instId'].strip(): r for r in new}
def num(s):
    try: return int(float(s))
    except Exception: return 0
pairs = [(num(O[i]['clctnBkDataCnt']), num(N[i]['clctnBkDataCnt']), N[i]['lbrryFndnMnbdNm']) for i in link]
val = [p for p in pairs if p[0] > 0 and p[1] > 0]
print('값 있음', len(val), '준', sum(n < o for o, n, _ in val), '는', sum(n > o for o, n, _ in val), '같은', sum(n == o for o, n, _ in val))
for t in (3, 5, 7, 20): print(t, sum((o - n) * 100 > t * o for o, n, _ in val))
# --- C069-02
for g in ('지자체', '교육청', '사립'):
    v = [p for p in val if p[2] == g]
    print(g, len(v), '준', sum(n < o for o, n, _ in v), '7%', sum((o - n) * 100 > 7 * o for o, n, _ in v), '20%', sum((o - n) * 100 > 20 * o for o, n, _ in v))
# --- C046-16
sp = collections.Counter()
for r in pop:
    if ' ' in r['시군구']: continue
    sp[r['행정기관코드'][:2]] += int(r['총인구'])
print('전국 인구', sum(sp.values()))
nl = collections.Counter(r['sggCd'][:2] for r in new)
tot_b = tot_s = 0; bins = collections.Counter(); lt4 = collections.Counter(); n = 0
for r in new:
    if r['lbrryFndnMnbdNm'] not in ('지자체', '교육청'): continue
    n += 1
    per = sp[r['sggCd'][:2]] / nl[r['sggCd'][:2]]
    A = math.floor((per - 20000) / 20000) if per >= 20000 else 0
    f = float(r['fcar'] or 0); B = math.floor((f - 330) / 330) if f >= 330 else 0
    b = 4 + A + B; s = float(r['lbrjCnnmCnt'] or 0); tot_b += b; tot_s += s
    q = s / b; bins['100+' if q >= 1 else '75' if q >= .75 else '50' if q >= .5 else '25' if q >= .25 else '<25'] += 1
    if s < 4: lt4[r['lbrryFndnMnbdNm']] += 1
print('대상', n, '기준 합', tot_b, '사서 합', tot_s, round(tot_s / tot_b * 100, 1), dict(bins), dict(lt4), sum(lt4.values()))
