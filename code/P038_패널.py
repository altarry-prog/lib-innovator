"""P038 학교 사서 × 학생 1인당 대출 — 패널 만들기·칸 확인·가장 단순한 이중차분(잠정).

자료: gov-lib-data data/schoollib/<공시연도>/<학교급>_운영현황.csv, _이용현황.csv
      (학교알리미 OpenAPI apiType 58, 출처: 교육부·한국교육학술정보원 학교알리미, 출처표시 후 자유 이용)
사용: SCHOOLLIB=<gov-lib-data>/data/schoollib python3 code/P038_패널.py [결과폴더]

정의
- 학교급: 초등·중학교·고등학교만(특수·각종 제외).
- 열쇠: SCHUL_CODE. 2024 공시의 같은 SCHUL_CODE 두 줄(초등 99·중 41 = 140줄 남음)은
  화성시가 조회 시군구 41590(화성시)과 새 구 코드(41591~41597)로 두 번 나온 것.
  규칙: 한 SCHUL_CODE 에 두 줄이면 '시군구코드_조회 != 41590' 인 줄을 남긴다
  (2025·2026 공시와 같은 구 코드 체계). 남기기 전에 값 칸이 두 줄에서 같은지 센다.
- 사서(엄격): LBRRY_CRQFC_RET_STAFF_FGR >= 1 (도서관 담당 인력 중 자격 보유로 읽음 — 칸 뜻 미확인, 진행 글 참고)
  사서(넓은): RET + LBRRY_CRQFC_UN_RET_STAFF_FGR >= 1 (자격 여부 상관없는 담당 인력)
- 1인당 대출 = LBRRY_LN_DTA_FGR / LYR_ALL_STDNT_FGR (공시의 DATA1 칸과 같은지 재현 검사)
- 패널: 세 공시연도(2024·2025·2026) 모두 운영·이용 두 표에 같은 학교급으로 있는 SCHUL_CODE.
- 네 묶음(공시 a→b): 생김 0→1, 없어짐 1→0, 계속 있음 1→1, 계속 없음 0→0.
"""
import os
import sys

import numpy as np
import pandas as pd

SRC = os.environ.get("SCHOOLLIB", "../gov-lib-data/data/schoollib")
OUT = sys.argv[1] if len(sys.argv) > 1 else None
YEARS = (2024, 2025, 2026)
KINDS = ("초등", "중학교", "고등학교")
VAL_OP = ["LBRRY_CRQFC_RET_STAFF_FGR", "LBRRY_CRQFC_UN_RET_STAFF_FGR", "LBRRY_FGR", "BKRUM_FGR",
          "PRTI_LBRRY_OPER_CST", "PRTI_DTA_PHS_CST"]
VAL_US = ["LBRRY_LN_DTA_FGR", "LYR_ALL_STDNT_FGR", "LBRRY_LEND_STDNT_FGR", "DATA1"]


def load(y, k, d):
    return pd.read_csv(os.path.join(SRC, str(y), f"{k}_{d}.csv"), dtype=str, encoding="utf-8-sig")


def dedup(df, vals, tag):
    d = df[df.SCHUL_CODE.duplicated(keep=False)]
    same = sum(1 for _, x in d.groupby("SCHUL_CODE") if len(x[vals].drop_duplicates()) == 1)
    n = d.SCHUL_CODE.nunique()
    keep = df[~(df.SCHUL_CODE.duplicated(keep=False) & (df["시군구코드_조회"] == "41590"))]
    keep = keep.drop_duplicates("SCHUL_CODE")
    return keep, (tag, len(df), n, same, len(keep))


def main():
    log = []
    frames = []
    for y in YEARS:
        for k in KINDS:
            o, a = dedup(load(y, k, "운영현황"), VAL_OP, f"{y} {k} 운영")
            u, b = dedup(load(y, k, "이용현황"), VAL_US, f"{y} {k} 이용")
            log += [a, b]
            m = o[["SCHUL_CODE", "SCHUL_NM", "ADRCD_NM", "ADRCD_CD", "FOND_SC_CODE", "PBAN_EXCP_YN"] + VAL_OP].merge(
                u[["SCHUL_CODE"] + VAL_US], on="SCHUL_CODE", how="inner")
            m["year"], m["kind"] = y, k
            frames.append(m)
    df = pd.concat(frames, ignore_index=True)
    for c in VAL_OP + VAL_US:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    print("## 중복 처리(표, 줄 수, 중복 코드 수, 값 칸이 같은 중복 코드 수, 남은 줄)")
    for r in log:
        if r[2]:
            print(" ", r)

    # 1) 공시 DATA1 재현
    df["perstu"] = df.LBRRY_LN_DTA_FGR / df.LYR_ALL_STDNT_FGR
    ok = df.DATA1.notna() & df.LYR_ALL_STDNT_FGR.gt(0)
    match = (df.loc[ok, "perstu"].round(1) - df.loc[ok, "DATA1"]).abs() <= 0.051
    print(f"\n## DATA1 재현: 비교 {ok.sum()}줄 중 일치 {match.sum()} ({match.mean():.4f})")
    for y in YEARS:
        s = ok & df.year.eq(y)
        mm = (df.loc[s, "perstu"].round(1) - df.loc[s, "DATA1"]).abs() <= 0.051
        print(f"  {y}: {s.sum()} 중 {mm.sum()}")

    # 2) 학교 수·배치율(학교 단위, 공시별)
    df["lib_s"] = (df.LBRRY_CRQFC_RET_STAFF_FGR >= 1).astype(int)
    df["lib_w"] = ((df.LBRRY_CRQFC_RET_STAFF_FGR.fillna(0) + df.LBRRY_CRQFC_UN_RET_STAFF_FGR.fillna(0)) >= 1).astype(int)
    print("\n## 공시별 학교 수(운영·이용 둘 다 있음)·자격 인력 있음 비율(엄격)·담당 인력 있음 비율(넓은)")
    print(df.groupby(["year", "kind"]).agg(학교=("SCHUL_CODE", "size"), 엄격=("lib_s", "mean"), 넓은=("lib_w", "mean")).round(4).to_string())
    print(df.groupby("year").agg(학교=("SCHUL_CODE", "size"), 엄격=("lib_s", "mean"), 넓은=("lib_w", "mean")).round(4).to_string())

    # 3) 패널
    cnt = df.groupby("SCHUL_CODE").agg(n=("year", "nunique"), kinds=("kind", "nunique"))
    pan_codes = cnt[(cnt.n == 3) & (cnt.kinds == 1)].index
    P = df[df.SCHUL_CODE.isin(pan_codes)].pivot(index="SCHUL_CODE", columns="year")
    kind = df[df.SCHUL_CODE.isin(pan_codes)].groupby("SCHUL_CODE").kind.first()
    print(f"\n## 패널: 세 공시 모두 있는 학교 {len(pan_codes)} (학교급 바뀐 학교 {int(((cnt.n == 3) & (cnt.kinds > 1)).sum())} 제외)")
    print(kind.value_counts().to_string())

    def grp(a, b):
        return np.select([(a == 0) & (b == 1), (a == 1) & (b == 0), (a == 1) & (b == 1)], ["생김", "없어짐", "계속 있음"], "계속 없음")

    res = []
    for ver in ("lib_s", "lib_w"):
        for a, b in ((2024, 2025), (2025, 2026)):
            g = pd.Series(grp(P[(ver, a)], P[(ver, b)]), index=P.index)
            t = pd.crosstab(kind, g)
            print(f"\n## 네 묶음 [{'엄격' if ver == 'lib_s' else '넓은'}] 공시 {a}→{b}")
            print(t.to_string())
            res.append((ver, a, b, g))

    # 4) 가장 단순한 이중차분(잠정): 생김 vs 계속 없음
    #   정렬 A(같은 공시): 인력 공시 a→b, 대출 공시 a→b
    #   정렬 B(한 해 늦춤): 인력 공시 2024→2025, 대출 공시 2025→2026 (대출 칸이 전년도 실적이라는 가정)
    y_ = P["perstu"]
    stu = P["LYR_ALL_STDNT_FGR"]
    print("\n## 가장 단순한 이중차분(잠정) — 1인당 대출 변화: 생김 − 계속 없음. 거름: 세 해 학생 수 >=30, 대출 >0, 학생 수 변화 ±30% 안")
    base_ok = (stu.min(axis=1) >= 30) & (P["LBRRY_LN_DTA_FGR"].min(axis=1) > 0) & \
              ((stu[2026] / stu[2024]).between(0.7, 1 / 0.7)) & y_.notna().all(axis=1)
    rows = []
    for ver, a, b, g in res:
        for lab, (o1, o2) in (("A 같은 공시", (a, b)), ("B 한 해 늦춤", (2025, 2026))):
            if lab.startswith("B") and (a, b) != (2024, 2025):
                continue
            d = (y_[o2] - y_[o1])
            for kd in KINDS:
                s = base_ok & kind.eq(kd)
                t1, c0 = d[s & g.eq("생김")], d[s & g.eq("계속 없음")]
                r1, r0 = d[s & g.eq("없어짐")], d[s & g.eq("계속 있음")]
                rows.append(dict(판=("엄격" if ver == "lib_s" else "넓은"), 인력=f"{a}→{b}", 대출=f"{o1}→{o2}", 정렬=lab, 학교급=kd,
                                 생김=len(t1), 계속없음=len(c0), 평균차=round(t1.mean() - c0.mean(), 2),
                                 중앙값차=round(t1.median() - c0.median(), 2),
                                 없어짐=len(r1), 계속있음=len(r0), 없어짐_평균차=round(r1.mean() - r0.mean(), 2),
                                 없어짐_중앙값차=round(r1.median() - r0.median(), 2)))
    R = pd.DataFrame(rows)
    print(R.to_string(index=False))
    # 기준 수준(평균으로의 회귀 점검): 출발 해 1인당 대출 중앙값
    print("\n## 출발 해 1인당 대출 중앙값(엄격, 인력 2024→2025, 공시 2024 대출)")
    g = res[0][3]
    print(pd.DataFrame({"g": g[base_ok], "k": kind[base_ok], "y": y_[2024][base_ok]}).groupby(["k", "g"]).y.median().round(1).unstack().to_string())

    # 5) 부천
    bc = df[df.ADRCD_NM.fillna("").str.contains("부천")]
    print("\n## 부천 학교(공시별 학교 수·엄격 비율·1인당 대출 중앙값)")
    print(bc.groupby(["year", "kind"]).agg(학교=("SCHUL_CODE", "size"), 엄격=("lib_s", "mean"), 대출중앙=("perstu", "median")).round(3).to_string())
    print("전국 1인당 대출 중앙값:")
    print(df.groupby(["year", "kind"]).perstu.median().round(1).unstack().to_string())

    if OUT:
        os.makedirs(OUT, exist_ok=True)
        R.to_csv(os.path.join(OUT, "P038_did_잠정.csv"), index=False)
        pd.Series(sorted(pan_codes)).to_csv(os.path.join(OUT, "P038_패널_학교코드.csv"), index=False, header=["SCHUL_CODE"])


if __name__ == "__main__":
    main()
