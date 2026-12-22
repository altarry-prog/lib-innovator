# 주의: 총람 판을 고정하지 않아 지금 돌리면 2024년 실적 판(금액 단위 원)으로 센다 — 옛 값 재현은 gov-lib-data 커밋 56124fd 로 고정할 것(2026-12-22 20:21 정리)
"""P046 둘째 바퀴: (1) C046-02 남은 부분의 정의를 다 적어 다시 계산 (2) 사서 0 인 관 (3) 관 크기를 맞춘 소속별 견주기.

실행: python3 code/P046_둘째바퀴.py [gov-lib-data/data 경로] [--결과표 <2023_원자료_분석용.csv.gz>]
원천(공개): data/law/도서관법 시행령/20261203_292191.md 별표 5, data/chongram-lib/list.csv(공공누리 1유형),
           data/population/by_sigungu_202312.csv(제한 없음, 출처 표시)
--결과표: 비공개로 옮긴 국가도서관통계 2023 도서관별 결과표(culture-research Release from-public,
          data_libsta_ref.tar.gz). 화면에만 찍고 파일에 쓰지 않는다.
출력: lab/board/P046/크기맞춤_0721.csv (구간 합계만)
"""
import csv, os, random, re, sys
from collections import Counter, defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
a = sys.argv[1:]
REF = None
if "--결과표" in a:
    i = a.index("--결과표"); REF = a[i + 1]; del a[i:i + 2]
D = a[0] if a else os.path.join(ROOT, "../gov-lib-data/data")
읽 = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
L = 읽(f"{D}/chongram-lib/list.csv")
새 = lambda c: {"42": "51", "45": "52"}.get(c[:2], c[:2])
인구 = defaultdict(int)
for p in 읽(f"{D}/population/by_sigungu_202312.csv"):
    if " " not in p["시군구"].strip(): 인구[새(p["행정기관코드"])] += int(p["총인구"])
관수 = Counter(r["sggCd"][:2] for r in L)
for i, r in enumerate(L):
    s = r["sggCd"][:2]; f = float(r["fcar"])
    r["i"], r["시도"], r["면적"], r["소속"] = i, s, f, r["lbrryFndnMnbdNm"]
    r["바닥"] = 4 + max(0, int((인구[s] / 관수[s] - 20000) // 20000))
    r["기준"] = r["바닥"] + (int((f - 330) // 330) if f >= 330 else 0)
    r["현원"], r["정원"], r["직원"] = float(r["lbrjCnnmCnt"]), float(r["lbrjPrcpCnt"]), float(r["empCnnmCnt"])
공 = [r for r in L if r["소속"] in ("지자체", "교육청")]
합 = lambda R, k: sum(r[k] for r in R)
율 = lambda R, h="현원", q="기준": 100 * 합(R, h) / 합(R, q)

print("[알려진 값] 줄", len(L), "사서 현원 합", 합(L, "현원"), "(공표 정규 사서 5,896)", "1관당 인구", round(sum(인구.values()) / len(L), 1))
assert len(L) == 1271 and 합(L, "현원") == 5896 and (len(공), 합(공, "기준"), 합(공, "현원")) == (1243, 13783, 5854.5)

# (1) 14곳: 총람 sggCd 앞 네 자리(일반구가 있는 시는 구 코드가 같은 네 자리로 시작)
시 = dict(수원=None, 김해="4825", 남양주="4136", 부천="4119", 성남="4113", 시흥="4139", 안산="4127", 안양="4117", 전주="5211",
         창원="4812", 천안="4413", 청주="4311", 파주="4148", 평택="4122", 화성="4159"); 시.pop("수원")
z = []
for n, c in 시.items():
    R = [r for r in 공 if r["sggCd"][:4] == c]
    z.append((n, len(R), 합(R, "기준"), 합(R, "현원"), 율(R), 합(R, "바닥"), 율(R, q="바닥"), Counter(r["소속"] for r in R), sorted({r["sggCd"] for r in R}), {r["instAddr"].split()[1] for r in R}))
for x in sorted(z, key=lambda x: -x[4]): print(x[0], x[1:4], round(x[4], 2), "| 바닥", x[5], round(x[6], 1), dict(x[7]), x[8], x[9])
B = [r for r in 공 if r["sggCd"][:4] == "4119"]
print("부천 바닥판", len(B), 합(B, "바닥"), round(율(B, q="바닥"), 1), "바닥 이상", sum(r["현원"] >= r["바닥"] for r in B), "그 현원", sum(r["현원"] for r in B if r["현원"] >= r["바닥"]))
print("바닥판 순위", [(x[0], round(x[6], 1)) for x in sorted(z, key=lambda x: -x[6])])

# (2) 사서 0
Z = [r for r in 공 if r["현원"] == 0]
F = lambda r, k: float(r[k])
print("\n[사서 0]", len(Z), Counter(r["소속"] for r in Z), "빈칸", sum(r["lbrjCnnmCnt"].strip() == "" for r in L), "시도", Counter(r["시도"] for r in Z).most_common())
print("연면적 가운뎃값", sorted(r["면적"] for r in Z)[len(Z) // 2], "지자체 전체", sorted(r["면적"] for r in 공 if r["소속"] == "지자체")[504], "1500미만", sum(r["면적"] < 1500 for r in Z))
for n, R in (("직원 0", [r for r in Z if r["직원"] == 0]), ("직원 있음", [r for r in Z if r["직원"] > 0])):
    print(n, len(R), "인건비>0", sum(F(r, "lbctCt") > 0 for r in R), "방문·대출 모두 0", sum(F(r, "ctmrCnt") == 0 == F(r, "utlzBkCnt") for r in R),
          "자격증 합>0", sum(F(r, "crqfOnePstnCnt") + F(r, "crqfTwoPstnCnt") + F(r, "aslbCnt") > 0 for r in R), "사서 정원>0", sum(r["정원"] > 0 for r in R), "기준 합", 합(R, "기준"))
미운영 = lambda r: F(r, "ctmrCnt") == 0 and F(r, "utlzBkCnt") == 0
for n, R in (("현원 0 인 43관 뺌", [r for r in 공 if r["현원"] > 0]), ("직원 0 인 관 뺌", [r for r in 공 if r["직원"] > 0]), ("방문·대출 모두 0 인 관 뺌", [r for r in 공 if not 미운영(r)])):
    print(n, len(R), 합(R, "기준"), 합(R, "현원"), round(율(R), 2))

# (3) 크기 맞춤
이름 = ["660㎡ 미만", "660~1,500", "1,500~3,000", "3,000~5,000", "5,000㎡ 이상"]
다섯 = lambda r: sum(r["면적"] >= x for x in (660, 1500, 3000, 5000))
정렬 = sorted(공, key=lambda r: (r["면적"], r["i"])); 셋자리 = {r["i"]: 3 * j // len(정렬) for j, r in enumerate(정렬)}


def 맞춤(R, 칸, h="현원", 소속=lambda r: r["소속"]):
    """교육청의 칸별 기준 합 비중으로 지자체 비율을 다시 평균. 두 쪽이 다 있는 칸만."""
    S = defaultdict(lambda: [0, 0, 0, 0])
    for r in R:
        o = S[칸(r)]; e = 2 * (소속(r) == "교육청"); o[e] += r[h]; o[e + 1] += r["기준"]
    S = [o for o in S.values() if o[1] and o[3]]; W = sum(o[3] for o in S)
    edu = 100 * sum(o[2] for o in S) / W; loc = 100 * sum(o[0] / o[1] * o[3] for o in S) / W
    return edu, loc, edu - loc


print("\n[본 추정] 그냥 차이", round(율([r for r in 공 if r["소속"] == "교육청"]) - 율([r for r in 공 if r["소속"] == "지자체"]), 2), "다섯 구간", [round(x, 2) for x in 맞춤(공, 다섯)])
out = []
for k, n in enumerate(이름):
    for s in ("지자체", "교육청"):
        R = [r for r in 공 if 다섯(r) == k and r["소속"] == s]
        out.append([n, s, len(R), 합(R, "기준"), 합(R, "현원"), round(율(R), 1), round(합(R, "기준") / len(R), 1), round(합(R, "현원") / len(R), 1)]); print(out[-1])
with open(f"{ROOT}/lab/board/P046/크기맞춤_0721.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["연면적 구간", "소속", "관 수", "기준 합(명)", "사서 현원 합(명)", "비율(%)", "관당 기준(명)", "관당 현원(명)"]); w.writerows(out)
P = lambda n, x: print(n, [round(y, 1) for y in x])
P("3분위", 맞춤(공, lambda r: 셋자리[r["i"]])); P("정원", 맞춤(공, 다섯, "정원")); P("직원 0 뺌", 맞춤([r for r in 공 if r["직원"] > 0], 다섯))
교시도 = {r["시도"] for r in 공 if r["소속"] == "교육청"}
P(f"교육청 관이 있는 {len(교시도)}개 시도만", 맞춤([r for r in 공 if r["시도"] in 교시도], 다섯)); P("시도×구간(두 쪽 다 있는 칸만)", 맞춤(공, lambda r: (r["시도"], 다섯(r))))
random.seed(46); 섞 = []
for _ in range(1000):
    m = {}
    for k in range(5):
        R = [r for r in 공 if 다섯(r) == k]; t = [r["소속"] for r in R]; random.shuffle(t); m.update((r["i"], x) for r, x in zip(R, t))
    섞.append(맞춤(공, 다섯, 소속=lambda r: m[r["i"]])[2])
섞.sort(); print("[0 이어야 하는 값] 섞은 차이 평균", round(sum(섞) / 1000, 2), "가운데 95%", round(섞[25], 1), round(섞[974], 1))

if REF:  # 비공개 — 화면에만
    import gzip
    T = list(csv.DictReader(gzip.open(REF, "rt", encoding="utf-8-sig")))
    n0 = lambda x: float((x or "0").replace(",", "") or 0) if (x or "").replace(",", "").replace(".", "").isdigit() else 0.0
    key = lambda s: re.sub(r"\s", "", s)
    K, K2 = defaultdict(list), defaultdict(list)
    for x in T:
        x["정규"] = n0(x["정규직_사서직_남"]) + n0(x["정규직_사서직_여"]); x["비"] = n0(x["비정규직_사서자격증소지자_남"]) + n0(x["비정규직_사서자격증소지자_여"])
        x["비전체"] = x["비"] + n0(x["비정규직_기타_남"]) + n0(x["비정규직_기타_여"])
        K[key(x["도서관명"]), round(n0(x["면적_도서관건물연면적"]))].append(x)
    print("\n[비공개] 결과표", len(T), "정규 사서 합", sum(x["정규"] for x in T), "비정규 자격증 합", sum(x["비"] for x in T))
    print("  0 관의 원표 빈칸", sum(not (x["정규직_사서직_남"] and x["정규직_사서직_여"]) for x in T))
    붙 = []
    for r in 공:
        v = K.get((key(r["lbrryNm"]), round(r["면적"])), [])
        r["T"] = v[0] if len(v) == 1 else None
        if r["T"]: 붙.append(r); r["더함"] = r["현원"] + r["T"]["비"]; r["방식"] = r["T"]["운영방식"]
    print("  붙은 관", len(붙), "/", len(공), "현원≠정규직 사서직", sum(abs(r["현원"] - r["T"]["정규"]) > .01 for r in 붙), "설립주체 다름", sum(r["소속"] != r["T"]["설립주체"] for r in 붙))
    print("  운영방식", Counter((r["소속"], r["방식"]) for r in 붙))
    zz = [r for r in 붙 if r["현원"] == 0]
    print("  사서 0:", len(zz), Counter(r["방식"] for r in zz), "비정규 사서>0", sum(r["T"]["비"] > 0 for r in zz), "비정규 아무나>0", sum(r["T"]["비전체"] > 0 for r in zz), "분관", Counter(r["T"]["분관내용"] for r in zz))
    y = [r for r in zz if r["직원"] == 0]; print("  직원 0:", len(y), Counter(r["방식"] for r in y), "비정규 아무나>0", sum(r["T"]["비전체"] > 0 for r in y), "비정규 사서>0", sum(r["T"]["비"] > 0 for r in y), "셋 다 0", [r["lbrryNm"] for r in y if r["T"]["비전체"] == 0])
    for s in ("지자체", "교육청"):
        R = [r for r in 붙 if r["소속"] == s]; print("  ", s, "정규", round(율(R), 1), "비정규 자격증 더함", round(율(R, "더함"), 1))
    print("  전국 비정규 더함", round(율(붙, "더함"), 1), "부천", round(율([r for r in 붙 if r in B], "더함"), 1), "부천 방식", Counter(r["방식"] for r in 붙 if r in B))
    P("  다섯 구간·비정규 더함", 맞춤(붙, 다섯, "더함")); P("  직영끼리", 맞춤([r for r in 붙 if r["방식"] == "직영"], 다섯))
    for m in {r["방식"] for r in 붙}: R = [r for r in 붙 if r["방식"] == m]; print("  방식", m, len(R), round(율(R), 1), round(율(R, "더함"), 1))
