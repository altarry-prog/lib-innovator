#!/usr/bin/env python3
"""검증원 2 — C046-16~21 독립 재계산. 주장 문장·정의 글·원천만 보고 새로 짬. 이름×값은 찍지 않는다."""
import csv, io, math, re, subprocess
from collections import Counter, defaultdict
from fractions import Fraction as F
R = "/home/claude/gov-lib-data"
OLD, NEW = "56124fd99595f7bb2491706bf463c19e0549af55", "ad29c103977e4a369aa0fcc9077e7ae179cd42f8"
def show(c, p):
    t = subprocess.run(["git", "-C", R, "show", f"{c}:{p}"], capture_output=True, check=True).stdout.decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(t)))
def num(s): return F((s or "0").replace(",", "").strip() or "0")
CM = {"42": "51", "45": "52"}
def pop(ym):
    d = defaultdict(int)
    for r in csv.DictReader(open(f"{R}/data/population/by_sigungu_{ym}.csv", encoding="utf-8-sig")):
        if " " in r["시군구"].strip(): continue
        s = r["행정기관코드"][:2]; d[CM.get(s, s)] += int(num(r["총인구"]))
    return d
def f1(x): return f"{float(x):.1f}"
def pc(a, b): return f"{float(100*F(a)/F(b)):.2f}"
L = {"옛": show(OLD, "data/chongram-lib/list.csv"), "새": show(NEW, "data/chongram-lib/list.csv")}
P = {"옛": pop("202312"), "새": pop("202412")}
lib = lambda r: num(r["lbrjCnnmCnt"])
pub = lambda r: r["lbrryFndnMnbdNm"] in ("지자체", "교육청")
def Amap(k, nokid=False, popk=None):
    n = Counter(CM.get(r["sggCd"][:2], r["sggCd"][:2]) for r in L[k] if not (nokid and "어린이" in r["lbrryNm"]))
    p = P[popk or k]; assert set(n) == set(p), set(n) ^ set(p)
    return {s: max(0, math.floor((F(p[s], n[s]) - 20000) / 20000)) for s in n}
def B(r, m): return max(0, math.floor((m * num(r["fcar"]) - 330) / 330))
def std(r, A, m): return 4 + A[CM.get(r["sggCd"][:2], r["sggCd"][:2])] + B(r, m)
def st(x): return sum(x >= F(c, 100) for c in (25, 50, 75, 100))

for k in L:
    X = L[k]; T = [r for r in X if pub(r)]
    print(f"== {k}판", len(X), "crtrYr", dict(Counter(r["crtrYr"] for r in X)), dict(Counter(r["lbrryFndnMnbdNm"] for r in X)),
          "인구", sum(P[k].values()), "사서합", float(sum(map(lib, X))), "국공립", len(T), float(sum(map(lib, T))),
          "사서빈칸", sum(not r["lbrjCnnmCnt"].strip() for r in X), "면적0", sum(num(r["fcar"]) == 0 for r in T), "어린이", sum("어린이" in r["lbrryNm"] for r in X),
          "빈번호", sum(not r["instId"].strip() for r in X), "옛시도코드", sum(r["sggCd"][:2] in CM for r in X))
    for nk in (False, True):
        A = Amap(k, nk)
        if nk: A0 = Amap(k); print("  A 달라진 시도 수", sum(A[s] != A0[s] for s in A), "차", [A[s] - A0[s] for s in A if A[s] != A0[s]])
        for m in (F(1), F(7, 10), F(1, 2), F(0)):
            S = [std(r, A, m) for r in T]; c = Counter(st(lib(r) / s) for r, s in zip(T, S))
            print("  어린이뺌" if nk else "  본", float(m), "기준", sum(S), "비율", pc(sum(map(lib, T)), sum(S)), "단계(높은순)", [c[i] for i in (4, 3, 2, 1, 0)], pc(c[4], len(T)))
    for g in (None, "지자체", "교육청"):
        G = [r for r in T if g in (None, r["lbrryFndnMnbdNm"])]; n = sum(lib(r) < 4 for r in G); print("  4미만", g, n, len(G), pc(n, len(G)))
    C14 = "4825 4136 4119 4113 4139 4127 4117 5211 4812 4413 4311 4148 4122 4159".split()
    for nk in (False, True):
        A = Amap(k, nk)
        for m in (1, 0):
            v = {}
            for c in C14:
                G = [r for r in T if r["sggCd"][:4] == c]; v[c] = (F(sum(map(lib, G))) / sum(std(r, A, m) for r in G), len(G), float(sum(map(lib, G))), sum(std(r, A, m) for r in G))
            o = sorted(C14, key=lambda c: -v[c][0]); i = o.index("4119"); q = [float(100 * v[c][0]) for c in o]
            print("  14시", "어린이뺌" if nk else "본", "m", m, "부천", v["4119"][1:], round(q[i], 2), "순위", i + 1, "위", round(q[i-1] - q[i], 2), "아래", round(q[i] - q[i+1], 2), "최저·가운데·최고", round(q[-1], 2), round((q[6] + q[7]) / 2, 2), round(q[0], 2))

# 잇기
C = {k: Counter(r["instId"].strip() for r in L[k]) for k in L}
ids = [i for i in C["옛"] if i and C["옛"][i] == 1 and C["새"][i] == 1]
D = {k: {r["instId"].strip(): r for r in L[k]} for k in L}
pr = [(D["옛"][i], D["새"][i]) for i in ids]
print("== 이은 관", len(pr), dict(Counter(b["lbrryFndnMnbdNm"] for a, b in pr)), "주체바뀜", sum(a["lbrryFndnMnbdNm"] != b["lbrryFndnMnbdNm"] for a, b in pr))
def chg(q, t):
    d = [lib(b) - lib(a) for a, b in q]; n = len(d)
    v = [sum(x < 0 for x in d), sum(x > 0 for x in d), sum(x == 0 for x in d), sum(x <= -2 for x in d), sum(x >= 2 for x in d)]
    print(" ", t, n, "준·는·그대로·≤-2·≥2", v, [pc(x, n) for x in v], "2명이상", v[3] + v[4], pc(v[3] + v[4], n), "합", float(sum(lib(a) for a, _ in q)), float(sum(lib(b) for _, b in q)))
chg(pr, "전체")
for g in ("지자체", "교육청", "사립"): chg([p for p in pr if p[1]["lbrryFndnMnbdNm"] == g], g)
bu = [p for p in pr if p[1]["sggCd"][:4] == "4119"]; chg(bu, "부천"); print("  부천 주체", Counter(b["lbrryFndnMnbdNm"] for _, b in bu), "4119 옛·새", sum(a["sggCd"][:4] == "4119" for a, _ in pr))
S = set(ids); U = {k: [r for r in L[k] if r["instId"].strip() not in S] for k in L}
def why(k, r):
    i = r["instId"].strip(); o = "새" if k == "옛" else "옛"
    return "빔" if not i else "겹침" if C[k][i] > 1 or C[o][i] > 1 else "상대없음"
for k in U: print("  못이음", k, len(U[k]), float(sum(map(lib, U[k]))), {w: (sum(why(k, r) == w for r in U[k]), float(sum(lib(r) for r in U[k] if why(k, r) == w))) for w in ("빔", "겹침", "상대없음")}, "부천", Counter(why(k, r) for r in U[k] if r["sggCd"][:4] == "4119"))
t = [sum(map(lib, L[k])) for k in ("옛", "새")]; li = sum(lib(b) - lib(a) for a, b in pr); u = sum(map(lib, U["새"])) - sum(map(lib, U["옛"]))
print("  증가", float(t[1] - t[0]), "이은", float(li), pc(li, t[1] - t[0]), "그밖", float(u), pc(u, t[1] - t[0]))
rx = re.compile(r"([가-힣0-9·.]+(?:로|길)\s*\d+(?:-\d+)?)(?!\s*번?길)")
def key(r):
    m = rx.search(re.sub(r"\(.*?\)", " ", r["instAddr"])); return (re.sub(r"\s", "", m.group(1)), r["sggCd"][:4]) if m else None
V = {k: [r for r in U[k] if why(k, r) != "겹침"] for k in U}; K = {k: Counter(key(r) for r in V[k]) for k in V}
M = {x for x in K["옛"] if x and K["옛"][x] == 1 and K["새"][x] == 1}
for k in V:
    a = [r for r in V[k] if key(r) in M]; b = [r for r in V[k] if key(r) not in M]
    print("  주소", k, len(V[k]), "맞음", len(a), float(sum(map(lib, a))), "안맞음", len(b), float(sum(map(lib, b))), "열쇠못뽑음", K[k][None], "겹친열쇠줄", sum(n for x, n in K[k].items() if x and n > 1))
# 안 맞은 줄에 이름이 같은 것이 남았는지(살펴보기)
nm = lambda r: (re.sub(r"\s", "", r["lbrryNm"]), r["sggCd"][:4]); un = {k: [r for r in V[k] if key(r) not in M] for k in V}
z = {nm(r) for r in un["옛"]} & {nm(r) for r in un["새"]}
print("  안맞은 줄 가운데 이름·시군이 같은 쌍", len(z), [float(sum(lib(r) for r in un[k] if nm(r) in z)) for k in un])
# 단계
Q = [p for p in pr if pub(p[0]) and pub(p[1])]; print("== 단계 대상", len(Q))
A = {k: Amap(k) for k in L}
for m in (1, 0):
    e = [(st(lib(a) / std(a, A["옛"], m)), st(lib(b) / std(b, A["새"], m)), lib(a) != lib(b)) for a, b in Q]
    up = sum(y > x for x, y, _ in e); dn = sum(y < x for x, y, _ in e); n = len(e)
    print("  m", m, "오름", up, pc(up, n), "내림", dn, pc(dn, n), "그대로", n - up - dn, pc(n - up - dn, n), "움직임 중 사서달라짐/그대로", sum(x != y and z for x, y, z in e), sum(x != y and not z for x, y, z in e), "100%선 위로/아래로", sum(x < 4 <= y for x, y, _ in e), sum(y < 4 <= x for x, y, _ in e))
print("  4미만", sum(lib(a) < 4 for a, _ in Q), sum(lib(b) < 4 for _, b in Q), "나감", sum(lib(a) < 4 <= lib(b) for a, b in Q), "들어옴", sum(lib(b) < 4 <= lib(a) for a, b in Q))
print("  사서그대로인데 단계 움직인 관에서 A·B 바뀜", Counter((A["옛"][CM.get(a["sggCd"][:2], a["sggCd"][:2])] != A["새"][b["sggCd"][:2]], B(a, 1) != B(b, 1)) for a, b in Q if lib(a) == lib(b) and st(lib(a) / std(a, A["옛"], 1)) != st(lib(b) / std(b, A["새"], 1))))
# 덧셈: 옛 기준을 그대로 두고 사서만 바꿔도 단계가 움직였는가
mv = [(a, b) for a, b in Q if st(lib(a) / std(a, A["옛"], 1)) != st(lib(b) / std(b, A["새"], 1)) and lib(a) != lib(b)]
print("  사서 달라진 채 움직인 관", len(mv), "그중 기준도 바뀜", sum(std(a, A["옛"], 1) != std(b, A["새"], 1) for a, b in mv), "옛 기준이면 안 움직임", sum(st(lib(a) / std(a, A["옛"], 1)) == st(lib(b) / std(a, A["옛"], 1)) for a, b in mv))
d = defaultdict(int)
for r in csv.DictReader(open(f"{R}/data/population/by_sigungu_202512.csv", encoding="utf-8-sig")):
    if r["시군구"].strip().endswith("시") and " " not in r["시군구"].strip(): d[CM.get(r["행정기관코드"][:2], r["행정기관코드"][:2]) + r["행정기관코드"][2:4]] += int(num(r["총인구"]))
big = {c for c, n in d.items() if 500000 <= n < 1000000 and c[:2] not in ("36", "50")}
print("14시 명단(2025-12, 50만~100만)", len(big), "차이", big ^ set(C14))
