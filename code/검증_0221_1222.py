"""검증원 2026-12-22 02:21 바퀴: C040-02, C014-20, C041-02 를 원천에서 처음부터 다시 계산.
연구원 코드는 보지 않음. 자료 폴더는 환경변수 DATA_ROOT(기본: 이 저장소의 부모 폴더).
쓰는 법: python3 code/검증_0221_1222.py [c040|c014|c041]
"""
import csv, gzip, json, os, sys

ROOT = os.environ.get("DATA_ROOT", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
STD = os.path.join(ROOT, "culture-standard/data/lbrry/latest.csv.gz")


def std_rows():
    return list(csv.DictReader(gzip.open(STD, "rt", encoding="utf-8-sig")))


# ---------------- C040-02 ----------------
def c040():
    d = json.load(open(os.path.join(ROOT, "gov-lib-data/data/subway_timetable/bucheon.json"), encoding="utf-8"))
    total = sum(len(t) for l in d["lines"].values() for dd in l["days"].values() for t in dd.values())
    print("열차 운행 수", total)
    libs = [x for x in std_rows() if x["SIGNGU_NM"] == "부천시" and x["LBRRY_SE"] == "작은도서관"
            and x["OPER_INSTITUTION_NM"] == "경기도 부천시청" and ("지하" in x["RDNMADR"] or "역(" in x["RDNMADR"])]
    for x in libs:
        print(" 관:", x["LBRRY_NM"], x["WEEKDAY_OPER_OPEN_HHMM"], x["WEEKDAY_OPER_COLSE_HHMM"], x["CLOSE_DAY"])

    def stops(line, st, day):
        L = d["lines"][line]
        si = L["stations"].index(st)
        out = {}
        for dr, trains in L["days"][day].items():
            ts = []
            for tr in trains:
                seq = tr[3]
                for k, (i, a, dep) in enumerate(seq):
                    if i != si:
                        continue
                    if a >= 0:
                        t = a
                    elif k == 0:
                        t = dep
                    else:
                        continue  # 통과
                    if t < 3 * 3600:
                        t += 86400
                    ts.append(t)
            out[dr] = ts
        return out

    # C040-01 일부 재현(정의 확인용)
    for line, st in [("1", "부천"), ("1", "소사"), ("1", "송내"), ("7", "상동")]:
        s = stops(line, st, "1")
        print(" 평일 양방향", st, sum(len(v) for v in s.values()))
    H = lambda h, m=0: h * 3600 + m * 60
    for line, st in [("7", "상동"), ("7", "신중동"), ("1", "소사")]:
        for day in ["1", "2", "3"]:
            s = stops(line, st, day)
            allt = s["1"] + s["2"]
            inn = [t for t in allt if H(11) <= t < H(20)]
            down = [t for t in s["2"] if H(11) <= t < H(20)]
            ev = [t for t in allt if H(20) <= t < H(22)]
            if day == "1":
                print(f" {st} 평일: 11~20 {len(inn)}/{len(allt)} ({100*len(inn)/len(allt):.1f}%), 하행 {len(down)}/{len(s['2'])}, 20~22 {len(ev)}")
            else:
                print(f" {st} 요일{day}: 정차 {len(allt)} (도서관 휴관이라 열려 있는 동안 0)")


# ---------------- C014-20 ----------------
# 자료실판: 연구원 코드(BCL_WK)를 보지 않고, 주장 C032-01·C032-04 문장에 적힌 "평일 20시에 여는 관" 명단으로 세움.
#   월휴관 3관(원미·별빛마루·수주) + 금휴관 5관(오정·꿈여울·한울빛·송내·상동)이 화~목 20시에 엶(8관), 그 밖 8관은 20시 전에 닫음.
BCL_OPEN20 = {"원미도서관": "월", "별빛마루도서관": "월", "수주도서관": "월",
              "오정도서관": "금", "꿈여울도서관": "금", "한울빛도서관": "금", "송내도서관": "금", "상동도서관": "금"}
DAYS = ["월", "화", "수", "목", "금"]


def c014():
    import numpy as np
    import shapely
    from shapely.geometry import shape
    from pyproj import Transformer
    geo = os.environ.get("HJD_GEOJSON")  # vuski/admdongkor ver20261001 HangJeongDong_ver20261001.geojson
    pop = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "gov-lib-data/data/sgis/emd_2025.csv"), encoding="utf-8-sig")):
        if r["시군구"].startswith("부천시"):
            pop[r["행정구역코드"]] = int(r["인구"])
    tr = Transformer.from_crs("EPSG:4326", "EPSG:5179", always_xy=True)
    gj = json.load(open(geo, encoding="utf-8"))
    polys = {}
    for f in gj["features"]:
        c = f["properties"]["adm_cd"]
        if c in pop:
            g = shapely.transform(shape(f["geometry"]), lambda a: np.column_stack(tr.transform(a[:, 0], a[:, 1])))
            polys[c] = g
    codes = sorted(polys)
    print("동", len(codes), "/", len(pop), "인구 합", sum(pop.values()))
    libs = [x for x in std_rows() if x["LBRRY_SE"] == "공공도서관" and x["RDNMADR"].startswith("경기도 부천시")]
    print("관", len(libs))

    def closed(x):
        head = x["CLOSE_DAY"].split("국가지정공휴일")[0]
        return {t for t in head.split("+") if len(t) == 1}

    def hm(s):
        h, m = s.split(":")
        return int(h) * 60 + int(m)

    open_sets = {"열람실판": {}, "자료실판": {}}
    for D in DAYS:
        open_sets["열람실판"][D] = [x for x in libs if D not in closed(x)
                                  and hm(x["WEEKDAY_OPER_OPEN_HHMM"]) <= 1200 < hm(x["WEEKDAY_OPER_COLSE_HHMM"])]
        open_sets["자료실판"][D] = [x for x in libs if x["LBRRY_NM"] in BCL_OPEN20 and BCL_OPEN20[x["LBRRY_NM"]] != D]
    # 후보점
    union = shapely.union_all([polys[c] for c in codes])
    minx, miny, maxx, maxy = union.bounds
    xs = np.arange(np.floor(minx / 50) * 50, maxx + 50, 50)
    ys = np.arange(np.floor(miny / 50) * 50, maxy + 50, 50)
    X, Y = np.meshgrid(xs, ys)
    P = shapely.points(X.ravel(), Y.ravel())
    inside = np.zeros(len(P), bool)
    home = np.full(len(P), -1)
    for i, c in enumerate(codes):
        m = shapely.contains(polys[c], P)
        home[m] = i
        inside |= m
    P = P[inside]; home = home[inside]
    print("후보점", len(P))
    # 점-동 거리
    Dm = np.column_stack([shapely.distance(polys[c], P) for c in codes])  # (n점, 37)
    popv = np.array([pop[c] for c in codes])
    for ver in ["열람실판", "자료실판"]:
        worst_none = {}
        per_day = []
        for D in DAYS:
            lp = shapely.points([tr.transform(float(x["LONGITUDE"]), float(x["LATITUDE"])) for x in open_sets[ver][D]]) if open_sets[ver][D] else []
            U = np.array([all(polys[c].distance(q) > 1500 for q in lp) for c in codes])
            worst_none[D] = int(popv[U].sum())
            per_day.append(((Dm > 1500) & U[None, :]) @ popv)
            print(f"  {ver} {D} 여는 관 {len(lp)}  하한 {worst_none[D]:,}")
        A = np.column_stack(per_day)
        worst = A.max(1)
        best = worst.min()
        idx = np.where(worst == best)[0]
        from collections import Counter
        cnt = Counter(codes[home[i]] for i in idx)
        names = {r["행정구역코드"]: r["행정구역명"] for r in csv.DictReader(open(os.path.join(ROOT, "gov-lib-data/data/sgis/emd_2025.csv"), encoding="utf-8-sig"))}
        days_of = Counter(DAYS[int(np.argmax(A[i]))] for i in idx)
        dayvals = {DAYS[j]: sorted(set(int(A[i, j]) for i in idx)) for j in range(5)}
        print(f"{ver}: 없음 가장 나쁜 날 {max(worst_none.values()):,} ({max(worst_none, key=worst_none.get)}), 한 점 더한 최소 {int(best):,}, 점 {len(idx)}개, 동 {[(names[c], n) for c, n in cnt.items()]}, 날별 값 {dayvals}")
        if ver == "열람실판":
            # 월요일에 남는 동(최솟값 점들 모두 같은지), 금요일 값 나눔
            lpm = shapely.points([tr.transform(float(x["LONGITUDE"]), float(x["LATITUDE"])) for x in open_sets[ver]["월"]])
            Um = np.array([all(polys[c].distance(q) > 1500 for q in lpm) for c in codes])
            left = {tuple(names[codes[k]] for k in range(len(codes)) if Um[k] and Dm[i, k] > 1500) for i in idx}
            print("   월 남는 동(최솟값 점들):", left)
            print("   금 값 나눔:", Counter(int(A[i, 4]) for i in idx))


# ---------------- C041-02 ----------------
def c041():
    import re
    from collections import Counter
    std = std_rows()
    rr = list(csv.DictReader(open(os.path.join(ROOT, "gov-lib-data/data/reading-rooms/list.csv"), encoding="utf-8-sig")))
    print("표준", len(std), "열람실", len(rr))
    JN = {"전라남도", "광주광역시"}

    def sido_eq(a, b):
        return a == b or (a in JN and b == "전남광주통합특별시")

    def sgg_set(r):
        out = {r["sggNm"].strip()}
        parts = r["lclgvNm"].split()
        if len(parts) >= 2:
            out.add(parts[1])
        return out

    def nname(s):
        s = re.sub(r"\([^)]*\)", "", s)
        s = re.sub(r"\s+", "", s)
        return s[:-3] if s.endswith("도서관") else s

    def naddr(s):
        return re.sub(r"\s+", "", re.sub(r"\([^)]*\)", "", s or ""))

    def finish(pairs):
        cnt = Counter(j for j in pairs.values())
        return {i: j for i, j in pairs.items() if cnt[j] == 1}

    def strict():
        pairs = {}
        for i, r in enumerate(rr):
            c = [j for j, x in enumerate(std) if r["ctpvNm"] == x["CTPRVN_NM"] and r["sggNm"] == x["SIGNGU_NM"] and r["pblibNm"] == x["LBRRY_NM"]]
            if len(c) == 1:
                pairs[i] = c[0]
        return finish(pairs)

    def region(r):
        ss = sgg_set(r)
        return [j for j, x in enumerate(std) if sido_eq(r["ctpvNm"], x["CTPRVN_NM"]) and x["SIGNGU_NM"] in ss]

    def norm():
        pairs = {}
        for i, r in enumerate(rr):
            c = [j for j in region(r) if nname(std[j]["LBRRY_NM"]) == nname(r["pblibNm"])]
            if len(c) == 1:
                pairs[i] = c[0]
        return finish(pairs)

    def loose(base, excl_used):
        pairs = dict(base)
        used = set(base.values())
        for i, r in enumerate(rr):
            if i in base:
                continue
            reg = [j for j in region(r) if not (excl_used and j in used)]
            a = naddr(r["pblibRoadNmAddr"])
            c = [j for j in reg if a and naddr(std[j]["RDNMADR"]) == a]
            if not c:
                n = nname(r["pblibNm"])
                c = [j for j in reg if len(n) >= 3 and len(nname(std[j]["LBRRY_NM"])) >= 3
                     and (n in nname(std[j]["LBRRY_NM"]) or nname(std[j]["LBRRY_NM"]) in n)]
            if len(c) == 1:
                pairs[i] = c[0]
        return finish(pairs)

    def smin(v):
        v = (v or "").strip()
        if not v or v == "00:00" or "운영" in v:
            return None
        h, m = v.split(":")[:2]
        return int(h) * 60 + int(m)

    def rmin(v):
        v = (v or "").strip()
        if not v or "운영" in v or not v[:4].isdigit():
            return None
        x = int(v[:2]) * 60 + int(v[2:4])
        return None if x == 0 else x

    def judge(pairs, t):
        c = Counter(); cl = Counter(); short_sameclose = 0
        for i, j in pairs.items():
            so, sc = smin(std[j]["WEEKDAY_OPER_OPEN_HHMM"]), smin(std[j]["WEEKDAY_OPER_COLSE_HHMM"])
            ro, rc = rmin(rr[i]["wkdyOperBgngTm"]), rmin(rr[i]["wkdyOperEndTm"])
            if None in (so, sc, ro, rc):
                c["모름"] += 1; continue
            if abs(so - ro) <= t and abs(sc - rc) <= t:
                k = "같음"
            elif so >= ro - t and sc <= rc + t:
                k = "짧음"
                if sc == rc:
                    short_sameclose += 1
            elif so <= ro + t and sc >= rc - t:
                k = "김"
            else:
                k = "엇갈림"
            c[k] += 1
            cl["같음" if sc == rc else ("이름" if sc < rc else "늦음")] += 1
        return dict(c), dict(cl), short_sameclose

    S, N = strict(), norm()
    for nm, pr in [("엄격", S), ("정규화", N)]:
        print(nm, len(pr), judge(pr, 0))
    for ex in [False, True]:
        L = loose(N, ex)
        print(f"느슨(판2 위에 덧붙임, 이미 쓴 표준줄 후보 제외={ex})", len(L), "0분", judge(L, 0), "30분", judge(L, 30)[0])


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "c040"
    globals()[what]()
