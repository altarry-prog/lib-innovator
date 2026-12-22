#!/usr/bin/env python3
"""P093 시연 「학교도서관 사서」 — 시험 돌리기와 칸 뜻 확인.

시험 글: 출품/시연/학교도서관-사서/시험.md (이 코드보다 먼저 커밋됨).
자료: gov-lib-data data/schoollib (학교알리미, 출처 표시 후 자유 이용). 폴더는 환경변수 SCHOOLLIB 로 바꿀 수 있다.
학교 이름이나 학교별 순위는 찍지 않는다(합계와 몫만).

쓰는 법: python3 code/시연_학교사서.py 칸뜻 | 시험
"""
import os
import sys

import numpy as np
import pandas as pd

SRC = os.environ.get("SCHOOLLIB", "/home/claude/gov-lib-data/data/schoollib")
KINDS = ("초등", "중학교", "고등학교")
RET, UN = "LBRRY_CRQFC_RET_STAFF_FGR", "LBRRY_CRQFC_UN_RET_STAFF_FGR"
SEED = 93
# 뉴시스 2026-08-02 보도(교육부 → 국회의원실 자료, 공립 초중고 사서교사 배치율 %). 2차 자료, 본 날 2026-12-23
NEWS = {"경기": 9.8, "서울": 13.6, "강원": 14.9, "(광주)": 15.2, "대구": 15.2, "충청북": 15.6, "경상남": 15.8, "(전남)": 17.3,
        "인천": 17.4, "경상북": 20.2, "부산": 20.4, "전북": 20.7, "충청남": 21.5, "제주": 27.1, "세종": 28.8, "울산": 29.1, "대전": 29.6}


def table(y, t):
    d = [pd.read_csv(os.path.join(SRC, str(y), f"{k}_{t}.csv"), dtype=str, encoding="utf-8-sig").assign(급=k) for k in KINDS]
    return pd.concat(d).drop_duplicates("SCHUL_CODE").set_index("SCHUL_CODE")


def num(s):
    return pd.to_numeric(s, errors="coerce")


def load(y):
    o, u, h = table(y, "운영현황"), table(y, "이용현황"), table(y, "자료보유")
    d = o[["급", "ATPT_OFCDC_ORG_NM", "ADRCD_CD", "FOND_SC_CODE", "LCTN_SC_CODE"]].copy()
    d["ret"], d["un"] = num(o[RET]).fillna(0), num(o[UN]).fillna(0)
    d["관"], d["운영비"], d["구입비"] = num(o.LBRRY_FGR).fillna(0), num(o.PRTI_LBRRY_OPER_CST), num(o.PRTI_DTA_PHS_CST)
    d["대출"] = num(u.DATA1).reindex(d.index)
    d["학생"], d["장서"] = num(h.PBAN_YR_ALL_STDNT_FGR).reindex(d.index), num(h.SUMCNT).reindex(d.index)
    d["시군구"] = d.ADRCD_CD.str[:5]
    return d


def pool(a, b):
    """a 해에 칸이 0인 후보와, b 해에 1 이상이 됐는지(새)."""
    c = a[(a.ret == 0) & (a["관"] >= 1) & (a["학생"] >= 1) & a.index.isin(b.index)].copy()
    c["새"] = (b.ret.reindex(c.index) >= 1).astype(int)
    return c.sort_index()


def feats(c, a):
    r1 = a.ret.ge(1).groupby(a["시군구"]).mean()
    r2 = a.ret.ge(1).groupby([a.ATPT_OFCDC_ORG_NM, a["급"]]).mean()
    X = pd.DataFrame(index=c.index)
    s = c["학생"]
    X["학생"] = np.log(s)
    X["대출"] = np.log1p(c["대출"].fillna(c["대출"].median()))
    X["장서"] = np.log1p(c["장서"].fillna(0) / s)
    X["구입비"] = np.log1p(c["구입비"].fillna(0) / s)
    X["운영비"] = np.log1p(c["운영비"].fillna(0) / s)
    X["자격없는직원"] = (c.un >= 1).astype(float)
    X["공립"] = (c.FOND_SC_CODE == "공립").astype(float)
    for v in ("02", "03", "04"):
        X["지역" + v] = (c.LCTN_SC_CODE == v).astype(float)
    X["중"], X["고"] = (c["급"] == "중학교").astype(float), (c["급"] == "고등학교").astype(float)
    X["시군구몫"] = c["시군구"].map(r1).to_numpy()
    X["교육청급몫"] = [r2[(o, k)] for o, k in zip(c.ATPT_OFCDC_ORG_NM, c["급"])]
    return X


def pick(c, keys):
    """교육청마다 정답 수만큼 위에서 고른다. keys: 큰 값이 먼저인 열들, 동점은 학교 코드 차례."""
    t = c[["ATPT_OFCDC_ORG_NM", "새"]].copy()
    for i, k in enumerate(keys):
        t[f"k{i}"] = -np.asarray(k, float)
    t = t.rename_axis("code").reset_index().sort_values([f"k{i}" for i in range(len(keys))] + ["code"], na_position="last")
    n = t.groupby("ATPT_OFCDC_ORG_NM")["새"].transform("sum")
    sel = t.groupby("ATPT_OFCDC_ORG_NM").cumcount() < n
    return pd.Series(sel.to_numpy(), index=t.code).reindex(c.index).to_numpy()


def chance(c):
    g = c.groupby("ATPT_OFCDC_ORG_NM")["새"].agg(["sum", "size"])
    return (g["sum"] ** 2 / g["size"]).sum() / g["sum"].sum()


def test():
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    A, B, C = load(2024), load(2025), load(2026)
    tr, te = pool(A, B), pool(B, C)
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(feats(tr, A), tr["새"])
    te["점수"] = m.predict_proba(feats(te, B))[:, 1]
    r24 = A.ret.reindex(te.index)
    te["되돌아옴"] = (r24 >= 1).astype(int)
    print(f"배움(24→25) 후보 {len(tr)} 새 {tr['새'].sum()} | 시험(25→26) 후보 {len(te)} 새 {te['새'].sum()}")
    print("새 학교의 2024 상태: 칸 1 이상", int(te["새"][r24 >= 1].sum()), "칸 0", int(te["새"][r24 == 0].sum()), "2024 에 없음", int(te["새"][r24.isna()].sum()))
    print("새로 생긴 몫: 2024 칸 1 이상이던 후보 %.3f (%d곳), 0이던 후보 %.3f (%d곳)" % (
        te["새"][r24 >= 1].mean(), (r24 >= 1).sum(), te["새"][r24 == 0].mean(), (r24 == 0).sum()))
    low = -te["대출"].fillna(np.inf)
    high = te["대출"].fillna(-np.inf)
    base = {"학생 큰 순": [te["학생"]], "대출 적은 순": [low], "대출 많은 순": [high], "되돌리기": [te["되돌아옴"], te["학생"]]}

    def score(c, ways):
        return {k: (c["새"].to_numpy()[pick(c, v)].sum() / c["새"].sum()) for k, v in ways.items()}

    R = {"무작위": chance(te), **score(te, base)}
    M = score(te, {"주 해법": [te["되돌아옴"], te["점수"]], "곁 해법": [te["점수"]]})
    for k, v in {**R, **M}.items():
        print(f"  {k}: {v:.4f}")
    best = max(R, key=R.get)
    print(f"ㄱ 주 해법 − {best}: {100 * (M['주 해법'] - R[best]):+.2f}%p")
    y = te["새"].to_numpy()
    p1 = pick(te, [te["되돌아옴"], te["점수"]])
    p0 = pick(te, base[best]) if best in base else None
    if p0 is not None:
        g = pd.DataFrame({"s": te["시군구"], "h1": y * p1, "h0": y * p0, "y": y}).groupby("s").sum().to_numpy()
        rng = np.random.default_rng(SEED)
        d = []
        for _ in range(1000):
            z = g[rng.integers(0, len(g), len(g))].sum(0)
            d.append((z[0] - z[1]) / z[2])
        print("ㄴ 차이의 2.5%%·97.5%% 값: %+.2f · %+.2f %%p" % tuple(100 * np.percentile(d, [2.5, 97.5])))
    f = te[r24 == 0]
    R2 = {"무작위": chance(f), **score(f, {"학생 큰 순": [f["학생"]], "대출 적은 순": [low[f.index]], "대출 많은 순": [high[f.index]]})}
    s = score(f, {"규칙": [f["점수"]]})["규칙"]
    b2 = max(R2, key=R2.get)
    print(f"처음 생긴 학교: 후보 {len(f)} 새 {f['새'].sum()}", {k: round(v, 4) for k, v in R2.items()}, f"규칙 {s:.4f}")
    print(f"ㄷ 규칙 − {b2}: {100 * (s - R2[b2]):+.2f}%p")


def meaning():
    for y in (2025, 2026):
        d = load(y)
        print(y, "초중고 전체", len(d), "칸≥1", int((d.ret >= 1).sum()), "| 자격 없는 칸≥1", int((d.un >= 1).sum()), "| 둘 다 0", int(((d.ret == 0) & (d.un == 0)).sum()))
    p = load(2026)
    p = p[p.FOND_SC_CODE == "공립"]
    print("2026 공립 초중고", len(p), "칸≥1", int((p.ret >= 1).sum()))
    s = []
    for o, g in p.groupby("ATPT_OFCDC_ORG_NM"):
        k = [k for k in NEWS if k in o]
        assert len(k) == 1, (o, k)
        s.append((k[0], len(g), int((g.ret >= 1).sum()), 100 * (g.ret >= 1).mean(), 100 * ((g.ret >= 1) | (g.un >= 1)).mean(), NEWS[k[0]]))
    t = pd.DataFrame(s, columns=["교육청", "학교", "칸≥1", "칸≥1 %", "둘 중 하나 %", "보도 사서교사 %"])
    print(t.round(1).to_string(index=False))
    print("칸 몫이 보도 사서교사 몫보다 작은 교육청", int((t["칸≥1 %"] < t["보도 사서교사 %"]).sum()), "/", len(t),
          "| 둘 중 하나로 넓혀도 작은 곳", int((t["둘 중 하나 %"] < t["보도 사서교사 %"]).sum()),
          "| 순위 상관", round(t["칸≥1 %"].corr(t["보도 사서교사 %"], method="spearman"), 3))


if __name__ == "__main__":
    {"칸뜻": meaning, "시험": test}[sys.argv[1] if len(sys.argv) > 1 else "시험"]()
