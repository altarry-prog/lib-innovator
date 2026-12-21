#!/usr/bin/env python3
"""P010 디오라마 확산 점수표: 시군구마다 같은 도서관 3D 지도를 만들 공개 자료가 얼마나 갖춰졌나.

쓰는 법:  python3 -I P010_확산점수표.py <culture-standard 경로> <gov-lib-data 경로> <출력 csv>
 예: python3 -I code/P010_확산점수표.py /home/claude/culture-standard /home/claude/gov-lib-data lab/board/P010/2026-12-21-점수표.csv

입력(모두 공개, 이용조건 제한 없음/공공누리 1유형):
  culture-standard/data/lbrry/latest.csv.gz            전국도서관표준데이터(공공데이터포털 15013109, 수집 2026-12-20)
  culture-standard/data/lifelong-lecture/latest.csv.gz 전국평생학습강좌표준데이터(15013110, 수집 2026-12-20)
  gov-lib-data/data/building/library_building.csv      공공도서관 건축물대장 연면적·사용승인연도(15134735, 수집 2026-12-18)
출력에는 좌표를 쓰지 않는다(집계만).

항목 정의(각 0~1, 시군구 단위. 합계 0~8):
  A1 위치       공공도서관 중 위도·경도가 있는 줄 비율
  A2 개관시간   공공도서관 중 평일 개관·폐관 시각이 있고 개관<폐관(00:00 자리표시 제외)인 줄 비율
  A3 휴관일     공공도서관 중 휴관일 칸이 '휴관·폐관·없음·-' 같은 빈말이 아닌 줄 비율
  A4 누리집     공공도서관 중 누리집 주소가 있는 줄 비율
  A5 규모       공공도서관 중 건물면적>0 이고 좌석수>0 인 줄 비율
  A6 작은도서관 작은도서관 줄 중 위도·경도가 있는 비율(작은도서관 줄이 하나도 없으면 0)
  A7 프로그램   평생학습강좌 표준데이터에 '도서관'이 장소·운영기관인 2026년 끝나는 강좌가 있으면 1, 없으면 0
  A8 건물정보   건축물대장 연면적·사용승인연도 줄 수 / 공공도서관 줄 수 (최대 1) — 줄 수 비교라 근사
  (참고, 점수에 안 넣음) B1 층별 안내도, B2 시간대별 이용: 전국 공개 원천 없음

v2(2026-12-21 20시): 시도명 정규화(전남광주통합특별시→전라남도/광주광역시)·같은 이름+주소(옛·새 시도 표기를 같게 봄) 중복 정리 추가. --nodedup 이면 규칙 2 생략.
"""
import sys
import pandas as pd

std_dir, gld_dir, out = sys.argv[1], sys.argv[2], sys.argv[3]
DEDUP = "--nodedup" not in sys.argv        # 기본: 이름+주소가 같은 줄은 기준일 늦은 것만(v2 규칙 2)
WEIGHTS = None                              # 민감도는 code/P010_민감도.py 가 따로 한다

# ── v2 규칙 1: 시도명 정규화 ──
# 표준데이터·강좌 표준데이터에 '전남광주통합특별시'(2026 통합 표기)가 옛 '전라남도'·'광주광역시'와 섞여 있다.
# 시군구 이름으로 갈라 옛 시도로 되돌린다(광주 5개 자치구 동·서·남·북·광산구 외는 전라남도).
GWANGJU_GU = {"동구", "서구", "남구", "북구", "광산구"}
SIDO_FIX = {"전남광주통합특별시": None, "광주광역시": None, "전라남도": None}


def fix_sido(sido, sgg):
    if sido in SIDO_FIX:
        return "광주광역시" if sgg in GWANGJU_GU else "전라남도"
    return sido


df = pd.read_csv(f"{std_dir}/data/lbrry/latest.csv.gz", dtype=str)
df["CTPRVN_NM"] = [fix_sido(a, b) for a, b in zip(df.CTPRVN_NM, df.SIGNGU_NM)]
n_raw = len(df)
# ── v2 규칙 2: 같은 도서관 이름+도로명주소가 두 줄 이상이면 REFERENCE_DATE 가 늦은 줄만 남긴다 ──
def _nm(x):  # 이름·주소 속 옛/새 시도 표기를 같게 본다(장흥도서관이 '전라남도교육청…'·'전남광주통합특별시교육청…' 두 이름으로 든 경우)
    return (x.fillna("").str.replace("전남광주통합특별시", "전라남도").str.replace("광주광역시", "광주").str.replace("전라남도", "전남")
             .str.replace(r"\s+", "", regex=True))


if DEDUP:
    df["_n"], df["_a"] = _nm(df.LBRRY_NM), _nm(df.RDNMADR)
    df = (df.sort_values("REFERENCE_DATE", na_position="first")
            .drop_duplicates(["LBRRY_SE", "_n", "_a"], keep="last").drop(columns=["_n", "_a"]))
print("표준데이터 줄:", n_raw, "→ 중복 정리 뒤", len(df))
pub = df[df.LBRRY_SE == "공공도서관"].copy()
small = df[df.LBRRY_SE == "작은도서관"].copy()
key = ["CTPRVN_NM", "SIGNGU_NM"]


def num(s):
    return pd.to_numeric(s, errors="coerce")


pub["a1"] = num(pub.LATITUDE).notna() & num(pub.LONGITUDE).notna()
op, cl = pub.WEEKDAY_OPER_OPEN_HHMM.fillna(""), pub.WEEKDAY_OPER_COLSE_HHMM.fillna("")
pub["a2"] = (op != "") & (cl != "") & ~((op == "00:00") & (cl == "00:00")) & (op < cl)
bad = {"", "휴관", "폐관", "없음", "-", "무"}
pub["a3"] = ~pub.CLOSE_DAY.fillna("").str.strip().isin(bad)
pub["a4"] = pub.HOMEPAGE_URL.fillna("").str.strip() != ""
pub["a5"] = (num(pub.BULD_AR) > 0) & (num(pub.SEAT_CO) > 0)
small["a6"] = num(small.LATITUDE).notna() & num(small.LONGITUDE).notna()

res = pub.groupby(key).agg(공공도서관수=("LBRRY_NM", "size"), A1_위치=("a1", "mean"), A2_개관시간=("a2", "mean"),
                          A3_휴관일=("a3", "mean"), A4_누리집=("a4", "mean"), A5_규모=("a5", "mean"))
sm = small.groupby(key).agg(작은도서관수=("LBRRY_NM", "size"), A6_작은도서관=("a6", "mean"))
res = res.join(sm, how="left")
res["작은도서관수"] = res["작은도서관수"].fillna(0).astype(int)
res["A6_작은도서관"] = res["A6_작은도서관"].fillna(0)

# A7 프로그램
lec = pd.read_csv(f"{std_dir}/data/lifelong-lecture/latest.csv.gz", dtype=str)
lib = lec[(lec.EDC_PLACE.fillna("").str.contains("도서관") | lec.OPER_INSTITUTION_NM.fillna("").str.contains("도서관"))
          & lec.EDC_END_DAY.fillna("").str.startswith("2026")]
tok = lib.INSTT_NM.fillna("").str.split()
lib = lib.assign(sido=[fix_sido(a, b) for a, b in zip(tok.str[0], tok.str[1])], sgg=tok.str[1])
have = set(zip(lib.sido, lib.sgg))
res["A7_프로그램"] = [1.0 if k in have else 0.0 for k in res.index]
unmatched = len(have - set(res.index))

# A8 건물정보
bd = pd.read_csv(f"{gld_dir}/data/building/library_building.csv", dtype=str)
bd = bd[bd["연면적㎡"].notna() & bd["사용승인연도"].notna()]
SIDO = {"강원": "강원특별자치도", "서울": "서울특별시", "경기": "경기도", "부산": "부산광역시", "대구": "대구광역시", "인천": "인천광역시",
        "광주": "광주광역시", "대전": "대전광역시", "울산": "울산광역시", "세종": "세종특별자치시", "충북": "충청북도", "충남": "충청남도",
        "전북": "전북특별자치도", "전남": "전라남도", "경북": "경상북도", "경남": "경상남도", "제주": "제주특별자치도"}
bd["sido"] = bd["시도"].map(SIDO).fillna(bd["시도"])
bd["sido"] = [fix_sido(a, b) for a, b in zip(bd["sido"], bd["시군구"])]
bcnt = bd.groupby(["sido", "시군구"]).size()
res["_b"] = [bcnt.get(k, 0) for k in res.index]
res["A8_건물정보"] = (res["_b"] / res["공공도서관수"]).clip(upper=1)
res = res.drop(columns="_b")

items = [c for c in res.columns if c[0] == "A" and c[1].isdigit()]
res["합계"] = res[items].sum(axis=1).round(3)
res["갖춘항목수(0.8이상)"] = (res[items] >= 0.8).sum(axis=1)
res = res.round(3).reset_index().rename(columns={"CTPRVN_NM": "시도", "SIGNGU_NM": "시군구"})
res = res.sort_values(["합계", "갖춘항목수(0.8이상)"], ascending=False)
res.to_csv(out, index=False, encoding="utf-8-sig")
print("시군구(공공도서관 줄 있는 곳):", len(res), " A7 짝 안 맞은 강좌 시군구:", unmatched)
print("공공도서관 줄:", len(pub), " 작은도서관 줄:", len(small))
