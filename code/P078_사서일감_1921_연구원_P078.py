"""P078 첫 바퀴: 정규직 사서 한 명당 대출·방문자·장서(단면) + 사서 는·준·그대로 관의 한 해 이용 변화(섞기 시험).
정의: lab/board/P078/정의_1921_연구원_P078.md (계산 전에 고정)
실행: python3 code/P078_사서일감_1921_연구원_P078.py [gov-lib-data 저장소]
      (커밋이 없으면 먼저 git fetch --depth 1 origin <커밋>). 공개 자료만 쓴다. 관 이름은 찍지 않는다.
"""
import csv, io, math, subprocess, sys
from collections import Counter, defaultdict
import numpy as np

R0 = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gov-lib-data"
옛커밋, 새커밋 = "56124fd99595f7bb2491706bf463c19e0549af55", "5daeb51fb58412cd68fb0178560600bc48d33626"
국공, 씨앗 = ("지자체", "교육청"), 20261222
지표 = {"대출": "utlzBkCnt", "방문자": "ctmrCnt", "장서": "clctnBkDataCnt"}


def 읽기(c):
    b = subprocess.run(["git", "-C", R0, "show", f"{c}:data/chongram-lib/list.csv"], capture_output=True, check=True).stdout
    L = list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
    for r in L:
        r["id"], r["사서"], r["면적"], r["주체"] = r["instId"].strip(), float(r["lbrjCnnmCnt"]), float(r["fcar"]), r["lbrryFndnMnbdNm"]
        for k, v in 지표.items(): r[k] = float(r[v])
    return L


def 반(x, n=0):
    return math.floor(x * 10**n + 0.5) / 10**n if n else math.floor(x + 0.5)


옛, 새 = 읽기(옛커밋), 읽기(새커밋)
co, cn = Counter(r["id"] for r in 옛 if r["id"]), Counter(r["id"] for r in 새 if r["id"])
열 = sorted(i for i in co if co[i] == 1 and cn[i] == 1)
O, N = {r["id"]: r for r in 옛}, {r["id"]: r for r in 새}
짝 = [(O[i], N[i]) for i in 열]
부 = lambda a, b: int(np.sign(b["사서"] - a["사서"]))
g = [r for r in 새 if r["주체"] in 국공]
c = Counter(부(a, b) for a, b in 짝)
본 = (len(옛), len(새), int(sum(r["대출"] for r in 옛)), len(짝), c[1], c[-1], c[0], len(g), sum(r["사서"] < 4 for r in g), sum(r["사서"] == 0 for r in g))
assert 본 == (1271, 1296, 139348531, 1140, 280, 251, 609, 1268, 641, 38), 본
print("[알려진 값] 맞음", 본)

# ── 단면
단 = lambda s: 0 if s < 4 else 1 if s < 8 else 2
단이름 = ("4명 미만", "4~8", "8 이상")
구간 = lambda a: sum(a >= x for x in (660, 1500, 3000, 5000))
h = [r for r in g if r["사서"] > 0]
print("[단면] 대상", len(h), Counter(단이름[단(r["사서"])] for r in h), "사서 1명 미만", sum(r["사서"] < 1 for r in h))
for k in 지표:
    for d in (0, 1, 2, None):
        R = [r for r in h if d is None or 단(r["사서"]) == d]; U = [r for r in R if r[k] > 0]
        q = np.percentile([r[k] / r["사서"] for r in U], [25, 50, 75]); m = np.median([r[k] for r in U])
        print(f"  {k} {'모두' if d is None else 단이름[d]:6} n={len(U)} 0인 관 {len(R)-len(U)} | 1/4·가운데·3/4 {[반(x) for x in q]} | 합÷합 {반(sum(r[k] for r in U)/sum(r['사서'] for r in U))} | 관 하나의 가운데 {반(m)}")
    for s in 국공:
        print("   ", s, [(단이름[d], len(U), 반(np.median(U))) for d in (0, 1, 2) for U in [[r[k] / r["사서"] for r in h if r["주체"] == s and 단(r["사서"]) == d and r[k] > 0]]])
    큰 = 칸 = 0
    for s in 국공:
        for b in range(5):
            V = [[r[k] / r["사서"] for r in h if r["주체"] == s and 구간(r["면적"]) == b and 단(r["사서"]) == d and r[k] > 0] for d in (0, 1, 2)]
            ok = len(V[0]) >= 10 and len(V[1]) >= 10
            if ok: 칸 += 1; 큰 += np.median(V[0]) > np.median(V[1])
            print("     ", s, "면적구간", b, [(len(v), 반(np.median(v)) if len(v) >= 5 else "-") for v in V], "견줌" if ok else "")
    print("   견주는 칸", 칸, "4명 미만 쪽이 큰 칸", 큰)


# ── 변화
def 순위(x):
    _, inv, n = np.unique(x, return_inverse=True, return_counts=True)
    끝 = np.cumsum(n); return ((끝 - n + 1 + 끝) / 2)[inv]


def 시험(d, G, 층=None, 번=10000):
    rng = np.random.default_rng(씨앗); r = 순위(d) - (len(d) + 1) / 2
    H = lambda g: sum(r[g == s].sum() ** 2 / (g == s).sum() for s in (-1, 0, 1))
    본, 넘 = H(G), 0
    자리 = [np.arange(len(d))] if 층 is None else [np.flatnonzero(층 == s) for s in np.unique(층)]
    for _ in range(번):
        p = G.copy()
        for z in 자리: p[z] = rng.permutation(G[z])
        넘 += H(p) >= 본 - 1e-9 * max(1, 본)
    return (넘 + 1) / (번 + 1)


def 범위(d, G, S, 번=2000):
    rng = np.random.default_rng(씨앗); u = np.unique(S); 묶 = [np.flatnonzero(S == s) for s in u]; out = []
    for _ in range(번):
        i = np.concatenate([묶[j] for j in rng.integers(0, len(u), len(u))]); a, b = d[i], G[i]
        m = {s: np.median(a[b == s]) for s in (-1, 0, 1)}; out.append((m[1] - m[0], m[-1] - m[0], m[1] - m[-1]))
    return np.percentile(out, [2.5, 97.5], axis=0).T


def 판(이름, k, P, 층=False):
    P = [p for p in P if p[0][k] > 0 and p[1][k] > 0]
    d = np.array([(b[k] / a[k] - 1) * 100 for a, b in P]); G = np.array([부(a, b) for a, b in P])
    S = np.array([b["sggCd"] for _, b in P]); F = np.array([b["sggCd"][:2] + b["주체"] for _, b in P])
    m = {s: np.median(d[G == s]) for s in (-1, 0, 1)}; p = 시험(d, G, F if 층 else None); 폭 = 범위(d, G, S)
    print(f"[{k}] {이름} n={len(d)} p={p:.4f}")
    for s, t in ((1, "는"), (-1, "준"), (0, "그대로")):
        q = np.percentile(d[G == s], [25, 50, 75]); print(f"     {t} {(G==s).sum()}관 사분위 {[반(x,1) for x in q]} 이용이 는 관 {반(100*np.mean(d[G==s]>0),1)}%")
    print("     차이(는−그대로·준−그대로·는−준)", [반(x, 1) for x in (m[1] - m[0], m[-1] - m[0], m[1] - m[-1])], "95%", [[반(y, 1) for y in z] for z in 폭])
    return d, G


for k in ("대출", "방문자"):
    쓸 = [p for p in 짝 if p[0][k] > 0 and p[1][k] > 0]; 율 = lambda p: p[1][k] / p[0][k] - 1
    print(f"\n{k}: 0 있어 뺀 관 {len(짝)-len(쓸)} | ±50% 넘는 관", Counter(부(*p) for p in 쓸 if abs(율(p)) > 0.5), "| 두 해 같은 값", sum(p[0][k] == p[1][k] for p in 쓸))
    안 = [p for p in 쓸 if abs(율(p)) <= 0.5]
    판("본판(모두)", k, 쓸); 판("±50% 뺀 판", k, 안)
    판("국공립만", k, [p for p in 쓸 if p[0]["주체"] in 국공 and p[1]["주체"] in 국공])
    큰 = lambda P: [p for p in P if abs(p[1]["사서"] - p[0]["사서"]) > 1 or 부(*p) == 0]
    판("1명 넘게 바뀐 관", k, 큰(쓸)); 판("1명 넘게 + ±50% 뺌", k, 큰(안))
    판("시도×주체 안에서 섞음", k, 쓸, True); 판("시도×주체 안 + ±50% 뺌", k, 안, True)
    판("두 해 같은 값 뺌", k, [p for p in 쓸 if p[0][k] != p[1][k]])
print("\n사서 변화가 정수 아닌 관", sum((b["사서"] - a["사서"]) % 1 != 0 for a, b in 짝))

# ── 값을 본 뒤에 더한 것(정의 글 8절)
def 잡는힘(d, G, 더, 번=1000):
    """이름표를 섞어 묶음 사이 차이를 지운 뒤 '는 관'의 변화에 더(%p)를 더하고, 시험이 p<0.025 로 잡는 몫. p 는 자유도 2 카이제곱 어림."""
    rng = np.random.default_rng(씨앗); n, 잡 = len(d), 0
    for _ in range(번):
        g = rng.permutation(G); x = d + 더 * (g == 1); r = 순위(x) - (n + 1) / 2
        잡 += 12 / (n * (n + 1)) * sum(r[g == s].sum() ** 2 / (g == s).sum() for s in (-1, 0, 1)) > -2 * math.log(0.025)
    return 잡 / 번


print("\n[뒤에 더함] 는 관에만 더한 %p 를 시험이 잡는 몫")
for k in ("대출", "방문자"):
    P = [p for p in 짝 if p[0][k] > 0 and p[1][k] > 0]
    for 이름, Q in (("본판", P), ("±50% 뺀 판", [p for p in P if abs(p[1][k] / p[0][k] - 1) <= 0.5])):
        d = np.array([(b[k] / a[k] - 1) * 100 for a, b in Q]); G = np.array([부(a, b) for a, b in Q])
        print("  ", k, 이름, {x: round(잡는힘(d, G, x), 2) for x in (0, 1, 2, 3, 4, 5, 7)})
print("[부천] 국공립 관의 한 명당 값이 같은 단계 전국 사분위의 어느 칸에 드나(낮은 넷째 → 높은 넷째)")
for k in 지표:
    칸 = Counter()
    for r in h:
        if r["sggCd"][:4] == "4119" and r[k] > 0:
            q = np.percentile([x[k] / x["사서"] for x in h if 단(x["사서"]) == 단(r["사서"]) and x[k] > 0], [25, 50, 75]); 칸[int(sum(r[k] / r["사서"] > q))] += 1
    print("  ", k, [칸[i] for i in range(4)])

print("[되풀이] 주체×면적(또는 장서 5만·10만·20만) 칸에서 4명 미만 쪽 가운데 값이 4~8명보다 큰 칸 / 견준 칸")
for 이름, L in (("옛 판", 옛), ("새 판", 새)):
    for 자, 띠 in (("면적", lambda r: 구간(r["면적"])), ("장서", lambda r: sum(r["장서"] >= x for x in (5e4, 1e5, 2e5)))):
        for k in 지표:
            말 = []
            for s in 국공:
                H = [r for r in L if r["주체"] == s and r["사서"] > 0 and r[k] > 0]; 큰 = 칸 = 0
                for b in range(5):
                    V = [[r[k] / r["사서"] for r in H if 띠(r) == b and 단(r["사서"]) == d] for d in (0, 1)]
                    if min(map(len, V)) >= 10: 칸 += 1; 큰 += np.median(V[0]) > np.median(V[1])
                말.append(f"{s} {큰}/{칸}")
            print("  ", 이름, 자, k, 말)
    print("  ", 이름, "교육청 한 명당 대출 단계별", [반(np.median([r["대출"] / r["사서"] for r in L if r["주체"] == "교육청" and r["사서"] > 0 and r["대출"] > 0 and 단(r["사서"]) == d])) for d in (0, 1, 2)])
print("새 판 전국 합", {k: int(sum(r[k] for r in 새)) for k in 지표})
