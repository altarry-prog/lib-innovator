#!/usr/bin/env python3
"""P077: 앞 바퀴 네 도시 밖의 도서관 강좌 목록에서 접수 시작→강좌 시작 날 수와 접수 기간.
정의: lab/board/P077/정의_2021_연구원_P077.md (원천은 모두 공개, 이용조건 "제한 없음")
쓰는 법: python3 code/P077_다른도시접수_2021_연구원_P077.py [culture-files 폴더]
강좌·관 이름은 찍지 않는다."""
import csv, gzip, io, json, re, statistics, sys
from collections import Counter
from datetime import date

B = (sys.argv[1] if len(sys.argv) > 1 else "/home/claude/culture-files") + "/data/"
# 번호, 이름 칸, 대상 칸, 접수 시작, 접수 끝, 강좌 시작
앞 = {"광주 서구": ("15135693", "강좌명", "대상", "접수기간시작일", "접수기간종료일", "강좌기간시작일"),
      "의왕": ("15136612", "강좌명", "대상", "신청시작일", "신청종료일", "교육시작일"),
      "용인": ("15137103", "제목", "대상", "신청시작일자", "신청종료일자", "강좌시작일자"),
      "세종": ("15131237", "강좌명", "수강 대상", "신청 시작일", "신청 종료일", "운영 시작일")}
새 = {"부천": ("3075878", "강좌명", "대상", "신청기간시작일", "신청기간종료일", "교육시작일"),
      "성남": ("15037126", "강좌명", "강좌대상", "강좌접수시작일", "강좌접수종료", "강좌시작일"),
      "여수": ("15036489", "강좌명", "신청대상", "모집기간~0", "모집기간~1", "교육기간~0"),
      "경남대표도서관": ("15136569", "강좌명", "교육대상", "모집시작일", "모집종료일", "교육시작일"),
      "양주": ("15085869", "강좌명", "대상", "접수시작일자", "접수마감일자", "강좌시작일자"),
      "부산 강서구": ("15050065", "강좌명", "교육구분", "접수시작일", "접수마감일", "강좌시작일"),
      "인천 남동구": ("15040799", "프로그램명", None, "접수시작일", "접수마감일", "교육시작일"),
      "충주": ("15130728", None, None, "접수시작일", "접수종료일", "강좌시작일"),
      "울산 남구": ("15049362", "강좌명", "대상", "접수시작일", "접수종료일", "강좌시작일"),
      "창원": ("15088809", "강좌명", None, "모집공고일", "모집공고종료일", "강좌시작일"),
      "보령": ("15134507", None, "대상", "접수시작일시", "접수종료일시", "강좌시작일")}
기대 = {"광주 서구": (982, 27, 27), "의왕": (580, 20, 13), "용인": (870, 16, 12), "세종": (99, 14, 9)}


def 날(r, 칸):
    칸, _, i = 칸.partition("~")
    s = r[칸] or ""
    if i:
        p = s.split("~")
        s = p[int(i)] if len(p) > int(i) else ""
    try:
        return date.fromisoformat(s.strip()[:10])
    except ValueError:
        return None


def 셈(곳, 칸들):
    번호, 이름, 대상, s, e, t = 칸들
    줄 = list(csv.DictReader(io.StringIO(gzip.open(f"{B}{번호}/latest.csv.gz").read().decode("utf-8-sig"))))
    assert len(줄) == json.load(open(f"{B}{번호}/meta.json", encoding="utf-8"))["건수"]
    a = [r for r in 줄 if not re.search("테스트|test", "".join(r[k] or "" for k in (이름, 대상) if k), re.I)]
    b = [(날(r, s), 날(r, e), 날(r, t), r) for r in a]
    c = [x for x in b if x[2] and x[2].year >= 2022 and not (곳 == "용인" and x[3]["온라인정원"].strip() == "1")]
    d = [x for x in c if x[0] and x[1]]
    f = [x for x in d if x[1] >= x[0] and x[2] >= x[0]]
    print(f"{곳}: 줄 {len(줄)} 시험 뺌 {len(a)} 2022년 뒤 {len(c)} 날짜 있음 {len(d)} 쓴 줄 {len(f)}", end="")
    if len(f) < 50:
        print(" — 50줄 안 됨, 값 안 냄")
        return None
    q = lambda v: statistics.quantiles(v, n=4, method="inclusive")
    앞당김 = [(x[2] - x[0]).days for x in f]
    기간 = [(x[1] - x[0]).days + 1 for x in f]
    주말 = sum(x[2].weekday() >= 5 for x in c)
    print(f" | 앞당김 {q(앞당김)} 접수 기간 {q(기간)} | 7일 안 {sum(v <= 7 for v in 앞당김) / len(f):.1%} 28일 넘음 {sum(v > 28 for v in 앞당김) / len(f):.1%}"
          f" | 주말 시작 {주말}/{len(c)} | 접수 중에 강좌 시작 {sum(x[1] >= x[2] for x in f)} | 해 {dict(sorted(Counter(x[2].year for x in f).items()))}")
    return len(f), q(앞당김)[1], q(기간)[1], f


if __name__ == "__main__":
    print("[재현] C077-02")
    for k, v in 앞.items():
        assert 셈(k, v)[:3] == 기대[k], k
    print("\n[새 목록]")
    r = {k: 셈(k, v) for k, v in 새.items()}
    w = {k: v[:3] for k, v in r.items() if v}
    남 = {k: v for k, v in w.items() if k != "부천"}
    print("\n쓴 곳", len(w), "부천", w["부천"], "| 부천 밖", len(남), "앞당김", sorted(v[1] for v in 남.values()), "기간", sorted(v[2] for v in 남.values()))
    print("\n[흔들기 — 부천]")
    f = r["부천"][3]
    med = lambda g: (len(g), statistics.median((x[2] - x[0]).days for x in g), statistics.median((x[1] - x[0]).days + 1 for x in g)) if g else None
    print(" 이름에 '도서관' 이 든 운영도서관", med([x for x in f if "도서관" in x[3]["운영도서관"]]), "그 밖", med([x for x in f if "도서관" not in x[3]["운영도서관"]]))
    print(" 정원 2명 이상", med([x for x in f if (x[3]["정원"] or "0").strip().isdigit() and int(x[3]["정원"]) >= 2]))
    print(" 똑같은 줄 접음", med(list({tuple(x[3].values()): x for x in f}.values())))
    print(" 상반기·하반기 시작", med([x for x in f if x[2].month <= 6]), med([x for x in f if x[2].month > 6]))
