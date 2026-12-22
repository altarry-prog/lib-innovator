#!/usr/bin/env python3
"""쉬운 강좌 안내(P096) 표본 뽑기. 규칙은 출품/시연/쉬운-강좌-안내/시험.md 4절.

  python3 code/시연_쉬운강좌_표본.py [culture-standard 경로]
내는 것: 출품/시연/쉬운-강좌-안내/표본/{연습,시험}.csv — 시험 줄의 내용은 화면에 찍지 않는다.
"""
import csv, datetime, gzip, io, random, re, sys
from collections import Counter
from pathlib import Path

뿌리 = Path(__file__).resolve().parents[1]
자료 = Path(sys.argv[1] if len(sys.argv) > 1 else 뿌리.parent / "culture-standard")
낼곳 = 뿌리 / "출품/시연/쉬운-강좌-안내/표본"
칸 = {"강좌 이름": "LCTRE_NM", "시작일": "EDC_START_DAY", "요일": "OPER_DAY", "시작 시각": "EDC_START_TIME",
      "장소": "EDC_PLACE", "대상": "EDC_TRGET_TYPE", "수강료": "LCTRE_COST", "접수 방법": "RCEPT_MTH_TYPE"}
부서 = re.compile(r"도서관(정책|운영|사업|지원)?과")
사람 = re.compile("작가|저자|강사|교수|박사|선생|대표|감독|시인|화가|가수|소설가|아나운서|만남|초청|북토크|북콘서트")
전화 = re.compile(r"\d{2,4}[-.) ]+\d{3,4}[-. ]\d{4}|01\d{8,9}")
주소 = re.compile(r"[가-힣](로|길)\s*\d+[가-힣]?길?\s*\d*")
씨앗 = 20261223


def 도서관인가(r):
    return any("도서관" in 부서.sub("", r[k]) for k in ("OPER_INSTITUTION_NM", "EDC_PLACE"))


def 찼나(v):
    if not all(v.values()):
        return False
    try:
        datetime.date.fromisoformat(v["시작일"])
    except ValueError:
        return False
    return bool(re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", v["시작 시각"]) and v["시작 시각"] != "00:00"
                and v["수강료"].isdigit() and re.search("[월화수목금토일]", v["요일"]))


def 기관(r):
    이름 = r["OPER_INSTITUTION_NM"].strip()
    끝 = 이름.split()[-1] if 이름 else "(빈칸)"
    return 끝 if "도서관" in 끝 else 이름 or "(빈칸)"


def main():
    with gzip.open(자료 / "data/lifelong-lecture/latest.csv.gz") as f:
        줄들 = list(csv.DictReader(io.TextIOWrapper(f, "utf-8-sig")))
    도서관 = [r for r in 줄들 if 도서관인가(r)]
    후보, 참 = [], 0
    for r in 도서관:
        v = {k: r[c].strip() for k, c in 칸.items()}
        if not 찼나(v):
            continue
        참 += 1
        if 사람.search(v["강좌 이름"]) or 전화.search(" ".join(v.values())) or 주소.search(v["장소"]):
            continue
        날 = datetime.date.fromisoformat(v["시작일"])
        후보.append((기관(r), {**v, "시작일의 요일": "월화수목금토일"[날.weekday()] + "요일"}))
    난수 = random.Random(씨앗)
    난수.shuffle(후보)
    센, 본, 뽑힘 = Counter(), set(), []
    for 곳, v in 후보:
        열쇠 = re.sub(r"\s", "", v["강좌 이름"])
        if 센[곳] >= 2 or 열쇠 in 본:
            continue
        센[곳] += 1; 본.add(열쇠); 뽑힘.append((곳, v))
        if len(뽑힘) == 120:
            break
    곳들 = sorted({곳 for 곳, _ in 뽑힘})
    난수.shuffle(곳들)
    시험곳, 수 = set(), 0
    for 곳 in 곳들:
        if 수 + 센[곳] <= 60:
            시험곳.add(곳); 수 += 센[곳]
    낼곳.mkdir(parents=True, exist_ok=True)
    for 이름, 글자, 쪽 in (("연습", "D", False), ("시험", "T", True)):
        묶음 = [v for 곳, v in 뽑힘 if (곳 in 시험곳) == 쪽]
        with open(낼곳 / f"{이름}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["번호", *칸, "시작일의 요일"], lineterminator="\n")
            w.writeheader()
            w.writerows({"번호": f"{글자}{i:02d}", **v} for i, v in enumerate(묶음, 1))
        print(이름, len(묶음), "줄")
    print("전체", len(줄들), "/ 도서관 강좌", len(도서관), "/ 여덟 칸 참", 참, "/ 뺀 뒤 후보", len(후보),
          "/ 후보 기관", len({곳 for 곳, _ in 후보}), "/ 뽑힌 기관", len(곳들))


if __name__ == "__main__":
    main()
