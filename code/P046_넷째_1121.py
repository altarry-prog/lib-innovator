"""P046 넷째 바퀴: 기본 4명에 못 미치는 관 — 자격증 판, 별표 계단 띠, 설립주체, 시도 분포(이름 없이).
정의: lab/board/P046/넷째바퀴_정의_1121.md (값을 보기 전에 고정)
실행: python3 code/P046_넷째_1121.py [gov-lib-data/data 경로]
원천(공개): data/chongram-lib/list.csv (2023년 실적, 공공누리 1유형)
출력: lab/board/P046/기본4명_묶음_1121.csv (묶음 합계만, 시도·시군구·관 이름 없음)
"""
import os, sys
import numpy as np, pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gov-lib-data/data"
L = pd.read_csv(f"{D}/chongram-lib/list.csv", encoding="utf-8-sig", dtype=str)
자격칸 = ["crqfOnePstnCnt", "crqfTwoPstnCnt", "aslbCnt"]
G = L[L.lbrryFndnMnbdNm.isin(["지자체", "교육청"])].copy()
print("[빈칸]", G[자격칸 + ["lbrjCnnmCnt", "empCnnmCnt", "fcar"]].isna().sum().to_dict())
G["정규"], G["직원"], G["면적"] = (G[c].astype(float) for c in ("lbrjCnnmCnt", "empCnnmCnt", "fcar"))
G["자격"] = G[자격칸].astype(float).sum(axis=1, skipna=False)
G["큰쪽"] = G[["정규", "자격"]].max(axis=1, skipna=False)
G["소속"], G["시도"] = G.lbrryFndnMnbdNm, G.sggCd.str[:2]

# 알려진 값
본 = (len(L), len(G), L.lbrjCnnmCnt.astype(float).sum(), int((G["정규"] < 4).sum()), int(((G["정규"] < 4) & (G["소속"] == "지자체")).sum()), int((G["정규"] == 0).sum()))
print("[알려진 값]", 본); assert 본 == (1271, 1243, 5896, 666, 605, 43)

print("[칸의 뜻] 자격증 합", G["자격"].sum(), "직원 현원 합", G["직원"].sum(), "정규 합", G["정규"].sum(),
      "| 자격>직원", (G["자격"] > G["직원"]).sum(), "자격>직원올림", (G["자격"] > np.ceil(G["직원"])).sum(), "자격>정규", (G["자격"] > G["정규"]).sum(), "자격=정규", (G["자격"] == G["정규"]).sum(),
      "자격<정규", (G["자격"] < G["정규"]).sum(), "| 자격 0", (G["자격"] == 0).sum(), "자격증 소수", (G["자격"] % 1 != 0).sum())
x, y = G["정규"] < 4, G["자격"] < 4
print("[옮겨 감] 둘 다 미만", (x & y).sum(), "정규만 미만", (x & ~y).sum(), "자격만 미만", (~x & y).sum(), "| 정규 0 인 43관의 자격>0", ((G["정규"] == 0) & (G["자격"] > 0)).sum(), "자격>=4", ((G["정규"] == 0) & ~y).sum())

띠이름 = ["330 미만", "330~660", "660~990", "990~1,320", "1,320~1,980", "1,980~3,630", "3,630 이상"]
G["띠"] = np.digitize(G["면적"], [330, 660, 990, 1320, 1980, 3630])
G["갈래"] = np.where(G["시도"].isin(["11", "26", "27", "28", "29", "30", "31", "36"]), "특별시·광역시·특별자치시", "도·특별자치도")
out = []
def 줄(축, 묶음, R):
    o = {"나눈 축": 축, "묶음": 묶음, "관 수": len(R)}
    for c, nm in (("정규", "정규"), ("자격", "자격증"), ("큰쪽", "큰 쪽")):
        k = R[c] < 4
        o[f"{nm} 판 4명 미만 관"] = int(k.sum()); o[f"{nm} 판 %"] = round(100 * k.mean(), 1); o[f"{nm} 판 4명까지 모자란 수"] = float((4 - R[c][k]).sum())
    out.append(o)
줄("전체", "국공립", G)
for s in ("지자체", "교육청"): 줄("설립주체", s, G[G["소속"] == s])
for k, nm in enumerate(띠이름): 줄("연면적(㎡)", nm, G[G["띠"] == k])
갈래들 = ("특별시·광역시·특별자치시", "도·특별자치도")
for s in 갈래들: 줄("시도 갈래", s, G[G["갈래"] == s])
T = pd.DataFrame(out); T.to_csv(f"{ROOT}/lab/board/P046/기본4명_묶음_1121.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 300, "display.max_columns", 30); print(T.to_string())

w = G["띠"].value_counts(normalize=True).sort_index()
for c in ("정규", "자격"):
    비 = (G[c] < 4).groupby(G["시도"]).mean() * 100; n = G.groupby("시도").size()
    for nm, v in (("17곳", 비), ("20관 이상", 비[n >= 20])):
        print(f"[시도 분포 {c} {nm}]", len(v), "최소·25·50·75·최대", np.round(np.percentile(v, [0, 25, 50, 75, 100]), 1), "50% 이상", (v >= 50).sum())
    print("  갈래별 시도 비율 범위", {s: (round(비[g].min(), 1), round(비[g].max(), 1), len(g)) for s in 갈래들 for g in [sorted(set(G[G["갈래"] == s]["시도"]))]})
    print("  크기 맞춤", {s: round(100 * sum(w[k] * (R[R["띠"] == k][c] < 4).mean() for k in w.index), 1) for s in 갈래들 for R in [G[G["갈래"] == s]]},
          "지자체 관만(안 맞춤)", {s: round(100 * (G[(G["갈래"] == s) & (G["소속"] == "지자체")][c] < 4).mean(), 1) for s in 갈래들})
print("교육청 관 몫", {s: round(100 * (G[G["갈래"] == s]["소속"] == "교육청").mean(), 1) for s in 갈래들})
print("띠×갈래 관 수", pd.crosstab(G["띠"], G["갈래"]).values.tolist(), "면적 0", (G["면적"] == 0).sum())
# 값을 본 뒤에 더한 확인: 시도 하나씩 뺐을 때 갈래 차이가 버티나 (이름 없이 범위만)
for c in ("정규", "자격"):
    율 = lambda R: 100 * (R[c] < 4).mean()
    a = [율(R[R["갈래"] == 갈래들[1]]) - 율(R[R["갈래"] == 갈래들[0]]) for t in sorted(set(G["시도"])) for R in [G[G["시도"] != t]]]
    print(f"[뒤에 더함 {c}] 시도 하나 뺀 갈래 차이(도 − 특별·광역시) 범위", round(min(a), 1), round(max(a), 1))
print("[뒤에 더함] 정규 3명 초과 4명 미만", ((G["정규"] > 3) & x).sum(), "| 이름에 작은도서관 뺌", *[( (~G.lbrryNm.str.contains("작은도서관")) & (G[c] < 4)).sum() for c in ("정규", "자격")])
