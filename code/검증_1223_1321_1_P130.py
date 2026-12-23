#!/usr/bin/env python3
"""검증원-1 (2026-12-23 13:21) C130-02 재계산. 정답은 C130-01 문장의 규칙만 보고 101가지 글을 새로 손으로 옮겨 적음.
연구원의 정답 파일·정답.py 는 보지 않음(재는 대상인 정규식.py 는 돌려야 하므로 읽음)."""
import csv, itertools, sys, datetime as D, importlib.util
from collections import Counter
SRC = "/home/claude/gov-lib-data/data/reading-rooms/list.csv"
sp = importlib.util.spec_from_file_location("rx", "/home/claude/lib-innovator/code/P130_1223_1221_정규식.py")
rx = importlib.util.module_from_spec(sp); sp.loader.exec_module(rx)
T = sorted({r["clsrInfoExpln"].strip() for r in csv.DictReader(open(SRC, encoding="utf-8-sig"))} - {""})
DAYS = [D.date(2027, *map(int, x.split("/"))) for x in
        "2/6 2/7 2/9 3/1 3/9 3/20 4/5 4/18 4/21 5/5 6/6 6/14 6/17 8/16 8/22 9/20 10/9 10/25 11/12 11/20".split()]
HOL = {(1,1),(2,6),(2,7),(2,8),(2,9),(3,1),(5,1),(5,3),(5,5),(5,13),(6,6),(7,17),(7,19),(8,15),(8,16),
       (9,14),(9,15),(9,16),(10,3),(10,4),(10,9),(10,11),(12,25),(12,27)}
# 한 글 = 자료실마다 (매주 요일, 몇째 요일, 공휴일, 명절)
#  몇째: (차례들, 요일, '주'가 있나)   공휴일: A 모두 / X 일요일 제외(겹침 말 없음) / - 없음
#  명절: H 연휴 / R 연휴+대체 / O 당일 / D '설날·추석'만 / - 없음
W, Z = lambda d, h="-", m="-": [(d, None, h, m)], lambda n, d, ju, h="-", m="-": [("", (n, d, ju), h, m)]
C = {}
def put(ix, v):
    for i in ix:
        assert i not in C, i
        C[i] = v
put([0], Z((1,3),"월",1,"A")); put([2], Z((2,4),"월",1,"A")); put([1], W("",m="H")); put([4], W("","A"))
put([3,*range(38,44),45,46,47,48,57,58,59,60,61,62,63,72,74,75,76,77,78,81], W("월","A"))
put([5,6,7,8,9,34,35,36,53,54,55], W("금","A")); put([33], W("금")); put([37,56], W("월"))
put([10], Z((2,4),"월",0,"A","H")); put([11], Z((2,4),"월",0,"X","H")); put([12,24,26], Z((2,4),"월",0,"A"))
put([13,14], Z((2,4),"금",1,m="H")); put([15,17,18], Z((2,4),"월",1,m="H")); put([16,23], Z((2,4),"월",1))
put([19], Z((2,4),"화",1,"A")); put([20], Z((2,4),"금",1,"A") + W("금","A"))
put([21], Z((2,4),"금",0,m="R")); put([22], Z((2,4),"월",0,m="R"))
put([25,32,89], Z((1,3),"월",0,"A")); put([27], Z((2,4),"월",1,"A")); put([28], Z((-1,),"월",1,"A"))
put([29], Z((1,),"금",0,"A")); put([30], Z((1,),"목",0,"A")); put([31], Z((1,),"월",0,"A"))
put([44,79,80], W("월","X")); put([49], Z((1,3),"월",1,"A")); put([50], W("토일","A")); put([51,52], W("화","A"))
put([64], W("일")); put([65,82,83,85], W("일","A")); put([66], W("화","X"))
put([67], Z((3,),"월",0,m="O")); put([68], W("",m="D")); put([69], W("",m="O")); put([70], W(""))
put([71], W("") + Z((2,),"월",0,m="H")); put([73], W("월","X","H")); put([84], W("월일","A")); put([86], W("","X"))
put([87], W("월","A") + W("",m="H")); put([88], Z((1,3),"월",0,"X","H")); put([90], Z((1,),"월",0,m="O"))
put([91,92], Z((1,3),"금",1,m="H")); put([93,100], Z((1,3),"월",1)); put([94,95,96,97], Z((1,3),"월",1,m="H"))
put([98], Z((1,3),"금",0,m="R")); put([99], Z((1,3),"월",0,m="R"))
assert sorted(C) == list(range(len(T))) and len(T) == 101

def nth(n, d, row):
    first = d.replace(day=1); off = (first.weekday() + 1) % 7
    last = (d.replace(day=28) + D.timedelta(4)).replace(day=1) - D.timedelta(1)
    if row:
        k, kl = (d.day + off - 1) // 7 + 1, (last.day + off - 1) // 7 + 1
        return k == (kl if n == -1 else n)
    return (d.day + 7 > last.day) if n == -1 else (d.day - 1) // 7 + 1 == n

def room(r, d, row, xs, wide):
    wk, z, h, m = r; y = "월화수목금토일"[d.weekday()]; md = (d.month, d.day)
    if y in wk: return True
    if z and y == z[1] and any(nth(n, d, row and z[2]) for n in z[0]): return True
    if md in HOL and (h == "A" or h == "X" and (y != "일" or xs)): return True
    if m != "-":
        if md in {(2,7),(9,15),(1,1)}: return True
        core, sub = md in {(2,6),(2,8),(9,14),(9,16)}, md == (2,9)
        if core and (m in "HR" or m == "D" and wide): return True
        if sub and (m == "R" or m in "HD" and wide): return True
    return False

amb = ok = okd = 0; per = Counter(); wrong = []; why = Counter()
for i, t in enumerate(T):
    for d in DAYS:
        a = {room(r, d, *o) for r in C[i] for o in itertools.product((0, 1), repeat=3)}
        if len(a) == 2:
            amb += 1
            rr = [{room(r, d, *o) for o in itertools.product((0, 1), repeat=3)} for r in C[i]]
            why["ㄹ" if len(rr) == 2 else "공휴일 일요일" if any(r[2] == "X" for r in C[i]) and d.weekday() == 6 else "명절" if d.month == 2 else "몇째 주"] += 1
        else:
            g = rx.닫나(t, d) == a.pop()
            okd += g
            if not g: wrong.append((i, t[:40], str(d)))
n = len(T) * len(DAYS)
print("칸", n, "못 정함", amb, dict(why), "정해짐", n - amb, "맞음", okd, f"{100*okd/n:.1f}% / {100*okd/(n-amb):.1f}%")
for w in wrong: print("  틀림", *w)
