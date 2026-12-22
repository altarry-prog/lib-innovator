# 주의(2026-12-22): 이 코드는 총람 옛 판(커밋 56124fd, 금액 천원)에 맞춰 짰다.
# 지금 판은 금액이 원 단위라 그대로 돌리면 1,000배 틀린다 — 옛 판으로 고정해 돌릴 것
"""P036: 총람(2023 실적) 투입 대비 실적 — 비슷한 도시 14곳 중 부천의 자리.

실행: python3 code/P036_efficiency.py <자료>/gov-lib-data/data
출력: 표준출력 + lab/board/P036/지표표_2321.csv
원천: data/chongram-lib/list.csv (문화기반시설총람 공공도서관, crtrYr=2023, pblshYr=2024, 공공누리 1유형)
      data/population/by_sigungu_202312.csv, by_sigungu_202512.csv (행안부 주민등록, 제한 없음·출처 표시)
"""
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import csv, sys, os
from collections import defaultdict

D = sys.argv[1] if len(sys.argv) > 1 else _os.path.join(LAB_DATA, "gov-lib-data/data")
OUT = os.path.join(os.path.dirname(__file__), "..", "lab", "board", "P036", "지표표_2321.csv")
METRO = ("특별시", "광역시")


def num(v):
    v = (v or "").strip()
    if v == "":
        return None
    return float(v)


def load_pop(ym):
    rows = list(csv.DictReader(open(f"{D}/population/by_sigungu_{ym}.csv", encoding="utf-8-sig")))
    code2city, pop_city, has_gu = {}, defaultdict(int), set()
    for r in rows:
        sido, sgg, code = r["시도"], r["시군구"], r["행정기관코드"][:5]
        city = (sgg or sido).split()[0]
        code2city[code] = (sido, city)
        if " " in sgg:
            has_gu.add((sido, city))
    for r in rows:  # 구가 있는 시는 구 합, 없으면 시 줄 (시 총계 줄과 구 줄 이중 계산 방지)
        sido, sgg = r["시도"], r["시군구"]
        city = (sgg or sido).split()[0]
        if (sido, city) in has_gu and " " not in sgg:
            continue
        pop_city[(sido, city)] += int(r["총인구"])
    return code2city, pop_city


def is_general_city(key):
    sido, city = key
    return city.endswith("시") and not sido.endswith(METRO) and sido != "세종특별자치시" and sido != "제주특별자치도"


def group(pop, lo=500000, hi=1000000):
    return sorted([k for k, v in pop.items() if is_general_city(k) and lo <= v < hi])


def main():
    lib = list(csv.DictReader(open(f"{D}/chongram-lib/list.csv", encoding="utf-8-sig")))
    c23, p23 = load_pop("202312")
    c25, p25 = load_pop("202512")
    code2city = {**c23, **c25}
    F = ["utlzBkCnt", "ctmrCnt", "bgtAmt", "lbctCt", "operBgtDataPhct", "operBgtEtcOpct",
         "lbrjCnnmCnt", "empCnnmCnt", "fcar", "clctnBkDataCnt"]

    # 1. 칸 점검
    print("행 수", len(lib), "crtrYr", {r["crtrYr"] for r in lib}, "pblshYr", {r["pblshYr"] for r in lib})
    for f in F:
        vals = [num(r[f]) for r in lib]
        print(f"  {f}: 빈칸 {sum(v is None for v in vals)}, 0 {sum(v == 0 for v in vals)}, 합 {sum(v or 0 for v in vals):,.1f}")
    mism = [r["lbrryNm"] for r in lib if all(num(r[k]) is not None for k in ("bgtAmt", "lbctCt", "operBgtDataPhct", "operBgtEtcOpct"))
            and abs(num(r["bgtAmt"]) - num(r["lbctCt"]) - num(r["operBgtDataPhct"]) - num(r["operBgtEtcOpct"])) > 1]
    print("예산=인건비+자료구입비+기타운영비 안 맞는 행", len(mism))
    half = sum(1 for r in lib if num(r["lbrjCnnmCnt"]) and num(r["lbrjCnnmCnt"]) % 1)
    print("사서 현원이 정수가 아닌 행", half)
    ids = defaultdict(list)
    for r in lib:
        ids[r["instId"]].append(r["lbrryNm"])
    print("instId 겹침", {k: v for k, v in ids.items() if len(v) > 1})
    unmapped = [r for r in lib if r["sggCd"][:5] not in code2city]
    print("시군구 코드 못 붙인 행", len(unmapped), sorted({r["sggCd"] for r in unmapped}))

    # 2. 시로 합치기 (범위: all=지자체+교육청+사립, lg=지자체만)
    agg = {s: defaultdict(lambda: defaultdict(float)) for s in ("all", "lg")}
    for r in lib:
        key = code2city.get(r["sggCd"][:5])
        if not key:
            continue
        scopes = ["all"] + (["lg"] if r["lbrryFndnMnbdNm"] == "지자체" else [])
        for s in scopes:
            a = agg[s][key]
            a["n"] += 1
            for f in F:
                a[f] += num(r[f]) or 0

    def metrics(a, pop):
        g = lambda x, y: (x / y) if y else None
        return {
            "대출/예산_넓은(권/백만원)": g(a["utlzBkCnt"], a["bgtAmt"] / 1000),
            "대출/예산_엄격_인건비뺌(권/백만원)": g(a["utlzBkCnt"], (a["bgtAmt"] - a["lbctCt"]) / 1000),
            "대출/사서현원(권/명)": g(a["utlzBkCnt"], a["lbrjCnnmCnt"]),
            "대출/직원현원(권/명)": g(a["utlzBkCnt"], a["empCnnmCnt"]),
            "이용자/연면적(명/㎡)": g(a["ctmrCnt"], a["fcar"]),
            "1인당대출(권,2023-12인구)": g(a["utlzBkCnt"], pop),
        }

    grp = group(p25)  # P003 규칙: 2025-12 인구 50만~100만 미만 일반시
    grp23 = group(p23)
    print("비교군(202512 기준)", len(grp), [c for _, c in grp])
    print("202312 기준이면", len(grp23), "빠짐", [c for _, c in grp if (_, c) not in grp23], "더해짐", [c for _, c in grp23 if (_, c) not in grp])
    out = []
    for s in ("all", "lg"):
        for gname, G in (("g25", grp), ("g23", grp23)):
            table = {k: metrics(agg[s][k], p23[k]) for k in G}
            names = list(next(iter(table.values())).keys())
            print(f"\n== 범위 {s} / 비교군 {gname} ({len(G)}곳) ==")
            bk = ("경기도", "부천시")
            for m in names:
                order = sorted(G, key=lambda k: -table[k][m])
                i = order.index(bk)
                v = table[bk][m]
                up = table[order[i - 1]][m] if i > 0 else None
                dn = table[order[i + 1]][m] if i + 1 < len(order) else None
                gap_up = (up / v - 1) * 100 if up else None
                gap_dn = (1 - dn / v) * 100 if dn else None
                med = sorted(table[k][m] for k in G)[len(G) // 2] if len(G) % 2 else sum(sorted(table[k][m] for k in G)[len(G)//2-1:len(G)//2+1]) / 2
                print(f"  {m}: 부천 {v:,.3f} {i+1}/{len(G)}위 | 위 {order[i-1][1] if i else '-'} {'' if gap_up is None else f'+{gap_up:.1f}%'} | 아래 {order[i+1][1] if dn else '-'} {'' if gap_dn is None else f'-{gap_dn:.1f}%'} | 중앙값 {med:,.3f}")
                for k in order:
                    out.append([s, gname, m, k[1], agg[s][k]["n"], p23[k], round(table[k][m], 4), order.index(k) + 1])
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["범위", "비교군", "지표", "시", "도서관수", "인구202312", "값", "순위"])
        w.writerows(out)
    # 부천 원값
    a = agg["all"][("경기도", "부천시")]
    print("\n부천(전체) 합:", {k: round(v, 1) for k, v in a.items()}, "인구202312", p23[("경기도", "부천시")])


if __name__ == "__main__":
    main()
