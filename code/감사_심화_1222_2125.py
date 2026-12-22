"""심화 감사 2026-12-22 21:25 — 팀장이 주장 문장·정의 글만 보고 원천에서 다시 계산.
C080-01~03(작은도서관 등록 문턱 몰림), C082-01·02(별표 6 장서 문턱).
쓰는 법: python3 code/감사_심화_1222_2125.py <culture-standard data/lbrry/latest.csv.gz> <총람 새판 list.csv> <by_sigungu_202512.csv> <by_sigungu_202412.csv>
모두 공개 원천(공공누리 1유형)이라 Actions 에서 돌려도 된다.
"""
import csv, gzip, sys, io, collections
rows = list(csv.DictReader(io.TextIOWrapper(gzip.open(sys.argv[1]), encoding='utf-8-sig')))
print('표준 줄', len(rows))
sm = [r for r in rows if r['LBRRY_SE'] == '작은도서관']
print('작은 줄', len(sm))
best = {}
for r in sm:
    k = (r['CTPRVN_NM'].strip(), r['SIGNGU_NM'].strip(), ''.join(r['LBRRY_NM'].split()))
    if k not in best or r['REFERENCE_DATE'] > best[k]['REFERENCE_DATE']: best[k] = r
u = list(best.values())
print('곳', len(u), '시군구', len({(r['CTPRVN_NM'].strip(), r['SIGNGU_NM'].strip()) for r in u}))
def f(s):
    try: return float(s.replace(',', ''))
    except Exception: return None
ar = [f(r['BULD_AR']) for r in u]; bk = [f(r['BOOK_CO']) for r in u]
print('면적 빈', sum(r['BULD_AR'].strip() == '' for r in u), '33 미만', sum(a is not None and a < 33 for a in ar),
      '장서 1~999', sum(b is not None and 0 < b < 1000 for b in bk), '장서 0', sum(b == 0 for b in bk))
A = [a for a in ar if a is not None]; B = [b for b in bk if b is not None and b > 0]
def ratio(v, t, w):
    lo = sum(t - w <= x < t for x in v); hi = sum(t <= x < t + w for x in v); return lo, hi, (round(hi / lo, 2) if lo else None)
print('면적 33±5', ratio(A, 33, 5), '33±3', ratio(A, 33, 3))
print('거짓 면적', {t: ratio(A, t, 5)[2] for t in (49, 66, 82, 99, 132, 165, 50, 60, 70, 80, 90, 100, 120, 150)})
print('장서 1000±500', ratio(B, 1000, 500), '±250', ratio(B, 1000, 250))
print('거짓 장서', {t: ratio(B, t, 500)[2] for t in (1500, 2000, 2500, 3000, 4000, 5000, 6000, 7000, 8000, 10000)})
# --- C082
def rd(p): return list(csv.DictReader(open(p, encoding='utf-8-sig')))
new = rd(sys.argv[2])
def sido_pop(p):
    sp = collections.Counter()
    for r in rd(p):
        if ' ' in r['시군구']: continue
        sp[r['행정기관코드'][:2]] += int(r['총인구'])
    return sp
def num(s):
    try: return int(float(s))
    except Exception: return 0
for label, pf, drop in (('기본', 3, False), ('어린이 뺌', 3, True), ('어린이 뺌+2024-12', 4, True)):
    sp = sido_pop(sys.argv[pf])
    nl = collections.Counter(r['sggCd'][:2] for r in new if not (drop and '어린이' in r['lbrryNm']))
    thr = {}
    for s in nl:
        per = sp[s] / nl[s]; thr[s] = 10000 if per < 20000 else 15000 if per < 50000 else 30000
    c = collections.Counter(thr.values())
    pub = [r for r in new if r['lbrryFndnMnbdNm'] in ('지자체', '교육청')]
    below = [r for r in pub if num(r['clctnBkDataCnt']) < thr[r['sggCd'][:2]]]
    print(label, '인구', sum(sp.values()), '구간', dict(c), '국공립', len(pub), '아래', len(below),
          dict(collections.Counter(r['lbrryFndnMnbdNm'] for r in below)), '장서0', sum(num(r['clctnBkDataCnt']) == 0 for r in below))
