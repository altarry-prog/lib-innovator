#!/usr/bin/env python3
"""문서 쓰기 쌍("쓰기" 갈래)의 자료 칸을 원문에서 그대로 꺼낸다 (사용자 결정 2026-12-26, 4단계).

  python3 code/모델준비_쓰기자료.py <gov-lib-data> 찾기 <이름 낱말…>            # 쓸 수 있는 조례·규칙 목록(시험용 30곳은 뺀다)
  python3 code/모델준비_쓰기자료.py <gov-lib-data> 찾기 --본문 <낱말…>          # 도서관·독서·서점 조례·규칙 가운데 본문에 그 낱말이 모두 든 것
  python3 code/모델준비_쓰기자료.py <gov-lib-data> 차례 <일련번호|법령명>         # 조 목록과 글자 수(쓸 수 없는 조는 표시)
  python3 code/모델준비_쓰기자료.py <gov-lib-data> 조문 <일련번호|법령명> 제8조 [제9조제2항 …]   # 자료 칸(JSON) — 이대로 붙인다
  python3 code/모델준비_쓰기자료.py <gov-lib-data> 통계 <학습 통계 id>            # 이미 확인된 학습 통계의 표(합계가 있으면 비율 칸을 코드로 더함)
  python3 code/모델준비_쓰기자료.py <gov-lib-data> 인구 <시도…>                 # 2022·2025년 12월 시도별 나이대 인구(시군구 값을 더한 표)
자료의 "글"은 손으로 고치지 않는다. 시험·학습 나눔은 나눔.json 을 따른다(시험용 시군구의 조례, 나라 법령의 시험 쪽 조는 꺼내지 않는다).
"""
import csv, glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 모델준비_지문붙이기 import 법규  # noqa: E402

뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
나눔 = json.load(open(os.path.join(뿌리, "모델준비", "나눔.json"), encoding="utf-8"))
시험곳 = set(나눔["조례_시험_시군구"]) | {"충청남도/천안시"}  # 천안아산 쌍둥이 조례 때문에 천안시도 쓰지 않는다
낱말표 = re.compile("도서관|독서|서점|책|문고")


def 조읽기(글):
    m = re.fullmatch(r"제(\d+)조(?:의(\d+))?((?:제\d+항)*)", 글)
    if not m:
        raise SystemExit(f"조 이름을 못 읽음: {글}")
    return (int(m.group(1)), int(m.group(2) or 0)), [int(x) for x in re.findall(r"제(\d+)항", m.group(3))]


class 자료집:
    def __init__(self, 길):
        self.길 = os.path.join(길, "data")
        self.자치 = {r["자치법규일련번호"]: r for r in csv.DictReader(open(os.path.join(self.길, "ordinance", "index.csv"), encoding="utf-8-sig"))}
        self.법 = {r["법령명"]: r for r in csv.DictReader(open(os.path.join(self.길, "law", "index.csv"), encoding="utf-8-sig")) if r["구분"] == "현행"}

    def 막힌까닭(self, 이름):
        if 이름 in self.자치:
            r = self.자치[이름]
            return "시험용 시군구" if f"{r['광역']}/{r['기초']}" in 시험곳 or "천안아산" in r["자치법규명"] else ""
        return "" if 이름 in self.법 else "목록에 없음"

    def 시험조인가(self, 이름, k):
        return 이름 in self.법 and (k[0] % 2 == 0 or k[0] in 나눔["법령_1판이_쓴_조"].get(이름, []))

    def 열기(self, 이름):
        if 이름 in self.자치:
            r = self.자치[이름]
            d = r["시행일자"]
            if not re.search(r"\d{4}-\d", d):
                d = f"{d[:4]}-{d[4:6]}-{d[6:]}"
            return 법규(open(os.path.join(self.길, "ordinance", "text", r["경로"] + ".md"), encoding="utf-8").read(), True), f"{r['자치법규명']}(시행 {d})", r["원천주소"]
        r = self.법[이름]
        d = r["시행일자"]
        return 법규(open(os.path.join(self.길, "law", r["원문파일"]), encoding="utf-8").read(), False), f"{이름}(시행 {d[:4]}-{d[4:6]}-{d[6:]})", r["원천주소"]

    def 조문(self, 이름, 조들):
        까닭 = self.막힌까닭(이름)
        if 까닭:
            raise SystemExit(f"쓸 수 없음({까닭}): {이름}")
        법, 출처, 주소 = self.열기(이름)
        낸 = []
        for 글 in 조들:
            k, 항 = 조읽기(글)
            if k not in 법.조:
                raise SystemExit(f"그 조가 없음: {글}")
            if self.시험조인가(이름, k):
                raise SystemExit(f"쓸 수 없음(시험 쪽 조): {이름} {글}")
            낸.append({"출처": 출처, "위치": 글, "주소": 주소, "글": 법.조글(k, 항 or None)})
        return 낸

    def 통계(self, 번호):
        for f in glob.glob(os.path.join(뿌리, "모델준비", "학습", "통계-*.jsonl")):
            for 줄 in open(f, encoding="utf-8"):
                o = json.loads(줄)
                if o["id"] != 번호:
                    continue
                줄들 = o["질문"].split("\n")
                표 = [i for i, x in enumerate(줄들) if x.startswith("|")]
                머리 = [c.strip() for c in 줄들[표[0]].strip("|").split("|")]
                모 = next((c for c in ("합계", "개찰 건수") if c in 머리), None)
                나 = [c for c in ("유찰", "수의계약", "제한경쟁", "지방자치단체", "교육기관") if c in 머리]
                새 = []
                for j, i in enumerate(표):
                    칸 = [c.strip() for c in 줄들[i].strip("|").split("|")]
                    if 모:
                        if j == 0:
                            칸 += [f"{c} 비율(%)" for c in 나]
                        elif j == 1:
                            칸 += ["---:"] * len(나)
                        else:
                            수 = dict(zip(머리, 칸))
                            칸 += [f"{float(수[c].replace(',', '')) / float(수[모].replace(',', '')) * 100:.1f}" for c in 나]
                    새.append("| " + " | ".join(칸) + " |")
                앞 = "\n".join(x for x in 줄들[: 표[0]] if x.strip())
                뒤 = f"\n비율은 '{모}'에 대한 몫을 소수 첫째 자리까지 셈해 더한 칸이다." if 모 and 나 else ""
                g = o["근거"][0]
                return [{"출처": g["출처"], "위치": re.sub(r"\s*읽은 곳:.*", "", g["위치"]), "주소": g["주소"], "글": 앞 + 뒤 + "\n" + "\n".join(새)}], o["이용조건"]
        raise SystemExit("그 통계 id 가 없음")

    def 인구(self, 시도들):
        칸 = {}
        띠 = [("0~9세", ("0",)), ("10~19세", ("10",)), ("20~39세", ("20", "30")), ("40~59세", ("40", "50")), ("60세 이상", ("60", "70", "80", "90", "100"))]
        for 달 in ("202212", "202512"):
            for r in csv.DictReader(open(os.path.join(self.길, "population", f"by_sigungu_{달}.csv"), encoding="utf-8-sig")):
                시 = {"전라북도": "전북특별자치도", "강원도": "강원특별자치도"}.get(r["시도"], r["시도"])
                if 시 not in 시도들 or re.search(r"시 .+구$", r["시군구"]):
                    continue
                v = 칸.setdefault((시, 달), [0] * (len(띠) + 1))
                v[0] += int(r["총인구"])
                for i, (_, 나이) in enumerate(띠):
                    v[i + 1] += sum(int(r[f"{성}{n}AgeNmprCnt"] or 0) for n in 나이 for 성 in ("male", "feml"))
        글 = ["행정안전부 주민등록 인구통계의 시군구 값을 시도별로 더한 표다. 단위는 명, 비율은 그 달 인구에 대한 몫(%)이다. 증감은 2025년 12월 값에서 2022년 12월 값을 뺀 것이다.",
             "| 시도 | 나이대 | 2022년 12월 | 비율 | 2025년 12월 | 비율 | 증감 |", "|---|---|---:|---:|---:|---:|---:|"]
        for 시 in 시도들:
            가, 나 = 칸[시, "202212"], 칸[시, "202512"]
            assert sum(가[1:]) == 가[0] and sum(나[1:]) == 나[0], (시, 가, 나)
            for i, 이 in enumerate(["전체"] + [b[0] for b in 띠]):
                글.append(f"| {시} | {이} | {가[i]:,} | {가[i] / 가[0] * 100:.1f} | {나[i]:,} | {나[i] / 나[0] * 100:.1f} | {나[i] - 가[i]:+,} |")
        return [{"출처": "행정안전부 주민등록 인구통계(공공데이터포털, 기준 2022-12·2025-12)", "위치": "·".join(시도들) + " 시군구 줄을 시도별·나이대별로 더한 값(시 아래 일반구 줄은 뺌)",
                 "주소": "https://www.data.go.kr/data/15108072/openapi.do", "글": "\n".join(글)}]


def main():
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    집, 일, 나머지 = 자료집(sys.argv[1]), sys.argv[2], sys.argv[3:]
    if 일 == "찾기":
        본문 = "--본문" in 나머지
        말 = [x for x in 나머지 if x != "--본문"]
        n = 0
        for 번, r in 집.자치.items():
            if 집.막힌까닭(번) or not 본문 and not all(w in r["자치법규명"] for w in 말) or 본문 and not 낱말표.search(r["자치법규명"]):
                continue
            if 본문:
                글 = open(os.path.join(집.길, "ordinance", "text", r["경로"] + ".md"), encoding="utf-8").read()
                if not all(w in 글 for w in 말):
                    continue
            n += 1
            if n <= 120:
                print(번, r["광역"], r["기초"], r["자치법규명"], r["시행일자"], sep="\t")
        print("모두", n)
    elif 일 == "차례":
        법, 출처, 주소 = 집.열기(나머지[0])
        print(출처, 주소, 집.막힌까닭(나머지[0]) and "** 쓸 수 없음: 시험용 시군구 **")
        for k in 법.차례:
            print(f"제{k[0]}조" + (f"의{k[1]}" if k[1] else ""), len(법.조글(k)), "(시험 쪽 — 쓸 수 없음)" if 집.시험조인가(나머지[0], k) else "", 법.조글(k).split("\n")[0][:50], sep="\t")
    elif 일 == "조문":
        print(json.dumps(집.조문(나머지[0], 나머지[1:]), ensure_ascii=False, indent=1))
    elif 일 == "통계":
        낸, 조건 = 집.통계(나머지[0])
        print(json.dumps(낸, ensure_ascii=False, indent=1), "\n이용조건:", 조건)
    elif 일 == "인구":
        print(json.dumps(집.인구(나머지), ensure_ascii=False, indent=1), "\n이용조건: 공공데이터포털 이용허락범위 제한 없음(출처 표시)")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
