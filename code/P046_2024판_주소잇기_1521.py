"""P046 일곱째 바퀴: (가) 2024년 실적 판의 자격증·크기·0명 값, (나) 못 이은 줄을 주소로 더 이은 민감도.
정의: lab/board/P046/정의_1521_P046.md (계산 전에 고정). 앞 코드를 부르지 않고 새로 짰다.
실행: python3 code/P046_2024판_주소잇기_1521.py [gov-lib-data 저장소] [--눈으로]
원천(공개): 총람 공공도서관(공공누리 1유형) 두 커밋, 주민등록 인구, 시행령 별표 5. 화면에 합계만 나온다(--눈으로 는 확인용).
"""
import csv, io, re, subprocess, sys
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F
from statistics import median

인자 = [a for a in sys.argv[1:] if not a.startswith("--")]
R0 = 인자[0] if 인자 else "/home/claude/gov-lib-data"
국공 = ("지자체", "교육청")
구간끝 = (660, 1500, 3000, 5000)


def r1(x):
    x = F(x); return float((D(x.numerator) / D(x.denominator)).quantize(D("0.1"), ROUND_HALF_UP))
def 비(a, b): return f"{a}({r1(F(100 * a, b))}%)"


def 읽기(커밋, 달):
    글 = subprocess.run(["git", "-C", R0, "show", f"{커밋}:data/chongram-lib/list.csv"], capture_output=True, check=True).stdout.decode("utf-8-sig")
    줄 = list(csv.DictReader(io.StringIO(글)))
    인구 = Counter()
    for p in csv.DictReader(open(f"{R0}/data/population/by_sigungu_{달}.csv", encoding="utf-8-sig")):
        if " " in p["시군구"].strip(): continue
        s = p["행정기관코드"][:2]; 인구[{"42": "51", "45": "52"}.get(s, s)] += int(p["총인구"])
    관 = Counter(r["sggCd"][:2] for r in 줄)
    for r in 줄:
        칸 = ("lbrjCnnmCnt", "fcar", "crqfOnePstnCnt", "crqfTwoPstnCnt", "aslbCnt", "empCnnmCnt", "lbctCt", "ctmrCnt", "utlzBkCnt")
        assert all(r[c].strip() for c in 칸[:6])
        v = {c: F(r[c] or 0) for c in 칸}
        r.update(사서=v["lbrjCnnmCnt"], 면적=v["fcar"], 자격=sum(v[c] for c in 칸[2:5]), 직원=v["empCnnmCnt"], 인건비=v["lbctCt"], 방문=v["ctmrCnt"], 대출=v["utlzBkCnt"], 주체=r["lbrryFndnMnbdNm"], 시=r["sggCd"][:4])
        s = r["sggCd"][:2]; A = max(0, (F(인구[s], 관[s]) - 20000) // 20000)
        r["기0"] = 4 + A; r["기1"] = 4 + A + max(0, (r["면적"] - 330) // 330)
        r["구간"] = sum(r["면적"] >= e for e in 구간끝); r["열쇠"] = 열쇠(r)
    return 줄


길식 = re.compile(r"([가-힣A-Za-z0-9·.]+?(?:로|길|거리)(?:\s*\d+번?길)?)\s*(?:지하\s*)?(\d+(?:-\d+)?)(?!\d|\s*번?길)")
번식 = re.compile(r"([가-힣0-9]+(?:동|리|가))\s*(산?\s*\d+(?:-\d+)?)")
def 열쇠(r):
    a = re.sub(r"\([^)]*\)", " ", r["instAddr"]); m = 길식.search(a) or 번식.search(a)
    return (r["시"], re.sub(r"\s", "", m[1]), re.sub(r"\s", "", m[2])) if m else None


옛 = 읽기("56124fd99595f7bb2491706bf463c19e0549af55", "202312")
새 = 읽기("ad29c103977e4a369aa0fcc9077e7ae179cd42f8", "202412")
합 = lambda R, k="사서": sum((r[k] for r in R), F(0))


def 가(이름, L):
    G = [r for r in L if r["주체"] in 국공]; n = len(G); o = {}
    정 = [r for r in G if r["사서"] < 4]; 자 = [r for r in G if r["자격"] < 4]
    print(f"\n== {이름}: {len(L)}줄 사서 {float(합(L))} | 국공립 {n} 기준 {합(G,'기1')}·{합(G,'기0')}")
    print("[자격증] 4명 미만 정규", 비(len(정), n), "자격증", 비(len(자), n))
    for s in 국공:
        k = sum(r["주체"] == s for r in G); print("  ", s, k, "정규", 비(sum(r["주체"] == s for r in 정), k), "자격증", 비(sum(r["주체"] == s for r in 자), k))
    둘 = sum(r["자격"] < 4 for r in 정); print("   두 판 모두", 둘, "정규만", len(정) - 둘, "자격증만", len(자) - 둘, "| 모자란 수", float(sum(4 - r["사서"] for r in 정)), float(sum(4 - r["자격"] for r in 자)), "| 자격증>직원", sum(r["자격"] > r["직원"] for r in G), "| 자격증<사서직", sum(r["자격"] < r["사서"] for r in G), "큰 쪽으로 세면", 비(sum(max(r["자격"], r["사서"]) < 4 for r in G), n))
    print("[크기]")
    for i in range(5):
        R = [r for r in G if r["구간"] == i]; k = len(R)
        print(f"   구간{i+1} {k}관 | 4명 미만 정규 {비(sum(r['사서']<4 for r in R),k)} 자격증 {비(sum(r['자격']<4 for r in R),k)} | 가운데 충족률", *(r1(median(100 * r["사서"] / r[m] for r in R)) for m in ("기1", "기0")), "| 100% 이상", *(sum(r["사서"] >= r[m] for r in R) for m in ("기1", "기0")))
    Z = [r for r in G if r["사서"] == 0]; Y = [r for r in Z if r["직원"] == 0]
    print("[0명]", len(Z), Counter(r["주체"] for r in Z), 비(len(Z), n), "1,500㎡ 미만", sum(r["면적"] < 1500 for r in Z), "| 자격증 1명 이상", sum(r["자격"] > 0 for r in Z), "4명 이상", sum(r["자격"] >= 4 for r in Z), "| 직원도 0", len(Y), "인건비>0", sum(r["인건비"] > 0 for r in Y), "방문·대출 0", sum(r["방문"] == 0 == r["대출"] for r in Y))
    빼 = [r for r in G if r["사서"] > 0]; print("   0명 관 빼면 비율", len(빼), r1(100 * 합(빼) / 합(빼, "기1")))
    return (len(L), float(합(L)), len(정), len(자), len(Z), 합(G, "기1"), [sum(r["구간"] == i for r in 정) for i in range(5)])


assert 가("2023년 실적 판", 옛) == (1271, 5896.0, 666, 423, 43, 13783, [128, 271, 194, 64, 9])
assert 가("2024년 실적 판", 새)[:3] == (1296, 6071.5, 641)
print("\n[알려진 값] 옛 판 C046-06·09·10, 새 판 C046-16 맞음")

# ---- (나) 주소로 더 잇기
co, cn = (Counter(r["instId"] for r in L if r["instId"].strip()) for L in (옛, 새))
열 = sorted(i for i in co if co[i] == 1 == cn[i]); O = {r["instId"]: r for r in 옛}; N = {r["instId"]: r for r in 새}
번호쌍 = [(O[i], N[i]) for i in 열]; 이o, 이n = {id(a) for a, _ in 번호쌍}, {id(b) for _, b in 번호쌍}
남o, 남n = [r for r in 옛 if id(r) not in 이o], [r for r in 새 if id(r) not in 이n]


def 주소쌍(A, B, 셈A, 셈B):
    a, b = (Counter(r["열쇠"] for r in L if r["열쇠"]) for L in (셈A, 셈B)); d = {r["열쇠"]: r for r in B}
    return [(r, d[r["열쇠"]]) for r in A if r["열쇠"] and a[r["열쇠"]] == 1 == b[r["열쇠"]] and r["열쇠"] in d]


단 = lambda r, m: sum(r["사서"] / r[m] >= F(k, 4) for k in (1, 2, 3, 4))
def 재기(이름, P):
    print(f"\n[{이름}]")
    for s in ("전체", *국공, "부천"):
        Q = [p for p in P if s == "전체" or p[1]["주체"] == s or (s == "부천" and p[1]["시"] == "4119")]; d = [b["사서"] - a["사서"] for a, b in Q]; n = len(Q)
        print("  ", s, n, "준", 비(sum(x < 0 for x in d), n), "는", 비(sum(x > 0 for x in d), n), "그대로", 비(sum(x == 0 for x in d), n), "| 2명 이상", 비(sum(abs(x) >= 2 for x in d), n), sum(x <= -2 for x in d), sum(x >= 2 for x in d), "| 합", float(합(a for a, _ in Q)), "→", float(합(b for _, b in Q)), float(sum(d)))
    Q = [p for p in P if p[0]["주체"] in 국공 and p[1]["주체"] in 국공]; n = len(Q)
    for m in ("기1", "기0"):
        올, 내 = (sum(f(단(b, m) - 단(a, m)) for a, b in Q) for f in (lambda x: x > 0, lambda x: x < 0)); print("   단계", m, n, "오름", 비(올, n), "내림", 비(내, n), "그대로", 비(n - 올 - 내, n))
    print("   4명 미만", sum(a["사서"] < 4 for a, _ in Q), "→", sum(b["사서"] < 4 for _, b in Q), "나감", sum(a["사서"] < 4 <= b["사서"] for a, b in Q), "들어옴", sum(b["사서"] < 4 <= a["사서"] for a, b in Q))
    전 = 합(새) - 합(옛); 이 = sum(b["사서"] - a["사서"] for a, b in P)
    print("   가름 전체", float(전), "이은 관", float(이), f"{r1(100*이/전)}%", "그 밖", float(전 - 이), "| 못 이은 옛", len(옛) - len(P), float(합(옛) - 합(a for a, _ in P)), "새", len(새) - len(P), float(합(새) - 합(b for _, b in P)))


재기("번호만", 번호쌍)
d = [b["사서"] - a["사서"] for a, b in 번호쌍]; assert (len(d), sum(x < 0 for x in d), sum(x > 0 for x in d)) == (1140, 251, 280)
print("\n[열쇠] 못 뽑음 옛", sum(not r["열쇠"] for r in 옛), "새", sum(not r["열쇠"] for r in 새), "| 번호 쌍에서 열쇠 같음", 비(sum(a["열쇠"] == b["열쇠"] for a, b in 번호쌍), len(번호쌍)))
전쌍 = 주소쌍(옛, 새, 옛, 새); 짝 = {id(a): id(b) for a, b in 번호쌍}
낀 = [(a, b) for a, b in 전쌍 if id(a) in 이o or id(b) in 이n]; 틀 = [(a, b) for a, b in 낀 if 짝.get(id(a)) != id(b)]
print("   번호를 가리고 이은 쌍", len(전쌍), "번호로 이은 관이 낀 쌍", len(낀), "번호와 어긋남", 비(len(틀), len(낀)))
좁 = [(a, b) for a, b in 전쌍 if id(a) not in 이o and id(b) not in 이n]; 넓 = 주소쌍(남o, 남n, 남o, 남n)
빈 = lambda r: re.sub(r"\s", "", r["lbrryNm"])
까 = lambda r, c: "빔" if not r["instId"].strip() else "겹침" if co[r["instId"]] > 1 or cn[r["instId"]] > 1 else "상대 없음"
for 이름, P in (("좁은 규칙", 좁), ("넓은 규칙", 넓)):
    print(f"\n### {이름}: 더 이은 {len(P)}쌍 | 이름 다름", sum(빈(a) != 빈(b) for a, b in P), "주체 다름", sum(a["주체"] != b["주체"] for a, b in P), "연면적 절반 밑·두 배 위", sum(not (a["면적"] and F(1, 2) <= b["면적"] / a["면적"] <= 2) for a, b in P), "| 까닭", Counter((까(a, 0), 까(b, 0)) for a, b in P), "주체", Counter(b["주체"] for _, b in P))
    재기("더 이은 쌍만", P); 재기("번호 + 주소", 번호쌍 + P)
if "--눈으로" in sys.argv:
    print("\n-- 어긋난 쌍"); [print(a["lbrryNm"], "|", b["lbrryNm"], "|", a["열쇠"]) for a, b in 틀]
    print("-- 더 이은 쌍(넓은)"); 좁id = {id(a) for a, _ in 좁}
    [print("  " if id(a) in 좁id else "넓", a["lbrryNm"], "|", b["lbrryNm"], "|", a["열쇠"][1:], a["fcar"], b["fcar"], float(a["사서"]), float(b["사서"])) for a, b in 넓]
    io_, in_ = {id(a) for a, _ in 넓}, {id(b) for _, b in 넓}
    print("-- 남은 옛"); [print("  ", r["lbrryNm"], r["instAddr"], float(r["사서"]), 까(r, 0)) for r in 남o if id(r) not in io_]
    print("-- 남은 새"); [print("  ", r["lbrryNm"], r["instAddr"], float(r["사서"]), 까(r, 0)) for r in 남n if id(r) not in in_]
