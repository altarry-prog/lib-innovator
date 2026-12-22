"""P078 둘째 바퀴: (가) 총람 새 판을 문체부 발표와 맞대기 (나) 교육청 관 한 명당 대출의 방향을 시도 빼기로 흔들기 (다) 사서 한 명당 주민.
정의: lab/board/P078/정의_2021_연구원_P078.md (계산 전에 고정). 공개 자료만 쓴다. 관 이름은 찍지 않는다.
실행: python3 code/P078_맞대기_시도빼기_봉사인구_2021_연구원_P078.py [gov-lib-data 저장소]
"""
import csv, io, math, subprocess, sys
from collections import Counter, defaultdict
import numpy as np

R0 = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gov-lib-data"
옛커밋, 새커밋 = "56124fd99595f7bb2491706bf463c19e0549af55", "5daeb51fb58412cd68fb0178560600bc48d33626"
씨앗 = 20261222
반 = lambda x, n=0: math.floor(x * 10**n + 0.5) / 10**n if n else math.floor(x + 0.5)


def 총람(c):
    b = subprocess.run(["git", "-C", R0, "show", f"{c}:data/chongram-lib/list.csv"], capture_output=True, check=True).stdout
    L = list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
    for r in L:
        r["사서"], r["대출"], r["방문"], r["장서"], r["주체"], r["시도"] = float(r["lbrjCnnmCnt"]), float(r["utlzBkCnt"]), float(r["ctmrCnt"]), float(r["clctnBkDataCnt"]), r["lbrryFndnMnbdNm"], r["sggCd"][:2]
    return L


def 인구(달):
    P = list(csv.DictReader(open(f"{R0}/data/population/by_sigungu_{달}.csv", encoding="utf-8-sig")))
    시도 = defaultdict(int)
    for p in P:
        if " " not in p["시군구"].strip(): 시도[p["행정기관코드"][:2]] += int(p["총인구"])
    return {p["행정기관코드"][:5]: (p["시군구"].strip(), int(p["총인구"])) for p in P}, 시도


새, 옛 = 총람(새커밋), 총람(옛커밋)
시군, 시도인 = 인구("202412")
assert (len(새), sum(r["대출"] for r in 새), sum(r["방문"] for r in 새)) == (1296, 146742153, 224207926)
assert len({r["sggCd"] for r in 새}) == 229 and all(r["sggCd"] in 시군 for r in 새)

# ── (가) 발표 값: 보도자료 2025-05-15(2024년 기준) 표 1·2·12·13~16, 대출 합만 2026-04-24 종합지표의 2024년 칸
코드 = "11 26 27 28 29 30 31 36 41 51 43 44 52 46 47 48 50".split()  # 서울 부산 대구 인천 광주 대전 울산 세종 경기 강원 충북 충남 전북 전남 경북 경남 제주
발표 = {
    "관 수": [212, 56, 49, 54, 30, 26, 21, 16, 323, 69, 56, 65, 67, 77, 74, 79, 22],
    "한 관당 방문자": [246462, 197315, 182684, 195010, 196382, 215966, 231152, 96781, 206367, 100138, 81904, 105933, 82609, 102163, 119369, 174972, 109094],
    "한 관당 대출": [126800, 147799, 145671, 111855, 113618, 158239, 137593, 134599, 147854, 50222, 72441, 85336, 53170, 52297, 76197, 117288, 114581],
    "사서 한 명당 인구": [6400, 9150, 9647, 10637, 9918, 10429, 11091, 13472, 10526, 6570, 7877, 8685, 6739, 6458, 8062, 8112, 7057]}
주체발표 = {"지자체": (1034, 167178, 116681), "교육청": (234, 216805, 109122), "사립": (28, 21924, 19996)}
합 = lambda L, k: sum(r[k] for r in L)
print("[전국] 관", len(새), "방문", 합(새, "방문"), "대출(천)", 반(합(새, "대출") / 1000), "장서", 합(새, "장서"), "사서", 합(새, "사서"), "인구", sum(시도인.values()), "한 명당", 반(sum(시도인.values()) / 합(새, "사서")))
print("  발표: 1296 / 224,207,926 / 146,742 / 124,384,893 / 6,072 / 51,217,221 / 8,435")
for 이름, 값 in 발표.items():
    같, 다 = 0, []
    for c, v in zip(코드, 값):
        L = [r for r in 새 if r["시도"] == c]
        x = {"관 수": len(L), "한 관당 방문자": 합(L, "방문") / len(L), "한 관당 대출": 합(L, "대출") / len(L), "사서 한 명당 인구": 시도인[c] / 합(L, "사서")}[이름]
        if 반(x) == v: 같 += 1
        else: 다.append((c, 반(x), v, round((x / v - 1) * 100, 3)))
    print(f"[시도] {이름}: 같음 {같}/17", "다름", 다)
for s, v in 주체발표.items():
    L = [r for r in 새 if r["주체"] == s]; print("[주체]", s, (len(L), 반(합(L, "방문") / len(L)), 반(합(L, "대출") / len(L))) == v)

# ── (나)
단 = lambda s: 0 if s < 4 else 1 if s < 8 else 2


def 셋(L):
    V = [[r["대출"] / r["사서"] for r in L if 단(r["사서"]) == d] for d in (0, 1, 2)]
    return [float(np.median(v)) if v else math.nan for v in V], [len(v) for v in V]


def 순위(x):
    _, inv, n = np.unique(x, return_inverse=True, return_counts=True); 끝 = np.cumsum(n)
    return ((끝 - n + 1 + 끝) / 2)[inv]


def 시도안(L):
    S = np.array([r["시도"] for r in L]); X = np.array([r["사서"] for r in L]); Y = np.array([r["대출"] / r["사서"] for r in L])
    칸 = [np.flatnonzero(S == s) for s in np.unique(S) if (S == s).sum() >= 5]
    고 = lambda v: np.concatenate([(순위(v[z]) - (len(z) + 1) / 2) / len(z) for z in 칸])
    x, y = 고(X), 고(Y); 상 = lambda a: float((a * y).sum() / math.sqrt((a**2).sum() * (y**2).sum())); 본 = 상(x)
    rng = np.random.default_rng(씨앗); 끝 = np.cumsum([len(z) for z in 칸])[:-1]; 토막 = np.split(x, 끝)
    넘 = sum(abs(상(np.concatenate([rng.permutation(t) for t in 토막]))) >= abs(본) - 1e-12 for _ in range(10000))
    r1 = [float(np.corrcoef(순위(X[z]), 순위(Y[z]))[0, 1]) for z in 칸]
    return len(x), len(칸), round(본, 3), round((넘 + 1) / 10001, 4), "양", sum(r > 0 for r in r1), "음", sum(r < 0 for r in r1)


오름 = lambda m: m[0] < m[1] < m[2]
for 판, T in (("새 판", 새), ("옛 판", 옛)):
    for 주 in ("교육청", "지자체"):
        L = [r for r in T if r["주체"] == 주 and r["사서"] > 0 and r["대출"] > 0]; m, n = 셋(L); c = Counter(r["시도"] for r in L)
        if (판, 주) == ("새 판", "교육청"): assert [반(x) for x in m] == [6540, 10202, 14847]
        위 = sorted(c, key=lambda s: (-c[s], s))[:3]
        print(f"\n[{판} {주}] n={len(L)} 단계 {n} 가운데 {[반(x) for x in m]} 오름 {오름(m)} | 시도 {len(c)} 위 셋 {[(s, c[s]) for s in 위]}")
        U = {s: 셋([r for r in L if r["시도"] != s])[0] for s in c}
        print("   한 곳 빼기: 남음", sum(오름(u) for u in U.values()), "/", len(U), "| A<B", sum(u[0] < u[1] for u in U.values()), "B<C", sum(u[1] < u[2] for u in U.values()), "| A·B·C 폭", [(반(min(u[i] for u in U.values())), 반(max(u[i] for u in U.values()))) for i in range(3)])
        print("   가장 좁은 B−A, C−B", [(반(x), s) for x, s in (min((u[1] - u[0], s) for s, u in U.items()), min((u[2] - u[1], s) for s, u in U.items()))])
        m3, n3 = 셋([r for r in L if r["시도"] not in 위]); print("   셋 빼기:", n3, [반(x) for x in m3], "오름", 오름(m3))
        print("   시도 안(관·시도·상관·p):", 시도안(L))
        for 말, f in (("군", True), ("시·구", False)):
            g = [r for r in L if 시군.get(r["sggCd"], ("",))[0].endswith("군") == f]; a, b = 셋(g); print("    ", 말, b, [반(x) if k >= 5 else "-" for x, k in zip(a, b)])

# ── (다)
def 한명당(T, 시):
    사 = defaultdict(float)
    for r in T: 사[r["sggCd"]] += r["사서"]
    return {k: 시[k][1] / v for k, v in 사.items() if v > 0 and k in 시}, sum(v == 0 for v in 사.values()), sum(k not in 시 for k in 사)


시23, _ = 인구("202312"); 띠 = lambda p: sum(p >= x for x in (5e4, 1e5, 3e5, 5e5)); 띠이름 = ("5만 미만", "5~10만", "10~30만", "30~50만", "50만 이상")
print()
for 말, T, 시 in (("본판", 새, 시군), ("사립 뺌", [r for r in 새 if r["주체"] != "사립"], 시군), ("옛 판·2023년 12월", 옛, 시23)):
    D, 영, 없 = 한명당(T, 시); v = np.array(list(D.values())); q = np.percentile(v, [25, 50, 75]); b = D["41190"]
    print(f"[한 명당 주민 {말}] 시군구 {len(D)} 사서 0인 곳 {영} 인구 못 이음 {없} | 사분위 {[반(x) for x in q]} 가장 작음·큼 {반(v.min())}·{반(v.max())} | 부천 {반(b)} 순위(적은 쪽부터) {1+int((v<b).sum())} 넷째 칸 {1+int(sum(b>q))}")
    for t in range(5):
        w = [x for k, x in D.items() if 띠(시[k][1]) == t]; print("     ", 띠이름[t], len(w), 반(np.median(w)), [반(x) for x in np.percentile(w, [25, 75])], f"부천 {1+sum(x < b for x in w)}위" if t == 띠(시["41190"][1]) else "")
print("부천 사서 합", sum(r["사서"] for r in 새 if r["sggCd"] == "41190"), "인구", 시군["41190"][1])

# ── 값을 본 뒤에 더한 것(정의 글 6절)
print("\n[뒤에 더함] 시도 사서 합을 먼저 명으로 반올림(0.5 위로)하면 한 명당 인구가 발표와 같은 시도", sum(반(시도인[c] / 반(합([r for r in 새 if r["시도"] == c], "사서"))) == v for c, v in zip(코드, 발표["사서 한 명당 인구"])), "/17 | 전국", 반(sum(시도인.values()) / 반(합(새, "사서"))))
print("  시도 발표 값 × 관 수의 합 − 전국 방문자 합", sum(a * b for a, b in zip(발표["관 수"], 발표["한 관당 방문자"])) - 224207926)
for 판, T in (("새 판", 새), ("옛 판", 옛)):
    L = [r for r in T if r["주체"] == "교육청" and r["사서"] > 0 and r["대출"] > 0]; 묶 = defaultdict(list)
    for r in L: 묶[r["시도"]].append(r)
    키 = sorted(묶); rng = np.random.default_rng(씨앗); 차 = []
    for _ in range(2000):
        m, _n = 셋([r for j in rng.integers(0, len(키), len(키)) for r in 묶[키[j]]]); 차.append((m[1] - m[0], m[2] - m[1], m[2] - m[0]))
    차 = np.array(차); print(f"  [{판} 교육청] 시도 되뽑기 2,000번: 오름 {100*np.mean((차[:,0]>0)&(차[:,1]>0)):.0f}% | B−A, C−B, C−A 95%", [[반(x) for x in np.percentile(차[:, i], [2.5, 97.5])] for i in range(3)])
L = [r for r in 새 if r["주체"] == "교육청" and r["사서"] > 0 and r["대출"] > 0]
for 뺄 in (("47", "48", "46"), ("47", "48", "51"), ("47", "48", "11", "46", "51")):
    m, n = 셋([r for r in L if r["시도"] not in 뺄]); print("  셋째 자리가 22관으로 셋이 같아 바꿔 뺀 판", 뺄, n, [반(x) for x in m], "오름", 오름(m))
