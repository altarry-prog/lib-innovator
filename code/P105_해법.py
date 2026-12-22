#!/usr/bin/env python3
"""P105 해법(첫 시도): 칸 여섯으로 만든 작은 로지스틱 회귀.
쓰기: python3 code/P105_해법.py <꾸러미의 "나" 방> <답.csv>
  "나" 방의 배우는몫.csv(정답 있음)·시험몫.csv(정답 없음)만 읽는다. 그냥 AI "나"가 받은 것과 똑같은 자료다.
칸: 이용자·대출·예산 합계·한 해 늘어난 책·가진 책의 지역 안 순위(두 몫의 2022 값을 합쳐 매김, 0~1), 값이 0인 칸의 수(여섯 칸 가운데).
빈칸은 0. 표준화 뒤 L2 로지스틱(C=1). 계수와 확률은 화면에 찍지 않는다(이용조건 "확인 필요").
"""
import sys
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

순위칸 = ["이용자수_연간총이용자수", "연간도서대출권수", "작년한해도서관예산현황_합계", "도서자료인쇄_연간증가장서수", "도서자료인쇄_현재총보유장서수"]
영칸 = 순위칸[:4] + ["인력현황및교육현황_직원수_직원배치", "인력현황및교육현황_자원봉사자수_봉사자배치"]

def main(방, 답):
    d = pd.read_csv(f"{방}/배우는몫.csv", dtype=str, keep_default_na=False)
    e = pd.read_csv(f"{방}/시험몫.csv", dtype=str, keep_default_na=False)
    if "멈춤" in e: sys.exit("시험 몫에 정답이 있다. 멈춘다")
    A = pd.concat([d, e], ignore_index=True)
    수 = {c: pd.to_numeric(A[c].str.replace(",", ""), errors="coerce").fillna(0) for c in set(순위칸 + 영칸)}
    X = pd.DataFrame({c: 수[c].groupby(A["지역"]).rank(pct=True) for c in 순위칸})
    X["영수"] = sum((수[c] == 0).astype(int) for c in 영칸)
    n = len(d)
    m = make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=2000)).fit(X[:n].values, d["멈춤"].astype(int))
    e["점수"] = [f"{p:.10f}" for p in m.predict_proba(X[n:].values)[:, 1]]
    e[["줄번호", "점수"]].to_csv(답, index=False)
    print("적음:", len(e), "줄")

main(*sys.argv[1:3])
