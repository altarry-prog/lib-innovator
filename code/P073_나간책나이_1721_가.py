"""P073 한 관 안에서 꽂힌 책과 나간 책의 나이 · 총람 해 맞추기 · 주제별 나이.
정의: lab/board/P073/정의_1721_가.md
쓰는 법: python3 code/P073_나간책나이_1721_가.py [자료 저장소들이 있는 폴더, 기본 /home/claude]
원천은 모두 공개(culture-files '제한 없음', 총람 공공누리 1유형)."""
import contextlib, csv, io, os, re, subprocess, sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__))
B = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'
# 앞 바퀴 코드에서 읽기·발행년 함수와 33관의 걸러 낸 줄 수(res)를 그대로 가져온다
P = {'__name__': 'p'}; cap = io.StringIO()
with contextlib.redirect_stdout(cap):
    exec(compile(open(f'{HERE}/P073_장서나이_1621_가.py', encoding='utf-8').read(), 'p', 'exec'), P)
read, year, res, KID = P['read'], P['year'], P['res'], P['KID']
print('앞 바퀴 재현:', Counter(o['k'] for o in res), '관', len(res))


def rd(a, b, d='0.1', k=100):
    return float((Decimal(a) * k / Decimal(b)).quantize(Decimal(d), ROUND_HALF_UP)) if b else None


def age(R, base, yc):
    a = sorted(max(0, base - y) for y in (year(r[yc]) for r in R) if y is not None and y <= base + 1)
    n = len(a); c = lambda f: rd(sum(map(f, a)), n)
    return dict(권=len(R), 읽음=n, 가운데=a[(n - 1) // 2] if n else None, 오년안=c(lambda x: x <= 5), 십년넘=c(lambda x: x > 10), 이십년넘=c(lambda x: x > 20))


def bands(o, s, base, yc):
    for nm, lo, hi in (('0~2', 0, 2), ('3~5', 3, 5), ('6~10', 6, 10), ('11~20', 11, 20), ('21~', 21, 9999)):
        f = lambda R: sum(1 for r in R if (y := year(r[yc])) is not None and y <= base + 1 and lo <= max(0, base - y) <= hi)
        x, y_ = f(o), f(s); print('     나이', nm, '나감', x, '꽂힘', y_, '나가 있는 몫', rd(x, x + y_))


def topic(R, base, yc):
    G = defaultdict(list)
    for r in R:
        m = re.search(r'(?<!\d)(\d)\d\d(?!\d)', r['청구기호'] or ''); G[m[1] if m else '못읽음'].append(r)
    return G


LIB = [('15077187', '월평', None, None, '출판년'), ('15053055', '서산', '도서관명', '서산시립도서관', '발행년'),
       ('15112366', '용두', '관리구분', '용두어린이영어도서관', '발행년')]
for i, nm, col, val, yc in LIB:
    R, m = read(i)
    if col: R = [r for r in R if r[col] == val]
    seen, u = set(), []
    for r in R:
        if r['등록번호'] and r['등록번호'] in seen: continue
        seen.add(r['등록번호']); u.append(r)
    R = u; base = {o['i']: o['base'] for o in res}[i]
    if nm == '월평':
        out = [r for r in R if r['대출상태'] == '대출중']
        shelf = [r for r in R if r['대출상태'] == '대출가능' and r['자료상태'] == '이용가능']; wide = None
    else:
        out = [r for r in R if r['배가상태'] == '관외대출자료']
        shelf = [r for r in R if r['배가상태'] in ('배가자료(소장자료)', '비치자료')]
        wide = out + [r for r in R if r['배가상태'] == '특별대출자료']
    print('\n==', nm, '줄', len(R), '기준 해', base)
    show = lambda t, o, s: print('  ', t, '| 나감', age(o, base, yc), '| 꽂힘', age(s, base, yc), '| 나가 있는 몫', rd(len(o), len(o) + len(s)))
    show('본', out, shelf); bands(out, shelf, base, yc)
    if wide: show('넓힌 판', wide, shelf)
    rc = {'월평': '자료실', '서산': '자료실명'}.get(nm)
    if rc:
        key = (lambda r: r[rc]) if nm == '월평' else (lambda r: '어린이' if KID.search(r[rc] or '') else '그 밖')
        w = t = w5 = 0
        for k in sorted({key(r) for r in out}):
            o, s = [r for r in out if key(r) == k], [r for r in shelf if key(r) == k]
            show(k, o, s)
            a = [base - y for r in s if (y := year(r[yc])) is not None and y <= base + 1]
            if a: w += len(o) * sum(x > 10 for x in a) / len(a); w5 += len(o) * sum(x <= 5 for x in a) / len(a); t += len(o)
        print('   방 맞춤: 꽂힌 책 10년 넘음', rd(w, t), '| 5년 안(덧붙임)', rd(w5, t))
    if nm == '월평':
        NEW = ('신착도서', '새로 들어온 책')
        show('새 책 서가 뺌', [r for r in out if r['서가'] not in NEW], [r for r in shelf if r['서가'] not in NEW])
    if nm == '서산':  # 덧붙임: 서고 뺀 판
        ns = lambda R: [r for r in R if '서고' not in (r['자료실명'] or '')]
        show('서고 뺌', ns(out), ns(shelf)); bands(ns(out), ns(shelf), base, yc)
        sg = lambda R: [r for r in R if '서고' in (r['자료실명'] or '')]
        print('   서고만', len(sg(out)), len(sg(shelf)))
    if nm != '용두':
        O, S = topic(out, base, yc), topic(shelf, base, yc)
        for k in sorted(set(O) | set(S)):
            a, o, s = age(O[k] + S[k], base, yc), age(O[k], base, yc), age(S[k], base, yc)
            print('     주제', k, a['권'], '가운데', a['가운데'], '10년 넘음', a['십년넘'], '| 나감', o['권'], o['십년넘'], '꽂힘', s['십년넘'], '| 나가 있는 몫', rd(o['권'], a['권']))

print('\n== 총람 해 맞추기')
def ver(c, n):
    t = subprocess.check_output(['git', '-C', f'{B}/gov-lib-data', 'show', c + ':data/chongram-lib/list.csv']).decode('utf-8-sig')
    r = list(csv.DictReader(io.StringIO(t))); assert len(r) == n; return r
A, N = ver('56124fd99595f7bb2491706bf463c19e0549af55', 1271), ver('5daeb51fb58412cd68fb0178560600bc48d33626', 1296)
ca, cn = (Counter(x['instId'].strip() for x in r) for r in (A, N))
key = {(k[0], k[1]) for i, c, mp in P['L'] for k in (mp.values() if c else [mp])}
code = {k[1]: k[0] for k in key}
band = lambda q: '전체' if .8 <= q <= 1.2 else '일부' if q < .8 else '더 큼'
T, near = Counter(), Counter()
# 덧붙임: 번호·이름으로 못 이은 넷은 주소(도로명+건물번호)가 같은 관으로 손으로 이음
HAND = {'대전광역시 동구 가오도서관': '대전동구가오도서관', '삽교공공도서관': '예산삽교도서관', '영어특성화도서관': '양천구 영어특성화도서관', '둔산도서관': '대전둔산도서관'}
Q3 = []
for o in res:
    n = [x for x in N if (x['sggCd'], x['lbrryNm']) == (code[o['name']], o['name'])]; assert len(n) == 1; n = n[0]
    j = n['instId'].strip()
    a = [x for x in A if j and x['instId'].strip() == j] if ca[j] == 1 == cn[j] else []
    how = '번호'
    if not a: a = [x for x in A if (x['sggCd'], x['lbrryNm']) == (n['sggCd'], n['lbrryNm'])]; how = '이름'
    if not a and o['name'] in HAND: a = [x for x in A if (x['sggCd'], x['lbrryNm']) == (n['sggCd'], HAND[o['name']])]; how = '손(주소)'
    if len(a) != 1 or int(a[0]['clctnBkDataCnt'] or 0) == 0: T['못 이음'] += 1; print('못 이음', o['i'], o['base']); continue
    h23, h24 = int(a[0]['clctnBkDataCnt']), int(n['clctnBkDataCnt'])
    q3, q4 = o['flt'] / h23, o['flt'] / h24
    Q3.append((q3, q4, band(q3), band(q4))); T[band(q4), band(q3), how] += 1; near[o['base'], '2023이 가까움' if abs(q3 - 1) < abs(q4 - 1) else '2024가 가까움'] += 1
    star = '***' if o['base'] == 2023 else ''
    if star or band(q3) != band(q4): print(star, o['i'], o['name'], '목록 해', o['base'], how, '걸러냄', o['flt'], '2023판', h23, rd(o['flt'], h23, '0.001', 1), '2024판', h24, rd(o['flt'], h24, '0.001', 1))
print('(2024판 갈래, 2023판 갈래)', dict(T)); print('가까운 판', dict(near))
for t, c in (('2023판', 0), ('2024판', 1)):
    v = sorted(x[c] for x in Q3 if x[c + 2] == '전체'); print(t, Counter(x[c + 2] for x in Q3), '전체로 본 관의 비', round(v[0], 3), round(P['st'].median(v), 3), round(v[-1], 3))
