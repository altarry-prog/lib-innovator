#!/usr/bin/env python3
"""P093 — 학교마다 사서교사가 있는지 알려 주는 자료 잇기와 칸 뜻 확인(합계만 찍는다, 학교 이름은 찍지 않는다).

자료 둘: ① 국가도서관통계 전국학교도서관통계(data.go.kr 15072352, 이용허락 제한 없음) = culture-files data/15072352/latest.csv.gz
        ② 학교알리미 학교도서관 현황(gov-lib-data data/schoollib) = 시연_학교사서.py 가 읽는 것
①의 파일은 폴더가 비어 있으면 `git -C culture-files show HEAD:data/15072352/latest.csv.gz > <파일>` 로 꺼내 환경변수 LIBFILE 로 준다.
쓰는 법: LIBFILE=<파일> python3 code/시연_학교사서_자료.py [칸뜻 | 시험2]
  시험2 = 시험.md 둘째 판(10~13절). 해법과 셈은 첫 판 코드(시연_학교사서.py test)를 그대로 쓰고 후보만 좁힌다.
"""
import importlib
import os
import sys

import pandas as pd

m = importlib.import_module("시연_학교사서")
FILE = os.environ.get("LIBFILE", "/home/claude/culture-files/data/15072352/latest.csv.gz")
SIDO = {"서울": "서울", "부산": "부산", "대구": "대구", "인천": "인천", "대전": "대전", "울산": "울산", "세종": "세종", "경기": "경기", "강원": "강원",
        "충청북": "충북", "충청남": "충남", "전북": "전북", "(광주)": "광주", "(전남)": "전남", "경상북": "경북", "경상남": "경남", "제주": "제주"}


def sido(org):
    return next(v for k, v in SIDO.items() if k in org)


def link(y=2025):
    """② y 공시(초중고)에 ①의 사서수를 붙인다. 못 이으면 빈칸."""
    d, o = m.load(y), m.table(y, "운영현황")
    d["이름"] = o.SCHUL_NM.str.replace(r"\s", "", regex=True)
    d["시도"] = d.ATPT_OFCDC_ORG_NM.map(sido)
    d["군구"] = o.ADRCD_NM.str.split().str[1].fillna("")
    f = pd.read_csv(FILE, dtype=str, encoding="utf-8-sig")
    f["이름"] = f["도서관명"].str.replace(r"\s", "", regex=True)
    f["시도"], f["군구"] = f["행정구역"], f["시군구"].fillna("").str.split().str[0].fillna("")
    f["사서수"], f["장서수"] = m.num(f["사서수"]), m.num(f["장서수"])
    d["사서교사"], d["장서2"] = float("nan"), float("nan")
    for ks in (["시도", "군구", "이름"], ["시도", "이름"]):   # 두 쪽 모두 하나뿐인 것만 잇는다
        a = d[d["사서교사"].isna()]
        ka, kf = a[ks].agg("|".join, axis=1), f[ks].agg("|".join, axis=1)
        g = f[~kf.duplicated(keep=False)].set_index(kf[~kf.duplicated(keep=False)])
        ka = ka[~ka.duplicated(keep=False) & ka.isin(g.index)]
        d.loc[ka.index, "사서교사"] = g["사서수"].reindex(ka).to_numpy()
        d.loc[ka.index, "장서2"] = g["장서수"].reindex(ka).to_numpy()
    return d, f


def test2():
    d, _ = link()
    ok = set(d.index[d["사서교사"] == 0])
    first = m.pool
    m.pool = lambda a, b: first(a, b).loc[lambda c: c.index.isin(ok)]
    m.test()


def meaning():
    d, f = link()
    j = d[d["사서교사"].notna()]
    print("① 학교", len(f), "사서수≥1", int((f["사서수"] >= 1).sum()), "합", int(f["사서수"].sum()))
    print("② 2025 초중고", len(d), "이음", len(j), "%.1f%%" % (100 * len(j) / len(d)),
          "| 장서수 차이 10% 안", "%.1f%%" % (100 * ((j["장서"] - j["장서2"]).abs() <= 0.1 * j["장서"]).mean()))
    print(pd.crosstab(j.ret >= 1, j["사서교사"] >= 1, rownames=["학교알리미 칸≥1"], colnames=["사서수≥1"]))
    p = j[j.FOND_SC_CODE == "공립"]
    t = p.groupby("시도").agg(학교=("ret", "size"), 사서수=("사서교사", "sum"), 칸=("ret", "sum"))
    t["사서수 %"] = 100 * t["사서수"] / t["학교"]
    t["칸 %"] = 100 * t["칸"] / t["학교"]
    t["보도 %"] = [m.NEWS[next(k for k, v in SIDO.items() if v == s)] for s in t.index]
    t["전체 학교"] = d[d.FOND_SC_CODE == "공립"].groupby("시도").size()
    print(t.round(1).to_string())
    for c in ("사서수 %", "칸 %"):
        x = t.drop("경기")
        print(c, "보도와 순위 상관 %.3f" % t[c].corr(t["보도 %"], method="spearman"), "평균 차이(절댓값) %.1f%%p" % (t[c] - t["보도 %"]).abs().mean(),
              "| 경기 빼고 %.3f %.1f" % (x[c].corr(x["보도 %"], method="spearman"), (x[c] - x["보도 %"]).abs().mean()))
    s = p[p["시도"] == "서울"]
    print(s.groupby("급").agg(학교=("ret", "size"), 사서수=("사서교사", "sum"), 칸=("ret", "sum"), 자격없음칸=("un", "sum")))
    c = d[(d.ret == 0) & (d["관"] >= 1) & (d["학생"] >= 1)]
    print("2025 후보(2026 이음 전)", len(c), "사서수≥1", int((c["사서교사"] >= 1).sum()), "0", int((c["사서교사"] == 0).sum()), "못 이음", int(c["사서교사"].isna().sum()))


if __name__ == "__main__":
    {"칸뜻": meaning, "시험2": test2}[sys.argv[1] if len(sys.argv) > 1 else "칸뜻"]()
