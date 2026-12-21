# 검증원(Opus 5.5) 2026-12-22 00시 바퀴 — 독립 재계산
# 연구원 스크립트를 보지 않고 주장 문장과 원천만으로 다시 계산한다.
# 자료 경로는 환경변수로: GLD(gov-lib-data), CS(culture-standard), ADM(vuski geojson 파일)
# 쓰는 법: python3 code/검증_0021_1222.py p014|p038|p035
import csv, gzip, json, os, sys
from collections import Counter, defaultdict

GLD = os.environ.get("GLD", "../gov-lib-data")
CS = os.environ.get("CS", "../culture-standard")
ADM = os.environ.get("ADM", "HangJeongDong_ver20261001.geojson")


def libs_bucheon():
    with gzip.open(os.path.join(CS, "data/lbrry/latest.csv.gz"), "rt", encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader(f)
                if r["LBRRY_SE"] == "공공도서관" and r["RDNMADR"].startswith("경기도 부천시")]


# ---------------- P014 ----------------
def p014():
    import numpy as np
    from pyproj import Transformer
    from shapely.geometry import shape, Point
    from shapely.ops import transform, unary_union
    from shapely import contains_xy
    from scipy.signal import fftconvolve

    tr = Transformer.from_crs(4326, 5179, always_xy=True)
    pop = {}
    with open(os.path.join(GLD, "data/sgis/emd_2025.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["시군구"].startswith("부천시"):
                pop[r["행정구역코드"]] = (r["행정구역명"], int(r["인구"]))
    gj = json.load(open(ADM, encoding="utf-8"))
    dongs = {}
    for ft in gj["features"]:
        c = ft["properties"]["adm_cd"]
        if c in pop:
            dongs[c] = transform(tr.transform, shape(ft["geometry"]))
    assert len(dongs) == 37, len(dongs)
    libs = [Point(tr.transform(float(r["LONGITUDE"]), float(r["LATITUDE"]))) for r in libs_bucheon()]
    assert len(libs) == 16
    print("37동 넓이 합 ㎢", round(sum(g.area for g in dongs.values()) / 1e6, 3))

    # --- C014-14: 기하 방식(다른 원 분할 수) + 10m 래스터 방식 두 가지 ---
    res = {}
    for T in (1500, 1000):
        cov = unary_union([p.buffer(T, quad_segs=512) for p in libs])
        low, up, est = [], [], 0.0
        rem = {}
        for c, g in dongs.items():
            nm, pp = pop[c]
            dmin = min(g.distance(p) for p in libs)
            r_ = g.difference(cov)
            rem[c] = r_
            if dmin > T:
                low.append(c)
            if r_.area > 1:
                up.append((c, r_.area))
            est += pp * r_.area / g.area
        res[T] = rem
        print(f"[C014-14 기하 q512] T={T}: 하한 {len(low)}동 {sum(pop[c][1] for c in low):,} {[pop[c][0] for c in low]}"
              f" · 상한 {len(up)}동 {sum(pop[c][1] for c,_ in up):,} {[(pop[c][0], round(a)) for c,a in up]}"
              f" · 추정 {est:,.0f} ({est/sum(p for _,p in pop.values())*100:.1f}%)")

    # 래스터: 5m 칸 중심이 동 안이고 가장 가까운 도서관 점까지 > T 인 칸의 넓이 비율
    minx, miny, maxx, maxy = unary_union(list(dongs.values())).bounds
    step = 5.0
    xs = np.arange(minx + step / 2, maxx, step)
    ys = np.arange(miny + step / 2, maxy, step)
    X, Y = np.meshgrid(xs, ys)
    L = np.array([[p.x, p.y] for p in libs])
    D = np.full(X.shape, np.inf)
    for lx, ly in L:
        D = np.minimum(D, np.hypot(X - lx, Y - ly))
    code_grid = np.full(X.shape, -1, dtype=int)
    codes = list(dongs)
    for i, c in enumerate(codes):
        code_grid[contains_xy(dongs[c], X, Y)] = i
    total = sum(p for _, p in pop.values())
    for T in (1500, 1000):
        est = 0.0
        ups = []
        for i, c in enumerate(codes):
            m = code_grid == i
            n = m.sum()
            k = (m & (D > T)).sum()
            est += pop[c][1] * k / n
            if k:
                ups.append(pop[c][0])
        print(f"[C014-14 래스터 5m] T={T}: 추정 {est:,.0f} ({est/total*100:.1f}%), 칸이 남은 동 {len(ups)}")

    # --- C014-17: FFT 원판 합성곱으로 최적 중심 (10m 칸) ---
    step = 10.0
    xs = np.arange(minx - 2000 + step / 2, maxx + 2000, step)
    ys = np.arange(miny - 2000 + step / 2, maxy + 2000, step)
    X, Y = np.meshgrid(xs, ys)
    dong_idx = np.full(X.shape, -1, dtype=int)
    for i, c in enumerate(codes):
        dong_idx[contains_xy(dongs[c], X, Y)] = i
    inside = dong_idx >= 0
    D = np.full(X.shape, np.inf)
    for lx, ly in L:
        D = np.minimum(D, np.hypot(X - lx, Y - ly))
    dens = np.zeros(len(codes))
    for i, c in enumerate(codes):
        dens[i] = pop[c][1] / dongs[c].area
    for T in (1500, 1000):
        rmask = inside & (D > T)
        val = np.where(rmask, dens[np.clip(dong_idx, 0, None)] * step * step, 0.0)
        remaining = val.sum()
        r = int(T / step)
        ky, kx = np.mgrid[-r:r + 1, -r:r + 1]
        K = ((kx * step) ** 2 + (ky * step) ** 2 <= T * T).astype(float)
        for k in (1, 2):
            S = fftconvolve(val, K, mode="same")
            S[~inside] = -1
            j = np.unravel_index(np.argmax(S), S.shape)
            best = S[j]
            cx, cy = X[j], Y[j]
            disk = (X - cx) ** 2 + (Y - cy) ** 2 <= T * T
            per = Counter()
            for i in np.unique(dong_idx[disk & rmask]):
                per[pop[codes[i]][0]] = val[disk & rmask & (dong_idx == i)].sum()
            near99 = sorted({pop[codes[i]][0] for i in np.unique(dong_idx[(S >= 0.99 * best) & inside])})
            remaining -= best
            val[disk] = 0
            print(f"[C014-17 FFT 10m] T={T} {k}곳째: 중심 동 {pop[codes[dong_idx[j]]][0]}, 덮음 {best:,.0f}, "
                  f"남음 {remaining:,.0f}, 동별 {[(a, round(b)) for a,b in per.most_common()]}, 최선 99%+ 중심이 든 동 {near99}")


# ---------------- P038 ----------------
def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def dedup(rows):
    cnt = Counter(r["SCHUL_CODE"] for r in rows)
    out, dropped = [], 0
    for r in rows:
        if cnt[r["SCHUL_CODE"]] > 1 and r.get("시군구코드_조회", "") == "41590":
            dropped += 1
            continue
        out.append(r)
    return out, cnt


def p038():
    base = os.path.join(GLD, "data/schoollib")
    lv = ["초등", "중학교", "고등학교"]
    sets = {}
    for y in ("2024", "2025", "2026"):
        for l in lv:
            s = None
            for t in ("운영현황", "이용현황"):
                rows = read_csv(os.path.join(base, y, f"{l}_{t}.csv"))
                cnt = Counter(r["SCHUL_CODE"] for r in rows)
                dups = [c for c, n in cnt.items() if n > 1]
                if y == "2024" or dups:
                    out, _ = dedup(rows)
                    if dups:
                        g = defaultdict(list)
                        for r in rows:
                            if cnt[r["SCHUL_CODE"]] > 1:
                                g[r["SCHUL_CODE"]].append(r)
                        sgg = Counter(tuple(sorted(x.get("시군구코드_조회", "") == "41590" for x in v)) for v in g.values())
                        print(f"{y} {l} {t}: 줄 {len(rows)}, 중복 코드 {len(dups)}, 남는 줄 {len(rows)-len(cnt)}, 41590 짝 {dict(sgg)}, 제거 후 {len(out)}, 고유 {len(cnt)}")
                codes = set(cnt)
                s = codes if s is None else s & codes
            sets[(y, l)] = s
    allc = defaultdict(set)
    for (y, l), s in sets.items():
        for c in s:
            allc[c].add(l)
    panel = {}
    for l in lv:
        p = sets[("2024", l)] & sets[("2025", l)] & sets[("2026", l)]
        panel[l] = p
    tot = set().union(*panel.values())
    print("패널", len(tot), {l: len(p) for l, p in panel.items()})
    # 학교급이 바뀐 코드: 여러 해에 걸쳐 둘 이상 학교급 파일에 나온 코드(두 표 모두에 있는 것 기준)
    multi = [c for c, s in allc.items() if len(s) > 1]
    print("두 학교급 이상에 나온 코드", len(multi))
    # 연구원 명단과 차집합
    lp = os.environ.get("PANEL_LIST")
    if lp and os.path.exists(lp):
        rows = read_csv(lp)
        col = [k for k in rows[0] if "CODE" in k.upper() or "코드" in k][0]
        theirs = {r[col] for r in rows}
        print("명단 줄", len(theirs), "내 것-명단", sorted(tot - theirs)[:10], len(tot - theirs),
              "명단-내 것", sorted(theirs - tot)[:10], len(theirs - tot))


# ---------------- P035 ----------------
def p035():
    with gzip.open(os.path.join(CS, "data/lbrry/latest.csv.gz"), "rt", encoding="utf-8-sig") as f:
        L = [r for r in csv.DictReader(f) if r["LBRRY_SE"] == "공공도서관" and "부천" in r["SIGNGU_NM"]]
    print("부천 공공(SIGNGU_NM)", len(L))
    B = read_csv(os.path.join(GLD, "data/building/library_building.csv"))
    print("building 열", list(B[0].keys()))
    bb = [b for b in B if "부천" in json.dumps(b, ensure_ascii=False)]
    for b in bb:
        print({k: v for k, v in b.items() if v})



# ---------------- P008 (원천 비공개: 건수만 출력) ----------------
def p008():
    import re, glob, itertools
    WW = os.environ.get("WW", "evidence/web-watch")
    rows = []  # (파일, 칸, 날짜, 제목, 주소)
    for fn in sorted(glob.glob(os.path.join(WW, "kr-*.md"))):
        sec = None
        for line in open(fn, encoding="utf-8"):
            if line.startswith("## "):
                sec = re.sub(r"\s*\(\d+건\)\s*$", "", line[3:].strip())
                continue
            m = re.match(r"\| (\d{4}-\d\d-\d\d) \| \[(.*)\]\((.*?)\) \|", line)
            if m and sec:
                rows.append((os.path.basename(fn), sec, m.group(1), m.group(2), m.group(3)))
    secs = sorted({r[1] for r in rows if "부천" in r[1]})
    print("부천 칸", secs)
    kw = {"자원봉사": "자원봉사", "동아리": "동아리", "서포터": "서포터"}
    files = sorted({r[0] for r in rows})
    sec_sets = {
        "공지만": [s for s in secs if "공지" in s and "부천시립" in s],
        "공지+작은": [s for s in secs if ("공지" in s and "부천시립" in s) or "공립작은" in s],
        "공지+독서+작은": [s for s in secs if "부천시립" in s and "강좌" not in s or "공립작은" in s],
        "시립전부+작은": [s for s in secs if "부천시립" in s or "공립작은" in s],
    }
    hits = []
    for (sn, ss), upto, (d0, d1), key in itertools.product(
            sec_sets.items(), [files[-1], "kr-2026-12-15.md"],
            [("2026-11-19", "2026-12-18"), ("0000", "9999"), ("2026-11-16", "2026-12-18")],
            ["url", "title", "none"]):
        sel = [r for r in rows if r[1] in ss and r[0] <= upto and d0 <= r[2] <= d1]
        if key == "url":
            sel = list({r[4]: r for r in sel}.values())
        elif key == "title":
            sel = list({(r[2], r[3]): r for r in sel}.values())
        k = {n: sum(w in r[3] for r in sel) for n, w in kw.items()}
        tag = f"{sn}|~{upto}|{d0}~{d1}|{key}"
        print(tag, len(sel), k)
        if len(sel) == 141:
            hits.append(tag)
    print("141 나오는 정의:", hits)


if __name__ == "__main__":
    {"p014": p014, "p038": p038, "p035": p035, "p008": p008}[sys.argv[1]]()
