#!/usr/bin/env python3
"""통계-나라장터-0024 를 새로 만든다(옛 시도 이름을 지금 시도로 합쳐 다시 셈).
쓰는 법: python3 code/모델준비_통계_나라장터_시험_손봄.py [gov-lib-data 경로]   → 문항 한 줄(JSON)을 화면에 찍는다.
세는 규칙은 code/모델준비_통계_나라장터_시험.py 와 같고, 둘을 더했다.
- 기관 이름 첫 낱말이 옛 시도 이름이면 지금 시도로 합친다(제주도 → 제주특별자치도 등).
- 확정계약번호와 차수가 같은 줄이 둘 이상이면 체결일이 늦은 줄, 체결일도 같으면 통합계약번호가 큰 줄 하나만 남긴다.
업체·계약·기관 이름과 번호는 찍지 않는다."""
import csv, json, sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

자료길 = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "gov-lib-data"
원천 = 자료길 / "data" / "g2b_culture"
주소 = "https://www.data.go.kr/data/15129427/openapi.do"
meta = json.loads((원천 / "meta.json").read_text(encoding="utf-8"))
assert "제한 없음" in meta["이용조건"]
해 = "2025"
시도들 = ["인천광역시", "대구광역시", "울산광역시", "대전광역시", "충청남도", "제주특별자치도"]  # 옛 문항의 줄 차례
옛이름 = {"제주도": "제주특별자치도", "강원도": "강원특별자치도", "전라북도": "전북특별자치도",
       "인천직할시": "인천광역시", "대구직할시": "대구광역시", "대전직할시": "대전광역시", "부산직할시": "부산광역시"}

묶음 = defaultdict(dict)
with open(원천 / "works.csv", encoding="utf-8-sig") as g:
    줄들 = list(csv.DictReader(g))
assert len(줄들) == meta["건수"]["works"]
늦음 = lambda r: (r["cntrctCnclsDate"], r["untyCntrctNo"])
for r in 줄들:
    번호 = r["dcsnCntrctNo"]
    칸 = 묶음[번호[:-2] or "빈번호" + r["untyCntrctNo"]]
    차수 = 번호[-2:]
    if 차수 not in 칸 or 늦음(r) > 늦음(칸[차수]):
        칸[차수] = r

def 세기(합침):
    건, 돈 = defaultdict(int), defaultdict(int)
    for 칸 in 묶음.values():
        첫, 끝 = 칸[min(칸)], 칸[max(칸)]
        if 첫["cntrctCnclsDate"][:4] != 해 or 끝["cntrctInsttJrsdctnDivNm"] != "지방자치단체":
            continue
        a = 끝["cntrctInsttNm"].split()[0]
        a = 옛이름.get(a, a) if 합침 else a
        건[a] += 1
        돈[a] += int(float(끝["totCntrctAmt"]))
    return {a: (건[a], (돈[a] + 500000) // 1000000) for a in 시도들}

표, 앞 = 세기(True), 세기(False)
for a in 시도들:
    if 표[a] != 앞[a]:
        print("바뀐 줄:", a, 앞[a], "→", 표[a], file=sys.stderr)

def 몫(금액줄, 건수줄):
    x = Fraction(표[금액줄][1], 표[건수줄][0]) * 10
    assert (x * 2).denominator != 1 or x.denominator == 1
    n = int(x + Fraction(1, 2))
    return f"{n // 10:,}.{n % 10}백만 원"

정답 = 몫("인천광역시", "인천광역시")
# 틀린 보기: 다른 시도 줄을 읽은 값 둘, 금액은 맞고 건수를 옆줄에서 읽은 값 하나
보기 = [몫("울산광역시", "울산광역시"), 정답, 몫("대구광역시", "대구광역시"), 몫("인천광역시", "대구광역시")]
assert len(set(보기)) == 4
물음 = (f"다음은 조달청 나라장터 계약정보(공공데이터포털, {meta['수집일']} 수집)에서 이름에 '도서관'이 든 {해}년 공사 계약을 모은 표다. "
      "수집할 때 이름에 공사·건립·리모델링·보수 같은 낱말이 든 계약만 남겼고, 학교·대학 도서관 공사도 섞여 있다. "
      "계약번호 끝 두 자리(차수)를 떼어 변경 계약을 처음 계약과 한 건으로 묶었고, 달과 해는 가장 앞 차수의 체결일로 나눴다. "
      "계약번호와 차수가 모두 같은 줄이 둘 이상이면 체결일이 가장 늦은 줄을, 체결일도 같으면 통합계약번호가 가장 큰 줄 하나만 남겼다. "
      "지방자치단체(시도와 그 안의 시군구)가 맺은 계약만 기관 이름으로 시도를 나눠 셌고(교육청은 뺌), "
      "기관 이름이 옛 시도 이름으로 적힌 계약은 지금의 시도로 합쳤다(예: 제주도는 제주특별자치도). 시도는 일부만 실었다. "
      "금액은 계약마다 마지막 차수의 총계약금액을 더해 백만 원 단위로 반올림한 값이다. 여러 해에 걸쳐 나눠 맺은 공사는 전체 금액이 두 번 이상 들어 있을 수 있다.\n\n"
      "| 시도 | 계약(건) | 금액(백만 원) |\n|---|---:|---:|\n"
      + "\n".join(f"| {a} | {표[a][0]:,} | {표[a][1]:,} |" for a in 시도들)
      + "\n\n이 표를 보고 답하라. 인천광역시의 계약 한 건당 금액은 평균 약 얼마인가? (소수 둘째 자리에서 반올림)")
근거 = (f"조달청 나라장터 계약정보 공사 계약({주소}) works.csv (gov-lib-data data/g2b_culture/works.csv, 수집일 {meta['수집일']}; "
      f"이름에 '도서관'이 든 {해}년 공사 계약, 칸: 계약기관명(cntrctInsttNm)의 첫 낱말(옛 시도 이름은 지금 시도로 합침)·총계약금액(totCntrctAmt); 읽은 곳: 인천광역시 줄의 두 칸)")
print(json.dumps({"번호": "통계-나라장터-0024", "물음": 물음, "보기": 보기, "정답": 보기.index(정답) + 1, "근거": 근거, "갈래": "통계",
                  "난이도": "보통", "원천": "공개", "이용조건": meta["이용조건"], "기준일": 해, "만든이": "1224-1817-P3", "검증": "미검증"}, ensure_ascii=False))
