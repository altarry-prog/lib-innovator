#!/usr/bin/env python3
"""P010 디오라마 확산 점수표 v3 — 연구원 재계산 (2026-12-22 02:21, 주장 C010-16 의 정의를 그대로 코드로).

쓰는 법: python3 -I code/P010_확산점수표_v3.py <culture-standard 경로> <gov-lib-data 경로> [출력.csv]
입력(모두 공개): culture-standard data/lbrry/latest.csv.gz(전국도서관표준데이터, 수집 2026-12-20, 공공누리 1유형),
  data/lifelong-lecture/latest.csv.gz(전국평생학습강좌표준데이터, 수집 2026-12-20, 공공누리 1유형),
  gov-lib-data data/building/library_building.csv(건축물대장 공공도서관, 수집 2026-12-18, 제한 없음).
출력 csv 에는 좌표를 쓰지 않는다(시군구 집계만).

정의 (C010-16 문장과 같음)
D1 단위 = (시도, 시군구). 시도 줄임말(서울·경기·전남 …)은 정식 이름으로. 시군구 이름 앞에 '시도 ' 가 붙어 있으면 뗀다.
   '전남광주통합특별시'·'전라남도'·'광주광역시' 는 시군구가 동구·서구·남구·북구·광산구면 광주광역시, 아니면 전라남도.
D2 중복 ①: (LBRRY_SE, 이름, 도로명주소 RDNMADR) 가 같으면 REFERENCE_DATE 가 가장 늦은 한 줄만(같으면 먼저 나온 줄).
   이름·주소는 세 시도 이름(전남광주통합특별시·전라남도·광주광역시)을 같은 글자로 바꾸고 공백을 모두 지워 비교.
   중복 ②: 좌표 없는 줄(위도·경도가 숫자가 아니거나 0) 은, 같은 단위·같은 LBRRY_SE·같은 이름(①처럼 정리)·같은 주소
   (첫 여는 괄호부터 끝까지 지우고 ①처럼 정리) 인 좌표 있는 줄이 있으면 버린다.
D3 분모 = 중복 정리 뒤 공공도서관(LBRRY_SE='공공도서관') 줄이 1개 이상인 단위.
D4 항목(0~1):
   A1 공공도서관 줄 중 좌표 있음 비율
   A2 공공도서관 줄 중 평일 개관·폐관이 HH:MM 꼴이고, 폐관이 '00:00' 이 아니며, 개관<폐관인 비율
   A3 공공도서관 줄 중 휴관일(CLOSE_DAY, 앞뒤 공백 지움) 이 '', '없음', '휴관', '-' 가 아닌 비율
   A4 공공도서관 줄 중 누리집(HOMEPAGE_URL) 이 빈칸 아닌 비율
   A5 공공도서관 줄 중 건물면적(BULD_AR)>0 이고 좌석수(SEAT_CO)>0 (쉼표 지우고 숫자로, 못 읽으면 0) 인 비율
   A6 작은도서관 줄 중 좌표 있음 비율(작은도서관 줄이 없으면 0)
   A7 평생학습강좌 표준데이터에서 기관명 INSTT_NM 의 첫 낱말=시도·나머지=시군구(D1 로 정리) 이고, 교육장소 EDC_PLACE
      또는 운영기관 OPER_INSTITUTION_NM 에 '도서관' 이 들고, 시작일 또는 종료일이 2026 으로 시작하는 강좌가 1개라도
      있으면 1, 없으면 0
   A8 min(1, 건축물대장 줄 중 연면적㎡·사용승인연도가 둘 다 빈 문자열이 아닌 줄 수 — 사용승인연도가 공백 한 칸(' ')인 14줄도 셈.
      --a8strip 을 주면 앞뒤 공백을 지운 뒤 빈칸 아닌 줄만(민감도)(시도·시군구 D1 로 정리) ÷ 공공도서관 줄 수)
D5 합계 = A1~A8 합(0~8, 소수 6자리 반올림). 순위 = 1 + 합계가 더 큰 단위 수(동점은 같은 순위). 경기 순위는 경기도 단위끼리 같은 방법.
"""
import csv, gzip, re, sys
from collections import Counter, defaultdict

GJ = {"동구", "서구", "남구", "북구", "광산구"}
SHORT = {"서울": "서울특별시", "부산": "부산광역시", "대구": "대구광역시", "인천": "인천광역시", "광주": "광주광역시",
         "대전": "대전광역시", "울산": "울산광역시", "세종": "세종특별자치시", "경기": "경기도", "강원": "강원특별자치도",
         "충북": "충청북도", "충남": "충청남도", "전북": "전북특별자치도", "전남": "전라남도", "경북": "경상북도",
         "경남": "경상남도", "제주": "제주특별자치도"}
THREE = ("전남광주통합특별시", "전라남도", "광주광역시")


def unit(sido, sgg):
    sido = SHORT.get(sido.strip(), sido.strip()); sgg = sgg.strip()
    if sgg.startswith(sido + " "): sgg = sgg[len(sido) + 1:]
    if sido in THREE: sido = "광주광역시" if sgg in GJ else "전라남도"
    return (sido, sgg)


def txt(s):
    for a in THREE: s = s.replace(a, "§")
    return re.sub(r"\s+", "", s)


def xy(r):
    try: return float(r["LATITUDE"]) != 0 and float(r["LONGITUDE"]) != 0
    except ValueError: return False


def hm(t):
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", (t or "").strip())
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def num(v):
    try: return float(str(v).replace(",", ""))
    except ValueError: return 0.0


A8STRIP = "--a8strip" in sys.argv; sys.argv = [a for a in sys.argv if a != "--a8strip"]
cs, gl = sys.argv[1], sys.argv[2]
L = list(csv.DictReader(gzip.open(f"{cs}/data/lbrry/latest.csv.gz", "rt", encoding="utf-8-sig")))
best = {}
for r in L:
    k = (r["LBRRY_SE"], txt(r["LBRRY_NM"]), txt(r["RDNMADR"]))
    if k not in best or r["REFERENCE_DATE"] > best[k]["REFERENCE_DATE"]: best[k] = r
R1 = list(best.values())
U = lambda r: unit(r["CTPRVN_NM"], r["SIGNGU_NM"])
k2 = lambda r: (U(r), r["LBRRY_SE"], txt(r["LBRRY_NM"]), txt(re.sub(r"\(.*$", "", r["RDNMADR"])))
withxy = {k2(r) for r in R1 if xy(r)}
R = [r for r in R1 if xy(r) or k2(r) not in withxy]
pubn = lambda rs: sum(r["LBRRY_SE"] == "공공도서관" for r in rs)
print(f"표준데이터 {len(L)}→①{len(R1)}→②{len(R)} / 공공 {pubn(L)}→{pubn(R1)}→{pubn(R)}")

P, S = defaultdict(list), defaultdict(list)
for r in R:
    if r["LBRRY_SE"] == "공공도서관": P[U(r)].append(r)
    elif r["LBRRY_SE"] == "작은도서관": S[U(r)].append(r)
units = list(P)
prog = set()
for x in csv.DictReader(gzip.open(f"{cs}/data/lifelong-lecture/latest.csv.gz", "rt", encoding="utf-8-sig")):
    t = x["INSTT_NM"].split()
    if len(t) >= 2 and "도서관" in (x["EDC_PLACE"] + x["OPER_INSTITUTION_NM"]) and (x["EDC_START_DAY"].startswith("2026") or x["EDC_END_DAY"].startswith("2026")):
        prog.add(unit(t[0], " ".join(t[1:])))
B = Counter(unit(x["시도"], x["시군구"]) for x in csv.DictReader(open(f"{gl}/data/building/library_building.csv", encoding="utf-8-sig"))
            if ((x["연면적㎡"].strip() and x["사용승인연도"].strip()) if A8STRIP else (x["연면적㎡"] and x["사용승인연도"])))

share = lambda rs, f: sum(1 for r in rs if f(r)) / len(rs) if rs else 0.0
T = {}
for u in units:
    p = P[u]; n = len(p)
    a = {"A1": share(p, xy),
         "A2": share(p, lambda r: (o := hm(r["WEEKDAY_OPER_OPEN_HHMM"])) is not None and (c := hm(r["WEEKDAY_OPER_COLSE_HHMM"])) is not None
                     and r["WEEKDAY_OPER_COLSE_HHMM"].strip() != "00:00" and o < c),
         "A3": share(p, lambda r: r["CLOSE_DAY"].strip() not in ("", "없음", "휴관", "-")),
         "A4": share(p, lambda r: bool(r["HOMEPAGE_URL"].strip())),
         "A5": share(p, lambda r: num(r["BULD_AR"]) > 0 and num(r["SEAT_CO"]) > 0),
         "A6": share(S[u], xy), "A7": 1.0 if u in prog else 0.0, "A8": min(1.0, B[u] / n)}
    a["합계"] = round(sum(a.values()), 6); a["공공"] = n; a["작은"] = len(S[u]); a["건물"] = B[u]
    T[u] = a
rank = lambda D: {u: 1 + sum(D[w]["합계"] > D[u]["합계"] for w in D) for u in D}
RK = rank(T); GG = {u: a for u, a in T.items() if u[0] == "경기도"}; RG = rank(GG)
bu = ("경기도", "부천시")
print("분모(공공도서관 있는 단위)", len(T), "| 8.0:", [u[1] for u in T if T[u]["합계"] >= 8 - 1e-9], "| 7.0 이상", sum(T[u]["합계"] >= 7 - 1e-9 for u in T))
print("부천", {k: round(v, 3) for k, v in T[bu].items()}, "전국", RK[bu], "경기", RG[bu], "(경기 단위", len(GG), ")")
print("0.8 미만 단위 수", {k: sum(a[k] < 0.8 for a in T.values()) for k in ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"]})
print("7.0 이상 시도별", Counter(u[0] for u in T if T[u]["합계"] >= 7 - 1e-9).most_common())
if len(sys.argv) > 3:
    with open(sys.argv[3], "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["시도", "시군구", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "합계", "전국순위", "공공줄", "작은줄", "건물줄"])
        for u in sorted(T, key=lambda u: (RK[u], u)):
            a = T[u]; w.writerow([u[0], u[1]] + [round(a[k], 3) for k in ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"]] + [round(a["합계"], 3), RK[u], a["공공"], a["작은"], a["건물"]])
    print("썼음", sys.argv[3])
