#!/usr/bin/env python3
"""C041-14 를 C041-16(확인, 지자체 이름을 합친 204곳·따로 적은 34곳) 명단으로 다시 맞댄다. 정의: lab/board/P041/P041_정의_D판.md 1·3·4·5절 + lab/board/P050/갈래_정의_1121.md 6절.
쓰는 법: python3 code/P041_조례맞대기_1121.py   (관 이름 표는 만들지 않는다 — 앞 명단 P041_조례_맞대기_명단_D.csv 와 같은지만 본다)"""
import collections, csv, gzip, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LAB = os.environ.get('LAB_DATA') or '/home/claude'
sys.argv = [sys.argv[0], LAB + '/gov-lib-data', '-']
import P041_조례_이용시간 as m  # noqa: E402
from P041_중복정리_D import dedup_D  # noqa: E402
GJ = '전남광주통합특별시'; key = lambda g, s: (GJ if g in ('전라남도', '광주광역시') else g, s); C = collections.Counter
two = C()
raw = list(csv.DictReader(gzip.open(LAB + '/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
std = [r for r in dedup_D(raw) if r['LBRRY_SE'] == '공공도서관' and '교육' not in r['OPER_INSTITUTION_NM']]


def run(merge, front=True):
    P = collections.defaultdict(lambda: (set(), set()))
    for r in csv.DictReader(open(m.ORD + '/index.csv', encoding='utf-8-sig')):
        k = (r['광역'], r['기초'])
        if k[1].startswith('_') or '도서관' not in r['자치법규명'] or m.EXCL.search(r['자치법규명']): continue
        if merge and k in (('인천광역시', '중구'), ('인천광역시', '동구')): continue
        t = open(os.path.join(m.ORD, 'text', r['경로'] + '.md'), encoding='utf-8').read()
        if not front and t.startswith('---'): t = t[t.index('\n---', 3) + 4:]
        a, b = m.extract(t); d = P[key(*k) if merge else k]; d[0].update(a); d[1].update(b)
    sep = {k: d for k, d in P.items() if d[0] and d[1] and not d[0] & d[1]}
    out = []
    for k, (R, Y) in sep.items():
        for s in std:
            if key(s['CTPRVN_NM'], s['SIGNGU_NM']) != key(*k): continue
            o, c = m.t_std(s['WEEKDAY_OPER_OPEN_HHMM']), m.t_std(s['WEEKDAY_OPER_COLSE_HHMM'])
            ye, re_ = {y[1] for y in Y}, {x[1] for x in R}
            v = ('모름' if o is None or c is None else '열람실과 같음' if (o, c) in Y else '자료실과 같음' if (o, c) in R else '폐관만 열람실' if c in ye else '폐관만 자료실' if c in re_ else '둘 다 아님')
            out.append((k, s['LBRRY_NM'], c, v)); two[(merge, front)] += c in ye and c in re_
    n = [x for x in out if x[3] != '모름']; late = [x for x in n if x[2] > 1200]; E = lambda L, w: sum(w in x[3] for x in L)
    print(f'합침={merge} 머리={front}: 지자체 {len(P)} 따로 적음 {len(sep)} 관 있는 곳 {len({x[0] for x in out})} 관 {len(out)}', dict(C(x[3] for x in out)))
    print(f'  모름 뺀 {len(n)}: 폐관=열람실 {E(n,"열람실")} ({E(n,"열람실")/len(n):.1%}) 자료실 {E(n,"자료실")} ({E(n,"자료실")/len(n):.1%}) | 20:00 뒤 {len(late)}: 열람실 {E(late,"열람실")} ({E(late,"열람실")/len(late):.1%}) 자료실 {E(late,"자료실")}', C(x[0][1] for x in late if '자료실' in x[3]),
          '| 시도', C(x[0][0] for x in out).most_common(5), '둘 다 아님', C(x[0][1] for x in out if x[3] == '둘 다 아님').most_common(3), '관 없는 곳', [k for k in sep if k not in {x[0] for x in out}])
    return C((key(*x[0]), x[1], x[3]) for x in out)


a, b = run(False), run(True); run(True, False)
old = C((key(r['시도'], r['시군구']), r['표준_이름'], r['판정']) for r in csv.DictReader(open(HERE + '/../lab/board/P041/P041_조례_맞대기_명단_D.csv', encoding='utf-8-sig')))
print('폐관이 두 방 폐관에 다 있는 관(0 이어야 함)', sum(two.values()))
print('앞 명단 173줄과 같은가', a == old, b == old)
