"""P046 전국 분포: 관별 사서 충족률의 사분위·100% 이상·사서 0·사서 4명 미만을 소속·연면적 구간별로, 면적 두 정의 나란히.
정의: lab/board/P046/전국분포_정의.md (계산 전에 고정)
실행: python3 code/P046_전국분포_1021.py [gov-lib-data/data 경로]
원천(공개): data/chongram-lib/list.csv(공공누리 1유형), data/population/by_sigungu_202312.csv(제한 없음, 출처 표시), 도서관법 시행령 별표 5
출력: lab/board/P046/전국분포_1021.csv (묶음 합계만, 관 이름 없음)
"""
import os, sys
import numpy as np, pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/pub/gov-lib-data/data"
L = pd.read_csv(f"{D}/chongram-lib/list.csv", encoding="utf-8-sig", dtype=str)
P = pd.read_csv(f"{D}/population/by_sigungu_202312.csv", encoding="utf-8-sig", dtype=str)
P = P[~P["시군구"].fillna("").str.strip().str.contains(" ")]
인구 = P["총인구"].astype(int).groupby(P["행정기관코드"].str[:2].replace({"42": "51", "45": "52"})).sum()
L["시도"] = L.sggCd.str[:2]
L["면적"], L["사서"], L["소속"] = L.fcar.astype(float), L.lbrjCnnmCnt.astype(float), L.lbrryFndnMnbdNm
관당 = 인구 / L.groupby("시도").size()
assert 관당.notna().all()
L["몫0"] = 4 + L["시도"].map(np.floor((관당 - 20000) / 20000).clip(lower=0))
L["연면적"] = L["몫0"] + np.floor((L["면적"] - 330) / 330).clip(lower=0)
G = L[L["소속"].isin(["지자체", "교육청"])].copy()
B = G[G.sggCd.str.startswith("4119")]

# 알려진 값
합 = lambda R, q: round(100 * R["사서"].sum() / R[q].sum(), 1)
본 = dict(줄=len(L), 관당인구=round(인구.sum() / len(L)), 사서합=L["사서"].sum(), 국공립=len(G), 기준합=G["연면적"].sum(), 현원=G["사서"].sum(),
         부천=(len(B), B["연면적"].sum(), 합(B, "연면적"), B["몫0"].sum(), 합(B, "몫0")),
         충족=((G["사서"] >= G["연면적"]).sum(), (G["사서"] >= G["몫0"]).sum()), 사서0=(G["사서"] == 0).sum())
print("[알려진 값]", 본)
assert (본["줄"], 본["관당인구"], 본["사서합"], 본["국공립"], 본["기준합"], 본["현원"]) == (1271, 40382, 5896, 1243, 13783, 5854.5)
assert 본["부천"] == (17, 218, 27.8, 85, 71.2) and 본["충족"] == (82, 471) and 본["사서0"] == 43
print("시도별 인구 몫", (관당 // 1).astype(int).to_dict(), "기본+인구 몫 분포", G["몫0"].value_counts().to_dict())

이름 = ["660 미만", "660~1,500", "1,500~3,000", "3,000~5,000", "5,000 이상"]
G["구간"] = np.digitize(G["면적"], [660, 1500, 3000, 5000])
out = []
def 줄(소속, 구간, R):
    n = len(R); o = {"소속": 소속, "연면적 구간(㎡)": 구간, "관 수": n}
    if n >= 20:
        for q, nm in (("연면적", "연면적 판"), ("몫0", "면적 몫 0 판")):
            r = 100 * R["사서"] / R[q]; a = np.percentile(r, [25, 50, 75]); k = int((R["사서"] >= R[q]).sum())
            o.update({f"{nm} 25%": round(a[0], 1), f"{nm} 가운데": round(a[1], 1), f"{nm} 75%": round(a[2], 1), f"{nm} 100% 이상 관": k, f"{nm} 100% 이상(%)": round(100 * k / n, 1)})
        o.update({"사서 0 관": int((R["사서"] == 0).sum()), "사서 4명 미만 관": int((R["사서"] < 4).sum()), "사서 4명 미만(%)": round(100 * (R["사서"] < 4).mean(), 1)})
    out.append(o)
줄("국공립", "전체", G)
for s in ("지자체", "교육청"): 줄(s, "전체", G[G["소속"] == s])
for k, nm in enumerate(이름): 줄("국공립", nm, G[G["구간"] == k])
for s in ("지자체", "교육청"):
    for k, nm in enumerate(이름): 줄(s, nm, G[(G["소속"] == s) & (G["구간"] == k)])
T = pd.DataFrame(out)
for c in T.columns:
    if c.endswith(" 관"): T[c] = T[c].astype("Int64")
T.to_csv(f"{ROOT}/lab/board/P046/전국분포_1021.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 300, "display.max_columns", 30)
print(T.to_string())
print("사서 수 가운데", G["사서"].median(), G.groupby("소속")["사서"].median().to_dict(), "연면적 구간별", G.groupby("구간")["사서"].median().to_dict())
print("[곁들임] 이름에 '작은도서관' 뺌", (~G.lbrryNm.str.contains("작은도서관")).sum(), "4명 미만", (G[~G.lbrryNm.str.contains("작은도서관")]["사서"] < 4).sum())
