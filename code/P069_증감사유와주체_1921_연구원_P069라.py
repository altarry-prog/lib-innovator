"""P069라(2026-12-22 19:21) — 크게 준 관이 적은 까닭(C069-34·35), 설립 주체·개관 연대와 제적 0(C069-36).
정의: lab/board/P069/정의_1921_연구원_P069라.md
**Actions 금지**: 비공개로 옮긴 자료(국가도서관통계 결과표·증감 사유)의 수를 찍는다. 출력을 저장소·로그에 남기지 않는다.
쓰는 법: python3 -I <이 파일> <libsta_ref/tables 폴더> [--글]   (--글 은 사유 글을 화면에 찍는다. 옮기지 말 것)
"""
import csv, gzip, io, re, sys
from collections import Counter, defaultdict
T = sys.argv[1]
SUBJ = '총류 철학 종교 사회과학 순수과학 기술과학 예술 언어 문학 역사'.split()
CAT = {'버림': r'제적|폐기|불용|폐책', '옮김': r'이관|관리\s*전환|이첩|이송|양여|전출|인계|재배치|이동',
       '바로잡음': r'오류|오기|정정|착오|누락|잘못|수정|정확|기준|집계|산정|전산|시스템|RFID',
       '점검·잃음': r'장서\s*점검|분실|망실|미반납', '휴관·공사': r'휴관|공사|리모델링|폐관'}
CAT = {k: re.compile(v, re.I) for k, v in CAT.items()}


def rd(n):
    return list(csv.reader(io.TextIOWrapper(gzip.open(f'{T}/{n}.csv.gz'), encoding='utf-8-sig')))


def num(s):
    s = (s or '').replace(',', '').strip()
    return float(s) if s else None


def load(y, n, dcol):
    X = rd(n); H = X[0]; ix = [H.index(a + b) for a in ('국내서_', '국외서_') for b in SUBJ]
    c, d, w, o = H.index('도서관코드'), H.index(dcol), H.index('설립주체'), H.index('개관년도')
    seen = Counter(r[c].strip() for r in X[1:]); L = {}
    for r in X[1:]:
        k = r[c].strip()
        if k and seen[k] == 1: L[k] = dict(S=sum(num(r[i]) or 0 for i in ix), D=num(r[d]), W=r[w].strip(), O=r[o].strip()[:4])
    print(y, '줄', len(X) - 1, '쓴 관', len(L), '도서 합', sum(x['S'] for x in L.values()), '제적 합', sum(x['D'] or 0 for x in L.values()), 'D 빈칸', sum(x['D'] is None for x in L.values()))
    return L


L = {2022: load(2022, '2022_입력데이터', '연간제적자료수_도서자료_폐기'), 2023: load(2023, '2023_원자료_분석용', '연간제적자료수_도서자료'),
     2024: load(2024, '2024_원자료_분석용', '연간제적자료수_도서자료'), 2025: load(2025, '2025_원자료_분석용', '연간제적자료_도서자료')}
pc = lambda f, ks: '%d/%d=%.1f%%' % (sum(map(f, ks)), len(ks), 100 * sum(map(f, ks)) / len(ks)) if ks else '0'

print('\n== 사유 표')
W = defaultdict(list)
for r in rd('2023_전년_대비_증감_사유')[1:]:
    it = r[2].strip()
    if (it.startswith(('3.1 ', '3.6 ')) or it == '3. 소장자료') and not re.match(r'^([\s\-.·0]*|없음|해당\s*없음)$', r[3].strip()): W[r[0].strip()].append(r[3].strip())
W = {k: ' / '.join(v) for k, v in W.items()}
A, B = L[2022], L[2023]
both = [k for k in A if k in B and A[k]['S'] > 0 and B[k]['S'] > 0]
drop = lambda k: A[k]['S'] - B[k]['S']
big = [k for k in both if drop(k) * 100 > 7 * A[k]['S']]; rest = [k for k in both if k not in set(big)]
print('적은 관', len(W), '결과표와 이어짐', sum(k in B for k in W), '두 해', len(both), '크게 준 관', pc(lambda k: k in set(big), both))
for nm, g in (('크게 준', big), ('그 밖', rest), ('그 밖 중 준', [k for k in rest if drop(k) > 0])):
    q = [k for k in g if k in W]
    print(nm, '적음', pc(lambda k: k in W, g), {c: pc(lambda k: bool(p.search(W[k])), q) for c, p in CAT.items()}, '없음', pc(lambda k: not any(p.search(W[k]) for p in CAT.values()), q))
    print('    D=0', pc(lambda k: B[k]['D'] == 0, g), '| 버림 적은 관 중 D>=순감', pc(lambda k: (B[k]['D'] or 0) >= drop(k), [k for k in q if CAT['버림'].search(W[k])]), '버림 안 적은(사유 있음)', pc(lambda k: (B[k]['D'] or 0) >= drop(k), [k for k in q if not CAT['버림'].search(W[k])]), '사유 없음', pc(lambda k: (B[k]['D'] or 0) >= drop(k), [k for k in g if k not in W]))
big7 = [k for k in both if (B[k]['D'] or 0) * 100 > 7 * A[k]['S']]
print('제적 7% 넘은 관의 사유', pc(lambda k: k in W, big7), {c: pc(lambda k: bool(p.search(W[k])), [k for k in big7 if k in W]) for c, p in CAT.items()})
if '--글' in sys.argv:
    for k in big:
        if k in W: print('  *', B[k]['W'], round(100 * drop(k) / A[k]['S']), '%% 제적÷순감 %.2f' % ((B[k]['D'] or 0) / drop(k)), '|', W[k][:260].replace('\n', ' '))

print('\n== 제적 0 × 주체 × 개관 연대')
def era(o):
    if not re.match(r'^\d{4}$', o) or not 1900 <= int(o) <= 2025: return None
    y = int(o); return 0 if y < 1990 else 1 if y < 2000 else 2 if y < 2010 else 3 if y < 2020 else 4
for t in (2023, 2024, 2025):
    X = L[t]; al = [k for k in X if X[k]['D'] is not None]; z = lambda k: X[k]['D'] == 0
    print(t, '모두', pc(z, al), {w: pc(z, [k for k in al if X[k]['W'] == w]) for w in sorted({X[k]['W'] for k in al})}, '연대 모름', sum(era(X[k]['O']) is None for k in al))
    for w in (None, '지자체', '교육청', '사립'):
        print('   ', w or '모두', [pc(z, [k for k in al if era(X[k]['O']) == e and (w is None or X[k]['W'] == w)]) for e in range(5)])

print('\n== 정의 5절(값을 본 뒤 더한 것)')
FIX = re.compile(r'오류|오입력|잘못|누락|수정|착오|정정|재구분|통계평가기준|시스템 변경')
ratio = lambda k: (B[k]['D'] or 0) / drop(k)
q = [k for k in big if k in W]
print('고침(좁게)', pc(lambda k: bool(FIX.search(W[k])), q), '| 크게 준 관 중 제적이 순감의 h 배 미만')
for h in (.3, .5, .7, 1):
    g = [k for k in big if ratio(k) < h]; u = [k for k in g if k in W]; v = [k for k in q if ratio(k) >= h]
    print('  h', h, len(g), pc(lambda k: ratio(k) < h, big), '사유 적음', pc(lambda k: k in W, g), '고침', pc(lambda k: bool(FIX.search(W[k])), u), '넓은 바로잡음', pc(lambda k: bool(CAT['바로잡음'].search(W[k])), u), '버림', pc(lambda k: bool(CAT['버림'].search(W[k])), u), '|| h 이상 쪽 고침', pc(lambda k: bool(FIX.search(W[k])), v), '버림', pc(lambda k: bool(CAT['버림'].search(W[k])), v))
mv = [k for k in W if '이관' in W[k]]
print("'이관' 적은 관", len(mv), '크게 준', sum(k in set(big) for k in mv))
if '--글' in sys.argv:
    for k in mv:
        a = A.get(k); b = B[k]; i = [m.start() for m in re.finditer('이관', W[k])]
        print('  -', '크게' if k in set(big) else '    ', '앞해', a and a['S'], '올해', b['S'], '제적', b['D'], '|', ' … '.join(W[k][max(0, x - 60):x + 30].replace('\n', ' ') for x in i[:2]))
for t in (2023, 2024, 2025):
    X = L[t]; f = lambda w, e: [k for k in X if X[k]['W'] == w and era(X[k]['O']) == e]; z = lambda k: X[k]['D'] == 0; m = lambda g: sum(map(z, g)) / len(g)
    n = [len(f('교육청', e)) for e in (0, 1)]; ed = [k for e in (0, 1) for k in f('교육청', e)]
    al = {w: [k for k in X if X[k]['W'] == w] for w in ('지자체', '교육청')}
    print(t, '2000년 전에 연 몫', {w: pc(lambda k: era(X[k]['O']) in (0, 1), g) for w, g in al.items()}, '2000년 전에 연 관의 0: 교육청', pc(z, ed), '지자체를 교육청 연대 몫에 맞춤 %.1f%%' % (100 * sum(m(f('지자체', e)) * n[e] for e in (0, 1)) / sum(n)), '맞추기 전 차이 %.1f' % (100 * (m(al['지자체']) - m(al['교육청']))))
for t in (2023, 2024, 2025):
    a, b = L[t - 1], L[t]; ks = [k for k in a if k in b and a[k]['S'] > 0 and b[k]['S'] > 0]
    print(t - 1, '→', t, '7% 넘게 준', pc(lambda k: (a[k]['S'] - b[k]['S']) * 100 > 7 * a[k]['S'], ks))

print('\n== 새 자료 시험: 2024·2025년 실적의 도서자료수_비고 (낱말·h 는 위 그대로)')
for t, n in ((2024, '2024_원자료_분석용'), (2025, '2025_원자료_분석용')):
    X = rd(n); H = X[0]; c, i = H.index('도서관코드'), H.index('도서자료수_비고')
    N = {r[c].strip(): r[i].strip() for r in X[1:] if not re.match(r'^([\s\-.·0]*|없음|해당\s*없음|무)$', r[i].strip())}
    a, b = L[t - 1], L[t]; g = [k for k in a if k in b and a[k]['S'] > 0 and b[k]['S'] > 0 and (a[k]['S'] - b[k]['S']) * 100 > 7 * a[k]['S']]
    lo = [k for k in g if (b[k]['D'] or 0) < .5 * (a[k]['S'] - b[k]['S'])]; hi = [k for k in g if k not in set(lo)]; f = lambda k: bool(FIX.search(N[k]))
    print(t, '비고 채움', len(N), '크게 준', pc(lambda k: k in N, g), '| 절반 미만', pc(lambda k: k in set(lo), g), '채움', pc(lambda k: k in N, lo), '고침', pc(f, [k for k in lo if k in N]), '| 절반 이상 채움', pc(lambda k: k in N, hi), '고침', pc(f, [k for k in hi if k in N]))
    if '--글' in sys.argv:
        for k in g:
            if k in N: print('   ', '미만' if k in set(lo) else '이상', N[k][:140].replace('\n', ' '))
