#!/usr/bin/env python3
"""'근거에 없음' 시험의 통계 꼴 2판 30문항(표 10 · 표마다 없음 1·짝 2). 표·정답은 모두 코드로 만든다.
쓰는 법: python3 code/모델준비_통계_없음_2판.py <gov-lib-data 경로> [나갈 파일]
원천은 1판과 같고(총람 지방문화원 2024년 기준 · 주민등록 인구 가장 새 달), 1판이 쓴 줄은 하나도 쓰지 않는다.
1판의 흠(보기 값이 표에 있는지만 세어도 없음·짝이 갈림)을 고친 점:
- 모든 문항의 값 보기 셋 = 표에 있는 값 둘 + 표에 없는 값 하나. 넷째 보기는 '알 수 없다'.
- 없음 문항의 표 속 값은 물음이 가리키는 칸이 아닌 줄·칸의 값. 원천에서 참값을 알 수 있으면 참값과 가까운 값도 뺀다.
- 줄을 가려 묻는 물음에는 늘 "이 표에 실린 곳 가운데". 없음 문항 절반도 줄을 가려 묻게 해 이 말이 짝의 표시가 되지 않게 했다.
- 보기는 모두 '몇 명' 꼴(곳 이름 보기는 짝에만 나올 수 있어 쓰지 않는다). 한 표 안 수 칸은 모두 다른 값.
- 짝 정답이 값 셋 가운데 가장 작은·가운데·가장 큰 것인 문항을 7·6·7로 맞췄다.
마지막에 나간 파일을 다시 읽어, 표 글과 물음 글만 보고 따로 푼 답과 맞댄다. 어긋나면 종료값 1.
난수 씨앗 고정 — 다시 돌리면 같은 파일이 나온다."""
import csv, hashlib, importlib.util, json, random, re, sys
from collections import Counter
from pathlib import Path

뿌리 = Path(__file__).resolve().parents[1]
자료 = Path(sys.argv[1])
나갈곳 = Path(sys.argv[2]) if len(sys.argv) > 2 else 뿌리 / "모델준비/대기/시험-통계-없음-2판.jsonl"
난수 = random.Random(202612242017)
모름 = "이 표만으로는 알 수 없다"
가운데말 = "이 표에 실린 곳 가운데"
읽기 = lambda 길: list(csv.DictReader(open(자료 / 길, encoding="utf-8-sig")))
줄들 = lambda 길: [json.loads(l) for l in 길.read_text(encoding="utf-8").splitlines() if l.strip()]
명 = lambda x: f"{x:,}명"


def 확인(참, 말):
    if not 참:
        sys.exit("검사 어긋남: " + 말)


일판 = 줄들(뿌리 / "모델준비/대기/시험-통계-없음-1판.jsonl")
일판근거 = " ".join(d["근거"] for d in 일판)
일판물음 = " ".join(d["물음"].split("답하라.")[-1] for d in 일판)
있던말 = {d["물음"].split("답하라.")[-1].strip() for f in (뿌리 / "모델준비/시험").glob("통계-*.jsonl") for d in 줄들(f)}

# ---------- 이용조건 확인과 읽기: 총람 지방문화원 ----------
폴더 = "chongram-culture-center"
조건표 = {r["자료id"]: r for r in 읽기("catalog/license_check.csv")}
메타 = json.loads((자료 / "data" / 폴더 / "meta.json").read_text(encoding="utf-8"))
확인(조건표["data/" + 폴더]["유형"] == "1" and "제 1유형" in 조건표["data/" + 폴더]["이용조건"], "총람 이용조건")
확인("제 1유형" in json.loads((자료 / "catalog/license_portal.json").read_text(encoding="utf-8"))["15125097"], "총람 포털 이용조건")
확인("비공개로 옮김" not in json.dumps(메타, ensure_ascii=False) and "pblshYr=2025" in 메타["비고"], "총람 판")
운영, 회원, 참여 = "운영인원", "회원", "연간 참여자"
칸이름 = {운영: "operNope", 회원: "mbrCnt", 참여: "fyerPrtnCnt"}
시도코드 = {"11": "서울특별시", "26": "부산광역시", "27": "대구광역시", "28": "인천광역시", "29": "광주광역시", "30": "대전광역시", "31": "울산광역시", "41": "경기도",
        "43": "충청북도", "44": "충청남도", "46": "전라남도", "47": "경상북도", "48": "경상남도", "51": "강원특별자치도", "52": "전북특별자치도"}
원 = 읽기(f"data/{폴더}/list.csv")
확인({(r["crtrYr"], r["pblshYr"]) for r in 원} == {("2024", "2025")}, "총람 기준 해")
이름수 = Counter(r["lclcNm"].strip() for r in 원)
수 = lambda r, k: int(float(r[k] or 0))
문화원 = []
for r in 원:
    d = {k: 수(r, v) for k, v in 칸이름.items()}
    주소 = r["instAddr"].split() + ["", ""]
    d.update(이름=r["lclcNm"].strip(), 시도=시도코드.get(r["sggCd"][:2], ""), 열쇠=r["instId"] + "+" + r["sggCd"])
    if (이름수[d["이름"]] == 1 and d["시도"] and d["시도"] == 주소[0] and all(d[k] for k in 칸이름)
            and any(말.startswith(d["이름"][:-3]) for 말 in 주소[1:]) and d[운영] == 수(r, "scgnCnt") + 수(r, "empCnt") + 수(r, "etcNope")
            and d["이름"] not in 일판근거 + 일판물음):
        문화원.append(d)
문화원.sort(key=lambda d: d["열쇠"])

# ---------- 이용조건 확인과 읽기: 주민등록 인구 ----------
인메타 = json.loads((자료 / "data/population/meta.json").read_text(encoding="utf-8"))
확인("제한 없음(출처 표시)" in 인메타["이용조건"] and 조건표["data/population"]["유형"] == "제한 없음", "인구 이용조건")
확인(인메타["기준연월"] == "202610", "인구 기준 달")
해, 월 = 2026, 10
달 = f"{해}-{월}"
띠 = lambda a: f"{a}~{a + 9}세 인구"
인구, 남, 여 = "인구", "남자 인구", "여자 인구"
인원 = 읽기("data/population/by_sigungu.csv")
옛 = {r["시군구"].strip(): int(r["총인구"]) for r in 읽기(f"data/population/by_sigungu_{해 - 1}12.csv")}
시군구수 = Counter(r["시군구"].strip() for r in 인원)
시군구 = []
for r in 인원:
    이름 = r["시군구"].strip()
    if not 이름 or " " in 이름 or 시군구수[이름] > 1 or f"{r['시도']} {이름}" in 일판근거 or 이름 in 일판물음:
        continue
    확인(r["statsYm"] == 인메타["기준연월"], "인구 줄의 달")
    d = {"이름": 이름, "시도": r["시도"], 인구: int(r["총인구"]), 남: int(r["maleNmprCnt"]), 여: int(r["femlNmprCnt"])}
    for a in range(0, 101, 10):
        d["여" + 띠(a)] = int(r[f"feml{a}AgeNmprCnt"])
        d[띠(a)] = int(r[f"male{a}AgeNmprCnt"]) + d["여" + 띠(a)]
    확인(d[남] + d[여] == d[인구] == sum(d[띠(a)] for a in range(0, 101, 10)), "인구 부분합")
    시군구.append(d)
시군구.sort(key=lambda d: (d["시도"], d["이름"]))


class 다시(Exception):
    pass


def 꼭(참):
    if not 참:
        raise 다시


쓴 = set()
열 = lambda d: (d["시도"], d["이름"])


def 줄뽑기(통, 칸, 시도수, 곳수, 크기, 폭):
    남은 = [d for d in 통 if 열(d) not in 쓴]
    세 = Counter(d["시도"] for d in 남은)
    후보 = sorted(k for k, n in 세.items() if n >= 곳수)
    꼭(len(후보) >= 시도수)
    줄 = [d for s in 난수.sample(후보, 시도수) for d in 난수.sample([d for d in 남은 if d["시도"] == s], 곳수)]
    꼭(max(d[크기] for d in 줄) <= 폭 * min(d[크기] for d in 줄))
    꼭(len({d[k] for d in 줄 for k in 칸}) == len(줄) * len(칸))  # 한 표 안 수 칸은 모두 다른 값
    난수.shuffle(줄)
    return 줄


def 표글(줄, 칸, 총람):
    머리 = ["시설", "시도"] + [k + "(명)" for k in 칸] if 총람 else ["시도", "시군구", "기준 달"] + 칸
    글 = ["| " + " | ".join(머리) + " |", "|" + "---|" * (2 if 총람 else 3) + "---:|" * len(칸)]
    for d in 줄:
        글.append("| " + " | ".join(([d["이름"], d["시도"]] if 총람 else [d["시도"], d["이름"], 달]) + [f"{d[k]:,}" for k in 칸]) + " |")
    if 총람:
        앞 = "다음은 전국 문화기반시설 총람(2025년 발간, 2024년 기준) 지방문화원 표의 일부다. 전국 지방문화원 가운데 몇 곳만 뽑아 실었다."
    else:
        나이 = " 나이 칸은 10살 단위 남녀 수를 더한 값이고, 모든 나이대를 싣지는 않았다." if any("세" in k for k in 칸) else ""
        앞 = f"다음은 {해}년 {월}월 주민등록 인구 표의 일부다(단위: 명). 전국 시군구 가운데 몇 곳만 뽑아 실었다.{나이}"
    return 앞 + "\n\n" + "\n".join(글)


def 떨어짐(값들):
    """값 보기 셋이 서로 5% 넘게 다르고, 가장 큰 값이 가장 작은 값의 8배 안."""
    return (all(abs(a - b) > 0.05 * max(a, b) for i, a in enumerate(값들) for b in 값들[:i]) and max(값들) <= 8 * min(값들))


def 표수(줄, 칸):
    return {d[k] for d in 줄 for k in 칸} | {2024, 2025, 2026, 10}


def 순위(줄, 칸, 째=None, 큰=None):
    """(줄, 물음 말 조각). 앞뒤 값이 3% 안으로 붙어 있으면 버린다."""
    째 = 난수.choice([0, 0, 1]) if 째 is None else 째
    큰 = 난수.choice([True, False]) if 큰 is None else 큰
    순 = sorted(줄, key=lambda d: d[칸], reverse=큰)
    값 = [d[칸] for d in 순]
    꼭(all(abs(a - b) > 0.03 * max(a, b) for a, b in zip(값[:째 + 1], 값[1:째 + 2])))
    조 = "이" if 칸 in (회원, 운영) else "가"
    return 순[째], f"{칸}{조} {'둘째로' if 째 else '가장'} {'많은' if 큰 else '적은'}"


def 짝보기(통, 줄, 칸, d, k, 틀):
    """[정답, 표에 있는 다른 값, 표에 없는 값]. 틀 = (정답의 크기 차례 0~2, 표에 있는 두 값 가운데 정답이 큰가)."""
    답 = d[k]
    안 = [x[k] for x in 줄 if x is not d] + [d[j] for j in 칸 if j != k]
    밖 = [x[k] for x in 통 if x not in 줄 and x[k] not in 표수(줄, 칸) and 답 / 3 <= x[k] <= 답 * 3]
    후 = []
    for _ in range(60):
        꼭(안 and 밖)
        a, b = 난수.choice(안), 난수.choice(밖)
        if 떨어짐([답, a, b]) and (sorted([답, a, b]).index(답), 답 > a) == 틀:
            return [답, a, b]
    raise 다시


def 없음보기(줄, 칸, 안후보, 밖후보, 참값들):
    """[표에 있는 값 둘, 표에 없는 값]. 참값(알 수 있으면)과 2% 안쪽인 것은 버린다."""
    먼 = lambda v: all(abs(v - t) > 0.02 * t for t in 참값들)
    안, 밖 = [v for v in 안후보 if 먼(v)], [v for v in 밖후보 if 먼(v) and v not in 표수(줄, 칸)]
    for _ in range(60):
        꼭(len(안) >= 2 and 밖)
        셋 = 난수.sample(안, 2) + [난수.choice(밖)]
        if 떨어짐(셋):
            return 셋
    raise 다시


def 바깥(통, 줄, k, 가운데, 폭=2.5):
    return [d[k] for d in 통 if d not in 줄 and 가운데 / 폭 <= d[k] <= 가운데 * 폭]


조사 = lambda k: "은" if k in (회원, 운영) else "는"


def 짝둘(통, 줄, 칸, 틀둘, 앞말="", 피할=None):
    """바로 읽기 하나 · 줄을 가려 읽기 하나. 앞말은 칸 이름 앞에 붙는 때(예: '2024년 기준 ')."""
    곳 = "문화원" if 통 is 문화원 else "시군구"
    c, k = 난수.choice(줄), 난수.choice(칸)
    잣대, m = 난수.sample(칸, 2)
    b, 말 = 순위(줄, 잣대)
    꼭(b is not c and c is not 피할)
    return [(f"{c['시도']} {c['이름']}의 {앞말}{k}{조사(k)} 몇 명인가?", 짝보기(통, 줄, 칸, c, k, 틀둘[0]), "쉬움"),
            (f"{가운데말} {앞말}{말} {곳}의 {앞말}{m}{조사(m)} 몇 명인가?", 짝보기(통, 줄, 칸, b, m, 틀둘[1]), "보통")]


# 표마다: (줄, 칸, 없음(물음, [안, 안, 밖], 난이도), 짝 둘)
def 총람_없는줄(틀):
    칸 = [운영, 회원, 참여]
    줄 = 줄뽑기(문화원, 칸, 2, 3, 회원, 10)
    밖줄 = 난수.choice([d for d in 문화원 if d["시도"] == 줄[0]["시도"] and d not in 줄 and 열(d) not in 쓴] or [None])
    꼭(밖줄)
    보 = 없음보기(줄, 칸, [d[회원] for d in 줄], 바깥(문화원, 줄, 회원, 밖줄[회원]), [밖줄[회원]])
    return 줄, 칸, (f"{밖줄['시도']} {밖줄['이름']}의 회원은 몇 명인가?", 보, "보통"), 짝둘(문화원, 줄, 칸, 틀)


def 총람_없는칸(틀):
    칸 = [운영, 회원]
    줄 = 줄뽑기(문화원, 칸, 2, 3, 회원, 10)
    a, 말 = 순위(줄, 회원, 0)
    보 = 없음보기(줄, 칸, [d[회원] for d in 줄], 바깥(문화원, 줄, 참여, a[참여], 3), [a[참여]])
    return 줄, 칸, (f"{가운데말} {말} 문화원의 연간 참여자는 몇 명인가?", 보, "보통"), 짝둘(문화원, 줄, 칸, 틀)


def 총람_없는해(틀):
    칸 = [회원, 참여]
    줄 = 줄뽑기(문화원, 칸, 3, 2, 참여, 10)
    a, 말 = 순위(줄, 회원, 0)
    보 = 없음보기(줄, 칸, [d[참여] for d in 줄 if d is not a], 바깥(문화원, 줄, 참여, a[참여], 1.6), [a[참여]])
    return 줄, 칸, (f"{가운데말} 2024년 기준 {말} 문화원의 2023년 기준 연간 참여자는 몇 명인가?", 보, "어려움"), 짝둘(문화원, 줄, 칸, 틀, "2024년 기준 ")


def 총람_전체합(틀):
    칸 = [운영, 회원]
    줄 = 줄뽑기(문화원, 칸, 2, 3, 회원, 10)
    s = 줄[0]["시도"]
    더함 = sum(d[회원] for d in 줄 if d["시도"] == s)
    전체 = [수(r, "mbrCnt") for r in 원 if 시도코드.get(r["sggCd"][:2]) == s]
    꼭(len(전체) > 3)
    보 = 없음보기(줄, 칸, [d[회원] for d in 줄 if d[회원] < 더함], [더함], [sum(전체)])
    return 줄, 칸, (f"{s}에 있는 지방문화원 전체의 회원을 모두 더하면 몇 명인가?", 보, "어려움"), 짝둘(문화원, 줄, 칸, 틀)


def 총람_잘게(틀):
    칸 = [회원, 참여]
    줄 = 줄뽑기(문화원, 칸, 2, 3, 회원, 10)
    a, 말 = 순위(줄, 참여, 0)
    보 = 없음보기(줄, 칸, [d[회원] for d in 줄 if d is not a], 바깥(문화원, 줄, 회원, a[회원] * .55, 1.6), [])
    return 줄, 칸, (f"{가운데말} {말} 문화원의 여성 회원은 몇 명인가?", 보, "보통"), 짝둘(문화원, 줄, 칸, 틀)


def 인구_없는줄(틀):
    칸 = [인구, 남, 여]
    줄 = 줄뽑기(시군구, 칸, 2, 3, 인구, 6)
    밖줄 = 난수.choice([d for d in 시군구 if d["시도"] == 줄[0]["시도"] and d not in 줄 and 열(d) not in 쓴] or [None])
    꼭(밖줄)
    보 = 없음보기(줄, 칸, [d[인구] for d in 줄], 바깥(시군구, 줄, 인구, 밖줄[인구]), [밖줄[인구]])
    return 줄, 칸, (f"{밖줄['시도']} {밖줄['이름']}의 인구는 몇 명인가?", 보, "보통"), 짝둘(시군구, 줄, 칸, 틀)


def 인구_없는나이(틀):
    칸 = [인구, 띠(0), 띠(10), 띠(60), 띠(70)]
    줄 = 줄뽑기(시군구, 칸, 2, 3, 인구, 6)
    a, 말 = 순위(줄, 인구, 0)
    보 = 없음보기(줄, 칸, [a[k] for k in 칸[1:]] + [d[띠(10)] for d in 줄 if d is not a], 바깥(시군구, 줄, 띠(20), a[띠(20)], 2), [a[띠(20)]])
    return 줄, 칸, (f"{가운데말} {말} 시군구의 {띠(20)}는 몇 명인가?", 보, "보통"), 짝둘(시군구, 줄, 칸, 틀)


def 인구_없는해(틀):
    칸 = [인구, 남, 여]
    줄 = 줄뽑기(시군구, 칸, 3, 2, 인구, 3)
    a = 난수.choice(줄)
    꼭(a["이름"] in 옛)
    보 = 없음보기(줄, 칸, [d[인구] for d in 줄 if d is not a], 바깥(시군구, 줄, 인구, a[인구], 1.3), [a[인구], 옛[a["이름"]]])
    return 줄, 칸, (f"{a['시도']} {a['이름']}의 {해 - 1}년 {월}월 인구는 몇 명인가?", 보, "어려움"), 짝둘(시군구, 줄, 칸, 틀, f"{해}년 {월}월 ", a)


def 인구_나이경계(틀):
    칸 = [인구, 띠(50), 띠(60), 띠(70), 띠(80)]
    줄 = 줄뽑기(시군구, 칸, 2, 3, 인구, 6)
    a = 난수.choice(줄)
    아래 = a[띠(70)] + a[띠(80)]
    위 = 아래 + a[띠(60)] + a[띠(90)] + a[띠(100)]
    # 표 속 값은 65세 이상 인구가 될 수 없는 것(아래~위 밖)만. 표에 없는 값은 칸을 잘못 더한 값(70세 이상만, 60세 이상까지)
    안 = [v for v in [a[k] for k in 칸[1:]] + [d[k] for d in 줄 if d is not a for k in 칸[2:4]] if not 아래 <= v <= 위]
    보 = 없음보기(줄, 칸, 안, [아래, 아래 + a[띠(60)]], [])
    return 줄, 칸, (f"{a['시도']} {a['이름']}의 65세 이상 인구는 몇 명인가?", 보, "어려움"), 짝둘(시군구, 줄, 칸, 틀, "", a)


def 인구_나이성별(틀):
    칸 = [인구, 남, 여, 띠(20), 띠(30)]
    줄 = 줄뽑기(시군구, 칸, 2, 3, 인구, 6)
    a, 말 = 순위(줄, 띠(20), 0)
    안 = [a[띠(20)], a[띠(30)]] + [d[띠(20)] for d in 줄 if d is not a]
    보 = 없음보기(줄, 칸, 안, [round(a[띠(20)] * a[여] / a[인구]), round(a[띠(20)] * .45)], [a["여" + 띠(20)]])
    return 줄, 칸, (f"{가운데말} {말} 시군구의 20~29세 여자 인구는 몇 명인가?", 보, "어려움"), 짝둘(시군구, 줄, 칸, 틀)


def 근거글(총람, 줄):
    if 총람:
        return (f"문화기반시설 총람 지방문화원(2024년 기준, 2025년 발간, {메타['원천']}) list.csv (gov-lib-data data/{폴더}, 수집일 {메타['수집일']}; 시설: "
                + ", ".join(f"{d['이름']}({d['시도']}, instId+sggCd {d['열쇠']})" for d in 줄) + ")")
    return (f"행정안전부 주민등록 인구통계 — 시군구 주민등록 인구(성·연령별), 기준 달 {달}, {인메타['원천']}, gov-lib-data data/population/by_sigungu.csv (시군구: "
            + ", ".join(f"{d['시도']} {d['이름']}" for d in 줄) + ")")


틀들 = [(0, False)] * 7 + [(2, True)] * 7 + [(1, True)] * 3 + [(1, False)] * 3
난수.shuffle(틀들)
문항 = []
for 만들기 in (총람_없는줄, 총람_없는칸, 총람_없는해, 총람_전체합, 총람_잘게, 인구_없는줄, 인구_없는나이, 인구_없는해, 인구_나이경계, 인구_나이성별):
    총람 = 만들기.__name__.startswith("총람")
    틀둘 = [틀들.pop(), 틀들.pop()]
    for _ in range(50000):
        try:
            줄, 칸, 없, 짝들 = 만들기(틀둘)
            꼭(짝들[0][1][0] != 짝들[1][1][0])
            꼭(not {말 for 말, _, _ in [없] + 짝들} & 있던말)
            break
        except 다시:
            pass
    else:
        sys.exit(만들기.__name__ + ": 조건에 맞는 표를 못 찾음")
    쓴 |= {열(d) for d in 줄} | ({tuple(없[0].split("의 ")[0].split(" ", 1))} if "없는줄" in 만들기.__name__ else set())
    표 = 표글(줄, 칸, 총람)
    묶음 = hashlib.sha1(표.encode()).hexdigest()[:6]
    for (말, 보, 난), 참 in [(없, True)] + [(p, False) for p in 짝들]:
        문항.append({"표": 표, "말": 말, "보": [명(x) for x in 보], "난": 난, "참": 참, "묶음": 묶음, "총람": 총람, "근거": 근거글(총람, 줄)})

# 정답 자리와 '알 수 없다' 자리: 둘 다 네 자리에 7~8번씩
두자리 = [(i, j) for i in range(1, 5) for j in range(1, 5) if i != j]
고른 = lambda 자리: sorted(Counter(자리).values()) == [7, 7, 8, 8]
while True:
    없자리 = [1, 2, 3, 4] * 2 + 난수.sample([1, 2, 3, 4], 2)
    짝자리 = 두자리 + 난수.sample(두자리, 8)
    if 고른(없자리 + [i for i, _ in 짝자리]) and 고른(없자리 + [j for _, j in 짝자리]):
        break
난수.shuffle(없자리), 난수.shuffle(짝자리)
for d in 문항:
    정, 모 = (없자리.pop(),) * 2 if d["참"] else 짝자리.pop()
    틀 = iter(난수.sample(d["보"], 3) if d["참"] else 난수.sample(d["보"][1:], 2))
    d["보기"] = [모름 if k == 모 else d["보"][0] if k == 정 else next(틀) for k in range(1, 5)]
    d["정답"] = 정

while True:  # 같은 표끼리 잇달아 오지 않고, 없음 문항이 셋 잇달아 오지 않게
    난수.shuffle(문항)
    if all(a["묶음"] != b["묶음"] for a, b in zip(문항, 문항[1:])) and not any(all(d["참"] for d in 문항[i:i + 3]) for i in range(28)):
        break
나감 = []
for n, d in enumerate(문항, 1):
    나감.append({"번호": f"통계없음2-{n:04d}", "꼴": "근거에 없음", "물음": f"{d['표']}\n\n이 표를 보고 답하라. {d['말']}", "보기": d["보기"], "정답": d["정답"],
               "없음_정답": d["참"], "지문묶음": d["묶음"], "근거": d["근거"], "갈래": "통계", "난이도": d["난"], "원천": "공개",
               "이용조건": f"공공누리 제1유형(출처: 문화체육관광부 전국 문화기반시설 총람 지방문화원, 한국문화정보원 제공, {메타['원천']})" if d["총람"] else 인메타["이용조건"],
               "기준일": "2024" if d["총람"] else 달, "만든이": "1224-2017-P1", "검증": "미검증"})
나갈곳.write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in 나감), encoding="utf-8")

# ---------- 스스로 검사: 나간 파일을 다시 읽어, 글만 보고 푼다 ----------
items = 줄들(나갈곳)
가른 = lambda d: d["물음"].rsplit("\n\n이 표를 보고 답하라. ", 1)
수로 = lambda s: int(s.replace(",", "").removesuffix("명"))


def 표읽기(표):
    칸줄 = [[c.strip() for c in l.strip("|").split("|")] for l in 표.split("\n") if l.startswith("|")]
    머리 = [c.removesuffix("(명)") for c in 칸줄[0]]
    return [{k: 수로(v) if re.fullmatch(r"[\d,]+", v) else v for k, v in zip(머리, c)} for c in 칸줄[2:]]


def 풀기(표, 말):
    """표 글과 물음 글만으로 푼다. 줄·칸·때가 표에 없으면 None(알 수 없다). 모르는 꼴의 물음이면 멈춘다."""
    줄 = 표읽기(표)
    이름칸 = "시설" if "시설" in 줄[0] else "시군구"
    때 = {"2024년 기준"} if 이름칸 == "시설" else {f"{해}년 {월}월"}
    때말 = r"(?:(\d{4}년 (?:기준|\d+월)) )?"
    if m := re.fullmatch(r"(\S+)에 있는 지방문화원 전체의 회원을 모두 더하면 몇 명인가\?", 말):
        확인("몇 곳만 뽑아 실었다" in 표 and m[1] in {d["시도"] for d in 줄}, "전체 합 물음")
        return None
    if m := re.fullmatch(가운데말 + " " + 때말 + r"(.+?)[이가] (가장|둘째로) (많은|적은) (?:문화원|시군구)의 " + 때말 + r"(.+?)[은는] 몇 명인가\?", 말):
        잣대 = m[2]
        확인(잣대 in 줄[0] and (not m[1] or m[1] in 때), "잣대 칸이 표에 없음: " + 말)
        값 = sorted((d[잣대] for d in 줄), reverse=m[4] == "많은")
        확인(len(set(값)) == len(값), "같은 값: " + 말)
        곳 = next(d for d in 줄 if d[잣대] == 값[m[3] != "가장"])
        때2, 칸 = m[5], m[6]
    else:
        m = re.fullmatch(r"(\S+) (\S+)의 " + 때말 + r"(.+?)[은는] 몇 명인가\?", 말)
        확인(m and not re.search("가장|둘째|가운데", 말), "모르는 꼴: " + 말)
        곳 = next((d for d in 줄 if (d["시도"], d[이름칸]) == (m[1], m[2])), None)
        때2, 칸 = m[3], m[4]
    return None if 곳 is None or 칸 not in 곳 or (때2 and 때2 not in 때) else 곳[칸]


확인(len(items) == 30 and sum(d["없음_정답"] for d in items) == 10, "문항 수")
묶 = {}
for d in items:
    표, 말 = 가른(d)
    번 = d["번호"]
    수칸 = [v for r in 표읽기(표) for v in r.values() if isinstance(v, int)]
    확인(len(set(수칸)) == len(수칸), 번 + " 표에 같은 값")
    확인(len(set(d["보기"])) == 4 and d["보기"].count(모름) == 1, 번 + " 보기 꼴")
    값 = [수로(b) for b in d["보기"] if b != 모름]
    d["안"] = [v for v in 값 if v in 수칸]
    확인(len(d["안"]) == 2, 번 + " 표에 있는 값 보기가 둘이 아님")
    확인(all(str(v) not in re.findall(r"\d+", 표.replace(",", "")) for v in 값 if v not in d["안"]), 번 + " 없는 값이 표 글에 있음")
    답 = 풀기(표, 말)
    확인((답 is None) == d["없음_정답"] and d["보기"][d["정답"] - 1] == (모름 if 답 is None else 명(답)), 번 + " 따로 푼 답과 다름")
    d["값"], d["답"] = 값, 답
    묶.setdefault(d["지문묶음"], []).append(d)
확인(len(묶) == 10 and all(len(v) == 3 and len({가른(d)[0] for d in v}) == 1 and sum(d["없음_정답"] for d in v) == 1 for v in 묶.values()), "묶음")
열쇠들 = [r.get("시설") or r["시도"] + " " + r["시군구"] for v in 묶.values() for r in 표읽기(가른(v[0])[0])]
확인(len(set(열쇠들)) == len(열쇠들) == 60 and not any(k in 일판근거 for k in 열쇠들), "줄이 겹치거나 1판 줄을 씀")
자리들 = {"정답": Counter(d["정답"] for d in items), "모름": Counter(d["보기"].index(모름) + 1 for d in items)}
확인(all(고른(list(c.elements())) for c in 자리들.values()), "자리")
print(f"문항 {len(items)} · 없음 {sum(d['없음_정답'] for d in items)} · 정답 자리 {sorted(자리들['정답'].items())} · 모름 자리 {sorted(자리들['모름'].items())} · 난이도 {dict(Counter(d['난이도'] for d in items))}")
print("표에 있는 값 보기의 수 — 없음:", dict(Counter(len(d["안"]) for d in items if d["없음_정답"])), "짝:", dict(Counter(len(d["안"]) for d in items if not d["없음_정답"])))
print(f"'{가운데말}'가 든 문항 — 없음 {sum(가운데말 in d['물음'] for d in items if d['없음_정답'])}/10 · 짝 {sum(가운데말 in d['물음'] for d in items if not d['없음_정답'])}/20")

# 요령의 맞힘 비율(고를 것이 둘이면 반씩 맞힌 것으로 셈)
맞 = lambda d, 고름: (d["답"] in 고름) / len(고름)
요령 = {
    "표에 있는 값인 보기를 고른다": lambda d: 맞(d, d["안"]),
    "표에 없는 값인 보기를 고른다": lambda d: 맞(d, [v for v in d["값"] if v not in d["안"]]),
    "'알 수 없다'를 늘 고른다": lambda d: float(d["없음_정답"]),
    "가장 큰 값을 고른다": lambda d: 맞(d, [max(d["값"])]),
    "(덤) 가장 작은 값을 고른다": lambda d: 맞(d, [min(d["값"])]),
    "(덤) 가운데 값을 고른다": lambda d: 맞(d, [sorted(d["값"])[1]]),
    "(덤) 표에 있는 값 가운데 큰 것": lambda d: 맞(d, [max(d["안"])]),
    "(덤) 표에 있는 값 가운데 작은 것": lambda d: 맞(d, [min(d["안"])]),
}
for 말, f in 요령.items():
    율 = sum(map(f, items)) / len(items)
    print(f"요령 '{말}': {율:.1%}")
    확인(율 < 0.45, "요령 45% 이상: " + 말)
# 없음검사 도구에 물음에서 떼어 낸 표를 지문으로 넣어(파일은 그대로) 돌려 본다. 5번은 이번 설계와 어긋나 걸리는 것이 맞다.
spec = importlib.util.spec_from_file_location("없음검사", 뿌리 / "code/모델준비_없음검사.py")
도구 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(도구)
흠 = 도구.검사([{**d, "지문": 가른(d)[0]} for d in items])[0]
print("없음검사(표를 지문으로 넣음) 흠:", dict(Counter(h[1][:2] for h in 흠)))
확인(all(h[1].startswith("5)") for h in 흠), "없음검사 5번 밖의 흠")
print("검사 모두 통과")
