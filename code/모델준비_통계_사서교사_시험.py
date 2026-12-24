#!/usr/bin/env python3
"""시군구별 공립 초중고 사서교사 배치(2026년 공시) 표 읽기 시험 1판 20문항을 만든다(표와 정답은 모두 코드로 센다).
쓰는 법: python3 code/모델준비_통계_사서교사_시험.py [gov-lib-data 경로]
원천: gov-lib-data data/schoollib-teachers/by_sigungu.csv (2026년 공시).

규칙
- 시군구가 빈칸인 줄은 뺀다. 시도 표는 시군구가 적힌 줄만 더한 값이다(머리말에 적음).
- '둘 다 0인 학교 수'는 한 시도 안의 시군구 표에만 쓰고 시도끼리 견주지 않는다.
- 전남광주통합특별시는 옛 광주와 옛 전남의 공시 모습이 달라 쓰지 않는다.
- 표는 난수로 뽑고, 동률이거나 너무 가까운 값이 생기면 버리고 다시 뽑는다. 씨앗 고정.
- 수 보기는 정답의 크기 순위(가장 작은 값~가장 큰 값)를 미리 정해 고루 나눈다."""
import csv, json, random, sys
from collections import Counter, defaultdict
from fractions import Fraction as P
from itertools import combinations
from pathlib import Path

뿌리 = Path(__file__).resolve().parents[1]
자료길 = Path(sys.argv[1]) if len(sys.argv) > 1 else 뿌리.parent / "gov-lib-data"
원천 = 자료길 / "data" / "schoollib-teachers" / "by_sigungu.csv"
나갈곳 = 뿌리 / "모델준비" / "대기" / "시험-통계-사서교사-1판.jsonl"
난수 = random.Random(202612242117)

학교, 직위, 자격, 영 = "공립 초중고 학교 수", "사서교사 직위 있는 학교 수", "사서교사 자격 교원 있는 학교 수", "둘 다 0인 학교 수(자격 사서교사·사서 자격증 직원)"
표이름 = {학교: "공립 초중고 학교", 직위: "사서교사 직위 있는 학교", 자격: "사서교사 자격 교원 있는 학교", 영: "자격 사서교사도 사서 자격증 직원도 0인 학교"}
시군구값, 시도값 = defaultdict(lambda: defaultdict(dict)), defaultdict(Counter)
with open(원천, encoding="utf-8-sig", newline="") as g:
    for r in csv.DictReader(g):
        assert r["기준일"] == "2026년" and r["항목"] in 표이름
        if not r["시군구"].strip():
            continue
        시군구값[r["시도"]][r["시군구"]][r["항목"]] = int(r["값"])
        시도값[r["시도"]][r["항목"]] += int(r["값"])
for 시도 in 시군구값.values():
    for v in 시도.values():
        assert v[직위] <= v[자격] <= v[학교]
del 시군구값["전남광주통합특별시"], 시도값["전남광주통합특별시"]


class 다시(Exception):
    pass


def 꼭(x):
    if not x:
        raise 다시


class 표:
    """시도=None 이면 시도로 더한 표, 아니면 그 시도의 시군구 표. n 줄을 뽑는다."""
    def __init__(s, 시도, n, 칸들):
        s.시도, s.칸들 = 시도, 칸들
        s.값 = 시군구값[시도] if 시도 else 시도값
        s.줄들 = 난수.sample(sorted(s.값), n)

    def __getitem__(s, 자리):
        a, b = 자리
        assert b in s.칸들
        return s.값[a][b]

    def 물음(s, 말):
        z = "다음은 학교알리미 공개용 데이터(2026년 공시)로 공립 초·중·고등학교를 " + (f"{s.시도} 안의 시군구별로" if s.시도 else "시도별로") + " 센 표다. "
        if 직위 in s.칸들:
            z += "'사서교사 직위 있는 학교'는 직위별 교원 현황에서 사서교사가 1명 이상인 학교다. "
        if 자격 in s.칸들:
            z += "'사서교사 자격 교원 있는 학교'는 자격종별 교원 현황에서 사서교사가 1명 이상인 학교로, 정규교원뿐 아니라 기간제교원·강사·순회교사도 센다. "
        if 직위 in s.칸들 and 자격 in s.칸들:
            z += "직위가 있는 학교에는 모두 자격 교원도 있다. "
        if 영 in s.칸들:
            z += "'자격 사서교사도 사서 자격증 직원도 0인 학교'는 일하는 사람이 없다는 뜻이 아니다. "
        z += "원자료에 시군구가 비어 있는 학교는 뺐다. " + ("시군구" if s.시도 else "시도") + "는 일부만 실었다. 단위는 곳(학교 수)이다.\n\n"
        줄 = ["| " + " | ".join(["시군구" if s.시도 else "시도"] + [표이름[k] for k in s.칸들]) + " |", "|---|" + "---:|" * len(s.칸들)]
        줄 += ["| " + " | ".join([a] + [f"{s[a, k]:,}" for k in s.칸들]) + " |" for a in s.줄들]
        return z + "\n".join(줄) + "\n\n이 표를 보고 답하라. " + 말


def 첫자리(x):
    y = P(x) * 10
    꼭((y * 2).denominator != 1 or y.denominator == 1)  # 딱 반인 값은 쓰지 않는다
    n = int(y + P(1, 2))
    return f"{n // 10:,}.{n % 10}"


토 = lambda 말, 받침, 없음: 말 + (받침 if (ord(말[-1]) - 0xAC00) % 28 else 없음)  # 조사 붙이기
곳 = lambda x: f"{x:,}곳"
군데 = lambda x: f"{x}군데"
퍼 = lambda x: 첫자리(x * 100) + "%"
배 = lambda x: 첫자리(x) + "배"
SU = " (소수 둘째 자리에서 반올림)"


def 수보기(꼴, 답, 후보, 순위, 틈):
    """후보(헷갈렸을 때 나오는 값)에서 셋을 골라 정답이 작은 쪽부터 순위째(0~3)가 되게 한다."""
    꼭(답 > 0)
    후보 = [x for x in dict.fromkeys(후보) if x > 0 and x != 답]
    for 셋 in combinations(후보, 3):
        순 = sorted([답, *셋])
        if 순.index(답) == 순위 and all(b - a >= 틈 for a, b in zip(순, 순[1:])):
            return 꼴(답), [꼴(x) for x in 셋]
    raise 다시


def 으뜸(값, 틈=0):
    순 = sorted(값, key=값.get, reverse=True)
    꼭(값[순[0]] - 값[순[1]] > 틈)
    return 순[0], 순[1:]


def 앞세움(답, 함정, 나머지):
    """헷갈리기 쉬운 줄을 틀린 보기에 먼저 넣는다."""
    return 답, [x for x in dict.fromkeys(함정 + 나머지) if x != 답][:3]


def 가장큰(t, 칸):
    return max(t.줄들, key=lambda a: t[a, 칸])


셋칸, 두칸 = [학교, 직위, 자격], [학교, 직위]


# 문항틀: (순위) → (표, 물음 말, (정답, 틀린 보기), 읽은 곳)
def 쉬1(_):
    t = 표("경기도", 7, 셋칸)
    a, 나 = 으뜸({x: t[x, 직위] for x in t.줄들})
    함정 = [가장큰(t, 자격), 가장큰(t, 학교)]
    꼭(a not in 함정)
    return t, "표에 실린 시군구 가운데 사서교사 직위 있는 학교가 가장 많은 곳은 어디인가?", 앞세움(a, 함정, 나), "모든 줄의 직위 칸"


def 쉬2(순위):
    t = 표("인천광역시", 6, 셋칸)
    a = t.줄들[난수.randrange(6)]
    후보 = [t[a, 직위], t[a, 학교] - t[a, 자격], t[a, 자격], t[a, 학교] - t[a, 직위]] + [t[b, 자격] - t[b, 직위] for b in t.줄들]
    return t, f"{a}에서 사서교사 자격 교원 있는 학교는 사서교사 직위 있는 학교보다 몇 곳 많은가?", 수보기(곳, t[a, 자격] - t[a, 직위], 후보, 순위, 2), f"{a} 줄의 직위·자격 칸"


def 쉬3(순위):
    t = 표("서울특별시", 7, 두칸)
    a, b, c, d = 난수.sample(t.줄들, 4)
    f = lambda *x: sum(t[y, 직위] for y in x)
    후보 = [f(a, b), f(b, c), f(a, c), f(a, b, d), f(a, c, d), f(b, c, d), f(a, b, c, d)]
    return t, f"{a}, {b}, {c}의 사서교사 직위 있는 학교를 모두 더하면 몇 곳인가?", 수보기(곳, f(a, b, c), 후보, 순위, 2), "이름을 부른 세 줄의 직위 칸"


def 쉬4(순위):
    t = 표("경상남도", 8, 두칸)
    f = lambda n: sum(t[x, 직위] >= n for x in t.줄들)
    return t, "표에 실린 시군구 가운데 사서교사 직위 있는 학교가 5곳 이상인 곳은 몇 군데인가?", 수보기(군데, f(5), [f(6), 8 - f(5), f(4), f(8), f(10), f(3), f(2)], 순위, 1), "모든 줄의 직위 칸"


def 쉬5(_):
    t = 표(None, 6, 셋칸)
    a, 나 = 으뜸({x: -t[x, 자격] for x in t.줄들})
    함정 = [min(t.줄들, key=lambda x: t[x, k]) for k in (직위, 학교)]
    꼭(a not in 함정)
    return t, "표에 실린 시도 가운데 사서교사 자격 교원 있는 학교가 가장 적은 곳은 어디인가?", 앞세움(a, 함정, 나), "모든 줄의 자격 칸"


def 쉬6(순위):
    t = 표("강원특별자치도", 6, 두칸)
    a = t.줄들[난수.randrange(6)]
    후보 = [t[a, 직위], t[a, 학교], t[a, 학교] + t[a, 직위]] + [t[b, 학교] - t[b, 직위] for b in t.줄들]
    return t, f"{a}의 공립 초중고 학교 가운데 사서교사 직위가 없는 학교는 몇 곳인가?", 수보기(곳, t[a, 학교] - t[a, 직위], 후보, 순위, 2), f"{a} 줄의 학교 수·직위 칸"


def 쉬7(순위):
    t = 표("대구광역시", 6, 셋칸)
    a, b = 난수.sample(t.줄들, 2)
    후보 = [t[a, 직위] - t[b, 직위], t[a, 학교] - t[b, 학교], t[a, 자격], t[a, 자격] + t[b, 자격], t[b, 자격], t[a, 자격] - t[b, 직위]]
    return t, f"사서교사 자격 교원 있는 학교는 {토(a, '이', '가')} {b}보다 몇 곳 많은가?", 수보기(곳, t[a, 자격] - t[b, 자격], 후보, 순위, 2), f"{a}·{b} 줄의 자격 칸"


def 보1(순위):
    t = 표("경기도", 6, 셋칸)
    a = t.줄들[난수.randrange(6)]
    율 = lambda b, k=직위: P(t[b, k], t[b, 학교])
    꼭(t[a, 자격])
    후보 = [율(a, 자격), P(t[a, 직위], t[a, 자격]), 1 - 율(a)] + [율(b) for b in t.줄들]
    return t, f"{a}의 공립 초중고 학교 가운데 사서교사 직위 있는 학교는 약 몇 %인가?" + SU, 수보기(퍼, 율(a), 후보, 순위, P(1, 100)), f"{a} 줄의 학교 수·직위 칸"


def 보2(순위):
    t = 표(None, 6, 셋칸)
    a = t.줄들[난수.randrange(6)]
    율 = lambda b, k=자격: P(t[b, k], t[b, 학교])
    꼭(율(a) - 율(a, 직위) > P(3, 100))
    후보 = [율(a, 직위), P(t[a, 직위], t[a, 자격]), 1 - 율(a)] + [율(b) for b in t.줄들]
    return t, f"{a}의 공립 초중고 학교 가운데 사서교사 자격 교원 있는 학교는 약 몇 %인가?" + SU, 수보기(퍼, 율(a), 후보, 순위, P(1, 100)), f"{a} 줄의 학교 수·자격 칸"


def 보3(순위):
    t = 표("경기도", 6, 셋칸)
    a = t.줄들[난수.randrange(6)]
    x, y, z = (t[a, k] for k in 셋칸)
    후보 = [x - y, x - y - z, z - y, z, x - z + y]
    return t, f"{a}의 공립 초중고 학교 가운데 사서교사 직위도, 사서교사 자격 교원도 없는 학교는 몇 곳인가?", 수보기(곳, x - z, 후보, 순위, 2), f"{a} 줄의 학교 수·자격 칸(직위 있는 학교는 자격 있는 학교에 들어 있음)"


def 보4(순위):
    t = 표("충청남도", 6, 두칸)
    가, 나 = sum(t[x, 직위] for x in t.줄들), sum(t[x, 학교] for x in t.줄들)
    큰 = 가장큰(t, 학교)
    후보 = [P(가, 나 - 가), P(가 - t[큰, 직위], 나), P(가, 나 - t[큰, 학교])] + [P(t[x, 직위], t[x, 학교]) for x in t.줄들]
    return t, "표에 실린 시군구를 모두 더하면, 공립 초중고 학교 가운데 사서교사 직위 있는 학교는 약 몇 %인가?" + SU, 수보기(퍼, P(가, 나), 후보, 순위, P(1, 100)), "모든 줄의 학교 수·직위 칸을 더함"


def 보5(_):
    t = 표("인천광역시", 7, 셋칸)
    a, 나 = 으뜸({x: t[x, 자격] - t[x, 직위] for x in t.줄들})
    함정 = [가장큰(t, k) for k in (자격, 학교, 직위)]
    꼭(a not in 함정)
    return t, "표에 실린 시군구 가운데 사서교사 자격 교원은 있지만 사서교사 직위는 없는 학교가 가장 많은 곳은 어디인가?", 앞세움(a, 함정, 나), "모든 줄의 직위·자격 칸(자격에서 직위를 뺌)"


def 보6(순위):
    t = 표(None, 6, 셋칸)
    a, b = 난수.sample(t.줄들, 2)
    f = lambda k: P(t[a, k], t[b, k])
    꼭(f(직위) > P(3, 2))
    후보 = [f(자격), f(학교), P(t[a, 직위] - t[b, 직위], t[b, 직위]), P(t[a, 자격], t[b, 직위])] + [P(t[a, 직위], t[c, 직위]) for c in t.줄들 if c != a]
    return t, f"{a}의 사서교사 직위 있는 학교 수는 {b}의 약 몇 배인가?" + SU, 수보기(배, f(직위), 후보, 순위, P(2, 10)), f"{a}·{b} 줄의 직위 칸"


def 보7(순위):
    t = 표("서울특별시", 6, [학교, 자격, 영])
    a = t.줄들[난수.randrange(6)]
    율 = lambda b, k=영: P(t[b, k], t[b, 학교])
    후보 = [1 - 율(a, 자격), 율(a, 자격), 1 - 율(a)] + [율(b) for b in t.줄들]
    return t, f"{a}의 공립 초중고 학교 가운데 자격 사서교사도 사서 자격증 직원도 0인 학교는 약 몇 %인가?" + SU, 수보기(퍼, 율(a), 후보, 순위, P(1, 100)), f"{a} 줄의 학교 수·'둘 다 0' 칸"


def 어1(_):
    t = 표("전북특별자치도", 7, 두칸)
    율 = {x: P(t[x, 직위], t[x, 학교]) for x in t.줄들}
    a, 나 = 으뜸(율, P(1, 100))
    함정 = [가장큰(t, 직위), 가장큰(t, 학교)]
    꼭(a not in 함정)
    return t, "표에 실린 시군구 가운데 공립 초중고 학교 수에 견준 사서교사 직위 있는 학교의 비율이 가장 높은 곳은 어디인가?", 앞세움(a, 함정, 나), "모든 줄의 학교 수·직위 칸"


def 어2(_):
    t = 표("경기도", 7, 셋칸)
    a, 나 = 으뜸({x: P(t[x, 자격] - t[x, 직위], t[x, 학교]) for x in t.줄들}, P(1, 100))
    함정 = [가장큰(t, 자격), max(t.줄들, key=lambda x: t[x, 자격] - t[x, 직위]), max(t.줄들, key=lambda x: P(t[x, 자격], t[x, 학교]))]
    꼭(a not in 함정)
    return t, "학교 수에 견준 '사서교사 자격 교원 있는 학교'의 비율에서 '사서교사 직위 있는 학교'의 비율을 뺀 차이가 가장 큰 곳은, 표에 실린 시군구 가운데 어디인가?", 앞세움(a, 함정, 나), "모든 줄의 학교 수·직위·자격 칸"


def 어3(순위):
    t = 표("경기도", 8, 셋칸)
    율 = [P(t[x, 자격], t[x, 학교]) for x in t.줄들]
    꼭(all(abs(x - P(1, 2)) > P(1, 100) for x in 율))
    f = lambda n: sum(x > P(n, 100) for x in 율)
    후보 = [8 - f(50), sum(t[x, 자격] > 20 for x in t.줄들), f(55), f(45), f(60), f(40), sum(t[x, 직위] * 2 > t[x, 자격] for x in t.줄들)]
    return t, "표에 실린 시군구 가운데 사서교사 자격 교원 있는 학교가 공립 초중고 학교의 절반을 넘는 곳은 몇 군데인가?", 수보기(군데, f(50), 후보, 순위, 1), "모든 줄의 학교 수·자격 칸"


def 어4(_):
    t = 표(None, 6, 두칸)
    율 = {x: P(t[x, 직위], t[x, 학교]) for x in t.줄들}
    순 = sorted(t.줄들, key=율.get, reverse=True)
    꼭(all(율[a] - 율[b] > P(1, 100) for a, b in zip(순[:3], 순[1:4])))
    수순 = sorted(t.줄들, key=lambda x: -t[x, 직위])
    꼭(len({t[x, 직위] for x in t.줄들}) == 6 and set(수순[:3]) != set(순[:3]))
    화 = " → ".join
    return t, "표에 실린 시도를 공립 초중고 학교 수에 견준 사서교사 직위 있는 학교의 비율이 높은 것부터 셋 늘어놓은 것은 무엇인가?", (화(순[:3]), [화(수순[:3]), 화([순[1], 순[0], 순[2]]), 화([순[0], 순[1], 순[3]])]), "모든 줄의 학교 수·직위 칸"


def 어5(_):
    t = 표("부산광역시", 6, 두칸)
    율 = {x: P(t[x, 직위], t[x, 학교]) for x in t.줄들}
    꼭(all(abs(x - P(1, 5)) > P(1, 100) for x in 율.values()))
    맞, 안 = [x for x in t.줄들 if 율[x] > P(1, 5)], [x for x in t.줄들 if 율[x] < P(1, 5)]
    꼭(len(맞) == 3)
    말 = lambda xs: "·".join(x for x in t.줄들 if x in xs)
    맞순, 안순 = sorted(맞, key=율.get), sorted(안, key=율.get, reverse=True)
    많 = sorted(t.줄들, key=lambda x: -t[x, 직위])
    꼭(t[많[2], 직위] > t[많[3], 직위] and set(많[:3]) != set(맞))
    틀 = list(dict.fromkeys([말(많[:3]), 말(set(맞) - {맞순[0]} | {안순[0]}), 말(set(맞) - {맞순[1]} | {안순[0]}), 말(set(맞) - {맞순[0]} | {안순[1]})]))[:3]
    return t, "표에 실린 시군구 가운데 사서교사 직위 있는 학교가 공립 초중고 학교의 20%를 넘는 곳을 모두 고른 것은 무엇인가?", (말(맞), 틀), "모든 줄의 학교 수·직위 칸"


def 어6(순위):
    t = 표("대구광역시", 6, 셋칸)
    a, b = 난수.sample(t.줄들, 2)
    f = lambda k, *x: P(sum(t[y, k] for y in x), sum(t[y, 학교] for y in x))
    꼭(t[a, 자격] and t[b, 자격])
    후보 = [f(직위, a, b), f(자격, a), f(자격, b), f(자격, *t.줄들), f(자격, a) + f(자격, b), 1 - f(자격, a, b)]
    return t, f"{토(a, '과', '와')} {토(b, '을', '를')} 하나로 합쳐 세면, 공립 초중고 학교 가운데 사서교사 자격 교원 있는 학교는 약 몇 %인가?" + SU, 수보기(퍼, f(자격, a, b), 후보, 순위, P(1, 100)), f"{a}·{b} 줄의 학교 수·자격 칸을 각각 더함"


틀들 = [("쉬움", f) for f in (쉬1, 쉬2, 쉬3, 쉬4, 쉬5, 쉬6, 쉬7)] + [("보통", f) for f in (보1, 보2, 보3, 보4, 보5, 보6, 보7)] + [("어려움", f) for f in (어1, 어2, 어3, 어4, 어5, 어6)]
수틀 = [쉬2, 쉬3, 쉬4, 쉬6, 쉬7, 보1, 보2, 보3, 보4, 보6, 보7, 어3, 어6]
순위표 = dict(zip(수틀, [0, 2, 3, 1, 1, 0, 3, 2, 1, 2, 0, 1, 3]))

결과 = []
for 난이도, f in 틀들:
    for _ in range(20000):
        try:
            t, 말, (정답, 틀림), 읽음 = f(순위표.get(f))
            꼭(len({정답, *틀림}) == 4)
            break
        except 다시:
            continue
    else:
        raise SystemExit(f"표를 못 뽑음: {f.__name__}")
    결과.append((난이도, t.물음(말), 정답, 틀림, 읽음, 순위표.get(f)))

난수.shuffle(결과)
자리들 = [1, 2, 3, 4] * 5
난수.shuffle(자리들)
with open(나갈곳, "w", encoding="utf-8", newline="\n") as g:
    for i, ((난이도, 물음, 정답, 틀림, 읽음, _), 자리) in enumerate(zip(결과, 자리들), 1):
        난수.shuffle(틀림)
        g.write(json.dumps({
            "번호": f"통계-사서교사-{i:04d}", "물음": 물음, "보기": 틀림[:자리 - 1] + [정답] + 틀림[자리 - 1:], "정답": 자리,
            "근거": "gov-lib-data data/schoollib-teachers/by_sigungu.csv(2026년 공시, 수집 2026-12-23, 원천 https://www.schoolinfo.go.kr/ng/go/pnnggo_a01_l2.do) — 표에 실은 줄. 읽은 곳: " + 읽음,
            "갈래": "통계", "난이도": 난이도, "원천": "공개",
            "이용조건": "공공누리 제1유형(출처: 교육부·한국교육학술정보원 학교알리미 공개용 데이터, 2026년 공시, 원자료를 시군구로 집계·가공함)",
            "기준일": "2026년 공시", "만든이": "1224-2117-P3", "검증": "미검증"}, ensure_ascii=False) + "\n")
print(len(결과), "문항 / 난이도", dict(Counter(x[0] for x in 결과)), "/ 정답 자리", sorted(Counter(자리들).items()),
      "/ 수 보기 정답의 크기 순위(1=가장 작음)", sorted(Counter(x[5] + 1 for x in 결과 if x[5] is not None).items()))
