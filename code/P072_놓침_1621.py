#!/usr/bin/env python3
"""P072 둘째 — 놓친 이음·거꾸로 본 몫·발행년. 정의: lab/board/P072/정의_1621.md
사용: python3 code/P072_놓침_1621.py [culture-files 경로] [--표본]   (--표본 은 책 제목을 화면에 찍는다 — 파일로 남기지 않음)"""
import re, statistics as st, sys
from collections import Counter, defaultdict
from pathlib import Path

뿌리 = Path(__file__).resolve().parent.parent
글 = (뿌리 / "code/P072_이음_1521.py").read_text(encoding="utf-8")
assert 글.rstrip().endswith("\nmain()")
앞 = {"__file__": str(뿌리 / "code/P072_이음_1521.py"), "__name__": "p072"}
exec(compile(글.rstrip()[:-len("main()")], "p072", "exec"), 앞)   # 앞 바퀴의 읽기·열쇠를 그대로, main 만 뺌
관, p067, 권 = 앞["관"], 앞["p067"], 앞["권"]
신 = {n: 앞["신착"](n) for n in 관}
청 = [x for x in 앞["읽기"]("15089207") if x["서명"].strip() and not p067.취소.search(x["서명"])]
기, 출 = {}, {}
for x in 청:
    t, p = x["서명"], x["출판사"] or ""
    if t not in 기: 기[t] = p067.서명열쇠(t)[1]
    if p not in 출: 출[p] = p067.출판열쇠(p)[1]
    x["k"] = (기[t], 출[p])
관청 = defaultdict(set)
for x in 청: 관청[x["도서관명"]].add(x["k"])
모 = set().union(*관청.values())
for n in 관:
    for b in 신[n]: b["하나"], b["둘"] = b["k"] in 관청[관[n]], b["k"] in 모
전 = [b for n in 관 for b in 신[n]]
N전, 이음 = len(전), sum(b["하나"] for b in 전)
print("재현", N전, 이음, f"{이음 / N전 * 100:.4f}")
요 = lambda v: "·".join(f"{f(v):.4f}" for f in (min, st.median, max))

# 4. 발행년
print("\n== 발행년")
못 = 0
for b in 전:
    y = int(b["y"] or 0); b["해"] = y if 1900 <= y <= 2026 else None; 못 += b["해"] is None
print("못 읽음", 못)
for 칸, 이름 in (("하나", "①"), ("둘", "②")):
    for 값 in (True, False):
        L = [b["해"] for b in 전 if b[칸] is 값 and b["해"]]
        print(이름, "이음" if 값 else "안 이음", len(L), "가운데", st.median(L), "사분위", st.quantiles(L, n=4, method="inclusive"),
              f"2026 {sum(y == 2026 for y in L)} {sum(y == 2026 for y in L) / len(L) * 100:.4f} | 2025+ {sum(y >= 2025 for y in L)} {sum(y >= 2025 for y in L) / len(L) * 100:.4f} | 2020 앞 {sum(y < 2020 for y in L) / len(L) * 100:.4f}")
    for 문 in (2026, 2025):
        몫 = lambda n, 값: (lambda L: sum(y >= 문 for y in L) / len(L) * 100)([b["해"] for b in 신[n] if b[칸] is 값 and b["해"]])
        print("  관마다", 문, "이음", 요([몫(n, True) for n in 관]), "| 안 이음", 요([몫(n, False) for n in 관]), "| 차", " ".join(f"{v:.2f}" for v in sorted(몫(n, True) - 몫(n, False) for n in 관)))

# 2. 거꾸로
print("\n== 거꾸로")
신열 = {n: {b["k"] for b in 신[n]} for n in 관}
def 거꾸로(달들):
    q = {n: set() for n in 관}
    for x in 청:
        if x["신청일자"][:7] in 달들 and x["도서관명"] in 역: q[역[x["도서관명"]]].add(x["k"])
    return q
역 = {v: k for k, v in 관.items()}
q = 거꾸로({"2026-03", "2026-04", "2026-05", "2026-06"})
print("3~6월 짝", sum(map(len, q.values())), "나타남", sum(len(q[n] & 신열[n]) for n in 관), f"{sum(len(q[n] & 신열[n]) for n in 관) / sum(map(len, q.values())) * 100:.4f}",
      "관마다", 요([len(q[n] & 신열[n]) / len(q[n]) * 100 for n in 관]), "바닥42", 요([len(q[n] & 신열[m]) / len(q[n]) * 100 for n in 관 for m in 관 if m != n]),
      "관마다 차(자기−다른 여섯의 가운데)", " ".join(f"{v:.2f}" for v in sorted(len(q[n] & 신열[n]) / len(q[n]) * 100 - st.median(len(q[n] & 신열[m]) / len(q[n]) * 100 for m in 관 if m != n) for n in 관)))
for 달 in [f"{y}-{m:02d}" for y in (2025, 2026) for m in range(1, 13)][:21]:
    q = 거꾸로({달}); T = sum(map(len, q.values()))
    print(달, T, f"{sum(len(q[n] & 신열[n]) for n in 관) / T * 100:.2f}", f"바닥 {sum(len(q[n] & 신열[m]) for n in 관 for m in 관 if m != n) / 6 / T * 100:.2f}", "관마다", *[f"{len(q[n] & 신열[n]) / len(q[n]) * 100:.0f}" if q[n] else "-" for n in 관])

# 값을 본 뒤 더한 셈(정의 글 '고친 것'): 2026-06~08 신청만으로 앞에서부터·거꾸로
창 = {"2026-06", "2026-07", "2026-08"}; q = 거꾸로(창)
print("\n== 더한 셈: 6~8월 신청", sum(map(len, q.values())), "나타남", sum(len(q[n] & 신열[n]) for n in 관), f"{sum(len(q[n] & 신열[n]) for n in 관) / sum(map(len, q.values())) * 100:.4f}")
q78 = 거꾸로({"2026-07", "2026-08"})
for 이름, Q in (("6~8월", q), ("7~8월", q78)):
    print(이름, "나타난 몫 관마다", 요([len(Q[n] & 신열[n]) / len(Q[n]) * 100 for n in 관]), "바닥42", 요([len(Q[n] & 신열[m]) / len(Q[n]) * 100 for n in 관 for m in 관 if m != n]),
          "합", sum(len(Q[n] & 신열[n]) for n in 관), sum(map(len, Q.values())), f"{sum(len(Q[n] & 신열[n]) for n in 관) / sum(map(len, Q.values())) * 100:.4f}")
앞셈 = lambda n, m: sum(b["k"] in q[m] for b in 신[n])
print("신착 가운데 6~8월 그 관 신청이 있던 줄", sum(앞셈(n, n) for n in 관), f"/ ①이음 {이음} = {sum(앞셈(n, n) for n in 관) / 이음 * 100:.4f}", "신착 몫 관마다", 요([앞셈(n, n) / len(신[n]) * 100 for n in 관]),
      "바닥42", 요([앞셈(n, m) / len(신[n]) * 100 for n in 관 for m in 관 if m != n]))

for 달 in ("2026-06", "2026-07", "2026-08"):
    Q = 거꾸로({달}); 자 = {n: len(Q[n] & 신열[n]) / len(Q[n]) * 100 for n in 관 if Q[n]}
    print(달, sum(len(Q[n] & 신열[n]) for n in 관), sum(map(len, Q.values())), "관마다", 요(list(자.values())), "자기 − 다른 여섯 가운데", 요([v - st.median(len(Q[n] & 신열[m]) / len(Q[n]) * 100 for m in 관 if m != n) for n, v in 자.items()]))

# 1. 놓친 이음
글자 = lambda s: p067.글자(p067.밑(s))
조각 = lambda s: {s[i:i + 2] for i in range(len(s) - 1)} or {s}
def 다듬(t):
    m = 권.search(t); t = t[:m.start()] if m else t
    return re.sub(r"=.*?(?=\s:\s|$)", "", t, flags=re.S) or t
군말 = re.compile("지은이|글쓴이|저자|원작|지음|글|저|그림|엮음|편|:")
def 첫이름(a):
    s = p067.글자(군말.sub("", p067.괄호.sub(" ", re.split(r"[;,/·]", p067.밑(a or ""))[0])))
    return s if len(s) >= 2 else ""
class 색인:
    def __init__(s, L):
        s.L = {}; s.역 = defaultdict(list)
        for x in L: s.L.setdefault((x["서명"], x["저자"], x["출판사"]), x)
        s.L = list(s.L.values()); s.g = [조각(글자(x["서명"])) for x in s.L]; s.a = [첫이름(x["저자"]) for x in s.L]
        for i, g in enumerate(s.g):
            for z in g: s.역[z].append(i)
    def 찾(s, t):
        좋 = {}
        for g in {frozenset(조각(글자(t))), frozenset(조각(글자(다듬(t))))}:
            c = Counter(i for z in g for i in s.역.get(z, ()))
            for i, v in c.items():
                w = (v / min(len(g), len(s.g[i])), 2 * v / (len(g) + len(s.g[i])))
                if w > 좋.get(i, (0, 0)): 좋[i] = w
        return sorted(좋.items(), key=lambda z: (-z[1][0], -z[1][1], z[0]))
색 = {n: 색인([x for x in 청 if x["도서관명"] == 관[n]]) for n in 관}
모집 = [b for n in 관 for b in sorted((b for b in 신[n] if not b["하나"]), key=lambda b: b["r"])]
후보 = []
for b in 모집:
    a = 첫이름(b["a"]); I = 색[b["n"]]
    b["후"] = [i for i, w in I.찾(b["t"]) if w[0] >= 0.8 and I.a[i] == a] if a else []
    if b["후"]: 후보.append(b)
print("\n== 놓친 이음: 모집단", len(모집), "후보", len(후보), "관마다", Counter(b["n"] for b in 후보))
if "--표본" in sys.argv:
    온 = 색인(청)
    보 = lambda x, w: f"{x['서명'][:70]} / {x['저자'][:25]} / {x['출판사']} ({w[0]:.2f},{w[1]:.2f})"
    print("\n### 표본 가")
    for i in range(50):
        b = 모집[int((i + .5) * len(모집) / 50)]; I = 색[b["n"]]
        print(f"[{i + 1}] {b['t'][:90]} / {b['a'][:30]} / {b['p']} {b['y']} | ②{'이음' if b['둘'] else '안'} 후보{'O' if b['후'] else 'X'}")
        for j, w in I.찾(b["t"])[:3]: print("    관:", 보(I.L[j], w))
        if not b["둘"]:
            for j, w in 온.찾(b["t"])[:3]: print("    시:", 보(온.L[j], w))
    print("표본 가에서 ② 안 이어진 것", sum(not 모집[int((i + .5) * len(모집) / 50)]["둘"] for i in range(50)))
    print("\n### 표본 나")
    for i in range(50):
        b = 후보[int((i + .5) * len(후보) / 50)]; I = 색[b["n"]]; W = dict(I.찾(b["t"]))
        print(f"[{i + 1}] {b['t'][:90]} / {b['a'][:30]} / {b['p']} {b['y']}")
        v = 권.search(b["t"]); v = v.group(1) if v else ""
        for z, j in enumerate(b["후"]):   # 셋까지, 그리고 권차 숫자가 같거나 숫자가 없는 것은 모두
            if z < 3 or not re.search(r"\d", I.L[j]["서명"]) or (v and re.search(rf"(?<!\d){v}(?!\d)", I.L[j]["서명"])): print("    " + ("*" if z >= 3 else " "), 보(I.L[j], W[j]))
