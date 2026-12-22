"""도서관 규칙 답하기 — 실제 시군구 명단과 시험 둘째 표본 뽑기 (정의는 시험.md 6절).
해법 코드를 불러오지 않는다. 쓰는 법: ORD=<data/ordinance 폴더> python3 code/시연_도서관규칙_표본둘째.py
"""
import csv, os, random, re

ORD = os.environ.get("ORD", "/home/claude/gov-lib-data/data/ordinance")
곳 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "출품/시연/도서관-규칙-답하기")
빼는말 = re.compile("작은도서관|학교도서관|위원회|기금|장애|점자|등록")
한이름 = {"전라남도": "전남광주통합특별시", "광주광역시": "전남광주통합특별시"}
J = "전남광주통합특별시"
# 첫 시험에서 이미 본 곳(random.Random(92) 32곳, 이름을 합치면 연습 12·시험 19, 강진군은 두 쪽에 다 있음)
연습 = [("서울특별시", "광진구"), ("인천광역시", "강화군"), (J, "강진군"), ("인천광역시", "연수구"), ("인천광역시", "제물포구"),
      ("충청북도", "단양군"), (J, "보성군"), ("경상북도", "영천시"), (J, "함평군"), ("충청남도", "아산시"), ("경기도", "남양주시"), (J, "고흥군")]
시험첫째 = [("인천광역시", "검단구"), ("서울특별시", "양천구"), ("경기도", "이천시"), ("경기도", "광명시"), (J, "광산구"), (J, "장성군"),
        (J, "나주시"), ("대전광역시", "유성구"), ("강원특별자치도", "횡성군"), ("강원특별자치도", "태백시"), ("강원특별자치도", "원주시"),
        (J, "순천시"), (J, "목포시"), ("경기도", "평택시"), (J, "남구"), ("충청남도", "예산군"), (J, "강진군"),
        ("전북특별자치도", "장수군"), ("서울특별시", "강서구")]
부천 = ("경기도", "부천시")

표 = {}
for r in csv.DictReader(open(f"{ORD}/index.csv", encoding="utf-8-sig")):
    if not r["기초"] or r["기초"].startswith("_") or "도서관" not in r["자치법규명"] or 빼는말.search(r["자치법규명"]):
        continue
    k = (한이름.get(r["광역"], r["광역"]), r["기초"])
    v = 표.setdefault(k, {"광역": set(), "문서": 0, "대출": 0, "경로": []})
    v["광역"].add(r["광역"]); v["문서"] += 1; v["경로"].append(r["경로"])
    v["대출"] += "대출" in open(f"{ORD}/text/{r['경로']}.md", encoding="utf-8").read()

틀 = sorted(k for k, v in 표.items() if v["대출"])
뺄것 = {부천, *연습, *시험첫째}
assert 뺄것 <= set(틀), 뺄것 - set(틀)
남은 = [k for k in 틀 if k not in 뺄것]
새표본 = random.Random(20261223).sample(남은, 20)

with open(f"{곳}/시군구-명단.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["광역(합친 이름)", "기초", "원천의 광역 이름", "볼 문서 수", "대출이 든 볼 문서 수", "쓰임"])
    for k in sorted(표):
        쓰임 = [n for n, s in (("부천(시연)", [부천]), ("연습", 연습), ("시험 첫째", 시험첫째), ("시험 둘째", 새표본)) if k in s]
        w.writerow([*k, "|".join(sorted(표[k]["광역"])), 표[k]["문서"], 표[k]["대출"], "|".join(쓰임)])
with open(f"{곳}/채점/둘째/표본.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["차례", "광역(합친 이름)", "기초", "볼 문서 경로(data/ordinance/text/ 아래, .md)"])
    for i, k in enumerate(새표본, 1):
        for p in sorted(표[k]["경로"]):
            w.writerow([i, *k, p])
print("볼 문서", sum(v["문서"] for v in 표.values()), "| 이름 짝", sum(len(v["광역"]) for v in 표.values()),
      "| 시군구", len(표), "| 대출", len(틀), "| 부천 빼면", len(틀) - 1, "| 두 이름", sum(len(v["광역"]) > 1 for v in 표.values()), "| 새 표본 틀", len(남은))
