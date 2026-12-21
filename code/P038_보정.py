"""P038 셋째 바퀴 — 여러 번 비교 보정, 시도 안 순열 검정, 대칭(0→1 vs 1→0), 해마다 따로(사전 추세), 규모 민감도, 공공도서관 적은 곳 나눔.

사용: SCHOOLLIB=<gov-lib-data>/data/schoollib UNIFIED=<gov-lib-data>/data/unified/by_sigungu.csv OUT=<폴더> python3 code/P038_보정.py
자료: 학교알리미 OpenAPI 학교도서관 현황(apiType 58, 출처표시 후 자유 이용),
      국가도서관통계 공공도서관 수(by_sigungu.csv 자료id=libsta, 2024년 실적), 행정안전부 주민등록 인구(자료id=population 총인구, 202610).

미리 고정한 정의
- 표본: code/P038_고정효과.py 와 같음(C038-06, 8,913곳: 세 공시 모두 있음, 광주·전남·세종 뺌, 학생>=30, 대출>0, 학생 2026/2024 0.7~1/0.7).
- D = LBRRY_CRQFC_RET_STAFF_FGR >= 1 (빈칸 0).
- 해마다 따로 2×2 이중차분(학교마다 한 줄 = 변화량이라 학교 묶음은 저절로):
    코호트 24→25: 처치(0→1) = D24=0,D25=1 / 대조 = D24=0,D25=0, Δ = y25−y24.  반대(1→0) = D24=1,D25=0 / 대조 1,1.
    코호트 25→26: 처치 = D25=0,D26=1 / 대조 = D25=0,D26=0, Δ = y26−y25.   반대(1→0) = D25=1,D26=0 / 대조 1,1.
    효과 = 평균 Δ(처치) − 평균 Δ(대조).
  사전 추세(코호트 25→26 만 가능): 처치 = (0,0,1), 대조 = (0,0,0) 에서 Δ = y25−y24 의 같은 차이(0 이어야 정상). 반대쪽: (1,1,0) vs (1,1,1).
- 결과 지표 2개: 1인당 대출 y=LBRRY_LN_DTA_FGR/LYR_ALL_STDNT_FGR, ln(y). (대출 학생 비율 LBRRY_LEND_STDNT_FGR 은 표본 대부분이 빈칸이라 첫 실행 뒤 뺌 — 진행 글에 적음.)
- 가족: 학교급 3 × 방향 2 × 코호트 2 × 지표 2 = 24 검정. p 값 = 시도(ATPT_OFCDC_ORG_NM) 안에서 처치 꼬리표를 섞는 순열 1,000번
  (numpy default_rng(3803), 검정마다 이 순서로 계속 씀), 양쪽: (|가짜| >= |실제| 수 + 1)/(1000+1). 본페로니(×24)·BH(24 안) 둘 다.
- 규모 민감도(라): Δy ~ 처치 + Δln학생 + ln학생(앞 해) + 시도 고정효과 OLS(이분산 강건 HC1), 그리고 학생 수 가중 평균 차이.
- 공공도서관 나눔(3): 학교 ADRCD_CD 앞 5자리 = 시군구코드. libsta 코드에 없으면 앞 4자리+'0'(일반구 → 시). 인구도 같은 코드.
  공공도서관 수(2024년 실적) ÷ 총인구(202610) × 10만. 표본 학교가 붙은 시군구들의 중앙값으로 아래/위(학교 단위로 나눔, 중앙값과 같으면 위).
  두 코호트를 합쳐(같은 학교가 두 코호트에 다 나올 수 있음 → 이 합친 값은 참고), 효과와 순열 p.
"""
import os
import json
import numpy as np
import pandas as pd

SRC = os.environ.get("SCHOOLLIB", "/home/claude/gov-lib-data/data/schoollib")
UNI = os.environ.get("UNIFIED", "/home/claude/gov-lib-data/data/unified/by_sigungu.csv")
OUT = os.environ.get("OUT", "/home/claude/lib-innovator/lab/board/P038")
YEARS = (2024, 2025, 2026)
KINDS = ("초등", "중학교", "고등학교")
NPERM = 1000


def load(y, k, d):
    df = pd.read_csv(os.path.join(SRC, str(y), f"{k}_{d}.csv"), dtype=str, encoding="utf-8-sig")
    dup = df.SCHUL_CODE.duplicated(keep=False)
    return df[~(dup & (df["시군구코드_조회"] == "41590"))].drop_duplicates("SCHUL_CODE")


def build():
    fr = []
    for y in YEARS:
        for k in KINDS:
            o = load(y, k, "운영현황")[["SCHUL_CODE", "ATPT_OFCDC_ORG_NM", "ADRCD_CD", "LBRRY_CRQFC_RET_STAFF_FGR"]]
            u = load(y, k, "이용현황")[["SCHUL_CODE", "LBRRY_LN_DTA_FGR", "LYR_ALL_STDNT_FGR", "LBRRY_LEND_STDNT_FGR"]]
            m = o.merge(u, on="SCHUL_CODE")
            m["year"], m["kind"] = y, k
            fr.append(m)
    df = pd.concat(fr, ignore_index=True)
    for c in ["LBRRY_CRQFC_RET_STAFF_FGR", "LBRRY_LN_DTA_FGR", "LYR_ALL_STDNT_FGR", "LBRRY_LEND_STDNT_FGR"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def sample(df):
    Y = df.pivot_table(index=["SCHUL_CODE", "kind"], columns="year",
                       values=["LBRRY_LN_DTA_FGR", "LYR_ALL_STDNT_FGR", "LBRRY_CRQFC_RET_STAFF_FGR", "LBRRY_LEND_STDNT_FGR"], aggfunc="first")
    first = df.sort_values("year").drop_duplicates("SCHUL_CODE").set_index("SCHUL_CODE")
    stu, ln = Y["LYR_ALL_STDNT_FGR"], Y["LBRRY_LN_DTA_FGR"]
    full = stu.notna().all(axis=1) & ln.notna().all(axis=1)
    P = Y[full]
    code = P.index.get_level_values(0)
    reg = pd.Series(code.map(first.ATPT_OFCDC_ORG_NM), index=P.index).fillna("")
    s, l = stu[full], ln[full]
    ok = (~reg.str.contains("광주|전남|세종")) & (s.min(axis=1) >= 30) & (l.min(axis=1) > 0) & (s[2026] / s[2024]).between(0.7, 1 / 0.7)
    P = P[ok]
    meta = pd.DataFrame({"kind": P.index.get_level_values(1), "sido": reg[ok].to_numpy(),
                         "adr": P.index.get_level_values(0).map(first.ADRCD_CD).to_numpy()}, index=P.index)
    return P, meta


def perm_p(dlt, treat, strata, rng):
    """시도 안에서 처치 꼬리표 섞기. dlt, treat(bool), strata: numpy."""
    real = dlt[treat].mean() - dlt[~treat].mean()
    idx = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    cnt = 0
    t = treat.copy()
    for _ in range(NPERM):
        for ii in idx:
            t[ii] = rng.permutation(treat[ii])
        f = dlt[t].mean() - dlt[~t].mean()
        cnt += abs(f) >= abs(real) - 1e-12
    return real, (cnt + 1) / (NPERM + 1)


def welch(a, b):
    return np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))


def bh(p):
    p = np.asarray(p); n = len(p); o = np.argsort(p)
    q = np.empty(n); prev = 1.0
    for rank in range(n, 0, -1):
        i = o[rank - 1]
        prev = min(prev, p[i] * n / rank); q[i] = prev
    return q


def hc1_ols(X, y):
    XtX = np.linalg.pinv(X.T @ X); b = XtX @ X.T @ y; e = y - X @ b
    n, k = X.shape
    V = XtX @ (X.T * e**2) @ X @ XtX * n / (n - k)
    return b, np.sqrt(np.diag(V))


def main():
    df = build()
    P, meta = sample(df)
    print("표본", len(P), meta.kind.value_counts().to_dict())
    stu = P["LYR_ALL_STDNT_FGR"]
    D = (P["LBRRY_CRQFC_RET_STAFF_FGR"].fillna(0) >= 1).astype(int)
    print("대출 학생 수 칸 빈칸 비율", round(float(P["LBRRY_LEND_STDNT_FGR"].isna().mean().mean()), 3))
    outs = {"1인당대출": P["LBRRY_LN_DTA_FGR"] / stu}
    outs["ln1인당대출"] = np.log(outs["1인당대출"])
    rng = np.random.default_rng(3803)
    rows = []
    cohorts = {"24→25": (2024, 2025), "25→26": (2025, 2026)}
    for kd in KINDS:
        sk = (meta.kind == kd).to_numpy()
        for cname, (a, b) in cohorts.items():
            for dirn, (pre, ctl_post) in (("0→1", (0, 0)), ("1→0", (1, 1))):
                base = sk & (D[a] == pre).to_numpy()
                treat_all = (D[b] != pre).to_numpy()
                for oname, Yo in outs.items():
                    dlt = (Yo[b] - Yo[a]).to_numpy()
                    m = base & ~np.isnan(dlt)
                    tr = treat_all[m]
                    real, p = perm_p(dlt[m], tr, meta.sido.to_numpy()[m], rng)
                    se = welch(dlt[m][tr], dlt[m][~tr])
                    rows.append(dict(학교급=kd, 코호트=cname, 방향=dirn, 지표=oname, n_처치=int(tr.sum()), n_대조=int((~tr).sum()),
                                     효과=real, 웰치_하한=real - 1.96 * se, 웰치_상한=real + 1.96 * se, 순열p=p))
    R = pd.DataFrame(rows)
    R["본페로니p"] = np.minimum(R.순열p * len(R), 1.0)
    R["BH_q"] = bh(R.순열p.to_numpy())
    print(R.round(3).to_string())

    # 사전 추세: 코호트 25→26
    pre_rows = []
    y = outs["1인당대출"]
    for kd in KINDS:
        sk = meta.kind == kd
        for dirn, tp, cp in (("0→1", (0, 0, 1), (0, 0, 0)), ("1→0", (1, 1, 0), (1, 1, 1))):
            st = sk & (D[2024] == tp[0]) & (D[2025] == tp[1]) & (D[2026] == tp[2])
            sc = sk & (D[2024] == cp[0]) & (D[2025] == cp[1]) & (D[2026] == cp[2])
            m = st | sc
            dpre = (y[2025] - y[2024])[m].to_numpy(); dpost = (y[2026] - y[2025])[m].to_numpy()
            tr = st[m].to_numpy()
            r_pre, p_pre = perm_p(dpre, tr, meta.sido[m].to_numpy(), rng)
            r_post, p_post = perm_p(dpost, tr, meta.sido[m].to_numpy(), rng)
            pre_rows.append(dict(학교급=kd, 방향=dirn, n_처치=int(tr.sum()), n_대조=int((~tr).sum()),
                                 사전추세_24to25=r_pre, 사전p=p_pre, 효과_25to26=r_post, 효과p=p_post))
    PR = pd.DataFrame(pre_rows)
    print("\n## 사전 추세 (코호트 25→26, 세 공시 패턴 고정)\n", PR.round(3).to_string())

    # 규모 민감도: 1인당대출, 두 코호트 각각
    sens = []
    for kd in KINDS:
        sk = (meta.kind == kd).to_numpy()
        for cname, (a, b) in cohorts.items():
            for dirn, pre in (("0→1", 0), ("1→0", 1)):
                m = sk & (D[a] == pre).to_numpy()
                tr = (D[b] != pre).to_numpy()[m].astype(float)
                dlt = (y[b] - y[a]).to_numpy()[m]
                dls = (np.log(stu[b]) - np.log(stu[a])).to_numpy()[m]
                ls = np.log(stu[a]).to_numpy()[m]
                sd = pd.get_dummies(meta.sido.to_numpy()[m], drop_first=True).to_numpy(float)
                X = np.column_stack([np.ones(m.sum()), tr, dls, ls, sd])
                bb, se = hc1_ols(X, dlt)
                w = stu[a].to_numpy()[m]
                wdiff = np.average(dlt[tr == 1], weights=w[tr == 1]) - np.average(dlt[tr == 0], weights=w[tr == 0])
                sens.append(dict(학교급=kd, 코호트=cname, 방향=dirn, 보정효과=bb[1], 하한=bb[1] - 1.96 * se[1], 상한=bb[1] + 1.96 * se[1], 학생가중효과=wdiff))
    S = pd.DataFrame(sens)
    print("\n## 규모 민감도 (1인당대출)\n", S.round(3).to_string())

    # 공공도서관 나눔
    u = pd.read_csv(UNI, dtype=str)
    lib = u[(u.자료id == "libsta") & (u.기준일 == "2024년 실적")].drop_duplicates("시군구코드").set_index("시군구코드").값.astype(float)
    pop = u[(u.자료id == "population") & (u.항목 == "총인구")].drop_duplicates("시군구코드").set_index("시군구코드").값.astype(float)
    c5 = meta.adr.astype(str).str[:5]
    key = c5.where(c5.isin(lib.index), c5.str[:4] + "0")
    rate = key.map(lib) / key.map(pop) * 1e5
    print(f"\n공공도서관 열쇠: 표본 {len(meta)}곳 중 붙은 곳 {rate.notna().sum()}, 시군구 {key[rate.notna()].nunique()}")
    med = rate.median()
    low = (rate < med)
    het = []
    for kd in KINDS:
        sk = meta.kind == kd
        for half, hm in (("아래(적음)", low), ("위(많음)", ~low & rate.notna())):
            for cname, (a, b) in cohorts.items():
                m = (sk & hm & (D[a] == 0)).to_numpy()
                tr = (D[b] == 1).to_numpy()[m]
                dlt = (y[b] - y[a]).to_numpy()[m]
                real, p = perm_p(dlt, tr, meta.sido.to_numpy()[m], rng)
                het.append(dict(학교급=kd, 공공도서관=half, 코호트=cname, n_처치=int(tr.sum()), n_대조=int((~tr).sum()), 효과=real, 순열p=p))
    H = pd.DataFrame(het)
    print(f"\n## 공공도서관 나눔 (0→1, 1인당대출) 중앙값 {med:.3f}관/10만\n", H.round(3).to_string())

    os.makedirs(OUT, exist_ok=True)
    R.round(4).to_csv(os.path.join(OUT, "보정_0321.csv"), index=False, encoding="utf-8-sig")
    PR.round(4).to_csv(os.path.join(OUT, "사전추세_0321.csv"), index=False, encoding="utf-8-sig")
    S.round(4).to_csv(os.path.join(OUT, "규모민감도_0321.csv"), index=False, encoding="utf-8-sig")
    H.round(4).to_csv(os.path.join(OUT, "공공도서관나눔_0321.csv"), index=False, encoding="utf-8-sig")
    print(json.dumps({"중앙값": round(med, 4), "BH_q<0.1": int((R.BH_q < 0.1).sum()), "본페로니<0.05": int((R.본페로니p < 0.05).sum()),
                      "순열p<0.05": int((R.순열p < 0.05).sum())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
