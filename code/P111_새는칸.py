#!/usr/bin/env python3
"""P111 새는 칸 찾기 — 칸이 "비었나"와 결과(유찰)가 지나치게 붙어 있는 칸의 목록.
쓰기: python3 -I code/P111_새는칸.py [gov-lib-data 폴더]
선은 돌리기 전에 정함(2026-12-23 09시 바퀴, S4): 빈 쪽·채워진 쪽이 저마다 100건 이상이고 유찰률 차이가 50%포인트 이상.
무리: 전체 하나 + (입찰 방식 × 예정가격 방식 × 용역 구분)이 같은 공고끼리. 익히는 몫(~2022)만 쓴다.
칸은 공고 표(bid*.csv)의 모든 칸. 빈칸 = 앞뒤 빈 자리를 지우면 글자가 없음. 기관 이름은 찍지 않는다."""
import os, sys
from collections import defaultdict
여기 = os.path.dirname(os.path.abspath(__file__))
g = {"__name__": "빌림"}
exec(open(os.path.join(여기, "P111_문지기.py"), encoding="utf-8").read(), g)
적어도, 선 = 100, 0.5
익힘, 시험, _, _ = g["표본"](sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gov-lib-data")
칸 = [c for c in 익힘[0] if c != "_유찰"]
빈 = lambda r, c: not (r[c] or "").strip()
열쇠 = lambda r: (r["bidMethdNm"], r["prearngPrceDcsnMthdNm"], r["srvceDivNm"])
무리 = defaultdict(list)
for r in 익힘: 무리["전체"].append(r); 무리[열쇠(r)].append(r)
print("익히는 몫", len(익힘), "칸", len(칸), "무리", len(무리) - 1)
def 견줌(줄, c):
    a = [r["_유찰"] for r in 줄 if 빈(r, c)]; b = [r["_유찰"] for r in 줄 if not 빈(r, c)]
    return (len(a), sum(a), len(b), sum(b)) if min(len(a), len(b)) >= 적어도 else None
잰칸, 걸림, 모두 = set(), defaultdict(list), []
for m, 줄 in 무리.items():
    for c in 칸:
        v = 견줌(줄, c)
        if not v: continue
        잰칸.add(c); d = v[1] / v[0] - v[3] / v[2]; 모두.append((abs(d), d, c, m, v))
        if abs(d) >= 선: 걸림[c].append((m, v, d))
print("견줄 수 있던 칸", len(잰칸), "(전체 무리만:", sum(견줌(익힘, c) is not None for c in 칸), ")")
print("\n[걸린 칸]", len(걸림))
for c, v in 걸림.items():
    for m, (a, x, b, y), d in v: print(f"  {c} | {m} | 빈칸 {x}/{a} {x/a:.1%} | 채움 {y}/{b} {y/b:.1%} | {100*d:+.1f}%p")
print("\n[차이 큰 차례 25]")
for _, d, c, m, (a, x, b, y) in sorted(모두, key=lambda t: -t[0])[:25]: print(f"  {100*d:+.1f}%p {c} | {m} | 빈칸 {x}/{a} | 채움 {y}/{b}")
print("\n[걸린 칸이 채워진 비율, 걸린 무리 안, 공고 해마다 — 결과는 안 봄]")
for c, v in 걸림.items():
    for m, _, _ in v:
        s = [r for r in 익힘 + 시험 if m == "전체" or 열쇠(r) == m]; o = []
        for y in sorted({r["bidNtceDt"][:4] for r in s}):
            t = [r for r in s if r["bidNtceDt"][:4] == y]; o.append(f"{y} {sum(not 빈(r, c) for r in t)}/{len(t)}")
        print(" ", c, m, ", ".join(o))

# 덧붙임(위 결과를 본 뒤 넣음): 엮을 칸을 미리 모를 때 — 값이 2~20가지인 칸 하나씩으로만 무리를 나눠도 걸리나
print("\n[엮을 칸 하나씩] 전체에서 기술평가비율:", 견줌(익힘, "techAbltEvlRt"))
갈래칸 = [c for c in 칸 if 2 <= len({r[c] for r in 익힘}) <= 20]; 찾음 = defaultdict(list)
for k in 갈래칸:
    m = defaultdict(list)
    for r in 익힘: m[r[k]].append(r)
    for 값, 줄 in m.items():
        for c in 칸:
            v = 견줌(줄, c)
            if v and abs(v[1] / v[0] - v[3] / v[2]) >= 선: 찾음[c].append((k, 값, v))
print("엮은 칸", len(갈래칸), "걸린 칸", len(찾음))
for c, v in 찾음.items(): print(" ", c, len(v), v[:4])
