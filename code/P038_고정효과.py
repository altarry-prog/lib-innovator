"""P038 둘째 바퀴 — 처치 정의 고정, 두 방향 고정효과(학교 묶음 표준오차), 짝지은 대조군, 가짜 처치 시험.

사용: SCHOOLLIB=<gov-lib-data>/data/schoollib python3 code/P038_고정효과.py
자료: 학교알리미 OpenAPI 학교도서관 현황(apiType 58), 출처표시 후 자유 이용.

미리 고정한 정의(계산 전에 적음)
- 표본: code/P038_패널.py 와 같은 패널(세 공시 모두 운영·이용에 있는 초·중·고 SCHUL_CODE, 2024 화성 중복은 41590 줄 버림)
  에서 ATPT_OFCDC_ORG_NM 에 '광주'·'전남'·'세종' 이 든 학교를 뺌(2024 수집 누락, C038-05).
  거름: 세 공시 모두 LYR_ALL_STDNT_FGR>=30, LBRRY_LN_DTA_FGR>0, 학생 수 2026/2024 가 0.7~1/0.7.
- 결과 y = LBRRY_LN_DTA_FGR / LYR_ALL_STDNT_FGR (학생 1인당 대출, 권).
- 사서 있음 D: 기본 = LBRRY_CRQFC_RET_STAFF_FGR >= 1. 민감도 = RET+UN >= 1(빈칸 0).
- 묶음(공시 2024,2025,2026 의 D): 생김 = (0,1,1), 계속 없음 = (0,0,0), 계속 있음 = (1,1,1), 없어짐 = (1,0,0). 그 밖(들쭉날쭉)은 이 비교에서 뺌.
- 정렬 A: 인력과 대출을 같은 공시로 봄 → 처치 전 = 2024, 처치 뒤 = 2025·2026.
  정렬 B: 대출 칸이 전년도 실적이라고 봄 → 처치 전 = 2024·2025, 처치 뒤 = 2026.
- (가) 두 방향 고정효과: y_it = a_i + d_t + b*Post_it, 생김+계속 없음 학교만(학교급마다). 학교 묶음 표준오차(CR1).
  (가') 모든 패널 학교, y_it = a_i + d_t + b*D_it (같은 공시 정렬), 학교 묶음 표준오차.
- (나) 짝짓기: 생김 학교마다 같은 학교급·같은 시도의 계속 없음 학교 중 (2024 y, log 학생 수)를 표준화한 거리로 가장 가까운 1곳(복원 추출).
  효과 = 평균[(처치 뒤 평균 − 처치 전 평균)_생김 − (같은 것)_짝]. 95% 구간 = 생김 학교 다시 뽑기 1,000번(난수 씨앗 38).
- (다) 가짜 처치: 계속 없음 학교만 두고, 그중 실제 생김 수만큼을 임의로 '가짜 생김'으로 뽑아 (나)와 같은 단순 차이(가짜 − 나머지)를 500번(씨앗 380).
"""
import os
import numpy as np
import pandas as pd

SRC = os.environ.get("SCHOOLLIB", "../gov-lib-data/data/schoollib")
YEARS = (2024, 2025, 2026)
KINDS = ("초등", "중학교", "고등학교")


def load(y, k, d):
    df = pd.read_csv(os.path.join(SRC, str(y), f"{k}_{d}.csv"), dtype=str, encoding="utf-8-sig")
    dup = df.SCHUL_CODE.duplicated(keep=False)
    df = df[~(dup & (df["시군구코드_조회"] == "41590"))].drop_duplicates("SCHUL_CODE")
    return df


def build():
    fr = []
    for y in YEARS:
        for k in KINDS:
            o = load(y, k, "운영현황")[["SCHUL_CODE", "ATPT_OFCDC_ORG_NM", "LBRRY_CRQFC_RET_STAFF_FGR", "LBRRY_CRQFC_UN_RET_STAFF_FGR"]]
            u = load(y, k, "이용현황")[["SCHUL_CODE", "LBRRY_LN_DTA_FGR", "LYR_ALL_STDNT_FGR"]]
            m = o.merge(u, on="SCHUL_CODE")
            m["year"], m["kind"] = y, k
            fr.append(m)
    df = pd.concat(fr, ignore_index=True)
    for c in ["LBRRY_CRQFC_RET_STAFF_FGR", "LBRRY_CRQFC_UN_RET_STAFF_FGR", "LBRRY_LN_DTA_FGR", "LYR_ALL_STDNT_FGR"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def cluster_ols(X, y, g):
    XtX_inv = np.linalg.pinv(X.T @ X)
    b = XtX_inv @ X.T @ y
    e = y - X @ b
    meat = np.zeros((X.shape[1], X.shape[1]))
    for gi in np.unique(g):
        s = g == gi
        sc = X[s].T @ e[s]
        meat += np.outer(sc, sc)
    G, n, k = len(np.unique(g)), len(y), X.shape[1]
    c = G / (G - 1) * (n - 1) / (n - k)
    V = c * XtX_inv @ meat @ XtX_inv
    return b, np.sqrt(np.diag(V))


def twfe(long, dcol):
    """학교·연도 고정효과를 학교 안 평균빼기로 없애고, 연도 더미 + 처치 칸 회귀. long: school, year, y, dcol"""
    d = long.copy()
    for yy in YEARS[1:]:
        d[f"t{yy}"] = (d.year == yy).astype(float)
    cols = [dcol] + [f"t{yy}" for yy in YEARS[1:]]
    W = d[cols + ["y"]] - d.groupby("school")[cols + ["y"]].transform("mean")
    X = W[cols].to_numpy(float)
    b, se = cluster_ols(X, W["y"].to_numpy(float), d.school.to_numpy())
    # 학교 평균빼기로 잃은 자유도 보정: 학교 수만큼 매개변수 더
    G = d.school.nunique(); n = len(d); k = len(cols)
    se = se * np.sqrt((n - k) / max(n - k - G, 1))
    return b[0], se[0]


def main():
    df = build()
    Y = df.pivot_table(index=["SCHUL_CODE", "kind"], columns="year", values=["LBRRY_LN_DTA_FGR", "LYR_ALL_STDNT_FGR", "LBRRY_CRQFC_RET_STAFF_FGR", "LBRRY_CRQFC_UN_RET_STAFF_FGR"], aggfunc="first")
    region = df.drop_duplicates("SCHUL_CODE").set_index("SCHUL_CODE").ATPT_OFCDC_ORG_NM
    stu, ln = Y["LYR_ALL_STDNT_FGR"], Y["LBRRY_LN_DTA_FGR"]
    full = stu.notna().all(axis=1) & ln.notna().all(axis=1)
    print("## 칸 값 분포(RET, 공시별, 패널 전)")
    for yy in YEARS:
        print(yy, df[df.year == yy].LBRRY_CRQFC_RET_STAFF_FGR.value_counts(dropna=False).sort_index().to_dict())
    P = Y[full].copy()
    reg = P.index.get_level_values(0).map(region)
    print(f"\n패널(세 해 모두 있음): {len(P)}")
    excl = pd.Series(reg, index=P.index).fillna("").str.contains("광주|전남|세종")
    print(f"광주·전남·세종 뺌: {excl.sum()}곳")
    ok = (~excl) & (stu[full].min(axis=1) >= 30) & (ln[full].min(axis=1) > 0) & (stu[full][2026] / stu[full][2024]).between(0.7, 1 / 0.7)
    P = P[ok]
    print(f"거름 뒤 분석 표본: {len(P)}")
    y = P["LBRRY_LN_DTA_FGR"] / P["LYR_ALL_STDNT_FGR"]
    kind = pd.Series(P.index.get_level_values(1), index=P.index)
    sido = pd.Series(P.index.get_level_values(0).map(region), index=P.index)
    ret = P["LBRRY_CRQFC_RET_STAFF_FGR"]
    un = P["LBRRY_CRQFC_UN_RET_STAFF_FGR"].fillna(0)
    Ds = {"엄격(RET>=1)": (ret >= 1).astype(int), "넓은(RET+UN>=1)": ((ret.fillna(0) + un) >= 1).astype(int)}
    rng = np.random.default_rng(38)
    out = []
    for dname, D in Ds.items():
        pat = D[2024].astype(str) + D[2025].astype(str) + D[2026].astype(str)
        grp = pat.map({"011": "생김", "000": "계속 없음", "111": "계속 있음", "100": "없어짐"}).fillna("기타")
        print(f"\n### {dname} 묶음 수")
        print(pd.crosstab(kind, grp).to_string())
        for kd in KINDS:
            sk = kind.eq(kd)
            # (가') 모든 학교 TWFE, 같은 공시 정렬
            long = pd.DataFrame({"school": np.repeat(np.arange(sk.sum()), 3), "year": np.tile(YEARS, sk.sum()),
                                 "y": y[sk].to_numpy().ravel(), "D": D[sk].to_numpy().ravel()})
            b, se = twfe(long, "D")
            out.append(dict(판=dname, 학교급=kd, 방법="가' 전체 TWFE(D_it)", 정렬="A", n_처치=int(sk.sum()), n_대조=None, 효과=b, 하한=b - 1.96 * se, 상한=b + 1.96 * se))
            for tr_lab, ctrl_lab, tr_pat in (("생김", "계속 없음", (0, 1, 1)), ("없어짐", "계속 있음", (1, 0, 0))):
                st, sc = sk & grp.eq(tr_lab), sk & grp.eq(ctrl_lab)
                if st.sum() < 10:
                    continue
                for al, pre, post in (("A", [2024], [2025, 2026]), ("B", [2024, 2025], [2026])):
                    # (가) TWFE 생김+대조
                    ss = st | sc
                    yy_ = y[ss].to_numpy(); n = ss.sum()
                    post_ind = np.array([1.0 if t in post else 0.0 for t in YEARS])
                    long = pd.DataFrame({"school": np.repeat(np.arange(n), 3), "year": np.tile(YEARS, n),
                                         "y": yy_.ravel(), "Post": (np.outer(st[ss].to_numpy().astype(float), post_ind)).ravel()})
                    b, se = twfe(long, "Post")
                    out.append(dict(판=dname, 학교급=kd, 방법=f"가 TWFE {tr_lab} vs {ctrl_lab}", 정렬=al, n_처치=int(st.sum()), n_대조=int(sc.sum()), 효과=b, 하한=b - 1.96 * se, 상한=b + 1.96 * se))
                    # (나) 짝짓기
                    dy = y[post].mean(axis=1) - y[pre].mean(axis=1)
                    z0 = pd.DataFrame({"y0": y[2024], "ls": np.log(P["LYR_ALL_STDNT_FGR"][2024])})
                    z = (z0 - z0[sk].mean()) / z0[sk].std()
                    T = st[st].index
                    diffs, miss = [], 0
                    for i in T:
                        cand = sc & sido.eq(sido[i])
                        if cand.sum() == 0:
                            miss += 1; continue
                        dist = ((z[cand] - z.loc[i]) ** 2).sum(axis=1)
                        j = dist.idxmin()
                        diffs.append(dy[i] - dy[j])
                    diffs = np.array(diffs)
                    bs = [rng.choice(diffs, len(diffs)).mean() for _ in range(1000)]
                    out.append(dict(판=dname, 학교급=kd, 방법=f"나 짝짓기 {tr_lab} vs {ctrl_lab}", 정렬=al, n_처치=len(diffs), n_대조=None, 효과=diffs.mean(), 하한=np.percentile(bs, 2.5), 상한=np.percentile(bs, 97.5)))
                    # 짝 맞춘 뒤 처치 전 균형
                    if tr_lab == "생김" and al == "A" and dname.startswith("엄격"):
                        print(f"  {kd} 처치 전 2024 y 평균: 생김 {y[2024][st].mean():.2f}, 계속 없음 전체 {y[2024][sc].mean():.2f}, 짝 못 찾음 {miss}")
                    # (다) 가짜 처치: 대조군 안에서
                    if tr_lab == "생김":
                        dyc = dy[sc].to_numpy(); m = st.sum()
                        rng2 = np.random.default_rng(380)
                        pl = []
                        for _ in range(500):
                            idx = rng2.permutation(len(dyc))
                            pl.append(dyc[idx[:m]].mean() - dyc[idx[m:]].mean())
                        pl = np.array(pl)
                        naive = dy[st].mean() - dyc.mean()
                        p = (np.abs(pl) >= abs(naive)).mean()
                        out.append(dict(판=dname, 학교급=kd, 방법="다 가짜 처치(계속 없음 안)", 정렬=al, n_처치=int(m), n_대조=int(sc.sum() - m), 효과=pl.mean(), 하한=np.percentile(pl, 2.5), 상한=np.percentile(pl, 97.5),
                                        메모=f"실제 단순차 {naive:.2f}, 가짜 분포에서 |값|이 그 이상인 비율 {p:.3f}"))
    R = pd.DataFrame(out)
    for c in ["효과", "하한", "상한"]:
        R[c] = R[c].round(2)
    pd.set_option("display.width", 250)
    print(R.to_string(index=False))
    o = os.environ.get("OUT")
    if o:
        R.to_csv(o, index=False)


if __name__ == "__main__":
    main()
