"""P046 여덟째 바퀴: 번호+주소로 이은 사서 증감 / 크기 맞춘 교육청·지자체 차이 / 사분위 / 시도별 폭.
정의: lab/board/P046/정의_1621.md (계산 전에 고정)
실행: python3 code/P046_크기맞춤_시도폭_1621.py [gov-lib-data 저장소]
원천(모두 공개): 총람 공공도서관(공공누리 1유형) 두 커밋, 주민등록 인구(제한 없음, 출처 표시), 시행령 별표 5. 관 이름은 찍지 않는다.
"""
import csv, io, random, re, subprocess, sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from statistics import median

G = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gov-lib-data"
옛c, 새c = "56124fd99595f7bb2491706bf463c19e0549af55", "ad29c103977e4a369aa0fcc9077e7ae179cd42f8"
시도명 = dict(zip("11 26 27 28 29 30 31 36 41 43 44 46 47 48 50 51 52".split(), "서울 부산 대구 인천 광주 대전 울산 세종 경기 충북 충남 전남 경북 경남 제주 강원 전북".split()))


def r1(x):  # 5 는 올림(음수는 크기로)
    x = F(x); n = int(abs(x) * 10 + F(1, 2)); return (n if x >= 0 else -n) / 10


def 읽(c):
    t = subprocess.run(["git", "-C", G, "show", f"{c}:data/chongram-lib/list.csv"], capture_output=True, check=True).stdout.decode("utf-8-sig")
    L = list(csv.DictReader(io.StringIO(t)))
    for r in L: r["사서"] = F(r["lbrjCnnmCnt"]); r["주"] = r["lbrryFndnMnbdNm"]
    return L


옛, 새 = 읽(옛c), 읽(새c)
인구 = Counter()
for p in csv.DictReader(open(f"{G}/data/population/by_sigungu_202412.csv", encoding="utf-8-sig")):
    if " " not in p["시군구"].strip(): 인구[p["행정기관코드"][:2]] += int(p["총인구"])
관수 = Counter(r["sggCd"][:2] for r in 새)
A = {s: max(0, (F(인구[s], 관수[s]) - 20000) // 20000) for s in 관수}
대 = [r for r in 새 if r["주"] in ("지자체", "교육청")]
for r in 대:
    r["면"], r["장"], r["시도"] = F(r["fcar"]), F(r["clctnBkDataCnt"]), r["sggCd"][:2]
    r["기0"] = 4 + A[r["시도"]]; r["기1"] = r["기0"] + max(0, (r["면"] - 330) // 330)
    r["면묶"] = sum(r["면"] >= e for e in (660, 1500, 3000, 5000)); r["장묶"] = sum(r["장"] >= e for e in (20000, 50000, 100000, 200000))
합 = lambda R, k: sum((r[k] for r in R), F(0))
assert (len(대), 합(대, "사서"), 합(대, "기1"), sum(r["사서"] < 4 for r in 대)) == (1268, 6031, 14066, 641)
assert (r1(100 * 합(대, "사서") / 합(대, "기1")), r1(100 * 합(대, "사서") / 합(대, "기0"))) == (42.9, 102.3)
print("[알려진 값] 1,268관·사서 6,031·기준 14,066·42.9%·102.3%·4명 미만 641 맞음")

# 2절
길 = re.compile(r"([가-힣A-Za-z0-9·.]+?(?:로|길|거리)(?:\s*\d+번?길)?)\s*(?:지하\s*)?(\d+(?:-\d+)?)(?!\d|\s*번?길)")
번 = re.compile(r"([가-힣0-9]+(?:동|리|가))\s*(산?\s*\d+(?:-\d+)?)")
def 열쇠(r):
    a = re.sub(r"\([^)]*\)", " ", r["instAddr"]); m = 길.search(a) or 번.search(a)
    return m and (r["sggCd"][:4], *(re.sub(r"\s", "", g) for g in m.groups()))
def 한번(L, f):
    c = Counter(map(f, L)); return {f(r): r for r in L if f(r) and c[f(r)] == 1}
번호 = lambda r: r["instId"].strip()
o, n = 한번(옛, 번호), 한번(새, 번호)
P1 = [(o[k], n[k]) for k in o.keys() & n.keys()]; 쓴 = {id(x) for p in P1 for x in p}
o, n = 한번(옛, 열쇠), 한번(새, 열쇠)
P2 = [(o[k], n[k]) for k in o.keys() & n.keys() if id(o[k]) not in 쓴 and id(n[k]) not in 쓴]
print("\n[2] 번호", len(P1), "주소", len(P2), "못 이은 옛·새", len(옛) - len(P1 + P2), len(새) - len(P1 + P2))
assert len(P1) == 1140
for 이름, P in (("번호만", P1), ("주소만", P2), ("번호+주소", P1 + P2)):
    for s in ("전체", "지자체", "교육청", "사립"):
        Q = [(a, b) for a, b in P if s in ("전체", b["주"])]; d = [b["사서"] - a["사서"] for a, b in Q]; k = len(d) or 1
        c = [sum(x < 0 for x in d), sum(x > 0 for x in d), sum(x == 0 for x in d), sum(x <= -2 for x in d), sum(x >= 2 for x in d)]
        print(f"  {이름} {s} {len(d)} | 준·는·그대로", *(f"{x}({r1(F(100 * x, k))})" for x in c[:3]), f"| 2명↑ {c[3] + c[4]}({r1(F(100 * (c[3] + c[4]), k))}) 준{c[3]} 는{c[4]} | 합 {float(합([a for a, _ in Q], '사서'))}→{float(합([b for _, b in Q], '사서'))} {float(sum(d)):+}")
print("  두 판 사서 합", float(합(옛, "사서")), float(합(새, "사서")))

# 3절
지, 교 = ([r for r in 대 if r["주"] == s] for s in ("지자체", "교육청"))
잣대 = {"연면적 판": ("사서", "기1"), "면적 몫 0 판": ("사서", "기0"), "4명 미만": ("미만", "하나")}
for r in 대: r["미만"], r["하나"] = F(r["사서"] < 4), F(1)
맞춤 = {"면적": lambda r: r["면묶"], "장서": lambda r: r["장묶"], "면적×장서": lambda r: (r["면묶"], r["장묶"])}


def 차이(칸, 표):  # 칸: {열쇠: [(분자, 분모)…]}, 표: {열쇠: [교육청인가…]}
    eN = eD = 맞 = 0
    for k, V in 칸.items():
        a = b = c = d = 0
        for (x, y), e in zip(V, 표[k]):
            if e: a += x; b += y
            else: c += x; d += y
        if not b or not d: continue
        eN += a; eD += b; 맞 += c / d * b
    return 100 * eN / eD, 100 * 맞 / eD


print("\n[3] 맞추기 전", {j: tuple(r1(100 * 합(R, a) / 합(R, b)) for R in (교, 지)) for j, (a, b) in 잣대.items()})
전 = {j: 100 * 합(교, a) / 합(교, b) - 100 * 합(지, a) / 합(지, b) for j, (a, b) in 잣대.items()}
print("   맞추기 전 차이", {j: r1(v) for j, v in 전.items()}, "| 장서 0 인 관", sum(r["장"] == 0 for r in 대))
버팀 = True
for 이름, f in 맞춤.items():
    모 = defaultdict(list)
    for r in 대: 모[f(r)].append(r)
    수 = {k: tuple(sum(r["주"] == s for r in v) for s in ("교육청", "지자체")) for k, v in sorted(모.items())}
    print(f"  <{이름}> 칸 {len(수)}, 둘 다 있는 칸 {sum(a > 0 < b for a, b in 수.values())}, 버린 교육청 {sum(a for a, b in 수.values() if not b)}관·지자체 {sum(b for a, b in 수.values() if not a)}관", 수 if len(수) < 6 else "")
    표 = {k: [r["주"] == "교육청" for r in v] for k, v in 모.items()}
    for j, (a, b) in 잣대.items():
        e, m = 차이({k: [(r[a], r[b]) for r in v] for k, v in 모.items()}, 표)
        빠 = {k: [(float(r[a]), float(r[b])) for r in v] for k, v in 모.items()}; 난 = random.Random(1621); S = []
        for _ in range(1000):
            T = {k: 난.sample(v, len(v)) for k, v in 표.items()}; x, y = 차이(빠, T); S.append(x - y)
        S.sort(); 낮, 높 = S[25], S[974]; ok = (e - m) * 전[j] > 0 and not 낮 <= e - m <= 높; 버팀 &= ok
        칸별 = [tuple(r1(100 * 합(R, a) / 합(R, b)) if R else None for R in ([r for r in 모[k] if r["주"] == s] for s in ("교육청", "지자체"))) for k in sorted(모)] if len(모) < 6 else ""
        print(f"    {j}: 교육청 {r1(e)} 맞춘 지자체 {r1(m)} 차이 {r1(e - m)} | 섞은 평균 {sum(S) / 1000:.1f} 95% {낮:.1f}~{높:.1f} {'밖' if ok else '★안'}", 칸별)
print("   잣대(아홉 모두 부호 같고 95% 밖):", 버팀)


# 4절
def 분위(V, p):
    V = sorted(V); h = (len(V) - 1) * p; i = int(h); return V[i] + (V[min(i + 1, len(V) - 1)] - V[i]) * (h - i)
print("\n[4] 사분위")
for s, R in (("국공립", 대), ("지자체", 지), ("교육청", 교)):
    for m in ("기1", "기0"):
        c = sum(r["사서"] >= r[m] for r in R)
        print("  ", s, len(R), m, *(r1(분위([100 * r["사서"] / r[m] for r in R], F(q, 4))) for q in (1, 2, 3)), "| 100%↑", c, r1(F(100 * c, len(R))))

# 5절
묶 = defaultdict(list)
for r in 대: 묶[r["시도"]].append(r)
print("\n[5] 뺀 시도", [(시도명[s], len(v)) for s, v in 묶.items() if len(v) < 20])
묶 = {s: v for s, v in 묶.items() if len(v) >= 20}; 줄 = {}
for m in ("기1", "기0", "미만"):
    V = {s: median(100 * r["사서"] / r[m] for r in v) if m != "미만" else 100 * 합(v, "미만") / len(v) for s, v in 묶.items()}; 줄[m] = V
    T = sorted(V, key=V.get); print("  ", m, len(T), "중앙", r1(median(V.values())), [f"{시도명[s]} {r1(V[s])}(관{len(묶[s])},A{A[s]})" for s in T])
def 자리(V): return {s: F(sum(x < v for x in V.values()) * 2 + sum(x == v for x in V.values()) + 1, 2) for s, v in V.items()}
def 스(a, b):
    a, b = 자리(a), 자리(b); k = len(a); q = F(k + 1, 2)
    c = lambda x, y: float(sum((x[s] - q) * (y[s] - q) for s in x)); return round(c(a, b) / (c(a, a) * c(b, b)) ** .5, 2)
print("   스피어만 연면적·면적 몫 0", 스(줄["기1"], 줄["기0"]), "| 연면적·4명 미만", 스(줄["기1"], 줄["미만"]))

# 값을 본 뒤에 더한 확인(정의 8절): 지자체 관만으로 본 시도 폭, 서울을 뺀 폭
for m in ("기1", "기0"):
    V = {s: median(100 * r["사서"] / r[m] for r in R) for s, v in 묶.items() if len(R := [r for r in v if r["주"] == "지자체"]) >= 20}
    T = sorted(V, key=V.get); print("   [더한 확인] 지자체만", m, len(T), [f"{시도명[s]} {r1(V[s])}" for s in T])
