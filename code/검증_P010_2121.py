"""P010 디오라마 확산 점수표 — Opus 검증원 독립 재계산 (2026-12-21 21시).

연구원 코드(code/P010_*.py)를 보지 않고 claims 정의만으로 다시 짰다.
쓰는 법:
  python3 -I code/검증_P010_2121.py <culture-standard 경로> <gov-lib-data 경로> [출력.csv]
출력: 화면에 주장별 값. 출력.csv 를 주면 시군구별 점수(좌표 없음, 집계만).

규칙
- 단위: (시도, 시군구). 시도는 '전남광주통합특별시'·'전라남도'·'광주광역시'를
  시군구 이름으로 갈라 광주광역시(동·서·남·북·광산구) / 전라남도(나머지)로 되돌린다.
  시군구 이름 앞에 시도 이름이 붙은 것('서울특별시 도봉구')은 뗀다.
  분모 = 표준데이터 전체 줄(종류 무관)에 나오는 (시도, 시군구) 짝.
- 중복 제거(dedup='v2'): 구분+이름+도로명주소(시도 표기 통일, 공백 제거) 같으면 REFERENCE_DATE 늦은 줄만.
- 중복 제거(dedup='v3', GPT 반론 규칙): v2 뒤, 좌표가 빈 줄은 같은 시군구·같은 구분에서
  '주소 정규화(괄호 뒤 지우고 공백 지움)'와 이름이 같은 좌표 있는 줄이 있으면 그 줄과 합친다(빈 줄을 버림).
  변형 v3a: 이름 조건 없이 주소만 같으면 합침.
- A1 공공도서관 줄 중 좌표 있음 / A2 평일 개관<폐관(00:00 자리표시 제외) / A3 휴관일 칸이
  빈칸·'없음'·'휴관'·'-' 아님 / A4 누리집 있음 / A5 건물면적>0 그리고 좌석>0 /
  A6 작은도서관 줄 중 좌표 있음(줄 없으면 0) /
  A7 평생학습강좌 표준데이터에서 기관명(INSTT_NM)이 '시도 시군구'이고 장소 또는 운영기관에 '도서관'이 든
     강좌 중 시작일이나 종료일이 2026년인 것이 있으면 1 /
  A8 min(1, 건축물대장 줄(연면적·사용승인연도 있음) 수 ÷ 공공도서관 줄 수), 공공도서관 0이면 0.
  공공도서관 줄이 0인 곳은 A1~A5 = 0.
- 합계 = A1~A8. 순위는 합계 내림차순, 동점은 같은 순위(min). 비교는 소수 6자리 반올림 뒤.
"""
import csv, gzip, re, sys
from collections import Counter, defaultdict

GJ = {"동구", "서구", "남구", "북구", "광산구"}
SHORT = {"서울": "서울특별시", "부산": "부산광역시", "대구": "대구광역시", "인천": "인천광역시", "광주": "광주광역시",
         "대전": "대전광역시", "울산": "울산광역시", "세종": "세종특별자치시", "경기": "경기도", "강원": "강원특별자치도",
         "충북": "충청북도", "충남": "충청남도", "전북": "전북특별자치도", "전남": "전라남도", "경북": "경상북도",
         "경남": "경상남도", "제주": "제주특별자치도"}


def norm_unit(sido, sgg):
    sido = SHORT.get(sido.strip(), sido.strip())
    sgg = sgg.strip()
    for p in (sido + " ",):
        if sgg.startswith(p):
            sgg = sgg[len(p):]
    if sido in ("전남광주통합특별시", "전라남도", "광주광역시"):
        sido = "광주광역시" if sgg in GJ else "전라남도"
    return sido, sgg


KEYSTYLE = {"v": "strict"}
A2_STRICT = False


def unify_text(s):
    if KEYSTYLE["v"] == "researcher":  # 연구원 v2 키: 통합→전라남도→전남, 광주광역시→광주 (광주 옛/새 줄은 안 합쳐짐)
        s = s.replace("전남광주통합특별시", "전라남도").replace("전라남도", "전남").replace("광주광역시", "광주")
    else:  # 엄격: 세 이름을 한 표시로 — 광주 옛 줄(광주광역시)과 새 줄(통합) 도 합쳐짐
        for a in ("전남광주통합특별시", "전라남도", "광주광역시"):
            s = s.replace(a, "§")
    return re.sub(r"\s+", "", s)


def addr_key(s):
    s = re.sub(r"\(.*$", "", s)  # 괄호 뒤 지움
    return unify_text(s)


def has_xy(x):
    try:
        return float(x["LATITUDE"]) != 0 and float(x["LONGITUDE"]) != 0
    except ValueError:
        return False


def hm(t):
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", (t or "").strip())
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def num(v):
    try:
        return float(str(v).replace(",", ""))
    except ValueError:
        return 0.0


def load(cs, gl):
    lib = list(csv.DictReader(gzip.open(f"{cs}/data/lbrry/latest.csv.gz", "rt", encoding="utf-8-sig")))
    lec = list(csv.DictReader(gzip.open(f"{cs}/data/lifelong-lecture/latest.csv.gz", "rt", encoding="utf-8-sig")))
    bld = list(csv.DictReader(open(f"{gl}/data/building/library_building.csv", encoding="utf-8-sig")))
    return lib, lec, bld


def dedup(rows, mode):
    if mode == "none":
        return rows
    best = {}
    for x in rows:
        k = (x["LBRRY_SE"], unify_text(x["LBRRY_NM"]), unify_text(x["RDNMADR"]))
        if k not in best or x["REFERENCE_DATE"] > best[k]["REFERENCE_DATE"]:
            best[k] = x
    out = list(best.values())
    if mode == "v2":
        return out
    # v3: 좌표 빈 줄을 같은 주소(+이름)의 좌표 있는 줄과 합침
    withxy = set()
    for x in out:
        if has_xy(x):
            u = norm_unit(x["CTPRVN_NM"], x["SIGNGU_NM"])
            withxy.add((u, x["LBRRY_SE"], addr_key(x["RDNMADR"])) + ((unify_text(x["LBRRY_NM"]),) if mode == "v3" else ()))
    res = []
    for x in out:
        if not has_xy(x):
            u = norm_unit(x["CTPRVN_NM"], x["SIGNGU_NM"])
            k = (u, x["LBRRY_SE"], addr_key(x["RDNMADR"])) + ((unify_text(x["LBRRY_NM"]),) if mode == "v3" else ())
            if k in withxy:
                continue
        res.append(x)
    return res


def score(lib, lec, bld, mode="v2", universe="pub"):
    rows = dedup(lib, mode)
    if universe == "all":  # 표준데이터 모든 줄의 시군구
        units = {norm_unit(x["CTPRVN_NM"], x["SIGNGU_NM"]) for x in lib}
    else:  # 공공도서관 줄이 1개 이상 있는 시군구(연구원 234곳과 같은 분모)
        units = {norm_unit(x["CTPRVN_NM"], x["SIGNGU_NM"]) for x in rows if x["LBRRY_SE"] == "공공도서관"}
    P, S = defaultdict(list), defaultdict(list)
    for x in rows:
        u = norm_unit(x["CTPRVN_NM"], x["SIGNGU_NM"])
        if x["LBRRY_SE"] == "공공도서관":
            P[u].append(x)
        elif x["LBRRY_SE"] == "작은도서관":
            S[u].append(x)
    prog = set()
    for x in lec:
        t = x["INSTT_NM"].split()
        if len(t) < 2:
            continue
        if "도서관" not in (x["EDC_PLACE"] + x["OPER_INSTITUTION_NM"]):
            continue
        if not (x["EDC_START_DAY"].startswith("2026") or x["EDC_END_DAY"].startswith("2026")):
            continue
        prog.add(norm_unit(t[0], " ".join(t[1:])))
    B = Counter()
    for x in bld:
        if x["연면적㎡"] and x["사용승인연도"]:
            B[norm_unit(x["시도"], x["시군구"])] += 1
    table = {}
    for u in units:
        p = P[u]; n = len(p)
        def share(f, rs=p):
            return sum(1 for x in rs if f(x)) / len(rs) if rs else 0.0
        a = {
            "A1": share(has_xy),
            # A2: 폐관 '00:00' 은 자리표시로 보고 뺀다. 개관 00:00~폐관 23:59(무인 스마트도서관)는 인정.
            #     (A2_STRICT=True 이면 개관 00:00 도 뺀다 — 처음 내 해석, 결과 차이는 진행 글 참고)
            "A2": share(lambda x: (o := hm(x["WEEKDAY_OPER_OPEN_HHMM"])) is not None and (c := hm(x["WEEKDAY_OPER_COLSE_HHMM"])) is not None
                        and not (A2_STRICT and x["WEEKDAY_OPER_OPEN_HHMM"] == "00:00") and x["WEEKDAY_OPER_COLSE_HHMM"] != "00:00" and o < c),
            "A3": share(lambda x: x["CLOSE_DAY"].strip() not in ("", "없음", "휴관", "-")),
            "A4": share(lambda x: bool(x["HOMEPAGE_URL"].strip())),
            "A5": share(lambda x: num(x["BULD_AR"]) > 0 and num(x["SEAT_CO"]) > 0),
            "A6": share(has_xy, S[u]),
            "A7": 1.0 if u in prog else 0.0,
            "A8": min(1.0, B[u] / n) if n else 0.0,
        }
        a["합계"] = round(sum(a[k] for k in a), 6)
        a["공공"] = n; a["작은"] = len(S[u]); a["건물"] = B[u]
        table[u] = a
    unmatched_b = [u for u in B if u not in units]
    return table, rows, unmatched_b


def ranks(table, key=lambda a: a["합계"]):
    vals = {u: round(key(a), 6) for u, a in table.items()}
    return {u: 1 + sum(1 for w in vals.values() if w > v) for u, v in vals.items()}, vals


def report(table, label):
    r, v = ranks(table)
    bc = ("경기도", "부천시")
    gg = {u: a for u, a in table.items() if u[0] == "경기도"}
    rg, _ = ranks(gg)
    print(f"--- {label}: 시군구 {len(table)}곳")
    print(" 8.0:", [u[1] for u in table if v[u] >= 8 - 1e-9], " 7.0이상:", sum(1 for u in table if v[u] >= 7 - 1e-9))
    print(" 부천:", {k: round(table[bc][k], 3) for k in table[bc]}, "전국", r[bc], "경기", rg[bc])
    print(" <0.8:", {k: sum(1 for a in table.values() if a[k] < 0.8) for k in ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"]})
    return r, v


WEIGHTS = {
    "A7·A8 뺌": {"A7": 0, "A8": 0},
    "A1·A6 2배": {"A1": 2, "A6": 2},
    "A7·A8 2배": {"A7": 2, "A8": 2},
    "A1~A5만": {"A6": 0, "A7": 0, "A8": 0},
}


def sens(table, base_v):
    top = {u for u in table if base_v[u] >= 7 - 1e-9}
    N = len(top)
    for name, w in WEIGHTS.items():
        def key(a, w=w):
            ws = {k: w.get(k, 1) for k in ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"]}
            return sum(a[k] * ws[k] for k in ws) * 8 / sum(ws.values())
        r, v = ranks(table, key)
        topn = {u for u in table if r[u] <= N}
        print(f"  {name}: 부천 {r[('경기도', '부천시')]}위, 상위{N}(동점포함 {len(topn)}곳)과 겹침 {len(top & topn)}")


if __name__ == "__main__":
    cs, gl = sys.argv[1], sys.argv[2]
    lib, lec, bld = load(cs, gl)
    pub = lambda rs: sum(1 for x in rs if x["LBRRY_SE"] == "공공도서관")
    res = {}
    for ks, mode, uni in (("researcher", "none", "pub"), ("researcher", "v2", "pub"), ("researcher", "v2", "all"),
                          ("strict", "v2", "pub"), ("researcher", "v3", "pub"), ("researcher", "v3a", "pub"),
                          ("strict", "v3", "pub"), ("strict", "v3a", "pub")):
        KEYSTYLE["v"] = ks
        t, rows, ub = score(lib, lec, bld, mode, uni)
        mode = f"{ks}-{mode}-{uni}"
        print(f"[{mode}] 줄 {len(lib)}→{len(rows)}, 공공 {pub(lib)}→{pub(rows)}, 건축물대장 못 짝지은 시군구 {ub}")
        r, v = report(t, mode)
        sens(t, v)
        res[mode] = (t, r, v)
    # v2 vs v3 차이
    t2, r2, v2 = res["researcher-v2-pub"]; t3, r3, v3 = res["strict-v3-pub"]
    ch = [(u, round(v2[u], 3), round(v3[u], 3)) for u in t2 if abs(v2[u] - v3[u]) > 1e-9]
    print("v2(연구원 키)→v3(엄격 키+좌표 합침) 점수 바뀐 시군구", len(ch), sorted(ch, key=lambda z: z[2] - z[1], reverse=True)[:15])
    for u in [("인천광역시", "부평구"), ("인천광역시", "남동구"), ("인천광역시", "연수구")]:
        print(" ", u[1], "A1 v2", round(t2[u]["A1"], 3), f"(공공 {t2[u]['공공']})", "→ v3", round(t3[u]["A1"], 3), f"(공공 {t3[u]['공공']})",
              "| v3a", round(res["strict-v3a-pub"][0][u]["A1"], 3), f"(공공 {res['strict-v3a-pub'][0][u]['공공']})")
    top2 = {u for u in t2 if v2[u] >= 7 - 1e-9}; top3 = {u for u in t3 if v3[u] >= 7 - 1e-9}
    print(" 7.0이상 v2·v3 같은 곳인가:", top2 == top3)
    print("7.0 문턱 넘나든 곳", [c for c in ch if (c[1] >= 7) != (c[2] >= 7)])
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["시도", "시군구", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "합계_v2", "순위_v2", "합계_v3", "순위_v3", "공공줄_v2", "작은줄_v2", "건물줄"])
            for u in sorted(t2, key=lambda u: -v2[u]):
                a = t2[u]
                w.writerow([u[0], u[1]] + [round(a[k], 3) for k in ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"]]
                           + [round(v2[u], 3), r2[u], round(v3[u], 3), r3[u], a["공공"], a["작은"], a["건물"]])
