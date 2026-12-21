#!/usr/bin/env python3
r"""P050 C050-03 다시 계산 — 월요일 전관 휴관 시군구를 규칙 D(code/P044_넷째바퀴.py)의 30곳으로 바꿔 휴관 요일이 적힌 층에 잇는다.
다시 돌리기: python3 code/P050_둘째바퀴_규칙D.py   (층 규칙은 code/P050_휴관요일_층.py v2 그대로, 중복 정리만 규칙 D 로 갈아 끼움)
"""
import collections, contextlib, csv, io, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = sys.argv[:1]
import P050_휴관요일_층 as L  # noqa: E402
from P044_넷째바퀴 import dedup_D, is_edu  # noqa: E402
from P044_둘째바퀴 import load, pop_table, count  # noqa: E402
from P044_휴관일풀기 import sig_key  # noqa: E402

L.dedup = lambda rows: dedup_D(rows)[2]
L.OUT = tempfile.mkdtemp()          # 옛 표(v1d)를 덮어쓰지 않게 임시 폴더에
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    L.main()
rd = lambda n: list(csv.DictReader(open(os.path.join(L.OUT, n), encoding='utf-8-sig')))
U = rd('P050_지자체별_층.csv')
old = {(r['광역'], r['기초']): r for r in csv.DictReader(open(os.path.join(HERE, '..', 'lab/board/P050/P050_지자체별_층.csv'), encoding='utf-8-sig'))}
print('지자체', len(U), '· 옛 표와 층이 다른 곳', sum(old[(r['광역'], r['기초'])][c] != r[c] for r in U for c in ('층_엄격', '층_넓은')))
M = [r for r in rd('P050_관별_맞대기.csv') if r['글에서_찾은길'] == '이름']
print('C050-02 를 규칙 D 로:', len(M), '관', len({(r['시도'], r['시군구']) for r in M}), '시군구', dict(collections.Counter(r['판정'] for r in M)))

D = L.dedup(load())
_, strict, _, big = count(D, pop_table(), 'D')
K = collections.defaultdict(list)
for r in U:
    K[sig_key({'CTPRVN_NM': r['광역'], 'SIGNGU_NM': r['기초']})].append(r)
out = []
for k in sorted(strict):
    us = K[k]
    assert len(us) <= 1
    u = us[0] if us else {'층_엄격': '공공도서관 조례 없음', '층_넓은': '공공도서관 조례 없음', '요일_조례_넓은': '', '요일_규칙_넓은': '', '근거_조(엄격, 없으면 넓은)': ''}
    v = big[k]
    out.append([*k, len(v), sum(map(is_edu, v)), u['층_넓은'], u['층_엄격'], u['요일_조례_넓은'] + u['요일_규칙_넓은'], u['근거_조(엄격, 없으면 넓은)']])
for i, n in ((4, '넓은'), (5, '엄격')):
    print(n, dict(collections.Counter(x[i] for x in out)))
print('요일 적힌 곳', sum(bool(x[6]) for x in out), '· 월 든 곳', sum('월' in x[6] for x in out))
print('조례 없음·별표·낱말만:', [(x[0], x[1], x[4], x[5]) for x in out if x[4][0] not in '①②' or x[5][0] not in '①②'])
e = [x for x in out if x[3]]
print('교육청 관 낀 곳', len(e), '· 교육청 관', sum(x[3] for x in out), '/', sum(x[2] for x in out), '· 교육청 관뿐인 곳', [x[1] for x in out if x[3] == x[2]], '· 교육청 관 없는 곳', [x[1] for x in out if not x[3]])
with open(os.path.join(HERE, '..', 'lab/board/P050/P050_규칙D_월요일전관휴관_층.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['시도', '시군구', '공공도서관수', '그중_교육청관수', '층_넓은', '층_엄격', '글에적힌_요일_넓은', '근거_조'])
    w.writerows(out)
