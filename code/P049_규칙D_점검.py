#!/usr/bin/env python3
"""P032·P043·P049 겹친 줄 점검 — 같은 계산을 '옛 판'과 '규칙 D 판'으로 나란히 돌려 값이 바뀌는지 본다.
옛 판: P032 는 겹친 줄을 지우지 않음, P049 는 v1d(code/P044_둘째바퀴.py dedup). 규칙 D: code/P041_중복정리_D.py dedup_D.
원래 스크립트를 고치지 않고 dedup 만 바꿔 끼워 그대로 돌린다. 좌표는 찍지 않는다.
쓰는 법: python3 code/P049_규칙D_점검.py <자료 저장소들이 있는 폴더> <admdongkor geojson> <작업 폴더>
작업 폴더에 옛/·D/ 표와 lbrry_D.csv.gz 가 생긴다. lab/ 아래는 건드리지 않는다."""
import collections, contextlib, csv, gzip, io, os, runpy, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LAB, ADM, W = sys.argv[1:4]
os.environ['CULTURE_STANDARD'] = f'{LAB}/culture-standard'; os.environ['GOV_LIB_DATA'] = f'{LAB}/gov-lib-data'
import P044_둘째바퀴 as p44
from P041_중복정리_D import dedup_D, nm, core, tail, HD
from P044_휴관일풀기 import sig_key
SRC = f'{LAB}/culture-standard/data/lbrry/latest.csv.gz'; os.makedirs(W, exist_ok=True)
ROWS = list(csv.DictReader(gzip.open(SRC, 'rt', encoding='utf-8-sig'))); KEEP = dedup_D(ROWS, True)
DF = f'{W}/lbrry_D.csv.gz'
with gzip.open(DF, 'wt', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(ROWS[0])); w.writeheader(); w.writerows(KEEP)
ok = {id(r) for r in KEEP}; GONE = [r for r in ROWS if id(r) not in ok]

print('\n== 0) 규칙 D 와 v1d ==')
pub = p44.load(); v = p44.dedup(pub); d = dedup_D(pub); vi, di = {id(r) for r in v}, {id(r) for r in d}
print('v1d', len(v), '· D', len(d), '· D 에만 있는 줄', len(di - vi), '· v1d 에만 있는 줄', len(vi - di))
print('v1d 에만 있는 줄의 시도:', collections.Counter(r['CTPRVN_NM'] for r in v if id(r) not in di).most_common())
C14 = ['창원시', '화성시', '성남시', '청주시', '부천시', '남양주시', '천안시', '전주시', '안산시', '평택시', '안양시', '김해시', '파주시', '시흥시', '수원시', '용인시', '고양시']
print('0 이어야 함 — 14곳+참고 3곳에서 지워진 줄:', sum(sig_key(r)[1] in C14 for r in GONE), '· 공공도서관 아닌데 지워진 줄:', sum(r['LBRRY_SE'] != '공공도서관' for r in GONE))
print('경기에서 지워진 줄:', [(r['SIGNGU_NM'], r['LBRRY_NM'], r['REFERENCE_DATE'], r['WEEKDAY_OPER_COLSE_HHMM']) for r in GONE if r['RDNMADR'].startswith('경기도 ')])
nc = [r for r in d if not p44.coord(r)]
rich = [r for r in GONE if p44.coord(r)]
print('D 뒤 좌표 없는 관', len(nc), '· 그중 지워진 같은 관 줄에서 좌표를 빌릴 수 있는 관(이름 또는 A·C 열쇠)', sum(any(sig_key(r) == sig_key(g) and (nm(r) == nm(g) or HD.sub('', nm(r)) == HD.sub('', nm(g)) or (core(r), tail(r)) == (core(g), tail(g))) for g in rich) for r in nc))

def p032(rows):
    a = collections.defaultdict(lambda: [0, 0, 0]); g = collections.defaultdict(lambda: [0, 0, 0])
    for r in rows:
        if r['LBRRY_SE'] != '공공도서관': continue
        try: h, m = map(int, r['WEEKDAY_OPER_COLSE_HHMM'].strip().split(':')[:2]); t = h * 60 + m
        except Exception: t = None
        k = 2 if t is None or t == 0 or t > 1440 else int(t > 1200)
        a['전국'][k] += 1; a[r['CTPRVN_NM']][k] += 1
        if r['RDNMADR'].startswith('경기도 '): g[r['SIGNGU_NM']][k] += 1; a['경기(주소)'][k] += 1
    s = {k: (x[1], x[0] + x[1]) for k, x in a.items()}; q = {k: x[1] / (x[0] + x[1]) for k, x in g.items() if x[0] + x[1] >= 3}
    return s, q, {k: (x[1], x[0] + x[1]) for k, x in g.items()}
print('\n== 1) P032 C032-06 ==')
A, B = p032(ROWS), p032(KEEP)
f = lambda t: f'{t[0]}/{t[1]}={100 * t[0] / t[1]:.1f}%'
for k in sorted(A[0], key=lambda k: -A[0][k][1]): print(k, f(A[0][k]), '→', f(B[0][k]) if k in B[0] else '없음', '' if A[0][k] == B[0].get(k) else '*바뀜')
for lab, (s, q, g) in (('옛', A), ('D', B)):
    b = q['부천시']; o = sorted((x, k) for k, x in s.items() if False)
    sd = sorted(((x[0] / x[1], k, x) for k, x in s.items() if k not in ('전국', '경기(주소)')))
    print(lab, '| 경기 3관 이상', len(q), '곳 · 부천', g['부천시'], '· 앞선 곳', sum(x > b for x in q.values()), '· 같은 곳', sum(x == b for x in q.values()) - 1, '| 시도 최저', sd[0][1:], '최고', sd[-1][1:])
print('시군 값이 바뀐 곳:', {k: (A[2][k], B[2].get(k)) for k in A[2] if A[2][k] != B[2].get(k)})

print('\n== 2) P043 ==')
def p43(cs):
    r = subprocess.run([sys.executable, '-I', f'{HERE}/P043_작은도서관_밤빈틈.py', f'{LAB}/gov-lib-data', cs, ADM, f'{LAB}/bucheon-diorama'], capture_output=True, text=True); assert r.returncode == 0, r.stderr
    return r.stdout
os.makedirs(f'{W}/cs/data/lbrry', exist_ok=True)
with open(DF, 'rb') as s, open(f'{W}/cs/data/lbrry/latest.csv.gz', 'wb') as t: t.write(s.read())
o1, o2 = p43(f'{LAB}/culture-standard'), p43(f'{W}/cs'); print('출력이 글자까지 같음:', o1 == o2, '· 줄 수', len(o1.splitlines()))

print('\n== 3) P049 ==')
old = p44.dedup; T = {}
for lab, fn in (('옛', old), ('D', lambda rows: dedup_D(rows))):
    p44.dedup = fn; os.makedirs(f'{W}/{lab}', exist_ok=True)
    for s in ('P049_전국밤빈틈.py', 'P049_전국표.py'):
        sys.argv = [s, f'{LAB}/gov-lib-data', ADM, f'{W}/{lab}']; b = io.StringIO()
        with contextlib.redirect_stdout(b): runpy.run_path(f'{HERE}/{s}', run_name='__main__')
        print(lab, s, '|', b.getvalue().splitlines()[0]); 
        if s == 'P049_전국표.py': print('   ', b.getvalue().splitlines()[-2:])
    T[lab] = [list(csv.DictReader(open(f'{W}/{lab}/{n}', encoding='utf-8-sig'))) for n in ('P049_도시별_밤빈틈.csv', 'P049_전국_시군구_참고표.csv')]
for i, (n, key) in enumerate((('도시별', ('시',)), ('전국 참고표', ('시도', '시군구')))):
    x, y = ({tuple(r[k] for k in key): r for r in T[l][i]} for l in ('옛', 'D'))
    ch = {k: {c: (x[k][c], y[k][c]) for c in x[k] if x[k][c] != y[k][c]} for k in x if x[k] != y[k]}
    print(n, '줄', len(x), len(y), '· 바뀐 줄', len(ch))
    for k, c in ch.items(): print('  ', k, c)
