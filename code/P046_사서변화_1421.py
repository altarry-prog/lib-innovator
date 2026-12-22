"""P046 여섯째 바퀴: 한 해 사이 사서 변화(총람 2023년 → 2024년 실적 판, 관 번호로 이음) + C046-13~15 값 다시 계산.
정의: lab/board/P046/사서변화_정의_1421.md (값을 보기 전에 고정)
실행: python3 code/P046_사서변화_1421.py [gov-lib-data 저장소]   (커밋이 없으면 git fetch --depth 1 origin <커밋>)
출력: 화면(합계만. 관·시도 이름 없음). 충족률은 분수로 견주어 소수 오차가 없다.
"""
import csv, io, re, subprocess, sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from statistics import median
R0 = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gov-lib-data"
판 = {"옛": ("56124fd99595f7bb2491706bf463c19e0549af55", "202312"), "새": ("ad29c103977e4a369aa0fcc9077e7ae179cd42f8", "202412")}
국공 = ("지자체", "교육청")
r1 = lambda x: round(float(x), 1)
몫 = lambda x, d: max(0, (x - d) // d)


def 읽기(커밋, 달):
    b = subprocess.run(["git", "-C", R0, "show", f"{커밋}:data/chongram-lib/list.csv"], capture_output=True, check=True).stdout
    L = list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
    인구, 관 = defaultdict(int), Counter(r["sggCd"][:2] for r in L)
    for p in csv.DictReader(open(f"{R0}/data/population/by_sigungu_{달}.csv", encoding="utf-8-sig")):
        if " " not in p["시군구"].strip():
            s = p["행정기관코드"][:2]; 인구[{"42": "51", "45": "52"}.get(s, s)] += int(p["총인구"])
    A = {s: 몫(F(인구[s], 관[s]), 20000) for s in 관}
    for r in L:
        r["사서"], r["면적"], r["주체"], r["시"] = F(r["lbrjCnnmCnt"]), F(r["fcar"]), r["lbrryFndnMnbdNm"], r["sggCd"][:4]
        for m in ("1", "0.7", "0.5", "0"): r["기" + m] = 4 + A[r["sggCd"][:2]] + 몫(F(m) * r["면적"], 330)
    return L, A


def 단계(r, m="1"):
    q = r["사서"] / r["기" + m]; return sum(q >= F(k, 4) for k in (1, 2, 3, 4))


합 = lambda R, k="사서": sum(r[k] for r in R)
(옛, Ao), (새, An) = 읽기(*판["옛"]), 읽기(*판["새"])
G = {n: [r for r in L if r["주체"] in 국공] for n, L in (("옛", 옛), ("새", 새))}
def 다섯(R, m="1"): c = Counter(단계(r, m) for r in R); return [c[k] for k in (4, 3, 2, 1, 0)]
assert (len(옛), 합(옛), len(G["옛"]), 다섯(G["옛"]), sum(r["사서"] < 4 for r in G["옛"])) == (1271, 5896, 1243, [82, 99, 273, 447, 342], 666)
assert (len(새), 합(새), len(G["새"]), 다섯(G["새"]), sum(r["사서"] < 4 for r in G["새"])) == (1296, F("6071.5"), 1268, [90, 104, 267, 474, 333], 641)
print("[알려진 값] 두 판 모두 맞음")

# C046-13~15 다시
g = G["새"]
for m in ("1", "0.7", "0.5", "0"):
    n = sum(r["사서"] >= r["기" + m] for r in g); print(f"[C046-13·14] m={m} 기준 {합(g, '기'+m)} 사서 {float(합(g))} 비율 {r1(100*합(g)/합(g,'기'+m))} 기준 이상 {n} ({r1(100*n/len(g))}%)")
for s in 국공: k = [r for r in g if r["주체"] == s]; n = sum(r["사서"] < 4 for r in k); print("  4명 미만", s, n, len(k), r1(100 * n / len(k)))
시코드 = "4825 4136 4119 4113 4139 4127 4117 5211 4812 4413 4311 4148 4122 4159".split()
for m in ("1", "0"):
    v = {c: 100 * 합([r for r in g if r["시"] == c]) / 합([r for r in g if r["시"] == c], "기" + m) for c in 시코드}
    z = sorted(v.values(), reverse=True); i = z.index(v["4119"]); b = [r for r in g if r["시"] == "4119"]
    print(f"[C046-15] m={m} 부천 {len(b)}관 {합(b)}/{합(b,'기'+m)} {r1(v['4119'])}% {i+1}위 위 {r1(z[i-1]-z[i])} 아래 {r1(z[i]-z[i+1])} 최저·가운데·최고 {r1(z[-1])} {r1(median(z))} {r1(z[0])}")
print("  새 판 국공립 이름에 '어린이':", sum("어린이" in r["lbrryNm"] for r in g), "전체 줄", sum("어린이" in r["lbrryNm"] for r in 새), "연면적 0:", sum(r["면적"] == 0 for r in g))

# 어린이도서관을 관 수에서 빼 보면(이름에 '어린이'가 든 줄을 시도 관 수에서만 뺌 — 어림. 대상 1,268관은 그대로)
P2 = defaultdict(int)
for p in csv.DictReader(open(f"{R0}/data/population/by_sigungu_202412.csv", encoding="utf-8-sig")):
    if " " not in p["시군구"].strip(): P2[p["행정기관코드"][:2]] += int(p["총인구"])
c2 = Counter(r["sggCd"][:2] for r in 새 if "어린이" not in r["lbrryNm"]); A2 = {s: 몫(F(P2[s], c2[s]), 20000) for s in An}
for m in ("1", "0.7", "0.5", "0"):
    기 = [r["기" + m] + A2[r["sggCd"][:2]] - An[r["sggCd"][:2]] for r in g]
    print(f"  [어린이 이름 뺀 관 수] m={m} 기준 {sum(기)} 비율 {r1(100*합(g)/sum(기))} 기준 이상 {sum(r['사서'] >= k for r, k in zip(g, 기))} 몫 바뀐 시도 {sum(A2[s] != An[s] for s in An)} 경기 바뀜 {A2['41'] != An['41']} 14시 시도 바뀜 {any(A2[c[:2]] != An[c[:2]] for c in 시코드)}")

# 잇기
co, cn = Counter(r["instId"] for r in 옛 if r["instId"]), Counter(r["instId"] for r in 새 if r["instId"])
열 = {i for i in co if co[i] == 1 and cn[i] == 1}
O, N = {r["instId"]: r for r in 옛 if r["instId"] in 열}, {r["instId"]: r for r in 새 if r["instId"] in 열}
짝 = [(O[i], N[i]) for i in sorted(열)]
def 까닭(r): i = r["instId"]; return "번호 빔" if not i else "겹침" if co[i] > 1 or cn[i] > 1 else "다른 판에 없음"
남o, 남n = [r for r in 옛 if r["instId"] not in 열], [r for r in 새 if r["instId"] not in 열]
빈 = lambda s: "".join(s.split())
print("\n[잇기] 이은 관", len(짝), "| 못 이은 옛", len(남o), Counter(map(까닭, 남o)), Counter(r["주체"] for r in 남o), "| 새", len(남n), Counter(map(까닭, 남n)), Counter(r["주체"] for r in 남n))
print("  이은 관 중 이름 다름", sum(빈(a["lbrryNm"]) != 빈(b["lbrryNm"]) for a, b in 짝), "시군구 코드 다름", sum(a["sggCd"] != b["sggCd"] for a, b in 짝), "앞 네 자리 다름", sum(a["시"] != b["시"] for a, b in 짝), "주체 다름", sum(a["주체"] != b["주체"] for a, b in 짝))
ko, kn = Counter((빈(r["lbrryNm"]), r["시"]) for r in 남o), Counter((빈(r["lbrryNm"]), r["시"]) for r in 남n)
print("  못 이은 줄끼리 이름+시군구 앞 네 자리가 한 번씩 같은 것", sum(ko[k] == 1 and kn[k] == 1 for k in ko))


def 변화(이름, P):
    d = [b["사서"] - a["사서"] for a, b in P]; n = len(d); c = lambda f: sum(map(f, d))
    준, 는, 그 = c(lambda x: x < 0), c(lambda x: x > 0), c(lambda x: x == 0); 이준, 이는 = c(lambda x: x <= -2), c(lambda x: x >= 2)
    print(f"[변화] {이름} {n}관 준 {준}({r1(100*준/n)}) 는 {는}({r1(100*는/n)}) 그대로 {그}({r1(100*그/n)}) | 2명 이상 준 {이준} 는 {이는} 합 {이준+이는}({r1(100*(이준+이는)/n)}%) | 사서 {float(합(a for a,_ in P))} → {float(합(b for _,b in P))} 차 {float(sum(d))} (준 합 {float(sum(x for x in d if x<0))}, 는 합 {float(sum(x for x in d if x>0))}) 소수 변화 {c(lambda x: x.denominator>1)}")


변화("이은 관 전체", 짝)
for s in (*국공, "사립"): 변화(s, [p for p in 짝 if p[1]["주체"] == s])
전 = 합(새) - 합(옛); 이 = sum(b["사서"] - a["사서"] for a, b in 짝)
print(f"[가름] 전체 {float(전)} = 이은 관 {float(이)}({r1(100*이/전)}%) + 그 밖 {float(전-이)}({r1(100*(전-이)/전)}%) ; 그 밖 옛 {len(남o)}줄 {float(합(남o))} → 새 {len(남n)}줄 {float(합(남n))}")
print("  소수 사서 관: 옛", sum(r["사서"].denominator > 1 for r in 옛), "새", sum(r["사서"].denominator > 1 for r in 새), "소수 부분", Counter(float(r["사서"] % 1) for r in 옛 + 새))

P = [p for p in 짝 if p[0]["주체"] in 국공 and p[1]["주체"] in 국공]
print("[단계] 대상", len(P), "| A 바뀐 시도", sum(Ao[s] != An[s] for s in An), "그 관", sum(Ao[a["sggCd"][:2]] != An[b["sggCd"][:2]] for a, b in P), "| 면적 바뀐 관", sum(a["면적"] != b["면적"] for a, b in P))
for m in ("1", "0"):
    t = Counter((단계(a, m), 단계(b, m)) for a, b in P)
    오, 내 = [p for p in P if 단계(p[1], m) > 단계(p[0], m)], [p for p in P if 단계(p[1], m) < 단계(p[0], m)]
    그대 = lambda R: sum(a["사서"] == b["사서"] for a, b in R)
    거꿀 = sum(b["사서"] < a["사서"] for a, b in 오) + sum(b["사서"] > a["사서"] for a, b in 내)
    n = len(P); print(f"  m={m} 오름 {len(오)}({r1(100*len(오)/n)}) 내림 {len(내)}({r1(100*len(내)/n)}) 그대로 {n-len(오)-len(내)}({r1(100*(n-len(오)-len(내))/n)}) | 사서 그대로인데 오름 {그대(오)} 내림 {그대(내)} | 사서와 거꾸로 {거꿀} | 두 단계 이상 오름 {sum(단계(b,m)-단계(a,m)>1 for a,b in 오)} 내림 {sum(단계(a,m)-단계(b,m)>1 for a,b in 내)}")
    print("     옛 단계별", 다섯([a for a, _ in P], m), "새", 다섯([b for _, b in P], m), "비율", r1(100 * 합(a for a, _ in P) / 합((a for a, _ in P), "기" + m)), r1(100 * 합(b for _, b in P) / 합((b for _, b in P), "기" + m)))
    print("     100% 선 위로", sum(v for (x, y), v in t.items() if x < 4 == y), "아래로", sum(v for (x, y), v in t.items() if x == 4 > y))
print("  4명 선 위로", sum(a["사서"] < 4 <= b["사서"] for a, b in P), "아래로", sum(b["사서"] < 4 <= a["사서"] for a, b in P), "4명 미만", sum(a["사서"] < 4 for a, _ in P), sum(b["사서"] < 4 for _, b in P))
for s in 국공:
    Q = [p for p in P if p[1]["주체"] == s]; print("  ", s, len(Q), "오름", sum(단계(b) > 단계(a) for a, b in Q), "내림", sum(단계(b) < 단계(a) for a, b in Q))
B = [p for p in 짝 if p[1]["시"] == "4119"]; 변화("부천", B)
print("  부천 못 이은 옛", sum(r["시"] == "4119" for r in 남o), "새", sum(r["시"] == "4119" for r in 남n), "사서", float(합(r for r in 남o if r["시"] == "4119")), float(합(r for r in 남n if r["시"] == "4119")), "까닭", [까닭(r) for r in 남o + 남n if r["시"] == "4119"], "| 사립", sum(b["주체"] == "사립" for _, b in B), "| 국공립 단계 오름", sum(단계(b) > 단계(a) for a, b in B if b["주체"] in 국공), "내림", sum(단계(b) < 단계(a) for a, b in B if b["주체"] in 국공))

# 값을 본 뒤에 더한 확인: 못 이은 줄(겹침 뺌) 가운데 주소가 같은 것 — "그 밖"에 이미 있던 관이 섞였는가
주 = lambda r: (r["시"], (re.search(r"([가-힣0-9·.]+(?:로|길)\s*\d+(?:-\d+)?)(?!\s*번?길)", re.sub(r"\(.*?\)", " ", r["instAddr"])) or [None, ""])[1].replace(" ", ""))
Xo, Xn = [r for r in 남o if 까닭(r) != "겹침"], [r for r in 남n if 까닭(r) != "겹침"]
a, b = Counter(map(주, Xo)), Counter(map(주, Xn)); 같 = {k for k in a if k[1] and a[k] == 1 and b[k] == 1}
Q = [(next(r for r in Xo if 주(r) == k), next(r for r in Xn if 주(r) == k)) for k in sorted(같)]
print("\n[뒤에 더함] 못 이은 옛", len(Xo), "새", len(Xn), "주소 못 읽음", sum(not 주(r)[1] for r in Xo), sum(not 주(r)[1] for r in Xn), "| 주소 한 번씩 같음", len(Q), "주체 같음", sum(x["주체"] == y["주체"] for x, y in Q), "사서", float(합(x for x, _ in Q)), "→", float(합(y for _, y in Q)))
나o, 나n = [r for r in Xo if 주(r) not in 같], [r for r in Xn if 주(r) not in 같]
print("  주소로도 안 맞은 옛", len(나o), float(합(나o)), "새", len(나n), float(합(나n)), "| 겹침 14줄", float(합(r for r in 남o if 까닭(r) == "겹침")), "→", float(합(r for r in 남n if 까닭(r) == "겹침")))
if "--눈으로" in sys.argv:
    for x, y in Q[::6]: print("   ", x["lbrryNm"], "/", y["lbrryNm"], "/", x["instAddr"], "/", y["instAddr"], x["fcar"], y["fcar"])
    for r in 나o[:12]: print("   옛", r["lbrryNm"], r["instAddr"])
    for r in 나n[::4]: print("   새", r["lbrryNm"], r["instAddr"])
