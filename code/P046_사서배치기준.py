"""P046: 도서관법 시행령 별표 5(사서의 배치기준) 식을 총람 2023 국공립 공공도서관에 한 관씩 대어 본 충족률.

실행: python3 code/P046_사서배치기준.py [gov-lib-data/data 경로] [--서비스면적 <facilities.csv>]
원천(공개): data/law/도서관법 시행령/20261203_292191.md 별표 5 <개정 2023. 9. 12.>
           data/chongram-lib/list.csv (문화기반시설총람 공공도서관, 2023 실적, 공공누리 1유형)
           data/population/by_sigungu_202312.csv (행안부 주민등록, 제한 없음·출처 표시)
--서비스면적: 비공개로 옮긴 자료(국가도서관통계 도서관별 서비스면적). 화면에만 찍고 파일에 쓰지 않는다.
출력: lab/board/P046/합산표_0621.csv (합산만, 관별 줄 없음)
"""
import csv, os, sys, re, math
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
args = sys.argv[1:]
SVC = None
if "--서비스면적" in args:
    i = args.index("--서비스면적"); SVC = args[i + 1]; del args[i:i + 2]
D = args[0] if args else os.path.join(os.environ.get("LAB_DATA") or os.path.join(ROOT, ".."), "gov-lib-data/data")
OUT = os.path.join(ROOT, "lab/board/P046/합산표_0621.csv")

기본, 인구단위, 면적단위 = 4, 20000, 330
단계이름 = ["100% 이상", "75~100% 미만", "50~75% 미만", "25~50% 미만", "25% 미만"]
비교14 = "김해 남양주 부천 성남 시흥 안산 안양 전주 창원 천안 청주 파주 평택 화성".split()


def 기준(면적, 인구):
    """별표 5 제1호가목. 두 가산은 따로 소수점 이하를 버린다."""
    a = math.floor((인구 - 인구단위) / 인구단위) if 인구 >= 인구단위 else 0
    b = math.floor((면적 - 면적단위) / 면적단위) if 면적 >= 면적단위 else 0
    return 기본 + a + b


# 손 계산 시험: 4명만 / 659.9→0, 660→1 / 인구 4만→+1, 3,300㎡→+9
assert 기준(300, 19999) == 4 and 기준(659.9, 39999) == 4 and 기준(660, 40000) == 6 and 기준(3300, 59826) == 14


def 단계(x):
    return 0 if x >= 1 else 1 if x >= .75 else 2 if x >= .5 else 3 if x >= .25 else 4


lib = list(csv.DictReader(open(f"{D}/chongram-lib/list.csv", encoding="utf-8-sig")))
pop = list(csv.DictReader(open(f"{D}/population/by_sigungu_202312.csv", encoding="utf-8-sig")))
F = lambda r, k: float(r[k])

# 시도 인구: 일반시의 구(시군구 이름에 빈칸)는 시 줄과 겹치므로 뺀다
시도인구, 시이름, 시도이름 = defaultdict(int), {}, {}
for p in pop:
    c = p["행정기관코드"]
    c = {"42": "51", "45": "52"}.get(c[:2], c[:2]) + c[2:]  # 강원·전북 옛 코드 → 총람의 새 코드
    시이름[c[:5]] = (p["시군구"].split() or [p["시도"]])[0]
    시도이름[c[:2]] = p["시도"]
    if " " not in p["시군구"].strip():
        시도인구[c[:2]] += int(p["총인구"])
시도관 = Counter(r["sggCd"][:2] for r in lib)
어린이등 = re.compile("어린이|점자|장애|시각|해밀|다문화|실버|노인|작은도서관")
일반관 = Counter(r["sggCd"][:2] for r in lib if not 어린이등.search(r["lbrryNm"]))
assert set(시도관) == set(시도인구), "시도 열쇠가 안 맞음"
당인구 = {s: 시도인구[s] / 시도관[s] for s in 시도관}
당인구_일반 = {s: 시도인구[s] / 일반관[s] for s in 시도관}

공 = [r for r in lib if r["lbrryFndnMnbdNm"] in ("지자체", "교육청")]
부천 = [r for r in 공 if r["sggCd"].startswith("4119")]
사람 = {"현원": lambda r: F(r, "lbrjCnnmCnt"), "정원": lambda r: F(r, "lbrjPrcpCnt"),
       "자격증": lambda r: F(r, "crqfOnePstnCnt") + F(r, "crqfTwoPstnCnt") + F(r, "aslbCnt")}
면적 = {"연면적": lambda r: F(r, "fcar"), "연면적×0.7(가정)": lambda r: .7 * F(r, "fcar"),
       "연면적×0.5(가정)": lambda r: .5 * F(r, "fcar"), "면적 가산 0(기준의 바닥)": lambda r: 0.0}


def 잰다(rows, 면, 사, 인구=당인구):
    need = [기준(면(r), 인구[r["sggCd"][:2]]) for r in rows]
    have = [사(r) for r in rows]
    n = Counter(단계(h / q) for h, q in zip(have, need))
    return dict(관=len(rows), 기준합=sum(need), 사서합=sum(have), 비율=100 * sum(have) / sum(need),
                단계=[n[i] for i in range(5)], 부족=sum(max(0, q - h) for h, q in zip(have, need)))


def 찍기(name, o):
    print(f"{name:42s} {o['관']:5d}관 기준 {o['기준합']:6d} 사서 {o['사서합']:7.1f} {o['비율']:5.1f}%  {o['단계']} 모자람 {o['부족']:.1f}")


if __name__ == "__main__":
    print("== 알려진 값", len(lib), "관 / 인구", sum(시도인구.values()), "/ 1관당", sum(시도인구.values()) / len(lib),
          "/ 정규 사서", sum(F(r, "lbrjCnnmCnt") for r in lib))
    print("== 0 이어야 하는 값: 사서 현원>직원 현원", sum(F(r, "lbrjCnnmCnt") > F(r, "empCnnmCnt") for r in lib),
          "| 네 직렬 합≠직원", sum(abs(sum(F(r, k) for k in ("lbrjCnnmCnt", "admjCnnmCnt", "cptjCnnmCnt", "etcCnnmCnt")) - F(r, "empCnnmCnt")) > .01 for r in lib),
          "| 사서 현원>자격증 합", sum(사람["현원"](r) > 사람["자격증"](r) for r in 공))
    print("설립주체", Counter(r["lbrryFndnMnbdNm"] for r in lib), "국공립 사서 0:", sum(사람["현원"](r) == 0 for r in 공),
          "그중 직원도 0:", sum(사람["현원"](r) == 0 and F(r, "empCnnmCnt") == 0 for r in 공), "면적 0:", sum(F(r, "fcar") == 0 for r in 공))
    print("시도 공공도서관당 인구", {시도이름[s]: (시도관[s], round(당인구[s]), 기준(0, 당인구[s]) - 4, round(당인구_일반[s]), 기준(0, 당인구_일반[s]) - 4) for s in 당인구})
    a = sum(기준(0, 당인구[r["sggCd"][:2]]) - 4 for r in 공)
    print("기준 합 나눔: 기본", 4 * len(공), "인구 가산", a, "연면적 가산", sum(기준(F(r, "fcar"), 0) - 4 for r in 공))
    out = []
    for 범위, rows in (("전국 국공립", 공), ("부천 국공립", 부천)):
        for 면n, 면 in 면적.items():
            for 사n, 사 in 사람.items():
                o = 잰다(rows, 면, 사); 찍기(f"{범위} · {면n} · {사n}", o)
                out.append([범위, 면n, 사n, o["관"], o["기준합"], o["사서합"], round(o["비율"], 1), *o["단계"]])
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["범위", "면적 판", "사서 판", "관 수", "기준 합(명)", "사서 합(명)", "비율(%)", *단계이름]); w.writerows(out)
    w0, h = 면적["연면적"], 사람["현원"]
    print("== 민감도(연면적·현원)")
    찍기("인구 분모에서 어린이·작은·장애 이름 뺌", 잰다(공, w0, h, 당인구_일반))
    찍기("면적 0 인 관 뺌", 잰다([r for r in 공 if F(r, "fcar") > 0], w0, h))
    찍기("이름에 '작은도서관' 뺌", 잰다([r for r in 공 if "작은도서관" not in r["lbrryNm"]], w0, h))
    찍기("직원도 0 인 관 뺌", 잰다([r for r in 공 if F(r, "empCnnmCnt") > 0], w0, h))
    찍기("조례로 달리 정한 5개 시도 뺌", 잰다([r for r in 공 if r["sggCd"][:2] not in ("26", "30", "51", "47", "50")], w0, h))
    찍기("지자체만", 잰다([r for r in 공 if r["lbrryFndnMnbdNm"] == "지자체"], w0, h))
    찍기("교육청만", 잰다([r for r in 공 if r["lbrryFndnMnbdNm"] == "교육청"], w0, h))
    for lo, hi in ((0, 660), (660, 1500), (1500, 3000), (3000, 5000), (5000, 1e9)):
        찍기(f"연면적 {lo}~{hi}", 잰다([r for r in 공 if lo <= F(r, "fcar") < hi], w0, h))
    print("== 비슷한 도시 14곳(국공립, 큰 비율부터)")
    시 = defaultdict(list)
    for r in 공:
        c = r["sggCd"][:5]; n = 시이름.get(c) or 시이름.get(c[:4] + "0", "")
        if r["sggCd"][:2] in ("41", "43", "44", "48", "52") and n.endswith("시") and n[:-1] in 비교14: 시[n[:-1]].append(r)
    for 면n in 면적:
        for 사n in ("현원", "정원"):
            z = sorted(((잰다(v, 면적[면n], 사람[사n])["비율"], k, len(v)) for k, v in 시.items()), reverse=True)
            print(면n, 사n, len(z), [k for _, k, _ in z].index("부천") + 1, [(k, n, round(x, 1)) for x, k, n in z])
    if SVC:  # 비공개 — 화면에만
        key = lambda n: re.sub(r"\s", "", n)
        S = defaultdict(list)
        for x in csv.DictReader(open(SVC, encoding="utf-8-sig")):
            if x["실적연도"] == "2023":
                v = x["서비스면적(㎡)"].replace(",", ""); S[key(x["도서관명"]), x["연면적(㎡)"].replace(",", "")].append(float(v) if v else None)
        S2 = {(k, round(float(a or 0))): v for (k, a), v in S.items()}
        def 서(r):
            v = S2.get((key(r["lbrryNm"]), round(F(r, "fcar"))))
            return v[0] if v and len(v) == 1 else None
        붙 = [r for r in 공 if 서(r)]
        print("[비공개] 붙은 관", len(붙), "/", len(공), "부천", sum(1 for r in 부천 if 서(r)), "서비스/연면적", sum(map(서, 붙)) / sum(F(r, "fcar") for r in 붙))
        for n, rows in (("전국", 붙), ("부천", [r for r in 부천 if 서(r)])):
            for 사n, 사 in 사람.items():
                찍기(f"[비공개] {n} 서비스면적 {사n}", 잰다(rows, 서, 사)); 찍기(f"   같은 관 연면적 {사n}", 잰다(rows, w0, 사))
