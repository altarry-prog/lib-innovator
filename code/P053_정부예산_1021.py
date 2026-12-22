#!/usr/bin/env python3
"""P053 셋째 바퀴: 국가 '공공도서관 개관시간 연장' 예산과 관당 지원액. 정의: lab/board/P053/정부예산_정의.md
열린재정은 공공누리 3유형 — 화면에만 찍고 해마다 금액 표를 저장소에 싣지 않는다.
비공개 보고서의 숫자는 코드에 적지 않고 본문에서 읽는다."""
import os
import re
from pathlib import Path

import pandas as pd

공개 = Path(os.environ.get("GOV_LIB_DATA", "/home/claude/pub/gov-lib-data"))
연구 = Path(os.environ.get("CULTURE_RESEARCH", "/home/claude/culture-research")) / "text"
수 = lambda s: int(s.replace(",", ""))


def 읽기(판, 해):
    p = 공개 / f"data/openfiscal/{판}/{해}_문화체육관광부.csv"
    if not p.exists():
        return None
    d = pd.read_csv(p, encoding="utf-8-sig")
    return d[d.SACTV_NM.str.startswith("공공도서관 개관시간 연장", na=False)]


합, 자율 = {}, {}
for 해 in range(2020, 2028):
    d = 읽기("ExpenditureBudgetInit5", 해)
    칸 = d.Y_YY_DFN_MEDI_KCUR_AMT
    합[해] = int(칸.sum())
    자율[해] = int(칸[d.SACTV_NM.str.contains("자율")].sum())
    print(해, "줄", len(d), "합(천원)", 합[해], "| MEDI 칸과 DFN_MEDI 칸이 같은가", bool((칸 == d.Y_YY_MEDI_KCUR_AMT).all()))
    a = 읽기("ExpenditureBudgetAdd7", 해)
    if a is not None and len(a):
        print("   추경판 차수별 합", a.groupby("SBUDG_DGR").Y_YY_DFN_KCUR_AMT.sum().to_dict())
print("2023→2027 늘어난 비율 %", round((합[2027] / 합[2023] - 1) * 100, 1))

글 = (연구 / "4030000-202500002_1.md").read_text(encoding="utf-8", errors="replace")
계획 = 수(re.search(r"지원규모; ([\d,]+)백만원", 글).group(1))
print("재현: 2024 계획(백만원)", 계획, "= 열린재정 합?", 계획 * 1000 == 합[2024])
관, 명 = re.search(r"경기도에는 (\d+)개 공공도\s*서관에 (\d+)명", 글).groups()
print("경기 2024 관당 인력", 명, "/", 관, "=", round(int(명) / int(관), 2))

글 = (연구 / "9010000-202500012_1.md").read_text(encoding="utf-8", errors="replace")
관23 = int(re.search(r"야간개관 지원\(‘23년, (\d+)개관\)", 글).group(1))
for 이름, 돈 in (("본(세 줄)", 합[2023]), ("민감도(자율만)", 자율[2023])):
    print(이름, 관23, "관 | 관당 국비(원)", round(돈 * 1000 / 관23), "| 50% 보조로 되돌린 값(원)", round(돈 * 2000 / 관23))

글 = (연구 / "6430000-202100015_1.md").read_text(encoding="utf-8", errors="replace")
백만, n = re.search(r"개관시간 연장사업\(([\d,]+)백만원\) : (\d+)개관", 글).groups()
print("엇맞춤: 충북 2020 계획 관당(원)", round(수(백만) * 1e6 / int(n)))
