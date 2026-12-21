"""P038 경기 11년 패널 사건 연구 (2026-12-22 04:21 바퀴).

돌리기: python3 code/P038_경기사건.py  (환경변수 GOV_LIB_DATA 기본 ../gov-lib-data)
원천(공개): gov-lib-data data/gg/Schoollibrryopert/list.csv, Schoollibrryuse/list.csv
           (경기데이터드림, 공공누리 1유형, 수집 2026-12-13)
           gov-lib-data data/schoollib/2025/*_운영현황.csv (학교알리미 OpenAPI, 공식 값 견주기용)
학교별 값은 쓰지 않는다 — 합계·계수만 찍는다.
"""
import os, glob
import numpy as np, pandas as pd
import statsmodels.formula.api as smf

ROOT = os.environ.get("GOV_LIB_DATA", os.path.join(os.path.dirname(__file__), "..", "..", "gov-lib-data"))
GG = os.path.join(ROOT, "data", "gg")
OUT = os.path.join(os.path.dirname(__file__), "..", "lab", "board", "P038")

def rd(p):
    return pd.read_csv(p, dtype=str, encoding="utf-8-sig")

# ---------- ① 공식 값 견주기 ----------
def official():
    print("== ① 학교알리미 2025 공시 학교도서관 수 (e-나라지표 2025 11,883 과 견줌)")
    tot_sch = 0; tot_lib1 = 0; tot_fgr = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "schoollib", "2025", "*_운영현황.csv"))):
        d = rd(f).drop_duplicates("SCHUL_CODE")
        fg = pd.to_numeric(d.LBRRY_FGR, errors="coerce").fillna(0)
        print(f"  {os.path.basename(f)}: 학교 {len(d)}, LBRRY_FGR>=1 {int((fg>=1).sum())}, 합 {int(fg.sum())}")
        tot_sch += len(d); tot_lib1 += int((fg >= 1).sum()); tot_fgr += int(fg.sum())
    print(f"  모두: 학교 {tot_sch}, 도서관 있는 학교 {tot_lib1}, LBRRY_FGR 합 {tot_fgr}")
    return tot_sch, tot_lib1, tot_fgr

# ---------- ② 패널 ----------
def panel():
    op = rd(os.path.join(GG, "Schoollibrryopert", "list.csv"))
    us = rd(os.path.join(GG, "Schoollibrryuse", "list.csv"))
    print("== ② 패널")
    print("  줄 수(해별):", op.groupby("STD_YY").size().to_dict())
    # 2015~2019 는 같은 학교가 코드 있는 줄 + 코드 없는 줄 두 번 — 코드 없는 줄을 버린다
    nocode = op.INFO_PBLNTF_SCHOOL_CD.isna().sum()
    op = op[op.INFO_PBLNTF_SCHOOL_CD.notna()]; us = us[us.INFO_PBLNTF_SCHOOL_CD.notna()]
    print(f"  코드 없는 줄 버림: {nocode}")
    k = ["STD_YY", "INFO_PBLNTF_SCHOOL_CD"]
    assert not op.duplicated(k).any() and not us.duplicated(k).any()
    d = op.merge(us[k + ["BFYY_ALL_STDNT_CNT", "LIBRRY_LOAN_DATA_CNT", "PERPSN_LOAN_DATA_CNT_RT", "EXCLSN_YN"]],
                 on=k, how="inner", suffixes=("", "_u"))
    print(f"  운영·이용 결합 {len(d)}줄 (운영 {len(op)}, 이용 {len(us)})")
    d["yr"] = d.STD_YY.astype(int)
    # 학교급: 코드마다 비어 있지 않은 SCHOOL_RK_NM 의 최빈값 (2019 는 칸이 빈칸)
    rk = d.dropna(subset=["SCHOOL_RK_NM"]).groupby("INFO_PBLNTF_SCHOOL_CD").SCHOOL_RK_NM.agg(lambda s: s.mode().iat[0])
    nlev = d.dropna(subset=["SCHOOL_RK_NM"]).groupby("INFO_PBLNTF_SCHOOL_CD").SCHOOL_RK_NM.nunique()
    print(f"  학교급이 해마다 다른 코드: {int((nlev>1).sum())}")
    d["lev"] = d.INFO_PBLNTF_SCHOOL_CD.map(rk)
    names = d.groupby("INFO_PBLNTF_SCHOOL_CD").SCHOOL_NM.nunique()
    print(f"  이름이 바뀐 코드(같은 코드에 이름 2개 이상): {int((names>1).sum())} / {len(names)}")
    d = d[d.lev.isin(["초등학교", "중학교", "고등학교"]) & (d.EXCLSN_YN == "N") & (d.EXCLSN_YN_u == "N")]
    for c in ["BFYY_ALL_STDNT_CNT", "LIBRRY_LOAN_DATA_CNT", "PERPSN_LOAN_DATA_CNT_RT", "LIBR_QULFCERT_HOLD_CNT"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    # 1인당 대출 재현: 대출 ÷ 전년도 학생, 소수 1자리
    ok = d.BFYY_ALL_STDNT_CNT > 0
    rep = (np.abs((d.LIBRRY_LOAN_DATA_CNT / d.BFYY_ALL_STDNT_CNT).round(1) - d.PERPSN_LOAN_DATA_CNT_RT) <= 0.05)
    print(f"  1인당 대출 칸 재현(|round(대출/학생,1)-칸|<=0.05): {int(rep[ok & d.PERPSN_LOAN_DATA_CNT_RT.notna()].sum())}/{int((ok & d.PERPSN_LOAN_DATA_CNT_RT.notna()).sum())}")
    yrs = d.groupby("INFO_PBLNTF_SCHOOL_CD").yr.nunique()
    print(f"  초·중·고 코드 {len(yrs)}곳, 11해 모두 있는 곳 {int((yrs==11).sum())}, 빠진 해 수 분포 {(11-yrs).value_counts().sort_index().to_dict()}")
    by = d.groupby(["yr", "lev"]).agg(n=("INFO_PBLNTF_SCHOOL_CD", "size"),
                                      ret=("LIBR_QULFCERT_HOLD_CNT", lambda s: (s.fillna(0) >= 1).mean()),
                                      loan=("LIBRRY_LOAN_DATA_CNT", "sum"), stu=("BFYY_ALL_STDNT_CNT", "sum")).reset_index()
    by["per"] = by.loan / by.stu
    print(by.round(3).to_string())
    return d, by

# ---------- ③④ 처치·사건 연구 ----------
def event(d, levels=("초등학교", "중학교", "고등학교"), tag="전체"):
    d = d[d.lev.isin(levels)].copy()
    d["D"] = np.where(d.yr >= 2016, (d.LIBR_QULFCERT_HOLD_CNT.fillna(0) >= 1).astype(float), np.nan)
    W = d.pivot(index="INFO_PBLNTF_SCHOOL_CD", columns="yr", values="D")
    lev = d.groupby("INFO_PBLNTF_SCHOOL_CD").lev.first()
    stacks = []; counts = {}
    for g in range(2019, 2023):
        pre = [y for y in range(2016, g)]
        win = list(range(g - 3, g + 4))
        sub = d[d.yr.isin(win)]
        good = sub[(sub.BFYY_ALL_STDNT_CNT >= 30) & (sub.LIBRRY_LOAN_DATA_CNT > 0)].groupby("INFO_PBLNTF_SCHOOL_CD").yr.nunique()
        bal = set(good[good == 7].index)
        Dw = W.reindex(columns=range(2016, 2026))
        prezero = Dw[pre].notna().all(axis=1) & (Dw[pre] == 0).all(axis=1)
        treat = prezero & (Dw[g] == 1)
        ctrl_cols = list(range(2016, g + 4))
        ctrl = Dw[ctrl_cols].notna().all(axis=1) & (Dw[ctrl_cols] == 0).all(axis=1)
        T = set(treat[treat].index) & bal; CC = set(ctrl[ctrl].index) & bal
        counts[g] = (len(T), len(CC))
        s = sub[sub.INFO_PBLNTF_SCHOOL_CD.isin(T | CC)].copy()
        s["tr"] = s.INFO_PBLNTF_SCHOOL_CD.isin(T).astype(int)
        s["e"] = s.yr - g; s["g"] = g
        stacks.append(s)
    S = pd.concat(stacks)
    S["y"] = np.log(S.LIBRRY_LOAN_DATA_CNT / S.BFYY_ALL_STDNT_CNT)
    S["unit"] = S.INFO_PBLNTF_SCHOOL_CD + "_" + S.g.astype(str)
    S["fe_t"] = S.yr.astype(str) + "_" + S.lev + "_" + S.g.astype(str)
    names = []
    for e in [-3, -2, 0, 1, 2, 3]:
        n = f"ev_{'m' if e < 0 else 'p'}{abs(e)}"; S[n] = ((S.tr == 1) & (S.e == e)).astype(float); names.append(n)
    # 두 고정효과(학교×묶음, 연도×학교급×묶음)를 번갈아 평균빼기(FWL)로 없앤 뒤 OLS, 학교 묶음 표준오차
    cols = names + ["y"]
    X = S[cols].astype(float).copy()
    for _ in range(200):
        prev = X.copy()
        X = X - X.groupby(S.unit.values).transform("mean")
        X = X - X.groupby(S.fe_t.values).transform("mean")
        if np.abs(X - prev).to_numpy().max() < 1e-10: break
    import statsmodels.api as sm
    m = sm.OLS(X["y"], X[names]).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(S.INFO_PBLNTF_SCHOOL_CD)[0]})
    n = len(S); nu = S.unit.nunique(); nt = S.fe_t.nunique(); k = len(names)
    adj = np.sqrt((n - k) / (n - k - nu - nt + 1))  # 없앤 고정효과 자유도 보정
    se = m.bse[names] * adj
    res = pd.DataFrame({"계수": m.params[names], "se": se, "lo": m.params[names] - 1.96 * se, "hi": m.params[names] + 1.96 * se})
    V = m.cov_params().loc[["ev_m3", "ev_m2"], ["ev_m3", "ev_m2"]].values * adj**2
    b = m.params[["ev_m3", "ev_m2"]].values
    W2 = float(b @ np.linalg.inv(V) @ b)
    from scipy.stats import chi2
    p = 1 - chi2.cdf(W2, 2)
    print(f"\n== ④ 사건 연구 [{tag}] 코호트(처치,비교): {counts}, 줄 {n}, 학교×묶음 {nu}")
    print(res.round(4).to_string())
    print(f"  앞 추세 합동 시험(e=-3,-2): 왈드 {W2:.3f}, p={p:.3f}")
    res["tag"] = tag; res["앞추세_p"] = round(p, 4)
    res["처치수"] = sum(c[0] for c in counts.values()); res["비교수"] = sum(c[1] for c in counts.values())
    return res, counts, S

if __name__ == "__main__":
    official()
    d, by = panel()
    by.round(4).to_csv(os.path.join(OUT, "경기연도합계_0421.csv"), index=False)
    out = []
    r, c, S = event(d); out.append(r)
    for lv in ["초등학교", "중학교", "고등학교"]:
        r, _, _ = event(d, (lv,), lv); out.append(r)
    pd.concat(out).round(4).to_csv(os.path.join(OUT, "경기사건연구_0421.csv"))
    # 곁가지: 해마다 2x2 (전국 C038-12 와 같은 꼴) — D(g-1)=0 학교에서 D(g)=1 대 0, post=ly(g+1)-ly(g), pre=ly(g)-ly(g-1)
    d["D"] = np.where(d.yr >= 2016, (d.LIBR_QULFCERT_HOLD_CNT.fillna(0) >= 1).astype(float), np.nan)
    okk = (d.BFYY_ALL_STDNT_CNT >= 30) & (d.LIBRRY_LOAN_DATA_CNT > 0)
    d["ly"] = np.where(okk, np.log(d.LIBRRY_LOAN_DATA_CNT.where(okk) / d.BFYY_ALL_STDNT_CNT.where(okk)), np.nan)
    Dw = d.pivot(index="INFO_PBLNTF_SCHOOL_CD", columns="yr", values="D"); Yw = d.pivot(index="INFO_PBLNTF_SCHOOL_CD", columns="yr", values="ly")
    rows = []
    for g in range(2017, 2025):
        base = Dw[g - 1] == 0; T = base & (Dw[g] == 1); Cc = base & (Dw[g] == 0)
        post = Yw[g + 1] - Yw[g]; pre = Yw[g] - Yw[g - 1]
        rows.append(dict(g=g, 처치=int(post[T].notna().sum()), 비교=int(post[Cc].notna().sum()),
                         post차=post[T].mean() - post[Cc].mean(), pre차=pre[T].mean() - pre[Cc].mean(),
                         처치_뒤해D1비율=Dw.loc[T, g + 1].mean()))
    t = pd.DataFrame(rows).round(4); print("\n== 곁가지: 해마다 2x2\n", t.to_string())
    t.to_csv(os.path.join(OUT, "경기해마다2x2_0421.csv"), index=False)
