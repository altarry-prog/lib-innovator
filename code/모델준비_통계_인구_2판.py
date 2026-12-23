#!/usr/bin/env python3
"""주민등록 인구 표 한 조각을 싣고 읽게 하는 사지선다 둘째 판 30문항(통계-0025~0054)을 만든다. 정답은 모두 코드로 계산.
원천: gov-lib-data data/population/by_sigungu.csv(가장 새 달) + meta.json. 난수 씨앗 고정 — 다시 돌리면 같은 파일이 나온다.
1판과 다른 점
- 1판에 실린 시군구 줄은 쓰지 않는다. 한 시군구 줄은 한 문항에만 쓴다.
- 틀린 보기는 같은 표의 옆 줄·옆 칸 값, 또는 그 값들로 한 다른 셈의 결과다(끝자리만 바꾼 수를 쓰지 않는다).
- 같은 권역에서 인구가 비슷한 곳끼리 한 표에 묶고, 표를 읽고 셈해야 풀리는 꼴만 쓴다."""
import csv, json, math, random, re
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

뿌리 = Path(__file__).resolve().parents[1]
원천 = 뿌리.parent / "gov-lib-data" / "data" / "population"
첫판 = 뿌리 / "모델준비" / "시험" / "통계-인구-1판.jsonl"
나갈곳 = 뿌리 / "모델준비" / "대기" / "시험-통계-인구-0021-P3.jsonl"
난수 = random.Random(20261224)

meta = json.loads((원천 / "meta.json").read_text(encoding="utf-8"))
assert "제한 없음(출처 표시)" in meta["이용조건"], "이용조건 확인 필요"
달 = f"{meta['기준연월'][:4]}-{meta['기준연월'][4:]}"
달말 = f"{int(달[:4])}년 {int(달[5:])}월"
나이 = list(range(0, 101, 10))
나이말 = lambda a: f"{a}~{a + 9}세"

# 1판 물음 속 표에서 쓴 줄(시도·시군구)을 읽는다
쓴줄 = set()
for 글 in 첫판.read_text(encoding="utf-8").splitlines():
    줄들 = re.findall(r"^\| ([^|]+) \| ([^|]+) \| \d{4}-\d{2} \|", json.loads(글)["물음"], re.M)
    assert 줄들, "1판 표를 읽지 못함"
    쓴줄.update(줄들)

# 권역: (시도 이름 앞 두 글자, 만들 표의 수)
권역 = {"수도권": ("서울 인천 경기", 13), "영남": ("부산 대구 울산 경북 경남 경상", 6),
      "충청": ("충북 충남 충청 대전", 6), "강원": ("강원", 1), "호남·제주": ("전북 전남 광주 제주", 4)}
통 = {k: [] for k in 권역}
for r in csv.DictReader(open(원천 / "by_sigungu.csv", encoding="utf-8-sig")):
    이름 = r["시군구"].strip()
    if not 이름 or (r["시도"], 이름) in 쓴줄:
        continue
    assert r["statsYm"] == meta["기준연월"]
    수 = lambda k: int(r[k])
    d = {"시도": r["시도"], "시군구": 이름, "인구": 수("총인구"), "남자": 수("maleNmprCnt"), "여자": 수("femlNmprCnt")}
    살 = {a: 수(f"male{a}AgeNmprCnt") + 수(f"feml{a}AgeNmprCnt") for a in 나이}
    assert d["남자"] + d["여자"] == d["인구"] == sum(살.values()), 이름
    d.update({나이말(a): 살[a] for a in 나이[:-1]})
    곳 = [k for k, (앞, _) in 권역.items() if r["시도"][:2] in 앞.split()]
    assert len(곳) == 1, r["시도"]
    통[곳[0]].append(d)


def 나누기():
    """권역마다 인구가 비슷한 곳끼리 이어 붙여 표 조각으로 나눈다. 모든 줄은 한 조각에만 든다."""
    조각들 = []
    for k, (_, n) in 권역.items():
        while True:
            순 = sorted(통[k], key=lambda d: (math.log(d["인구"]) + 난수.gauss(0, 0.35), d["시군구"]))
            끊 = [len(순) * i // n for i in range(n + 1)]
            나뉨 = [순[a:b] for a, b in zip(끊, 끊[1:])]
            # 이름이 같은 곳, 시와 그 시의 일반구는 한 표에 함께 싣지 않는다
            if all(len({d["시군구"] for d in 표줄}) == len(표줄) and
                   not any(b["시군구"].startswith(a["시군구"] + " ") for a in 표줄 for b in 표줄) for 표줄 in 나뉨):
                break
        조각들 += 나뉨
    for 조각 in 조각들:
        난수.shuffle(조각)
    return 조각들


class 다시(Exception):
    """이 조각·고름으로는 조건에 맞는 문항이 안 나옴"""


쉼 = lambda x: f"{x:,}"
명 = lambda x: f"{x:,}명"
받침 = lambda 말: (ord(말[-1]) - 0xAC00) % 28 > 0
와 = lambda a: a + ("과" if 받침(a) else "와")
성차 = lambda d: abs(d["남자"] - d["여자"])
기본 = ["인구", "남자", "여자"]
칸말 = {"인구": "전체 인구", "남자": "남자 인구", "여자": "여자 인구"}
차뜻 = "남녀 차(남자와 여자 가운데 많은 쪽에서 적은 쪽을 뺀 값)"
규칙 = "(소수 둘째 자리에서 반올림하여 소수 첫째 자리까지)"


def 표(줄, 칸):
    머리 = ["시도", "시군구", "기준 달"] + 칸
    글 = ["| " + " | ".join(머리) + " |", "|" + "---|" * 3 + "---:|" * len(칸)]
    글 += ["| " + " | ".join([d["시도"], d["시군구"], 달] + [쉼(d[k]) for k in 칸]) + " |" for d in 줄]
    return "\n".join(글)


def 백분(위, 아래):
    """위/아래×100 을 소수 둘째 자리에서 반올림한 글(정수 셈). 딱 반인 값은 쓰지 않는다."""
    if (위 * 2000 + 아래) % (2 * 아래) == 0:
        raise 다시
    t = (위 * 2000 + 아래) // (2 * 아래)
    return f"{t // 10}.{t % 10}"


def 나이칸고르기():
    a = 난수.choice(나이[:6])
    return [나이말(a + 10 * i) for i in range(4)]


def 셋(답, 후보):
    """후보 값이 서로 다르고 정답과도 다를 때만 셋을 뽑는다. 같은 값이 있으면 버리고 다시."""
    if len({답, *후보}) != len(후보) + 1:
        raise 다시
    return 난수.sample(후보, 3)


# 문항 꼴: (칸, 물음, 정답, 틀린 보기 셋, 난이도)
def 성차견주기(줄, i):
    a, b, c = 난수.sample(줄, 3)
    답 = abs(성차(a) - 성차(b))
    후 = [성차(a), 성차(b), 성차(a) + 성차(b), abs(성차(a) - 성차(c)), abs(성차(b) - 성차(c))]
    말 = f"{a['시군구']}의 남녀 차와 {b['시군구']}의 남녀 차를 견주면 몇 명 차이가 나는가? 남녀 차는 남자와 여자 가운데 많은 쪽에서 적은 쪽을 뺀 값이고, 두 남녀 차 가운데 큰 값에서 작은 값을 뺀다."
    return 기본, 말, 명(답), [명(x) for x in 셋(답, 후)], "어려움"


def 두곳합(줄, i):
    a, b, c = 난수.sample(줄, 3)
    if i % 2:  # 다른 칸끼리 더하기
        답 = a["남자"] + b["여자"]
        후 = [a["여자"] + b["남자"], a["남자"] + b["남자"], a["여자"] + b["여자"]]
        말 = f"{a['시군구']}의 남자 인구와 {b['시군구']}의 여자 인구를 더하면 몇 명인가?"
    else:
        k, 딴 = 난수.sample(["남자", "여자"], 2)
        답 = a[k] + b[k]
        후 = [a[딴] + b[딴], a[k] + c[k], b[k] + c[k], a[k] + b[딴]]
        말 = f"{와(a['시군구'])} {b['시군구']}의 {칸말[k]}를 더하면 몇 명인가?"
    return 기본, 말, 명(답), [명(x) for x in 셋(답, 후)], "쉬움"


def 성비(줄, i):
    a, b, c = 난수.sample(줄, 3)
    비 = lambda *곳: 백분(sum(d["남자"] for d in 곳), sum(d["여자"] for d in 곳))
    거꾸로 = lambda *곳: 백분(sum(d["여자"] for d in 곳), sum(d["남자"] for d in 곳))
    if i < 3:
        말, 답 = f"{a['시군구']}에서는 여자 100명에 남자가 몇 명꼴인가? {규칙}", 비(a)
        후 = [거꾸로(a), 비(b), 비(c)]
    else:
        말, 답 = f"{와(a['시군구'])} {b['시군구']}의 인구를 합치면 여자 100명에 남자가 몇 명꼴인가? {규칙}", 비(a, b)
        후 = [거꾸로(a, b), 비(a), 비(b), 비(a, c), 비(b, c)]
    return 기본, 말, 답 + "명", [x + "명" for x in 셋(답, 후)], ["보통", "어려움"][i >= 3]


def 나이둘(줄, i):
    나 = 나이칸고르기()
    x, y, z, w = 난수.sample(나, 4)
    x, y = sorted((x, y), key=나.index)
    a, b = 난수.sample(줄, 2)
    짝 = [(b, x, y), (a, x, z), (a, y, z), (a, x, w), (a, y, w)]
    if i < 3:
        말 = f"{a['시군구']}의 {x} 인구와 {y} 인구를 더하면 몇 명인가?"
        답, 후 = 명(a[x] + a[y]), [명(d[p] + d[q]) for d, p, q in 짝]
    else:
        말 = f"{a['시군구']}의 전체 인구에서 {와(x)} {y}를 합친 인구가 차지하는 비율은 몇 %인가? {규칙}"
        답, 후 = 백분(a[x] + a[y], a["인구"]) + "%", [백분(d[p] + d[q], d["인구"]) + "%" for d, p, q in 짝]
    return ["인구"] + 나, 말, 답, 셋(답, 후), ["쉬움", "보통"][i >= 3]


def 줄세기(줄, i):
    기준 = 난수.choice(줄)
    곳 = 기준["시군구"]
    if i < 3:
        칸 = 기본
        물 = [("남자가 여자보다 많은 곳", lambda d: d["남자"] > d["여자"]),
             (f"남자 인구가 {곳}의 여자 인구보다 많은 곳", lambda d: d["남자"] > 기준["여자"]),
             (f"{차뜻}가 {곳}보다 큰 곳", lambda d: 성차(d) > 성차(기준))]
        딴 = [lambda d: d["여자"] > d["남자"], lambda d: d["인구"] > 기준["인구"], lambda d: d["여자"] > 기준["남자"],
             lambda d: d["남자"] > 기준["남자"]]
        말, 맞 = 물[i]
        # 같은 값이 있으면 '많은/적은'이 흐려지므로 쓰지 않는다
        if any(d["남자"] == d["여자"] for d in 줄) or len({성차(d) for d in 줄}) < len(줄):
            raise 다시
        딴 += [f for m, f in 물 if m != 말]
    else:
        나 = 나이칸고르기()
        칸 = ["인구"] + 나
        짝 = list(combinations(나, 2))
        if i == 3:
            x, y = 난수.sample(나, 2)
            말, 맞 = f"{x} 인구가 {y} 인구보다 많은 곳", lambda d: d[x] > d[y]
        else:
            x, y, z = 난수.sample(나, 3)
            말, 맞 = f"{와(x)} {y}를 합친 인구가 {z} 인구의 두 배보다 많은 곳", lambda d: d[x] + d[y] > 2 * d[z]
            if any(d[x] + d[y] == 2 * d[z] for d in 줄):
                raise 다시
        if any(len({d[k] for k in 나}) < 4 for d in 줄):
            raise 다시
        딴 = [lambda d, p=p, q=q: d[p] > d[q] for p, q in 짝]
    답 = sum(map(맞, 줄))
    # 틀린 보기: 반대로 센 수, 다른 칸·다른 조건으로 센 수
    센수 = sorted(({len(줄) - 답} | {sum(map(f, 줄)) for f in 딴}) - {답})
    if not 0 < 답 < len(줄) or len(센수) < 3:
        raise 다시
    return 칸, f"표에 있는 {len(줄)}곳 가운데 {말}은 모두 몇 곳인가?", f"{답}곳", [f"{x}곳" for x in 난수.sample(센수, 3)], "보통"


def 둘째(줄, i):
    칸, 나 = 기본, 나이칸고르기()
    x, y = sorted(난수.sample(나, 2), key=나.index)
    말, 셈, 큰 = [
        (f"{차뜻}가 둘째로 큰 곳은?", 성차, True),
        ("여자 100명에 대한 남자 수의 비가 둘째로 높은 곳은?", lambda d: Fraction(d["남자"], d["여자"]), True),
        (f"{차뜻}가 둘째로 작은 곳은?", 성차, False),
        (f"전체 인구에서 {와(x)} {y}를 합친 인구가 차지하는 비율이 둘째로 높은 곳은?", lambda d: Fraction(d[x] + d[y], d["인구"]), True),
        (f"{와(x)} {y} 인구의 차(많은 쪽에서 적은 쪽을 뺀 값)가 둘째로 작은 곳은?", lambda d: abs(d[x] - d[y]), False)][i]
    if i >= 3:
        칸 = ["인구"] + 나
    순 = sorted(줄, key=셈, reverse=큰)
    인구순 = sorted(줄, key=lambda d: d["인구"], reverse=큰)
    # 값이 같은 곳이 있거나, 인구 차례만으로 맞힐 수 있거나, 비율이 0.1%p 안으로 붙어 있으면 버린다
    if len({셈(d) for d in 줄}) < len(줄) or 순[1] is 인구순[1]:
        raise 다시
    if i in (1, 3) and min(abs(셈(p) - 셈(q)) for p, q in zip(순, 순[1:])) < Fraction(1, 1000):
        raise 다시
    틀 = [순[0], 순[2], 난수.choice(순[3:])]
    return 칸, 말, 순[1]["시군구"], [d["시군구"] for d in 틀], "어려움"


꼴들 = [(성차견주기, 5), (두곳합, 4), (성비, 5), (나이둘, 6), (줄세기, 5), (둘째, 5)]
일 = [(f, i) for f, n in 꼴들 for i in range(n)]


def 한벌():
    조각들 = 나누기()
    assert len(조각들) == len(일) == 30
    난수.shuffle(조각들)
    # 줄 세기는 줄이 많은 조각에 맡긴다
    조각들.sort(key=len, reverse=True)
    차례 = sorted(일, key=lambda t: t[0] is not 줄세기)
    나옴 = []
    for f, i in 차례:
        for 조각 in 조각들:
            for _ in range(40):
                try:
                    결과 = f(조각, i)
                    break
                except 다시:
                    continue
            else:
                continue
            break
        else:
            return None
        조각들 = [x for x in 조각들 if x is not 조각]
        나옴.append((f.__name__, 조각, 결과))
    return 나옴


for _ in range(1000):
    벌 = 한벌()
    if 벌:
        break
else:
    raise SystemExit("조건에 맞는 문항 30개를 못 만듦")

난수.shuffle(벌)
자리들 = ([1, 2, 3, 4] * 8)[:30]
난수.shuffle(자리들)
쓴 = Counter((d["시도"], d["시군구"]) for _, 줄, _ in 벌 for d in 줄)
assert max(쓴.values()) == 1 and not 쓴줄 & set(쓴)

with open(나갈곳, "w", encoding="utf-8") as g:
    for n, ((_, 줄, (칸, 말, 답, 틀, 난이도)), 자리) in enumerate(zip(벌, 자리들), 25):
        보기 = 틀[:자리 - 1] + [답] + 틀[자리 - 1:]
        assert len(보기) == len(set(보기)) == 4 and 보기[자리 - 1] == 답
        풀이 = "" if 칸 is 기본 else " 표의 나이 칸은 원천의 10살 단위 남녀 수를 더한 값이고, 모든 나이대를 싣지는 않았다."
        물음 = f"다음은 {달말} 주민등록 인구 표의 일부다(단위: 명).{풀이}\n\n{표(줄, 칸)}\n\n이 표를 보고 답하라. {말}"
        g.write(json.dumps({"번호": f"통계-{n:04d}", "물음": 물음, "보기": 보기, "정답": 자리, "근거":
            f"행정안전부 주민등록 인구통계 — {meta['자료']}, 기준 달 {달}, {meta['원천']}, "
            f"gov-lib-data data/population/by_sigungu.csv (시군구: {', '.join(d['시도'] + ' ' + d['시군구'] for d in 줄)})",
            "갈래": "통계", "난이도": 난이도, "원천": "공개", "이용조건": meta["이용조건"],
            "기준일": 달, "만든이": "1224-0021-P3", "검증": "미검증"}, ensure_ascii=False) + "\n")
print(len(벌), dict(Counter(f for f, _, _ in 벌)), "정답 자리", sorted(Counter(자리들).items()), "쓴 줄", len(쓴))
