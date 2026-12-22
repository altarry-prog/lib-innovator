# 주의(2026-12-22): 이 코드는 총람 옛 판(커밋 56124fd, 금액 천원)에 맞춰 짰다.
# 지금 판은 금액이 원 단위라 그대로 돌리면 1,000배 틀린다 — 옛 판으로 고정해 돌릴 것
"""P036 셋째 바퀴: 비교군을 '도서관 수가 비슷한 시'(부천 18관의 0.7~1.3배)로 바꾸면 부천의 자리가 남나.

정의: lab/board/P036/민감도_정의_0921.md (돌리기 전에 적음).
실행: python3 code/P036_도서관수비교군_0921.py [<gov-lib-data>/data]   출력: 표준출력 + lab/board/P036/도서관수비교군_0921.csv
원천: data/chongram-lib/list.csv(2023 실적, 공공누리 1유형), data/population/by_sigungu_{202312,202512}.csv
"""
import csv, os, statistics as st, sys
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import P036_efficiency as E
import P036_민감도 as S

BK = S.BK
M = [m for m in S.M if m[1] != "두해끝평균인구"]


def main():
    lib = list(csv.DictReader(open(f"{E.D}/chongram-lib/list.csv", encoding="utf-8-sig")))
    (c23, p23), (c25, p25) = E.load_pop("202312"), E.load_pop("202512")
    code = {**c23, **c25}
    n = Counter(code[r["sggCd"][:5]] for r in lib)
    b = n[BK]
    bl = sum(int(r["utlzBkCnt"]) for r in lib if code[r["sggCd"][:5]] == BK)
    print("재현: 전국", len(lib), "관, 부천", b, "관, 부천 대출 합", bl)
    G4 = sorted(k for k in n if E.is_general_city(k) and 0.7 * b <= n[k] <= 1.3 * b)
    print("비교군 ④", len(G4), " ".join(f"{k[1]}({n[k]}관,{p23[k]:,}명)" for k in G4))
    G = {"②±30%(재현)": [k for k in E.group(p23, 0, 10**9) if 0.7 * p23[BK] <= p23[k] <= 1.3 * p23[BK]], "④도서관수": G4}
    out = []
    for name, dn, x, y, q in M:
        for sc, ok in S.SCOPE.items():
            a = defaultdict(lambda: defaultdict(float))
            for r in lib:
                if ok(r["lbrryFndnMnbdNm"]):
                    k = code[r["sggCd"][:5]]
                    for c in S.C:
                        a[k][c] += E.num(r[c])
            for g, L in G.items():
                v = {}
                for k in L:
                    a[k]["bgt_x"], a[k]["pop23"] = a[k]["bgtAmt"] - a[k]["lbctCt"], p23[k]
                    if a[k][y]:
                        v[k] = a[k][x] * q / a[k][y]
                s, N = 1 + sum(u > v[BK] for u in v.values()), len(v)
                band = "위쪽" if 3 * (s - 1) < N - 1 else ("가운데" if 3 * (s - 1) <= 2 * (N - 1) else "아래쪽")
                out.append([name, dn, sc, g, N, round(v[BK], 4), s, round((s - 1) / (N - 1) * 100, 1), band, round(st.median(v.values()), 4)])
    with open(os.path.join(HERE, "..", "lab", "board", "P036", "도서관수비교군_0921.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["지표", "분모정의", "도서관범위", "비교군", "시수", "부천값", "부천순위", "자리_%", "자리", "중앙값"])
        w.writerows(out)
    for o in out:
        print(*o, sep=" | ")


if __name__ == "__main__":
    main()
