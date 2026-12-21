"""P038 — 순열 p 가 난수를 쓰는 차례에 얼마나 기대나 (2026-12-22 05:21 바퀴).

쓰는 법: python3 code/P038_순서확인.py   (환경변수 SCHOOLLIB·UNIFIED 는 code/P038_보정.py 와 같음)
하는 일: P038_보정.py 의 표본·검정 함수를 그대로 불러,
 (가) 실제로 쓴 차례: 본검정 24 → 사전 추세 묶음 12(학교급·방향마다 '앞 해 변화' 다음 '뒤 해 변화' 순열) → 공공도서관 나눔 12
 (나) 뒤 해 변화 순열 6개를 건너뛴 차례(본검정 24 → 앞 해 변화 6 → 나눔 12)
 (다) 학교를 원파일 줄 차례로 둔 판
 을 견주고, 시드 20개로 흔들리는 폭을 낸다. 그리고 경기 STD_YY × 학교알리미 공시연도 모든 쌍의 RET 일치율,
 2025 공시 학교도서관 수(초·중·고 관수)를 다시 낸다. 학교별 값은 찍지 않는다.
"""
import os
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P038_보정 as B

KINDS = B.KINDS


def prep(order="코드"):
    df = B.build(); P, meta = B.sample(df)
    if order == "파일":  # 2024 공시 초→중→고 파일의 줄 차례
        o = {(c, k): i for i, (c, k) in enumerate(zip(df[df.year == 2024].SCHUL_CODE, df[df.year == 2024].kind))}
        pos = np.argsort([o[ix] for ix in P.index], kind="stable")
        P, meta = P.iloc[pos], meta.iloc[pos]
    D = (P["LBRRY_CRQFC_RET_STAFF_FGR"].fillna(0) >= 1).astype(int)
    y = P["LBRRY_LN_DTA_FGR"] / P["LYR_ALL_STDNT_FGR"]
    u = pd.read_csv(B.UNI, dtype=str)
    lib = u[(u.자료id == "libsta") & (u.기준일 == "2024년 실적")].drop_duplicates("시군구코드").set_index("시군구코드").값.astype(float)
    pop = u[(u.자료id == "population") & (u.항목 == "총인구")].drop_duplicates("시군구코드").set_index("시군구코드").값.astype(float)
    c5 = meta.adr.astype(str).str[:5]; key = c5.where(c5.isin(lib.index), c5.str[:4] + "0")
    rate = key.map(lib) / key.map(pop) * 1e5
    return meta, D, {"y": y, "ln": np.log(y)}, rate < rate.median()


def run(data, seed=3803, post=True):
    meta, D, Y, low = data
    rng = np.random.default_rng(seed); sido = meta.sido.to_numpy(); y = Y["y"]
    main, pre, het = [], [], []
    for kd in KINDS:
        sk = (meta.kind == kd).to_numpy()
        for a, b in ((2024, 2025), (2025, 2026)):
            for p0 in (0, 1):
                m = sk & (D[a] == p0).to_numpy(); tr = (D[b] != p0).to_numpy()[m]
                for o in ("y", "ln"):
                    main.append(B.perm_p((Y[o][b] - Y[o][a]).to_numpy()[m], tr, sido[m], rng)[1])
    for kd in KINDS:
        sk = meta.kind == kd
        for p0 in (0, 1):
            m = (sk & (D[2024] == p0) & (D[2025] == p0)).to_numpy(); tr = (D[2026] != p0).to_numpy()[m]
            pre.append(B.perm_p((y[2025] - y[2024]).to_numpy()[m], tr, sido[m], rng)[1])
            if post:
                B.perm_p((y[2026] - y[2025]).to_numpy()[m], tr, sido[m], rng)
    for kd in KINDS:
        for h in (low, ~low):
            for a, b in ((2024, 2025), (2025, 2026)):
                m = ((meta.kind == kd) & h & (D[a] == 0)).to_numpy(); tr = (D[b] == 1).to_numpy()[m]
                het.append(B.perm_p((y[b] - y[a]).to_numpy()[m], tr, sido[m], rng)[1])
    return np.array(main), np.array(pre), np.array(het)


def show(name, r):
    m, p, h = r
    print(f"{name}: 본검정 p<.05 {int((m < .05).sum())}개, 최소 BH q {B.bh(m).min():.3f} | 사전 추세 p {np.round(p, 3).tolist()} | 나눔 p<.05 {int((h < .05).sum())}개, 초 적음 24→25 {h[0]:.3f}")


def gg_pairs():
    gg = pd.read_csv(os.path.join(B.SRC, "..", "gg", "Schoollibrryopert", "list.csv"), dtype=str, encoding="utf-8-sig")
    S = {}
    for yy in B.YEARS:
        S[yy] = pd.concat([pd.read_csv(os.path.join(B.SRC, str(yy), f"{k}_운영현황.csv"), dtype=str, encoding="utf-8-sig") for k in KINDS]).drop_duplicates("SCHUL_CODE")
    print("\n경기 STD_YY × 공시연도 RET 문자열 일치율(%) [결합 학교 수]")
    for g in range(2016, 2026):
        a = gg[(gg.STD_YY == str(g)) & gg.INFO_PBLNTF_SCHOOL_CD.notna()].drop_duplicates("INFO_PBLNTF_SCHOOL_CD")
        c = []
        for yy in B.YEARS:
            m = a.merge(S[yy], left_on="INFO_PBLNTF_SCHOOL_CD", right_on="SCHUL_CODE")
            r = (m.LIBR_QULFCERT_HOLD_CNT == m.LBRRY_CRQFC_RET_STAFF_FGR).mean() * 100
            un = (m.LIBR_QULFCERT_NON_HOLD_CNT.fillna("0") == m.LBRRY_CRQFC_UN_RET_STAFF_FGR.fillna("0")).mean() * 100
            c.append(f"{yy}: {r:.2f}/미보유 {un:.2f} [{len(m)}]")
        print(g, " ".join(c))


def official():
    t = []
    for k in KINDS + ("특수", "각종"):
        d = pd.read_csv(os.path.join(B.SRC, "2025", f"{k}_운영현황.csv"), dtype=str, encoding="utf-8-sig").drop_duplicates("SCHUL_CODE")
        f = pd.to_numeric(d.LBRRY_FGR, errors="coerce").fillna(0)
        t.append((k, len(d), int((f >= 1).sum()), int(f.sum())))
    print("\n2025 공시 (학교, 1관 이상 학교, 관수):", t)
    s3 = [sum(x[i] for x in t[:3]) for i in (1, 2, 3)]; s5 = [sum(x[i] for x in t) for i in (1, 2, 3)]
    print("초중고", s3, "관수−11,883 =", s3[2] - 11883, "| 다섯 파일", s5)


if __name__ == "__main__":
    A = prep()
    print("정렬 확인: 학교코드 오름차순", list(A[0].index.get_level_values(0)) == sorted(A[0].index.get_level_values(0)),
          "| 교육청 차례", list(np.unique(A[0].sido.to_numpy())))
    show("(가) 실제 차례", run(A)); show("(나) 뒤 해 순열 건너뜀", run(A, post=False)); show("(다) 원파일 줄 차례", run(prep("파일")))
    R = [run(A, seed=s) for s in range(1, 21)]
    M = np.array([r[0] for r in R]); Pq = np.array([r[1] for r in R]); H = np.array([r[2] for r in R])
    print("시드 1~20: 본검정 p<.05 개수", sorted(set((M < .05).sum(1).tolist())), "최소 BH q", round(min(B.bh(m).min() for m in M), 3), "~", round(max(B.bh(m).min() for m in M), 3),
          "| 사전 추세 p 최소~최대", Pq.min().round(3), Pq.max().round(3), "| 초 적음 24→25", H[:, 0].min().round(3), H[:, 0].max().round(3),
          "| 나눔 p<.05 개수", sorted(set((H < .05).sum(1).tolist())))
    print("  본검정 중 p<.05 인 시드가 하나라도 있는 번호:", {int(i): [round(float(M[:, i].min()), 3), round(float(M[:, i].max()), 3)] for i in np.flatnonzero((M < .05).any(0))})
    gg_pairs(); official()
