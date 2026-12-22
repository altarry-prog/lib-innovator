#!/usr/bin/env python3
"""P105 그냥 AI 바닥선용 꾸러미 만들기·채점 (시험.md 5절). 해법이 아니다.
만들기: python3 -I code/P105_꾸러미.py 만들기 <자료 폴더> <저장소 밖 새 폴더>
  → 가/(정의 + 시험몫.csv) 나/(배우는몫.csv + 시험몫.csv) 열쇠/(팀장만)
채점:   python3 -I code/P105_꾸러미.py 채점 <그 폴더> <답.csv: 줄번호,점수 — 점수가 클수록 멈출 것 같음>
비공개 보관본의 줄이 들어 있으니 저장소 안에는 만들지 않는다.
"""
import csv, glob, hashlib, math, os, sys
from collections import defaultdict
h = lambda s: hashlib.sha256(("P105|" + s).encode()).hexdigest()
뺄칸 = {"번호", "도서관명", "시군구", "LOCAL_CODE", "대출도서관리현황_비고", "구분"}

def 읽기(폴더, 해, 열쇠):
    표 = {}
    for f in sorted(glob.glob(os.path.join(폴더, str(해), "*.csv"))):
        with open(f, encoding="utf-8-sig", newline="") as fp:
            for r in csv.DictReader(fp):
                r["_곳"] = os.path.basename(f)[:-4]; 표.setdefault(r[열쇠], r)
    return 표
def 수(v):
    try: return float(str(v).replace(",", ""))
    except ValueError: return 0.0
def 쓰기(길, 머리, 줄들):
    os.makedirs(os.path.dirname(길), exist_ok=True)
    with open(길, "w", encoding="utf-8", newline="") as fp:
        w = csv.writer(fp); w.writerow(머리); w.writerows(줄들)

정의 = """# 과제
2022년 실적 표만 보고, 2024년에 멈춘 작은도서관을 미리 짚는다.
- 멈춤 = 2024년 표에 그 도서관이 없거나(휴관·폐관 등으로 운영이 확인되지 않음), 있어도 연간 대출과 연간 이용자가 모두 0.
- 재는 값: 시도(지역)마다 시험 몫 도서관의 10%(올림)를 점수 높은 순으로 짚어, 짚은 곳 가운데 정말 멈춘 곳의 비율.
- `이전년도지원내역_*` 은 앞 해에 받은 지원, `작년한해도서관예산현황_*` 은 예산(원)이다. `열람` 은 좌석 수로 보이나 뜻은 미확인이다.
"""
가 = 정의 + """
# 할 일 (코드 없이)
`시험몫.csv` 를 열어 볼 수 있지만 셈하는 코드는 쓰지 않는다. 정답은 없다. 이 폴더 밖의 파일과 인터넷은 보지 않는다. 점수 매기는 식 하나를 적는다. 다른 사람이 그대로 셈할 수 있게 칸 이름·가중치·빈칸 처리를 모두 적는다.
"""
나 = 정의 + """
# 할 일 (코드를 써도 된다)
`배우는몫.csv`(정답 칸 `멈춤` 이 있음)와 `시험몫.csv`(정답 없음)가 있다. 이 폴더 밖의 파일과 인터넷은 보지 않는다.
`답.csv` 에 `줄번호,점수` 를 시험 몫의 모든 줄에 대해 적는다. 점수가 클수록 멈출 것 같은 곳이다. 어떻게 했는지 다섯 줄로 적는다.
"""

def 만들기(자료, 밖):
    저장소 = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    if (os.path.realpath(밖) + "/").startswith(저장소 + "/"): sys.exit("저장소 안에는 만들지 않는다")
    if os.path.exists(밖) and os.listdir(밖): sys.exit("빈 새 폴더를 달라")
    a, b = 읽기(자료, 2022, "번호"), 읽기(자료, 2024, "도서관일련번호")
    칸 = [c for c in next(iter(a.values())) if c not in 뺄칸 and not c.startswith("_")]
    멈춤 = lambda k: int(k not in b or (수(b[k]["연간대출도서수"]) == 0 and 수(b[k]["연간평균이용자수"]) == 0))
    몫 = {0: [], 1: []}
    for k in sorted(a, key=lambda k: h("섞기" + k)): 몫[int(h(a[k]["_곳"])[:8], 16) % 2].append(k)
    for 방 in "가나":
        쓰기(f"{밖}/{방}/시험몫.csv", ["줄번호"] + 칸, [[i] + [a[k][c] for c in 칸] for i, k in enumerate(몫[0], 1)])
    쓰기(f"{밖}/나/배우는몫.csv", ["줄번호"] + 칸 + ["멈춤"], [[i] + [a[k][c] for c in 칸] + [멈춤(k)] for i, k in enumerate(몫[1], 1)])
    쓰기(f"{밖}/열쇠/열쇠.csv", ["줄번호", "지역", "멈춤", "차례"], [[i, a[k]["지역"], 멈춤(k), h(k)] for i, k in enumerate(몫[0], 1)])
    os.makedirs(f"{밖}/가", exist_ok=True)
    open(f"{밖}/가/과제.md", "w", encoding="utf-8").write(가 + "\n칸 이름: " + ", ".join(칸) + "\n")
    open(f"{밖}/나/과제.md", "w", encoding="utf-8").write(나)
    print("만듦: 시험 몫", len(몫[0]), "배우는 몫", len(몫[1]))

def 채점(밖, 답):
    점 = {r["줄번호"].strip(): 수(r["점수"]) for r in csv.DictReader(open(답, encoding="utf-8-sig"))}
    열쇠 = list(csv.DictReader(open(f"{밖}/열쇠/열쇠.csv", encoding="utf-8")))
    없음 = sum(r["줄번호"] not in 점 for r in 열쇠)
    g = defaultdict(list)
    for r in 열쇠: g[r["지역"]].append(r)
    n = m = 0
    for v in g.values():
        v.sort(key=lambda r: (-점.get(r["줄번호"], float("-inf")), r["차례"]))
        for r in v[:math.ceil(len(v) / 10)]: n += 1; m += int(r["멈춤"])
    print("답 없는 줄", 없음, "짚은 곳", n, "맞음", m, "적중률 %.4f" % (m / n))

if len(sys.argv) == 4 and sys.argv[1] in ("만들기", "채점"): globals()[sys.argv[1]](*sys.argv[2:])
else: sys.exit(__doc__)
