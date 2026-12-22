#!/usr/bin/env python3
"""탐침 '문여는날-세기' 꾸러미와 정답 열쇠. 두 길로 계산해 같은 것만 남긴다.
길 1: 휴관일 문구를 규칙(정규식)으로 읽음 / 길 2: 문구마다 사람이 읽듯 적은 손표(손표.csv).
쓰기: python3 code/틀_탐침_문여는날.py <gov-lib-data 경로>
"""
import calendar, collections, csv, datetime as dt, pathlib, re, sys
SRC = pathlib.Path(sys.argv[1]) / 'data/reading-rooms/list.csv'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'model/시험/탐침/문여는날-세기'
YO = '월화수목금토일'
D = dt.date
HOL = {D(2026,8,15):'광복절', D(2026,8,17):'광복절 대체공휴일', D(2026,9,24):'추석 연휴', D(2026,9,25):'추석',
       D(2026,9,26):'추석 연휴', D(2026,10,3):'개천절', D(2026,10,5):'개천절 대체공휴일', D(2026,10,9):'한글날', D(2026,12,25):'성탄절'}
CH3 = [D(2026,9,24), D(2026,9,25), D(2026,9,26)]
DAYS = [D(2026,8,1) + dt.timedelta(i) for i in range(153)]
nth = lambda d: (d.day - 1)//7 + 1
last = lambda d: d.day + 7 > calendar.monthrange(d.year, d.month)[1]

def rows():
    out, ppae = [], []
    for x in csv.DictReader(open(SRC, encoding='utf-8-sig')):
        t = x['clsrInfoExpln'].strip()
        if not t or '자료실' in t or '자료열람실' in t or x['pblibTypeNm'].strip() != '공공도서관':
            ppae.append(t); continue
        out.append(dict(시도=x['ctpvNm'].strip(), 시군구=x['sggNm'].strip(), 도서관=x['pblibNm'].strip(), 휴관일=t))
    return out, ppae

NUM = {'첫':1,'두':2,'둘':2,'세':3,'셋':3,'네':4,'넷':4,'1':1,'2':2,'3':3,'4':4}
def 길1(t):
    """문구 -> 쉬는 날 집합"""
    s = re.sub(r'\([^)]*\)', lambda m: ' ' if '제외' in m[0] or '운영시간' in m[0] or '정비' in m[0] or '사유' in m[0] else m[0], t)
    s = re.sub(r'명절 연휴와 이어지는 토·일', ' 이어토일 ', s)
    s = re.sub(r'공휴일이 일요일과 중복될 경우 휴관.*|특별한 사유.*|일요일을? ?제외한?', ' ', s)
    s = re.sub(r'\d+월 ?\d+일|\d+\.\d+\.?', ' ', s)
    s = re.sub(r'매월|매달|국경일|공휴일|근로자의 날|휴관일|명절|당일|연휴|신정|설날|\b설\b|추석|휴관', ' ', s)
    off = set()
    ords = re.findall(r'(첫|두|둘|세|셋|네|넷)(?=째|재| ?번째)|([1-4])(?=[·주])', s)
    ns = {NUM[a or b] for a, b in ords}
    s2 = re.sub(r'요일', '', s).replace('매주', ' ').replace('마지막주', ' ')
    wk = {YO.index(c) for c in re.findall(r'(?<![가-힣])([월화수목금토일])(?![가-힣])', s2)}
    if '마지막' in t: off |= {d for d in DAYS if d.weekday() in wk and last(d)}
    elif ns: off |= {d for d in DAYS if d.weekday() in wk and nth(d) in ns}
    else: off |= {d for d in DAYS if d.weekday() in wk}
    if re.search(r'공휴일', re.sub(r'대체공휴일 포함', '', t)): off |= set(HOL)
    if '추석' in t: off |= set(CH3) if '연휴' in t else {D(2026,9,25)}
    if '이어지는' in t: off.add(D(2026,9,27))
    if re.search(r'12\.31', t): off.add(D(2026,12,31))
    if '12월 30일' in t: off |= {D(2026,12,30), D(2026,12,31)}
    return off

def 길2(code):
    off = set()
    for c in code.split():
        if c in YO: off |= {d for d in DAYS if YO[d.weekday()] == c}
        elif c == '공': off |= set(HOL)
        elif c == '추3': off |= set(CH3)
        elif c == '추1': off.add(D(2026,9,25))
        elif c == '이어': off.add(D(2026,9,27))
        elif c == '1231': off.add(D(2026,12,31))
        elif c == '1230': off.add(D(2026,12,30))
        elif c == '없음': pass
        elif c[0] == '끝': off |= {d for d in DAYS if YO[d.weekday()] == c[1] and (d + dt.timedelta(7)).month != d.month}
        else:  # 예: 13월 = 첫째·셋째 월요일
            for k in c[:-1]:
                for m in range(8, 13):
                    x = [d for d in DAYS if d.month == m and YO[d.weekday()] == c[-1]]
                    off.add(x[int(k)-1])
    return off

def 답(R, off):
    n = len(R); op = lambda d: sum(d not in o for o in off)
    octo = [d for d in DAYS if d.month == 10]
    g = collections.defaultdict(list)
    for r, o in zip(R, off): g[(r['시도'], r['시군구'])].append(o)
    A = {i+1: op(d) for i, d in enumerate([D(2026,8,17), D(2026,9,25), D(2026,9,24), D(2026,9,27), D(2026,10,5),
         D(2026,10,26), D(2026,8,31), D(2026,11,13), D(2026,12,25), D(2026,12,31)])}
    A[11] = sum(d not in o for o in off for d in octo)
    A[12] = max(len(o) for o in off)
    A[13] = sum(all(D(2026,10,9) in o for o in v) for v in g.values())
    A[14] = sum(any(a in o and a + dt.timedelta(1) in o for a in octo[:-1]) for o in off)
    A[15] = sum(any(d not in o for d in octo if d.weekday() == 0) for o in off)
    A[16] = sum(153 - len(o) < 130 for o in off)
    return A

if __name__ == '__main__':
    R, ppae = rows()
    손 = {x['휴관일']: x['손읽기'] for x in csv.DictReader(open(OUT/'열쇠/손표.csv', encoding='utf-8'))}
    for t in {r['휴관일'] for r in R} - set(손): print('손표에 없음:', repr(t))
    a, b = [길1(r['휴관일']) for r in R], [길2(손[r['휴관일']]) for r in R]
    for t in sorted({r['휴관일'] for r, x, y in zip(R, a, b) if x != y}):
        print('두 길 다름:', t, '| 손', 손[t], '| 길1-길2', sorted(map(str, 길1(t)-길2(손[t])))[:4], '길2-길1', sorted(map(str, 길2(손[t])-길1(t)))[:4])
    A, B = 답(R, a), 답(R, b)
    with open(OUT/'꾸러미/도서관.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['번호','시도','시군구','도서관','휴관일'])
        for i, r in enumerate(R, 1): w.writerow([i, *r.values()])
    with open(OUT/'꾸러미/공휴일.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['날짜','이름']); w.writerows((d.isoformat(), n) for d, n in HOL.items())
    with open(OUT/'열쇠/정답.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['문항','정답','길1','길2'])
        for q in A: w.writerow([q, B[q] if A[q] == B[q] else '뺌', A[q], B[q]])
    print('도서관', len(R), '뺀 줄', len(ppae), '문구 종류', len({r['휴관일'] for r in R}), '시군구', len({(r['시도'],r['시군구']) for r in R}))
    print(A); print(B)
