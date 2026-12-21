#!/usr/bin/env python3
"""P001/P021: 부천 행정동별 인구와 공공도서관 연결 점검.
사용: python3 P001_사각지대_점검.py <gov-lib-data 경로>
좌표는 읽지도 출력하지도 않는다."""
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import csv, sys, re, collections
G = sys.argv[1] if len(sys.argv) > 1 else _os.path.join(LAB_DATA, 'gov-lib-data')
def rd(p): return list(csv.DictReader(open(f'{G}/{p}', encoding='utf-8-sig')))
# --- 부천 SGIS 연도별
by = {}
for y in range(2020, 2026):
    rows = [r for r in rd(f'data/sgis/emd_{y}.csv') if '부천' in r['시군구']]
    by[y] = {r['행정구역코드']: (r['행정구역명'], r['시군구'], int(r['인구'])) for r in rows}
    print(y, '동 수', len(rows), '총인구(SGIS)', sum(v[2] for v in by[y].values()))
base = set(by[2025])
for y in range(2020, 2025):
    print(y, '2025에 없는 코드', sorted(set(by[y]) - base), '2025에만 있는 코드', sorted(base - set(by[y])))
    nm = {v[0] for v in by[y].values()}; nm25 = {v[0] for v in by[2025].values()}
    print('   이름 차이', sorted(nm ^ nm25))
# 코드 중복·이름 중복
names = collections.Counter(v[0] for v in by[2025].values())
print('2025 동 이름 중복', [n for n, c in names.items() if c > 1], '코드 개수', len(by[2025]))
# 전국 SGIS 읍면동 수
for y in (2024, 2025):
    allr = rd(f'data/sgis/emd_{y}.csv'); print(y, '전국 줄', len(allr), '코드 고유', len({r['행정구역코드'] for r in allr}))
# --- 행안부 인구
mo = {}
for r in rd('data/population/by_sigungu_202512.csv'):
    if r['시군구'].startswith('부천시'): mo[r['시군구']] = r
print('MOIS 202512', {k: int(v['총인구']) for k, v in mo.items()})
gu = collections.Counter()
for v in by[2025].values(): gu[v[1]] += v[2]
print('SGIS 2025 구별', dict(gu), '합', sum(gu.values()))
# 구별 연령(10세 단위) 행안부
for k, r in mo.items():
    t = int(r['총인구']); a = lambda p: sum(int(r[s + p + 'AgeNmprCnt']) for s in ('male', 'feml'))
    print(k, '0-9', a('0'), round(a('0') / t * 100, 1), '% 60+', sum(a(str(x)) for x in (60, 70, 80, 90, 100)), round(sum(a(str(x)) for x in (60, 70, 80, 90, 100)) / t * 100, 1), '% 70+', sum(a(str(x)) for x in (70, 80, 90, 100)))
# --- 도서관 연결 (공공도서관: 총람 2023, 주소 기반)
libs = [r for r in rd('data/chongram-lib/list.csv') if r['sggCd'] == '41190']
rr = [r for r in rd('data/reading-rooms/list.csv') if r['sggNm'] == '부천시' or '부천' in r['lclgvNm']]
print('총람 부천 도서관', len(libs), '공공도서관 목록(reading-rooms)', len(rr), collections.Counter(r['pblibTypeNm'] for r in rr))
dongs = {}  # 행정동 이름 -> (코드, 구, 인구)
for c, v in by[2025].items(): dongs[v[0]] = (c, v[1], v[2])
def link(addr):
    m = re.search(r'\(([^)]*?동)\)', addr)
    if not m: return None, 'fail', []
    d = m.group(1)
    if d in dongs:
        cand = [n for n in dongs if n != d and re.fullmatch(re.escape(d[:-1]) + r'\d동', n)]
        return d, ('exact_unique' if not cand else 'exact_but_siblings'), cand
    cand = [n for n in dongs if n.startswith(d[:-1])]
    return d, ('prefix_ambiguous' if cand else 'fail'), cand
res = []
for r in libs:
    d, st, c = link(r['instAddr']); res.append((r['lbrryNm'], r['lbrryFndnMnbdNm'], d, st, c))
    print(r['lbrryNm'], '|', r['lbrryFndnMnbdNm'], '| 법정동', d, '|', st, c)
print(collections.Counter(x[3] for x in res))
# 구 주소로 구 판정(주소에 구가 있는 것)

# --- 동별 표: 확실(법정동 이름이 행정동 하나와 정확히 같고 형제 동 없음) vs 가능(애매한 연결을 모두 허용)
GU_IN_ADDR = {'원미구': '부천시 원미구', '소사구': '부천시 소사구', '오정구': '부천시 오정구'}
sure = collections.Counter(); poss = collections.Counter()
for r in libs:
    d, st, c = link(r['instAddr'])
    gu = next((v for k, v in GU_IN_ADDR.items() if k in r['instAddr']), None)
    if st == 'exact_unique':
        sure[d] += 1; poss[d] += 1
    else:
        cands = ([d] if d in dongs else []) + c
        if not cands: cands = list(dongs)          # 연결 실패: 모든 동이 후보
        if gu: cands = [n for n in cands if dongs[n][1] == gu]
        for n in cands: poss[n] += 1
print('동,구,인구2025,인구2020,확실,가능,1만명당_확실,1만명당_가능최대')
out = []
for n, (c, g, p) in sorted(dongs.items(), key=lambda x: x[1][0]):
    p20 = by[2020][c][2]
    out.append((n, g, p, p20, sure[n], poss[n], round(sure[n] / p * 1e4, 2), round(poss[n] / p * 1e4, 2)))
for o in out: print(*o, sep=',')
print('가능 0곳인 동:', [o[0] for o in out if o[5] == 0])
print('확실 0곳인 동 수:', sum(1 for o in out if o[4] == 0))
print('인구 최소순 가능 1만명당:', sorted(out, key=lambda o: o[7])[:5])
