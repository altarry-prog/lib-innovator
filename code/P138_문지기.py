"""P138 문지기: 다음 공시에서 한 명당 대출이 절반 이하로 떨어질 학교. 뜻과 선은 출품/시연/대출이-뚝-떨어질-학교/시험.md. 합계만 찍는다."""
import csv, hashlib, math, os, bisect
from collections import Counter, defaultdict
R = os.environ.get("SCHOOLLIB", "/home/claude/gov-lib-data/data/schoollib")
KIND = ["초등", "중학교", "고등학교"]

def num(s):
    try: return float((s or "").replace(",", ""))
    except ValueError: return None

def load(y):
    d = {}
    for k in KIND:
        with open(f"{R}/{y}/{k}_이용현황.csv", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                c = r["SCHUL_CODE"]
                if c in d: continue
                n, l = num(r["LYR_ALL_STDNT_FGR"]), num(r["LBRRY_LN_DTA_FGR"])
                d[c] = dict(ok=r["PBAN_EXCP_YN"] == "N", n=n, l=l, k=k, o=r["ATPT_OFCDC_ORG_NM"],
                            v=l / n if n and l is not None else None)
    return d
Y = {y: load(y) for y in (2024, 2025, 2026)}
good = lambda r: r and r["ok"] and r["v"] is not None and r["n"] >= 30

def pairs(a, b):
    first = [c for c, r in Y[a].items() if good(r) and r["v"] >= 1]
    C = [c for c in first if good(Y[b].get(c))]
    return C, len(first) - len(C)
def cut(C, a, b, t): return {c for c in C if Y[b][c]["v"] <= t * Y[a][c]["v"]}
h = lambda c: hashlib.sha256(f"P138|{c}".encode()).hexdigest()

T, tm = pairs(2024, 2025); Tp = cut(T, 2024, 2025, .5)
S, sm = pairs(2025, 2026); Sp = cut(S, 2025, 2026, .5)
q = sorted(Y[2024][c]["v"] for c in T); edge = [q[len(q) * i // 5] for i in range(1, 5)]
cell = lambda r: (r["k"], bisect.bisect_right(edge, r["v"]))
def rate(f):
    n, p = Counter(), Counter()
    for c in T: n[f(Y[2024][c])] += 1; p[f(Y[2024][c])] += c in Tp
    return {k: p[k] / n[k] for k in n}
ro, rc = rate(lambda r: r["o"]), rate(cell)
def jump(c):
    p = Y[2024].get(c); return Y[2025][c]["v"] / p["v"] if p and p["v"] else 1
M = {"① 많이 빌리던 곳": lambda c, y: Y[y][c]["v"], "② 적게 빌리던 곳": lambda c, y: -Y[y][c]["v"],
     "③ 갑자기 뛴 곳": lambda c, y: jump(c), "④ 작은 학교": lambda c, y: -Y[y][c]["n"],
     "⑤ 교육청 버릇": lambda c, y: ro.get(Y[y][c]["o"], 0), "⑥ 닮은 학교": lambda c, y: rc.get(cell(Y[y][c]), 0)}
for name, C, P, miss, y in (("익힘 2024→2025", T, Tp, tm, 2024), ("시험 2025→2026", S, Sp, sm, 2025)):
    k = math.ceil(len(C) / 10)
    print(f"\n{name}: 후보 {len(C)} 정답 {len(P)} ({len(P)/len(C):.1%}) 못 이은 곳 {miss} 짚음 {k} 가장 좋을 때 {min(len(P),k)/k:.1%}")
    for m, f in M.items():
        if y == 2024 and m[0] == "③": continue
        hit = sum(c in P for c in sorted(C, key=lambda c: (-f(c, y), h(c)))[:k])
        print(f"  {m}: {hit} {hit/k:.1%}")
    b = y + 1
    print("  다음 공시 0:", sum(Y[b][c]["l"] == 0 for c in P), "학교급", dict(Counter(Y[y][c]["k"] for c in P)),
          "30%넘게", sum(Y[b][c]["v"] < .7 * Y[y][c]["v"] for c in C), "70%이상", len(cut(C, y, b, .3)))
E3 = [c for c in Sp if Y[2024].get(c) and Y[2024][c]["v"] is not None]
print("\n④ 2024 값 있는 정답", len(E3), "그중 2025가 2배 이상", sum(Y[2025][c]["v"] >= 2 * Y[2024][c]["v"] for c in E3))

# 적기만 하는 것 (센 뒤에 더함, 선 아님)
print("대출 권수 자체도 절반 이하로 준 정답", sum(Y[2026][c]["l"] <= .5 * Y[2025][c]["l"] for c in Sp))
for lo in (100, 300):
    C = [c for c in S if Y[2025][c]["n"] >= lo]; P = Sp & set(C); k = math.ceil(len(C) / 10)
    print(f"학생 {lo}명 이상만: 후보 {len(C)} 정답 {len(P)/len(C):.1%}",
          {m[0]: f"{sum(c in P for c in sorted(C, key=lambda c: (-f(c, 2025), h(c)))[:k])/k:.1%}" for m, f in M.items()})
both = [c for c in Sp if c in Tp]
print("두 해 잇달아 정답", len(both), "/ 앞 넘김에서 정답이던 후보", sum(c in Tp for c in S))
k = math.ceil(len(S) / 10); top = sorted(S, key=lambda c: (Y[2025][c]["n"], h(c)))[:k]
print("④가 짚은 곳의 학생 수 최대", max(Y[2025][c]["n"] for c in top))
