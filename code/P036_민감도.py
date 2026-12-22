# 주의(2026-12-22): 이 코드는 총람 옛 판(커밋 56124fd, 금액 천원)에 맞춰 짰다.
# 지금 판은 금액이 원 단위라 그대로 돌리면 1,000배 틀린다 — 옛 판으로 고정해 돌릴 것
"""P036 둘째 바퀴: 부천의 자리가 비교군·도서관 범위·분모 정의에 얼마나 흔들리나.

정의는 lab/board/P036/민감도_정의_1222.md (돌리기 전에 적음).
실행: python3 code/P036_민감도.py [<gov-lib-data>/data]
출력: 표준출력 + lab/board/P036/민감도_1222.csv
원천: data/chongram-lib/list.csv(2023 실적, 공공누리 1유형), data/population/by_sigungu_{202212,202312,202512}.csv
"""
import csv, os, random, statistics as st, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P036_efficiency as E

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab", "board", "P036", "민감도_1222.csv")
BK = ("경기도", "부천시")
C = ["utlzBkCnt", "ctmrCnt", "bgtAmt", "lbctCt", "lbrjCnnmCnt", "empCnnmCnt", "fcar"]
# 지표: (묶음, 정의, 분자, 분모, 배율)
M = [("가.예산대비대출", "본", "utlzBkCnt", "bgtAmt", 1000), ("가.예산대비대출", "인건비뺌", "utlzBkCnt", "bgt_x", 1000),
     ("나.사서대비대출", "본", "utlzBkCnt", "lbrjCnnmCnt", 1), ("나.사서대비대출", "직원전체", "utlzBkCnt", "empCnnmCnt", 1),
     ("다.연면적대비방문", "본", "ctmrCnt", "fcar", 1),
     ("라.1인당대출", "본", "utlzBkCnt", "pop23", 1), ("라.1인당대출", "두해끝평균인구", "utlzBkCnt", "popavg", 1)]
SCOPE = {"전체": lambda f: True, "교육청뺌": lambda f: f != "교육청", "지자체만": lambda f: f == "지자체"}


def main():
    lib = list(csv.DictReader(open(f"{E.D}/chongram-lib/list.csv", encoding="utf-8-sig")))
    (c22, p22), (c23, p23), (c25, p25) = (E.load_pop(y) for y in ("202212", "202312", "202512"))
    code = {**c23, **c25}
    rows = []
    for r in lib:
        d = {k: E.num(r[k]) for k in C}
        d["bgt_x"] = d["bgtAmt"] - d["lbctCt"]
        rows.append((code[r["sggCd"][:5]], r["lbrryFndnMnbdNm"], d))

    def agg(scope, drop0=None):
        a = defaultdict(lambda: defaultdict(float))
        for k, f, d in rows:
            if not SCOPE[scope](f) or (drop0 and any(d.get(x, 1) == 0 for x in drop0)):
                continue
            a[k]["n"] += 1
            for x, v in d.items():
                a[k][x] += v
        for k in a:
            a[k]["pop23"] = p23[k]
            a[k]["popavg"] = (p22[k] + p23[k]) / 2
        return a

    b = p23[BK]
    G = {"본14곳": E.group(p25), "①50만이상": E.group(p23, 500000, 10**9),
         "②±30%": [k for k in E.group(p23, 0, 10**9) if 0.7 * b <= p23[k] <= 1.3 * b],
         "③경기도시": [k for k in E.group(p23, 0, 10**9) if k[0] == "경기도"]}
    for g, L in G.items():
        print(g, len(L), "·".join(sorted(k[1] for k in L)))
    edu = defaultdict(int)
    for k, f, d in rows:
        edu[k] += f == "교육청"
    print("교육청 관이 있는 시(본14곳):", {k[1]: edu[k] for k in G["본14곳"] if edu[k]}, "부천", edu[BK])
    print("부천 인구", p22[BK], b, "±30%", 0.7 * b, 1.3 * b)

    def rank(a, L, m):
        _, _, x, y, q = m
        v = {k: a[k][x] * q / a[k][y] if k in a and a[k][y] else None for k in L}
        miss = [k[1] for k in L if v[k] is None]
        w = [u for u in v.values() if u is not None]
        s = 1 + sum(u > v[BK] for u in w)
        return v, s, len(w), miss

    out = []
    for m in M:
        for sc in SCOPE:
            a = agg(sc)
            for g, L in G.items():
                v, s, n, miss = rank(a, L, m)
                up = (s - 1) / (n - 1) * 100
                out.append([m[0], m[1], sc, g, n, round(v[BK], 4), s, round(up, 1), round(st.median(x for x in v.values() if x is not None), 4), "·".join(miss)])
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["지표", "분모정의", "도서관범위", "비교군", "시수", "부천값", "부천순위", "부천보다큰시_%", "중앙값", "값없는시"])
        w.writerows(out)
    for o in out:
        print(*o, sep=" | ")
    print("\n== 요약: 부천보다 값이 큰 시의 비율(%) 가장 작은 판 ~ 가장 큰 판")
    # 딱 1/3·2/3 은 가운데. 반올림한 값이 아니라 순위·시 수(정수)로 가른다
    band = lambda s, n: "위" if 3 * (s - 1) < n - 1 else ("가운데" if 3 * (s - 1) <= 2 * (n - 1) else "아래")
    for name in dict.fromkeys(m[0] for m in M):
        for lab, sel in (("본 분모만", [o for o in out if o[0] == name and o[1] == "본"]), ("모든 분모", [o for o in out if o[0] == name])):
            lo, hi = min(sel, key=lambda o: (o[7], o[6])), max(sel, key=lambda o: (o[7], o[6]))
            cnt = defaultdict(int)
            for o in sel:
                cnt[band(o[6], o[4])] += 1
            print(name, lab, len(sel), "판 |", f"{lo[6]}/{lo[4]}({lo[7]}%) {lo[1:4]} ~ {hi[6]}/{hi[4]}({hi[7]}%) {hi[1:4]}", dict(cnt))
        for g in G:
            s = [o for o in out if o[0] == name and o[3] == g]
            print("   ", g, f"{min(o[6] for o in s)}~{max(o[6] for o in s)}위 / {s[0][4]}")

    print("\n== 0 인 칸을 뺀 판(전체, 본 분모)")
    for m in M:
        if m[2] and m[1] in ("본",):
            keys = [m[2]] + ([m[3]] if m[3] in C else [])
            a0, a1 = agg("전체"), agg("전체", keys)
            for g, L in G.items():
                z = [(k, d) for k, f, d in rows if k in L and any(d[x] == 0 for x in keys)]
                r0, r1 = rank(a0, L, m), rank(a1, L, m)
                print(m[0], g, "0 있는 관", len(z), "부천", sum(k == BK for k, _ in z), f"순위 {r0[1]}/{r0[2]} → {r1[1]}/{r1[2]}", f"값 {r0[0][BK]:.3f}→{r1[0][BK]:.3f}")
    print("전국 빈칸 수", sum((r[k] or "").strip() == "" for r in lib for k in C))

    # 0 이어야 하는 값
    def rk(x):
        s = sorted(x)
        return [st.mean(i for i, u in enumerate(s) if u == t) for t in x] if len(set(x)) < len(x) else [s.index(t) for t in x]
    def rho(x, y):
        return st.correlation(rk(x), rk(y))
    rnd = random.Random(20261222)
    a = agg("전체")
    for g in ("본14곳", "③경기도시"):
        L = G[g]
        val = {m[0]: [rank(a, L, m)[0][k] for k in L] for m in M if m[1] == "본"}
        f = list(val)
        print("\n상관(순위)", g, {(p[0], q[0]): round(rho(val[p], val[q]), 2) for i, p in enumerate(f) for q in f[i + 1:]})
        sim, sha = [], []
        loan = [a[k]["utlzBkCnt"] for k in L]
        for _ in range(5000):
            y = val[f[3]][:]
            rnd.shuffle(y)
            sim.append(rho(val[f[2]], y))
            z = loan[:]
            rnd.shuffle(z)
            sha.append(rho([u / a[k]["bgtAmt"] for u, k in zip(z, L)], [u / a[k]["lbrjCnnmCnt"] for u, k in zip(z, L)]))
        print("  시 이름 섞기: 다-라 평균", round(st.mean(sim), 3), "표준편차", round(st.pstdev(sim), 3), "| 대출만 섞기: 가-나 평균", round(st.mean(sha), 3), "중앙 95%", [round(sorted(sha)[i], 2) for i in (125, 4875)])


if __name__ == "__main__":
    main()
