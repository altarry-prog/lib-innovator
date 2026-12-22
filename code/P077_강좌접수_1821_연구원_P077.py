#!/usr/bin/env python3
"""P077 도서관 강좌: 인원 칸의 뜻, 접수 시작→강좌 시작 날 수, 접수÷정원.
정의: lab/board/P077/정의_1821_연구원_P077.md  (원천은 모두 공개, 이용조건 "제한 없음")
쓰는 법: python3 code/P077_강좌접수_1821_연구원_P077.py [culture-files 폴더]
강좌 이름·관 이름·논평 칸은 찍지 않는다(강좌 이름은 같은 이름끼리 묶을 때와 시험 줄을 거를 때만 쓴다)."""
import csv, gzip, io, json, re, statistics, sys
from collections import Counter, defaultdict
from datetime import date

B = (sys.argv[1] if len(sys.argv) > 1 else "/home/claude/culture-files") + "/data/"
# 도시: 번호, 강좌이름, 대상, 접수시작, 접수종료, 강좌시작, 시작시각, 자리 수 칸
도시 = {
    "광주 서구": ("15135693", "강좌명", "대상", "접수기간시작일", "접수기간종료일", "강좌기간시작일", "강좌시작시간(시)", "모집정원"),
    "세종": ("15131237", "강좌명", "수강 대상", "신청 시작일", "신청 종료일", "운영 시작일", "강좌 시작시간", "계획 정원"),
    "의왕": ("15136612", "강좌명", "대상", "신청시작일", "신청종료일", "교육시작일", "교육시작시간", "신청인원"),
    "용인": ("15137103", "제목", "대상", "신청시작일자", "신청종료일자", "강좌시작일자", "강좌시작시간", "온라인정원"),
    "부산 동래구": ("15122630", "강좌명", "대상", None, None, "강좌시작일", "시작시간", "총접수인원"),
    "광주 동구": ("15120391", "제목", "대상", None, None, "시작일", "시간", "인원"),
}


def 읽기(번호):
    글 = gzip.open(f"{B}{번호}/latest.csv.gz").read().decode("utf-8-sig")
    줄 = list(csv.DictReader(io.StringIO(글)))
    건수 = json.load(open(f"{B}{번호}/meta.json", encoding="utf-8"))["건수"]
    assert len(줄) == 건수, (번호, len(줄), 건수)
    return 줄


def 날(s):
    try:
        return date.fromisoformat((s or "").strip()[:10])
    except ValueError:
        return None


def 수(s):
    s = (s or "").strip()
    return int(s) if re.fullmatch(r"\d+", s) else None


def 사분위(v):
    if len(v) < 2:
        return None
    return [round(x, 2) for x in statistics.quantiles(v, n=4, method="inclusive")]


def 대상묶음(t):
    t = t or ""
    아이 = re.search(r"유아|유·아동|영아|영유아|미취학|어린이|아동|아이|초등|초\s*\d|개월|(?<!\d)[1-9]\s*세(?!\s*이상)|(?<!\d)1[0-3]\s*세(?!\s*이상)", t)
    청 = re.search(r"청소년|중학|중등|고등|(?<![가-힣])[중고]\s*\d", t)
    어른 = re.search(r"성인|시니어|어르신|신?중년|청년|대학생|직장인", t)
    부모 = re.search(r"부모|양육자|보호자|육아", t)
    모두 = re.search(r"가족|누구나|시민|주민|구민|전연령|전체", t)
    if 부모 and not (아이 or 청 or 어른 or 모두):
        return "성인"
    n = bool(아이) + bool(청) + bool(어른)
    if n >= 2:
        return "섞임·누구나"
    if n == 1:
        return "아이" if 아이 else "청소년" if 청 else "성인"
    return "섞임·누구나" if 모두 else "모름"


def 때(d, s, 서구=False):
    if d is None:
        return "모름"
    if d.weekday() >= 5:
        return "주말"
    m = re.fullmatch(r"\s*(\d{1,2})\s*", s or "") if 서구 else re.search(r"(\d{1,2}):\d{2}", s or "")
    h = int(m[1]) if m else 0
    return "모름" if h == 0 else "평일 18시 뒤" if h >= 18 else "평일 낮"


def 만들기():
    모음 = {}
    for 이름, (번호, 강, 대, s, e, t, 시, 정) in 도시.items():
        줄 = 읽기(번호)
        v = []
        for r in 줄:
            시험 = bool(re.search(r"테스트|test", r[강] + r[대], re.I))
            v.append(dict(시험=시험, 강=r[강].strip(), 대=대상묶음(r[대]), 대글=r[대], s=날(r[s]) if s else None,
                          e=날(r[e]) if e else None, t=날(r[t]), 때=때(날(r[t]), r[시], 이름 == "광주 서구"), 정=수(r[정]), r=r))
        모음[이름] = v
        print(f"[재현] {이름} {번호}: {len(줄)}줄 = meta 건수, 시험 줄 {sum(x['시험'] for x in v)}")
    return 모음


def 칸검사(v, 이름, 칸):
    a = [(x, 수(x["r"][칸])) for x in v if not x["시험"]]
    있음 = [n for _, n in a if n]
    묶 = defaultdict(list)
    for x, n in a:
        if n:
            묶[x["강"]].append(n)
    겹 = [g for g in 묶.values() if len(g) > 1]
    print(f"  {이름:7}{칸:7} 줄 {len(a)} 빈칸 {sum(n is None for _, n in a)} 0 {sum(n == 0 for _, n in a)} 0보다 큼 {len(있음)}"
          f" | 5의 배수 {sum(n % 5 == 0 for n in 있음)}({100 * sum(n % 5 == 0 for n in 있음) / max(1, len(있음)):.1f}%)"
          f" | 같은 이름 묶음 {len(겹)} 중 늘 같은 수 {sum(len(set(g)) == 1 for g in 겹)}")


def 글맞대기(v, 이름, 칸):
    """대상 글에 '○명' 이 꼭 하나 있고 가족·팀·보호자·부모·'+' 가 없는 줄만."""
    짝 = []
    for x in v:
        m = re.findall(r"(\d+)\s*명", x["대글"])
        n = 수(x["r"][칸])
        if len(m) == 1 and n is not None and not x["시험"] and not re.search(r"가족|팀|보호자|부모|\+", x["대글"]):
            짝.append((int(m[0]), n))
    print(f"  {이름} {칸} 대 대상 글 ○명: {len(짝)}줄, 같음 {sum(a == b for a, b in 짝)}, 칸이 큼 {sum(b > a for a, b in 짝)}, 작음 {sum(b < a for a, b in 짝)}"
          f" | 잦은 짝 {Counter(짝).most_common(4)}")


def 찬정도(이름, v):
    """v: (대상, 때, 정원, 접수)"""
    def 줄(라벨, w):
        q = [b / a for _, _, a, b in w]
        if len(q) < 10:
            print(f"    {라벨}: {len(q)}줄(10줄 안 되어 값 안 냄)")
            return
        print(f"    {라벨}: {len(q)}줄, 사분위 {사분위(q)}, 정원 이상 {sum(x >= 1 for x in q)}({100 * sum(x >= 1 for x in q) / len(q):.1f}%),"
              f" 정원 넘음 {sum(x > 1 for x in q)}({100 * sum(x > 1 for x in q) / len(q):.1f}%), 정원 딱 {sum(x == 1 for x in q)}, 반 못 참 {sum(x < .5 for x in q)}")
    print("  " + 이름)
    줄("모두", v)
    for k in ("아이", "청소년", "성인", "섞임·누구나", "모름"):
        줄(k, [x for x in v if x[0] == k])
    for k in ("평일 낮", "평일 18시 뒤", "주말", "모름"):
        줄(k, [x for x in v if x[1] == k])


def main():
    모음 = 만들기()
    print("\n[1] 칸의 뜻")
    for 이름, 칸들 in {"광주 서구": ("모집정원", "대기정원", "대기인원", "승인인원", "취소인원"), "부산 동래구": ("총접수인원",),
                      "세종": ("계획 정원", "등록 정원"), "의왕": ("신청인원", "대기인원"),
                      "용인": ("신청정원", "온라인정원", "대기정원"), "광주 동구": ("인원", "대기인원", "최대신청인원")}.items():
        for 칸 in 칸들:
            칸검사(모음[이름], 이름, 칸)
    글맞대기(모음["부산 동래구"], "부산 동래구", "총접수인원")
    글맞대기(모음["의왕"], "의왕", "신청인원")
    글맞대기(모음["용인"], "용인", "온라인정원")
    w = 모음["광주 서구"]
    셋 = lambda x: any(수(x["r"][k]) for k in ("승인인원", "대기인원", "취소인원"))
    for 라벨, f in (("접수 시작 2025-12-16 까지", lambda d: d <= date(2025, 12, 16)), ("2025-12-17~31", lambda d: date(2025, 12, 17) <= d <= date(2025, 12, 31)),
                   ("2026-01-01~09-16", lambda d: date(2026, 1, 1) <= d <= date(2026, 9, 16)), ("2026-09-17 뒤", lambda d: d >= date(2026, 9, 17))):
        u = [x for x in w if f(x["s"])]
        print(f"  광주 서구 {라벨}: {len(u)}줄, 승인>0 {sum(수(x['r']['승인인원']) > 0 for x in u)}, 승인·대기·취소 가운데 하나라도>0 {sum(map(셋, u))}")
    print("  광주 서구 접수 시작이 17일인 줄", sum(x["s"].day == 17 for x in w), "/", len(w))
    z = 모음["세종"]
    print("  세종 해(강좌 시작)별 (줄, 등록 정원 있음)", {y: (sum((x["t"].year if x["t"] else "빈칸") == y for x in z), sum((x["t"].year if x["t"] else "빈칸") == y and 수(x["r"]["등록 정원"]) is not None for x in z)) for y in sorted({x["t"].year if x["t"] else "빈칸" for x in z}, key=str)})

    for 라벨, 첫 in (("강좌 시작 2022년부터(본 판)", 2022), ("모든 해(곁 판)", 1900)):
        print(f"\n[2] 날짜 — {라벨}")
        for 이름, v in 모음.items():
            u = [x for x in v if not x["시험"] and x["t"] and x["t"].year >= 첫]
            한사람 = sum(x["정"] == 1 for x in u)
            if 이름 == "용인":
                u = [x for x in u if x["정"] != 1]
            print(f"  {이름}: {len(u)}줄 (정원 1 줄 {한사람}{' 뺌' if 이름 == '용인' else ''}) 해 {min(x['t'] for x in u)}~{max(x['t'] for x in u)}")
            if 도시[이름][3]:
                g = [x for x in u if x["s"] and x["e"]]
                바 = [x for x in g if x["e"] >= x["s"] and x["t"] >= x["s"]]
                앞 = [(x["t"] - x["s"]).days for x in 바]
                print(f"    접수 날짜 있음 {len(g)}, 거꾸로 된 줄 {len(g) - len(바)} 뺌 → {len(바)} | 앞당김 {사분위(앞)} | 접수 기간 {사분위([(x['e'] - x['s']).days + 1 for x in 바])}"
                      f" | 마감→시작 {사분위([(x['t'] - x['e']).days for x in 바])} | 7일 안 {100 * sum(a <= 7 for a in 앞) / len(앞):.1f}% 28일 넘음 {100 * sum(a > 28 for a in 앞) / len(앞):.1f}%")
                for k in ("아이", "청소년", "성인", "섞임·누구나", "모름"):
                    q = [(x["t"] - x["s"]).days for x in 바 if x["대"] == k]
                    if len(q) >= 10:
                        print(f"      {k}: {len(q)}줄 앞당김 {사분위(q)}")
            c = Counter(x["때"] for x in u)
            안 = len(u) - c["모름"]
            print("    때(모름 뺀 몫)", {k: f"{c[k]}({100 * c[k] / 안:.1f}%)" for k in ("평일 낮", "평일 18시 뒤", "주말")}, "모름", c["모름"])
            print("    자리 수 가운데 값", {k: (len(q), statistics.median(q)) for k in ("아이", "청소년", "성인", "섞임·누구나", "모름") if len(q := [x["정"] for x in u if x["대"] == k and x["정"]]) >= 10},
                  "모두", statistics.median([x["정"] for x in u if x["정"]]))

    print("\n[3] 접수÷정원 (칸이 되는 곳만)")
    창 = [x for x in w if date(2026, 1, 1) <= x["s"] and x["e"] <= date(2026, 9, 16) and x["정"]]
    f = lambda x, *k: sum(수(x["r"][i]) for i in k)
    찬정도("광주 서구 — 승인÷모집정원", [(x["대"], x["때"], x["정"], f(x, "승인인원")) for x in 창])
    찬정도("광주 서구 — (승인+대기)÷모집정원", [(x["대"], x["때"], x["정"], f(x, "승인인원", "대기인원")) for x in 창])
    print("    승인 0 인데 대기>0 인 줄", sum(f(x, "승인인원") == 0 and f(x, "대기인원") > 0 for x in 창), "| 승인<정원인데 대기>0", sum(f(x, "승인인원") < x["정"] and f(x, "대기인원") > 0 for x in 창),
          "| 대기>0", sum(f(x, "대기인원") > 0 for x in 창), "| 대기>대기정원", sum(f(x, "대기인원") > f(x, "대기정원") for x in 창))
    찬정도("세종 — 등록 정원÷계획 정원", [(x["대"], x["때"], x["정"], 수(x["r"]["등록 정원"])) for x in z if x["정"] and 수(x["r"]["등록 정원"]) is not None])


if __name__ == "__main__":
    main()
