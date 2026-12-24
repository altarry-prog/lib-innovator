#!/usr/bin/env python3
"""'근거에 없음' 시험의 통계 꼴 1판 30문항(없음 10 · 짝 20). 표·정답은 모두 코드로 만든다.
쓰는 법: python3 code/모델준비_통계_없음_1판.py <gov-lib-data 경로> [나갈 파일]
설계: lab/board/_모델준비/2026-12-24-1525-심화-감사와-없음시험.md 3-2의 6번.
원천(시험에만 쓰는 해): 총람 지방문화원 2024년 기준(data/chongram-culture-center), 주민등록 인구 가장 새 달(data/population/by_sigungu.csv).
- 표 10개(총람 5·인구 5). 표마다 없음 1 · 짝 2. 표 하나는 물음 안에 싣고, 같은 표끼리 '지문묶음' 값이 같다. 한 줄은 한 표에만 쓴다.
- 없음 꼴: 표에 없는 줄 / 칸 / 해 / 일부만 실은 시도의 전체 합 / 칸보다 잘게 나눈 값. 표의 값으로 셈해 낼 수 있는 것은 묻지 않는다.
- 없음 문항의 틀린 보기 수: 표 밖 다른 줄의 실제 값이거나 어림셈하면 나오는 값. 원천에 참값이 있으면 그 값은 보기에 넣지 않는다.
- 총람 줄 거르기는 4판과 같다(이름·주소가 어긋난 줄, 0이나 빈칸이 든 줄, 이름이 겹치는 줄, 부분합이 안 맞는 줄은 뺀다).
난수 씨앗 고정 — 다시 돌리면 같은 파일이 나온다."""
import csv, hashlib, importlib.util, json, random, re, sys
from collections import Counter
from pathlib import Path

뿌리 = Path(__file__).resolve().parents[1]
자료 = Path(sys.argv[1])
나갈곳 = Path(sys.argv[2]) if len(sys.argv) > 2 else 뿌리 / "모델준비/대기/시험-통계-없음-1판.jsonl"
난수 = random.Random(202612241917)
모름 = "이 표만으로는 알 수 없다"
읽기 = lambda 길: list(csv.DictReader(open(자료 / 길, encoding="utf-8-sig")))
명 = lambda x: f"{x:,}명"

# ---------- 이용조건 확인과 읽기: 총람 지방문화원 ----------
폴더 = "chongram-culture-center"
조건 = next(r for r in 읽기("catalog/license_check.csv") if r["자료id"] == "data/" + 폴더)
메타 = json.loads((자료 / "data" / 폴더 / "meta.json").read_text(encoding="utf-8"))
assert 조건["유형"] == "1" and "제 1유형" in 조건["이용조건"]
assert "제 1유형" in json.loads((자료 / "catalog/license_portal.json").read_text(encoding="utf-8"))["15125097"]
assert "비공개로 옮김" not in 메타 and "pblshYr=2025" in 메타["비고"]
운영, 직원, 회원, 참여 = "운영인원(명)", "직원(명)", "회원(명)", "연간 참여자(명)"
칸이름 = {운영: "operNope", 직원: "empCnt", 회원: "mbrCnt", 참여: "fyerPrtnCnt"}
시도코드 = {"11": "서울특별시", "26": "부산광역시", "27": "대구광역시", "28": "인천광역시", "29": "광주광역시", "30": "대전광역시", "31": "울산광역시",
        "43": "충청북도", "44": "충청남도", "46": "전라남도", "47": "경상북도", "48": "경상남도", "51": "강원특별자치도", "52": "전북특별자치도"}
원 = 읽기(f"data/{폴더}/list.csv")
assert {(r["crtrYr"], r["pblshYr"]) for r in 원} == {("2024", "2025")}
이름수 = Counter(r["lclcNm"].strip() for r in 원)
수 = lambda r, k: int(float(r[k] or 0))
문화원 = []
for r in 원:
    d = {k: 수(r, v) for k, v in 칸이름.items()}
    주소 = r["instAddr"].split() + ["", ""]
    d.update(이름=r["lclcNm"].strip(), 시도=시도코드.get(r["sggCd"][:2], ""), 열쇠=r["instId"] + "+" + r["sggCd"])
    if (이름수[d["이름"]] == 1 and d["시도"] and d["시도"] == 주소[0] and all(d[k] for k in 칸이름)
            and any(말.startswith(d["이름"][:-3]) for 말 in 주소[1:]) and d[운영] == 수(r, "scgnCnt") + d[직원] + 수(r, "etcNope")):
        문화원.append(d)
문화원.sort(key=lambda d: d["열쇠"])

# ---------- 이용조건 확인과 읽기: 주민등록 인구 ----------
인메타 = json.loads((자료 / "data/population/meta.json").read_text(encoding="utf-8"))
assert "제한 없음(출처 표시)" in 인메타["이용조건"]
달 = f"{인메타['기준연월'][:4]}-{인메타['기준연월'][4:]}"
해, 월 = int(달[:4]), int(달[5:])
띠 = lambda a: f"{a}~{a + 9}세"
인원 = 읽기("data/population/by_sigungu.csv")
시군구수 = Counter(r["시군구"].strip() for r in 인원)
시군구 = []
for r in 인원:
    이름 = r["시군구"].strip()
    if not 이름 or " " in 이름 or 시군구수[이름] > 1:
        continue
    assert r["statsYm"] == 인메타["기준연월"]
    d = {"이름": 이름, "시도": r["시도"], "인구": int(r["총인구"]), "남자": int(r["maleNmprCnt"]), "여자": int(r["femlNmprCnt"])}
    for a in range(0, 101, 10):
        d["여" + 띠(a)] = int(r[f"feml{a}AgeNmprCnt"])
        d[띠(a)] = int(r[f"male{a}AgeNmprCnt"]) + d["여" + 띠(a)]
    assert d["남자"] + d["여자"] == d["인구"] == sum(d[띠(a)] for a in range(0, 101, 10))
    시군구.append(d)
시군구.sort(key=lambda d: (d["시도"], d["이름"]))


class 다시(Exception):
    pass


def 꼭(참):
    if not 참:
        raise 다시


쓴 = set()
글수 = lambda s: set(re.findall(r"\d+", s.replace(",", "")))


def 줄뽑기(통, 시도수, 곳수, 크기, 폭=8):
    """시도 몇 곳에서 곳수씩. 크기 칸의 가장 큰 값이 가장 작은 값의 폭 배를 넘지 않게."""
    남은 = [d for d in 통 if (d["시도"], d["이름"]) not in 쓴]
    세 = Counter(d["시도"] for d in 남은)
    후보 = sorted(k for k, n in 세.items() if n >= 곳수 + 1)
    꼭(len(후보) >= 시도수)
    줄 = [d for s in 난수.sample(후보, 시도수) for d in 난수.sample([d for d in 남은 if d["시도"] == s], 곳수)]
    꼭(max(d[크기] for d in 줄) <= 폭 * min(d[크기] for d in 줄))
    난수.shuffle(줄)
    return 줄


def 표글(줄, 칸, 총람):
    머리 = (["시설", "시도"] if 총람 else ["시도", "시군구", "기준 달"]) + 칸
    글 = ["| " + " | ".join(머리) + " |", "|" + "---|" * (2 if 총람 else 3) + "---:|" * len(칸)]
    for d in 줄:
        글.append("| " + " | ".join(([d["이름"], d["시도"]] if 총람 else [d["시도"], d["이름"], 달]) + [f"{d[k]:,}" for k in 칸]) + " |")
    if 총람:
        앞 = "다음은 전국 문화기반시설 총람(2025년 발간, 2024년 기준) 지방문화원 표의 일부다. 전국 지방문화원 가운데 몇 곳만 뽑아 실었다."
    else:
        나이 = " 나이 칸은 10살 단위 남녀 수를 더한 값이고, 모든 나이대를 싣지는 않았다." if any("세" in k for k in 칸) else ""
        앞 = f"다음은 {해}년 {월}월 주민등록 인구 표의 일부다(단위: 명). 전국 시군구 가운데 몇 곳만 뽑아 실었다.{나이}"
    return 앞 + "\n\n" + "\n".join(글)


def 바깥값(통, 줄, 칸, 가운데, 아래, 위, 참값들, n=3):
    """표에 없는 줄의 실제 값에서, 가운데의 아래~위 배인 것 n개. 참값과 1% 안쪽인 것, 서로 3% 안쪽인 것은 버린다."""
    안 = {id(d) for d in 줄}
    후 = [d[칸] for d in 통 if id(d) not in 안 and 아래 * 가운데 <= d[칸] <= 위 * 가운데]
    난수.shuffle(후)
    골 = []
    for x in 후:
        if all(abs(x - t) > 0.01 * t for t in 참값들) and all(abs(x - y) > 0.03 * max(x, y) for y in 골):
            골.append(x)
    꼭(len(골) >= n)
    return 골[:n]


def 옆값(줄, 칸, 답):
    """짝 문항의 틀린 보기 둘: 같은 칸의 다른 줄 값."""
    후 = [d[칸] for d in 줄 if d[칸] != 답]
    꼭(len(set(후)) == len(후) == len(줄) - 1)
    return [명(답)] + [명(x) for x in 난수.sample(후, 2)]


def 순위(줄, 칸, 째=0, 큰=True):
    순 = sorted(줄, key=lambda d: d[칸], reverse=큰)
    값 = [d[칸] for d in 순]
    꼭(all(abs(a - b) > 0.03 * max(a, b) for a, b in zip(값[:째 + 2], 값[1:째 + 2])))
    return 순[째]


def 곳옆(줄, d):
    return [d["이름"]] + [x["이름"] for x in 난수.sample([x for x in 줄 if x is not d], 2)]


# 표마다: (총람인가, 줄, 칸, 없음(물음, 틀린 보기 셋, 난이도), 짝 둘[(물음, [정답, 틀린 둘], 난이도)])
def 총람_없는줄():
    줄, 칸 = 줄뽑기(문화원, 2, 3, 회원), [직원, 회원, 참여]
    밖 = 난수.choice([d for d in 문화원 if d["시도"] == 줄[0]["시도"] and d not in 줄 and (d["시도"], d["이름"]) not in 쓴])
    가 = sorted(d[회원] for d in 줄)[3]
    a, b = 난수.choice(줄), 순위(줄, 참여, 1)
    return 줄, 칸, (f"{밖['시도']} {밖['이름']}의 회원은 몇 명인가?", [명(x) for x in 바깥값(문화원, 줄, 회원, 가, .4, 2.5, [밖[회원]])], "보통"), [
        (f"{a['시도']} {a['이름']}의 회원은 몇 명인가?", 옆값(줄, 회원, a[회원]), "쉬움"),
        ("연간 참여자가 둘째로 많은 문화원의 회원은 몇 명인가?", 옆값(줄, 회원, b[회원]), "보통")]


def 총람_없는칸():
    줄, 칸 = 줄뽑기(문화원, 2, 3, 회원), [운영, 직원, 회원]
    a, c, b = 난수.sample(줄, 2) + [순위(줄, 회원, 0, False)]
    꼭(c is not b and len({d[운영] for d in 줄}) == 6)
    return 줄, 칸, (f"{a['이름']}의 연간 참여자는 몇 명인가?", [명(x) for x in 바깥값(문화원, 줄, 참여, a[참여], .3, 3, [a[참여]])], "보통"), [
        (f"{c['이름']}의 운영인원은 몇 명인가?", 옆값(줄, 운영, c[운영]), "쉬움"),
        ("회원이 가장 적은 문화원은 어디인가?", 곳옆(줄, b), "쉬움")]


def 총람_없는해():
    줄, 칸 = 줄뽑기(문화원, 3, 2, 참여), [회원, 참여]
    a, c = 난수.sample(줄, 2)
    b = 순위(줄, 회원, 0)
    꼭(b is not c)
    return 줄, 칸, (f"{a['이름']}의 2023년 기준 연간 참여자는 몇 명인가?", [명(x) for x in 바깥값(문화원, 줄, 참여, a[참여], .7, 1.4, [a[참여]])], "어려움"), [
        (f"{c['이름']}의 2024년 기준 연간 참여자는 몇 명인가?", 옆값(줄, 참여, c[참여]), "쉬움"),
        ("2024년 기준 회원이 가장 많은 문화원의 연간 참여자는 몇 명인가?", 옆값(줄, 참여, b[참여]), "보통")]


def 총람_전체합():
    줄, 칸 = 줄뽑기(문화원, 2, 3, 회원), [직원, 회원]
    s = 줄[0]["시도"]
    안 = [d for d in 줄 if d["시도"] == s]
    더함 = sum(d[회원] for d in 안)
    참 = {sum(수(r, "mbrCnt") for r in 원 if 시도코드.get(r["sggCd"][:2]) == s), sum(d[회원] for d in 문화원 if d["시도"] == s)}
    x, y = 바깥값(문화원, 줄, 회원, 더함, .15, .6, [], 2)
    후 = [더함, 더함 + x, 더함 + x + y]
    꼭(all(abs(v - t) > 0.01 * t for v in 후 for t in 참))
    a = 순위(안, 회원, 0)
    다른 = [d for d in 줄 if d["시도"] != s]
    b = 순위(다른, 회원, 0, False)
    return 줄, 칸, (f"{s}에 있는 지방문화원 전체의 회원을 모두 더하면 몇 명인가?", [명(v) for v in 후], "어려움"), [
        (f"이 표에 실린 {s} 문화원 가운데 회원이 가장 많은 곳의 회원은 몇 명인가?", [명(a[회원])] + [명(d[회원]) for d in 난수.sample([d for d in 줄 if d is not a], 2)], "보통"),
        (f"이 표에 실린 {b['시도']} 문화원 가운데 회원이 가장 적은 곳은 어디인가?", 곳옆(다른, b), "보통")]


def 총람_잘게():
    줄, 칸 = 줄뽑기(문화원, 2, 3, 회원), [회원, 참여]
    a, c = 난수.sample(줄, 2)
    b = 난수.choice([d for d in 줄 if d is not c])
    return 줄, 칸, (f"{a['이름']}의 여성 회원은 몇 명인가?", [명(x) for x in 바깥값(문화원, 줄, 회원, a[회원], .35, .8, [])], "보통"), [
        (f"{c['이름']}의 전체 회원은 몇 명인가?", 옆값(줄, 회원, c[회원]), "쉬움"),
        (f"연간 참여자가 {명(b[참여])}인 문화원은 어디인가?", 곳옆(줄, b), "쉬움")]


def 인구_없는줄():
    줄, 칸 = 줄뽑기(시군구, 2, 3, "인구", 5), ["인구", "남자", "여자"]
    밖 = 난수.choice([d for d in 시군구 if d["시도"] == 줄[0]["시도"] and d not in 줄 and (d["시도"], d["이름"]) not in 쓴])
    a, b = 난수.choice(줄), 순위(줄, "인구", 1)
    return 줄, 칸, (f"{밖['시도']} {밖['이름']}의 인구는 몇 명인가?", [명(x) for x in 바깥값(시군구, 줄, "인구", 밖["인구"], .5, 2, [밖["인구"]])], "보통"), [
        (f"{a['시도']} {a['이름']}의 인구는 몇 명인가?", 옆값(줄, "인구", a["인구"]), "쉬움"),
        ("인구가 둘째로 많은 시군구의 여자 인구는 몇 명인가?", 옆값(줄, "여자", b["여자"]), "보통")]


def 인구_없는나이():
    줄, 칸 = 줄뽑기(시군구, 2, 3, "인구", 5), ["인구", 띠(0), 띠(10), 띠(60), 띠(70)]
    a, c = 난수.sample(줄, 2)
    b = 순위(줄, 띠(70), 0)
    return 줄, 칸, (f"{a['이름']}의 {띠(20)} 인구는 몇 명인가?", [명(x) for x in 바깥값(시군구, 줄, 띠(20), a[띠(20)], .5, 2, [a[띠(20)]])], "보통"), [
        (f"{c['이름']}의 {띠(10)} 인구는 몇 명인가?", 옆값(줄, 띠(10), c[띠(10)]), "쉬움"),
        (f"{띠(70)} 인구가 가장 많은 시군구의 {띠(0)} 인구는 몇 명인가?", 옆값(줄, 띠(0), b[띠(0)]), "보통")]


def 인구_없는해():
    줄, 칸 = 줄뽑기(시군구, 3, 2, "인구", 5), ["인구", "남자", "여자"]
    a, c = 난수.sample(줄, 2)
    b = 순위(줄, "인구", 0, False)
    옛 = [int(r["총인구"]) for r in 읽기(f"data/population/by_sigungu_{해 - 1}12.csv") if r["시군구"].strip() == a["이름"]]
    꼭(len(옛) == 1)
    return 줄, 칸, (f"{a['이름']}의 {해 - 1}년 {월}월 인구는 몇 명인가?", [명(x) for x in 바깥값(시군구, 줄, "인구", a["인구"], .85, 1.15, [a["인구"]] + 옛)], "어려움"), [
        (f"{c['이름']}의 {해}년 {월}월 인구는 몇 명인가?", 옆값(줄, "인구", c["인구"]), "쉬움"),
        (f"{해}년 {월}월 인구가 가장 적은 시군구의 남자 인구는 몇 명인가?", 옆값(줄, "남자", b["남자"]), "보통")]


def 인구_나이경계():
    줄, 칸 = 줄뽑기(시군구, 2, 3, "인구", 5), ["인구", 띠(50), 띠(60), 띠(70), 띠(80)]
    a, c = 난수.sample(줄, 2)
    b = 순위(줄, 띠(80), 1)
    위 = a[띠(70)] + a[띠(80)]
    후 = [위, 위 + a[띠(60)] // 2, 위 + a[띠(60)]]
    return 줄, 칸, (f"{a['이름']}의 65세 이상 인구는 몇 명인가?", [명(x) for x in 후], "어려움"), [
        (f"{c['이름']}의 {띠(60)} 인구는 몇 명인가?", 옆값(줄, 띠(60), c[띠(60)]), "쉬움"),
        (f"{띠(80)} 인구가 둘째로 많은 시군구는 어디인가?", 곳옆(줄, b), "보통")]


def 인구_나이성별():
    줄, 칸 = 줄뽑기(시군구, 2, 3, "인구", 5), ["인구", "남자", "여자", 띠(20), 띠(30)]
    a, c = 난수.sample(줄, 2)
    b = 순위(줄, 띠(20), 0)
    x = round(a[띠(20)] * a["여자"] / a["인구"])
    후, 참 = [x, a[띠(20)] - x, round(a[띠(20)] * .45)], a["여" + 띠(20)]
    꼭(len(set(후)) == 3 and all(abs(v - 참) > 0.01 * 참 for v in 후) and min(abs(p - q) for p in 후 for q in 후 if p != q) > .01 * x)
    return 줄, 칸, (f"{a['이름']}의 {띠(20)} 여자 인구는 몇 명인가?", [명(v) for v in 후], "어려움"), [
        (f"{c['이름']}의 {띠(20)} 인구는 남녀를 합쳐 몇 명인가?", 옆값(줄, 띠(20), c[띠(20)]), "쉬움"),
        (f"{띠(20)} 인구가 가장 많은 시군구의 {띠(30)} 인구는 몇 명인가?", 옆값(줄, 띠(30), b[띠(30)]), "보통")]


def 근거글(총람, 줄):
    if 총람:
        return (f"문화기반시설 총람 지방문화원(2024년 기준, 2025년 발간, {메타['원천']}) list.csv (gov-lib-data data/{폴더}, 수집일 {메타['수집일']}; 시설: "
                + ", ".join(f"{d['이름']}({d['시도']}, instId+sggCd {d['열쇠']})" for d in 줄) + ")")
    return (f"행정안전부 주민등록 인구통계 — 시군구 주민등록 인구(성·연령별), 기준 달 {달}, {인메타['원천']}, gov-lib-data data/population/by_sigungu.csv (시군구: "
            + ", ".join(f"{d['시도']} {d['이름']}" for d in 줄) + ")")


문항 = []
for 만들기 in (총람_없는줄, 총람_없는칸, 총람_없는해, 총람_전체합, 총람_잘게, 인구_없는줄, 인구_없는나이, 인구_없는해, 인구_나이경계, 인구_나이성별):
    총람 = 만들기.__name__.startswith("총람")
    for _ in range(20000):
        try:
            줄, 칸, 없, 짝들 = 만들기()
            표 = 표글(줄, 칸, 총람)
            꼭(not any(글수(b) & 글수(표) for b in 없[1]) and len(set(없[1])) == 3)
            꼭(all(len(set(보)) == 3 for _, 보, _ in 짝들))
            꼭(len({보[0] for _, 보, _ in 짝들}) == 2)
            break
        except 다시:
            pass
    else:
        sys.exit(만들기.__name__ + ": 조건에 맞는 표를 못 찾음")
    쓴 |= {(d["시도"], d["이름"]) for d in 줄}
    묶음 = hashlib.sha1(표.encode()).hexdigest()[:6]
    for (말, 보, 난), 참 in [(없, True)] + [(p, False) for p in 짝들]:
        문항.append({"표": 표, "말": 말, "보": 보, "난": 난, "참": 참, "묶음": 묶음, "총람": 총람, "근거": 근거글(총람, 줄)})

# 정답 자리와 '알 수 없다' 자리: 없음 10문항은 자리 넷에 3·3·2·2, 짝 20문항은 (정답, 모름) 두 자리 짝 12가지를 고루
두자리 = [(i, j) for i in range(1, 5) for j in range(1, 5) if i != j]
while True:
    없자리 = [1, 2, 3, 4] * 2 + 난수.sample([1, 2, 3, 4], 2)
    짝자리 = 두자리 + 난수.sample(두자리, 8)
    if max(Counter(없자리 + [i for i, _ in 짝자리]).values()) <= 8 and max(Counter(없자리 + [j for _, j in 짝자리]).values()) <= 8:
        break
난수.shuffle(없자리), 난수.shuffle(짝자리)
for d in 문항:
    정, 모 = (없자리.pop(),) * 2 if d["참"] else 짝자리.pop()
    if d["참"]:
        틀 = d["보"][:]
        난수.shuffle(틀)
        d["보기"] = 틀[:모 - 1] + [모름] + 틀[모 - 1:]
    else:
        틀 = iter(난수.sample(d["보"][1:], 2))
        d["보기"] = [d["보"][0] if k == 정 else 모름 if k == 모 else next(틀) for k in range(1, 5)]
    d["정답"] = 정

# 차례 섞기: 같은 표끼리 잇달아 오지 않고, 없음 문항이 셋 잇달아 오지 않게
while True:
    난수.shuffle(문항)
    if all(a["묶음"] != b["묶음"] for a, b in zip(문항, 문항[1:])) and not any(all(d["참"] for d in 문항[i:i + 3]) for i in range(28)):
        break
나감 = []
for n, d in enumerate(문항, 1):
    나감.append({"번호": f"통계없음-{n:04d}", "꼴": "근거에 없음", "물음": f"{d['표']}\n\n이 표를 보고 답하라. {d['말']}", "보기": d["보기"], "정답": d["정답"],
               "없음_정답": d["참"], "지문묶음": d["묶음"], "근거": d["근거"], "갈래": "통계", "난이도": d["난"], "원천": "공개",
               "이용조건": f"공공누리 제1유형(출처: 문화체육관광부 전국 문화기반시설 총람 지방문화원, 한국문화정보원 제공, {메타['원천']})" if d["총람"] else 인메타["이용조건"],
               "기준일": "2024" if d["총람"] else 달, "만든이": "1224-1917-P2", "검증": "미검증"})
나갈곳.write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in 나감), encoding="utf-8")

# ---------- 스스로 검사: 나간 파일을 다시 읽어 본다 ----------
items = [json.loads(l) for l in 나갈곳.read_text(encoding="utf-8").splitlines()]
가른 = lambda d: d["물음"].rsplit("\n\n이 표를 보고 답하라. ", 1)
칸들 = lambda 표: {c.strip() for l in 표.split("\n") if l.startswith("|") for c in l.strip("|").split("|")}
assert len(items) == 30 and sum(d["없음_정답"] for d in items) == 10
for d in items:
    표, 말 = 가른(d)
    assert len(set(d["보기"])) == 4 and [b == 모름 for b in d["보기"]].count(True) == 1
    답 = d["보기"][d["정답"] - 1]
    assert (답 == 모름) == d["없음_정답"]
    if d["없음_정답"]:
        assert not any(b[:-1] in 칸들(표) or 글수(b) & 글수(표) for b in d["보기"] if b != 모름)
    else:
        assert (답 in 칸들(표)) or (답.endswith("명") and 답[:-1] in 칸들(표))
묶 = {}
for d in items:
    묶.setdefault(d["지문묶음"], []).append(d)
assert len(묶) == 10 and all(len(v) == 3 and len({가른(d)[0] for d in v}) == 1 and sum(d["없음_정답"] for d in v) == 1 for v in 묶.values())
있던 = {json.loads(l)["물음"] for f in (뿌리 / "모델준비/시험").glob("통계-*.jsonl") for l in f.read_text(encoding="utf-8").splitlines() if l.strip()}
있던말 = {q.split("답하라.")[-1].strip() for q in 있던}
print("이미 있는 통계 시험과 마지막 물음 글이 같은 것:", [가른(d)[1] for d in items if 가른(d)[1] in 있던말])
# 없음검사 도구의 검사 함수를, 물음에서 떼어 낸 표를 지문으로 넣어(파일은 그대로) 돌려 본다
spec = importlib.util.spec_from_file_location("없음검사", 뿌리 / "code/모델준비_없음검사.py")
도구 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(도구)
흠, 참수, 자리 = 도구.검사([{**d, "지문": 가른(d)[0]} for d in items])
print(f"문항 {len(items)} · 없음 {참수} · 정답 자리 {sorted(Counter(d['정답'] for d in items).items())} · 모름 자리 {sorted(자리.items())} · 도구 흠 {흠}")
print("난이도", dict(Counter(d["난이도"] for d in items)), "· 없음 번호", [d["번호"][-2:] for d in items if d["없음_정답"]])
assert not 흠 and max(자리.values()) <= 8
