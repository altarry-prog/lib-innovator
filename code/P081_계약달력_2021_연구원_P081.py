"""P081 도서관 이름 용역 계약의 맺은 달 — 정의: lab/board/P081/정의_2021_연구원_P081.md
사용: python3 code/P081_계약달력_2021_연구원_P081.py [gov-lib-data 경로]"""
import json
import math
import re
import sys
import pandas as pd

R = (sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gov-lib-data") + "/data/g2b_culture/"
USE = ["_id", "cntrctNm", "cntrctCnclsDate", "cntrctDate", "cntrctDtlInfoUrl", "cntrctInsttCd", "cntrctInsttJrsdctnDivNm",
       "cntrctPrd", "pubPrcrmntLrgClsfcNm", "rgstDt", "thtmCntrctAmt", "totCntrctAmt", "wbgnDate", "thtmScmpltDate"]
d = pd.concat([pd.read_csv(R + f, dtype=str, keep_default_na=False, usecols=USE)
               for f in [f"contract-{y}.csv" for y in range(2016, 2025)] + ["contract.csv"]])
assert len(d) == json.load(open(R + "meta.json"))["건수"]["contract"] == 197861
print("줄 수 = meta 건수", len(d))
A = d[d.cntrctNm.str.contains("도서관")].copy()
A["no"] = A.cntrctDtlInfoUrl.str.extract(r"ctrtNo=([^&]*)")[0]
A["ord"] = A.cntrctDtlInfoUrl.str.extract(r"ctrtChgOrd=([^&]*)")[0].astype(int)
Y3 = ["2022", "2023", "2024"]
L = A[A.cntrctCnclsDate.str[:4].isin(Y3)].copy()
F0 = A.sort_values(["no", "ord", "rgstDt", "_id"]).drop_duplicates("no")
F0 = F0[F0.cntrctCnclsDate.str[:4].isin(Y3)].copy()
F = F0[F0.ord == 0].copy()
for x in (L, F0, F):
    x["y"], x["m"] = x.cntrctCnclsDate.str[:4].astype(int), x.cntrctCnclsDate.str[5:7].astype(int)
print("줄 판", len(L), "(변경 차수 1 이상", (L.ord > 0).sum(), ") / 계약 판", len(F), "/ 차수 0 없음", len(F0) - len(F))
print("체결일≠계약일(줄 판)", (L.cntrctCnclsDate != L.cntrctDate).sum(), "그중 계약일이 늦음", (L.cntrctDate > L.cntrctCnclsDate).sum())
pct = lambda a, b: float(round(100 * a / b, 1))


def cal(x, w=None):
    s = x.groupby("m").size() if w is None else x.groupby("m")[w].sum()
    return {int(k): pct(v, s.sum()) for k, v in s.items()}


print("\n[1] 달별 몫\n줄 판", cal(L), "12월", (L.m == 12).sum(), "\n계약 판", cal(F), "12월", (F.m == 12).sum(), "1월", (F.m == 1).sum())
for y in (2022, 2023, 2024):
    print(y, "줄", (L.y == y).sum(), cal(L[L.y == y])[12], "| 계약", (F.y == y).sum(), "12월", cal(F[F.y == y])[12], "1월", cal(F[F.y == y])[1])

for c in ("cntrctCnclsDate", "wbgnDate", "thtmScmpltDate"):
    F[c + "_"] = pd.to_datetime(F[c].str[:10], errors="coerce")
S, E = F.wbgnDate_, F.thtmScmpltDate_
unk = S.isna() | E.isna()
ga = ~unk & (S.dt.year > F.y)
na = ~unk & ~ga & (E.dt.year > F.y)
nxt = (E - pd.to_datetime((F.y + 1).astype(str) + "-01-01")).dt.days + 1
span = (E - S).dt.days + 1
F["k"] = "다"
F.loc[ga, "k"], F.loc[na, "k"], F.loc[unk, "k"] = "가", "나", "모름"
F["next"] = ga | (na & (nxt / span >= .9))
D = F[F.m == 12]


def days(s):
    m = re.fullmatch(r"(?:착공후|계약체결후)?\s*(\d+)\s*일?", s.strip()) or re.search(r"금차\s*(\d+)\s*일", s)
    return int(m[1]) if m else None


print("\n[2] 12월 계약", len(D), D.k.value_counts().to_dict(), "거의 다 다음 해", D.next.sum(), pct(D.next.sum(), len(D)), "| 아는 것 분모", pct(D.next.sum(), (D.k != "모름").sum()))
print("가 몫", pct((D.k == "가").sum(), len(D)), "다 몫", pct((D.k == "다").sum(), len(D)))
e = D[D.thtmScmpltDate_.notna()]
print("끝이 다음 해", (e.thtmScmpltDate_.dt.year > e.y).sum(), "/", len(e), pct((e.thtmScmpltDate_.dt.year > e.y).sum(), len(e)))
print("시작 1월 1~5일", pct(((D.wbgnDate_.dt.month == 1) & (D.wbgnDate_.dt.day <= 5) & (D.k == "가")).sum(), len(D)), "| 끝이 다음 해 12월", pct(((D.thtmScmpltDate_.dt.month == 12) & (D.thtmScmpltDate_.dt.year == D.y + 1)).sum(), len(D)))
for y in (2022, 2023, 2024):
    q = D[D.y == y]
    print(y, len(q), "다음 해", pct(q.next.sum(), len(q)), "다", pct((q.k == "다").sum(), len(q)))
for n, x in (("전체", F), ("12월", D)):
    N = x.cntrctPrd.map(days)
    diff = ((x.thtmScmpltDate_ - x.wbgnDate_).dt.days + 1 - N).dropna()
    print("기간 검산", n, "못 읽음", N.isna().sum(), "견줌", len(diff), "1일 안", pct((diff.abs() <= 1).sum(), len(diff)))
print("달마다 '거의 다 다음 해' 몫", {int(m): pct(g.next.sum(), len(g)) for m, g in F.groupby("m")})
T = F[~F.next & (F.k != "모름")]
print("덜어 낸 달력", len(T), cal(T), "12월", (T.m == 12).sum(), "| 해별 12월", {y: cal(T[T.y == y])[12] for y in (2022, 2023, 2024)})

F["big"] = F.pubPrcrmntLrgClsfcNm.str.strip()
F["a"], F["t"] = F.thtmCntrctAmt.astype(float), F.totCntrctAmt.astype(float)
D, T = F[F.m == 12], F[~F.next & (F.k != "모름")]
print("\n[3] 갈래(500건 이상)")
for b, n in F.big.value_counts().items():
    if n < 500:
        break
    x = F[F.big == b]
    dd, tt = x[x.m == 12], T[T.big == b]
    print(b, n, "12월", cal(x)[12], "1월", cal(x)[1], "| 12월 중 다음 해", pct(dd.next.sum(), len(dd)), f"({len(dd)})", "| 덜어 낸 12월", cal(tt)[12], "| 금액 12월", cal(x, "a")[12], {y: cal(x[x.y == y])[12] for y in (2022, 2023, 2024)})

print("\n[4] 금액 몫(이번 계약분)", cal(F, "a"), "\n총액", cal(F, "t"))
k = math.ceil(len(F) * .01)
C = F.sort_values(["a", "no"], ascending=[False, True]).iloc[k:]
print("위 1%", k, "건이 금액의", pct(F.a.sum() - C.a.sum(), F.a.sum()), "| 뺀 판", cal(C, "a"))
print("해별 12월 금액", {y: cal(F[F.y == y], "a")[12] for y in (2022, 2023, 2024)}, "뺀 판", {y: cal(C[C.y == y], "a")[12] for y in (2022, 2023, 2024)})
print("12월 금액 중 다음 해 일", pct(D[D.next].a.sum(), D.a.sum()), "| 덜어 낸 금액 달력", cal(T, "a"))
print("가운데 값: 12월", D.a.median(), "그 밖", F[F.m != 12].a.median())

print("\n[5] 민감도 12월 몫")
r = F.rgstDt.str[5:7].astype(int)
print("① 등록일", pct((r == 12).sum(), len(F)), "② 이른 줄 다", cal(F0)[12])
for n, x in (("③ 교육기관 뺌", F[F.cntrctInsttJrsdctnDivNm != "교육기관"]), ("③' 교육기관만", F[F.cntrctInsttJrsdctnDivNm == "교육기관"]),
             ("④ 겹침", F.drop_duplicates(["cntrctInsttCd", "cntrctNm", "cntrctCnclsDate", "totCntrctAmt"])),
             ("⑤ 짓기 이름 뺌", F[~F.cntrctNm.str.contains("설계|감리|건립|신축|증축|리모델링|공사")])):
    print(n, len(x), "12월", cal(x)[12], "1~3월", [cal(x)[i] for i in (1, 2, 3)], "12월 중 다음 해", pct(x[x.m == 12].next.sum(), (x.m == 12).sum()))

print("\n[6] 보탬(정의 8절): 거울 시험·한 해 통째")
nm = F.cntrctCnclsDate_.dt.to_period("M").dt.to_timestamp() + pd.offsets.MonthBegin(1)
sp = (F.thtmScmpltDate_ - F.wbgnDate_).dt.days + 1
F["mir"] = (F.k != "모름") & ((F.wbgnDate_ >= nm) | ((F.thtmScmpltDate_ >= nm) & (((F.thtmScmpltDate_ - nm).dt.days + 1) / sp >= .9)))
print("다음 달 잣대 달별", {int(m): pct(g.mir.sum(), len(g)) for m, g in F.groupby("m")}, "| 1~11월", pct(F[F.m < 12].mir.sum(), (F.m < 12).sum()), "12월", pct(F[F.m == 12].mir.sum(), (F.m == 12).sum()))
s_, e_ = F.wbgnDate_, F.thtmScmpltDate_
F["yr1"] = (s_.dt.month == 1) & (s_.dt.day <= 5) & (e_.dt.month == 12) & (e_.dt.day >= 26) & (s_.dt.year == e_.dt.year)
D = F[F.m == 12]
D1 = D[D.yr1 & (D.wbgnDate_.dt.year == D.y + 1)]
print("12월 중 한 해 통째", len(D1), pct(len(D1), len(D)), "금액", pct(D1.a.sum(), D.a.sum()), "해별", {y: pct((D1.y == y).sum(), (D.y == y).sum()) for y in (2022, 2023, 2024)})
print("한 해 통째 계약 모두", F.yr1.sum(), "그중 맺은 달", {int(k): int(v) for k, v in F[F.yr1].m.value_counts().items()})
U = F[~F.yr1]
print("통째 뺀 달력", len(U), cal(U), "12월", (U.m == 12).sum(), {y: cal(U[U.y == y])[12] for y in (2022, 2023, 2024)}, "금액", cal(U, "a")[12])
for b in F.big.value_counts().index[:6]:
    q = D[D.big == b]
    print(b, "12월 중 한 해 통째", pct((q.yr1 & (q.wbgnDate_.dt.year == q.y + 1)).sum(), len(q)), "통째 뺀 12월", cal(U[U.big == b])[12])
r12 = U[U.m == 12]
print("통째 뺀 12월의 맺은 날 21일 이후", pct((r12.cntrctCnclsDate_.dt.day >= 21).sum(), len(r12)), "가/나/다/모름", r12.k.value_counts().to_dict())
