#!/usr/bin/env python3
"""박물관·미술관 인허가 '표 읽기' 시험 문항 1판 30줄을 만든다(수는 모두 코드로 셈한다).
원천: gov-lib-data data/localdata-museums_and_art_galleries/list.csv + meta.json (행정안전부 인허가, 공공데이터포털).
- 겹침: 시설 이름(띄어쓰기 지움)과 인허가일이 같은 줄은 한 건(1,270줄 → 1,046건). 마지막 수정 시점이 가장 늦은 줄을 남기고,
  시점까지 같으면 먼저 나온 줄을 남긴 것과 나중 줄을 남긴 것에서 값이 같은 표만 쓴다.
- 인허가 2016년부터만 쓴다(2015년까지는 학습용: 모델준비_통계_박물관_학습.py).
- 쓰는 칸은 시도·인허가 해·설립 구분·종별뿐이다. 서울특별시는 2016년부터 0건이라 시도 표에 넣지 않는다.
- 틀린 보기는 표의 옆 줄·옆 칸 값이나 그 값들로 셈한 값이다. 답이 하나로 정해지지 않으면 버리고 다시 뽑는다.
- 시설·법인 이름, 주소, 관리번호는 싣지도 찍지도 않는다. 난수 씨앗 고정."""
import csv, json, random, re
from collections import Counter
from pathlib import Path

뿌리 = Path(__file__).resolve().parents[1]
원천 = 뿌리.parent / "gov-lib-data" / "data" / "localdata-museums_and_art_galleries"
나갈곳 = 뿌리 / "모델준비" / "대기" / "시험-통계-박물관-1판-1117.jsonl"
주소 = "https://www.data.go.kr/data/15155146/openapi.do"
난수 = random.Random(202612261117)

meta = json.loads((원천 / "meta.json").read_text(encoding="utf-8"))
assert meta["원천"] == 주소 and meta["건수"] == 1270 and meta["수집일"] == "2026-12-08"
assert "이용허락범위 제한 없음" in meta["이용조건"]
with open(원천 / "list.csv", encoding="utf-8-sig") as g:
    줄들 = list(csv.DictReader(g))
assert len(줄들) == 1270

묶음, 묶음뒤 = {}, {}
for r in 줄들:
    k = (re.sub(r"\s", "", r["BPLC_NM"]), r["LCPMT_YMD"])
    if k not in 묶음 or r["LAST_MDFCN_PNT"] > 묶음[k]["LAST_MDFCN_PNT"]:
        묶음[k] = r
    if k not in 묶음뒤 or r["LAST_MDFCN_PNT"] >= 묶음뒤[k]["LAST_MDFCN_PNT"]:
        묶음뒤[k] = r
assert len(묶음) == len(묶음뒤) == 1046
건들, 건들뒤 = ([{"시도": (r["LOTNO_ADDR"].strip() or r["ROAD_NM_ADDR"].strip()).split()[0],
              "해": r["LCPMT_YMD"][:4] + "년", "설립": r["FNDN_OPER_MNBD_SE_NM"], "종": r["MSM_ARTM_KND_NM"]}
             for r in 꾸러미.values() if int(r["LCPMT_YMD"][:4]) >= 2016] for 꾸러미 in (묶음, 묶음뒤))

설립들, 종들 = ["국립", "공립", "사립", "대학"], ["1종", "2종"]
해들 = [f"{y}년" for y in range(2016, 2026)]  # 2026년은 한 해가 다 차지 않아 뺀다
for 온 in (건들, 건들뒤):
    assert all(x["설립"] in 설립들 and x["종"] in 종들 for x in 온)  # 빈 칸 없음
    assert all(x["시도"] != "서울특별시" for x in 온)
시도수 = Counter(x["시도"] for x in 건들)
큰시도 = sorted(s for s, n in 시도수.items() if n >= 10)
원칸 = {"시도": "지번주소(비었으면 도로명주소)의 시도", "해": "인허가일의 해", "설립": "설립·운영 구분", "종": "종별"}


class 다시(Exception):
    """뽑은 표로는 답이 하나로 정해지지 않아 다시 뽑는다."""


def 확인(참):
    if not 참:
        raise 다시


class 표:
    """줄 갈래 × 칸 갈래. 칸 갈래가 None 이면 '건수' 한 칸. 거름 = (갈래, 값) 또는 None."""

    def __init__(self, 줄갈래, 줄, 칸갈래=None, 칸=("건수",), 거름=None):
        self.줄갈래, self.줄, self.칸갈래, self.칸, self.거름 = 줄갈래, list(줄), 칸갈래, list(칸), 거름
        센것 = []
        for 온 in (건들, 건들뒤):
            셈 = Counter((x[줄갈래], x[칸갈래] if 칸갈래 else "건수") for x in 온
                        if not 거름 or x[거름[0]] == 거름[1])
            센것.append({(l, c): 셈[l, c] for l in self.줄 for c in self.칸})
        확인(센것[0] == 센것[1])
        self.값 = 센것[0]
        self.열쇠 = (줄갈래, frozenset(self.줄), frozenset(self.칸), 거름)

    def __call__(self, l, c):
        return self.값[l, c]

    def 물음(self, 말):
        글 = "수집일 2026-12-08 기준, 행정안전부 박물관·미술관 인허가 자료를 센 표다. "
        글 += "2016년부터 인허가된 건만 셌고, 해는 인허가일의 해다. "
        if self.거름:
            갈래, 값 = self.거름
            글 += {"시도": f"{값}의 건만 셌다. ", "설립": f"설립 구분이 {값}인 건만 셌다. ", "종": f"종별이 {값}인 건만 셌다. "}[갈래]
        if "시도" in (self.줄갈래, self.칸갈래):
            글 += "일부 시도만 실었다. "
        elif not self.거름 or self.거름[0] != "시도":
            글 += "전국 값이며, 서울특별시는 이 자료에 2016년부터 0건이다. "
        if self.줄갈래 == "해":
            글 += "일부 해만 실었다. "
        머리 = {"시도": "시도", "해": "인허가 해", "설립": "설립 구분"}[self.줄갈래]
        판 = ["(같은 이름·같은 인허가일은 한 건으로 셈, 단위 인허가 건)",
             "| " + " | ".join([머리] + self.칸) + " |", "|---|" + "---:|" * len(self.칸)]
        판 += ["| " + " | ".join([l] + [str(self(l, c)) for c in self.칸]) + " |" for l in self.줄]
        return 글.strip() + "\n\n" + "\n".join(판) + "\n\n" + 말

    def 근거(self):
        쓴 = [self.줄갈래, self.칸갈래, "해"] + ([self.거름[0]] if self.거름 else [])
        return (f"행정안전부 박물관·미술관 인허가(수집일 2026-12-08, {주소}) — "
                + ", ".join(원칸[k] for k in dict.fromkeys(쓴) if k))


받침 = lambda 말: (ord(말[-1]) - 0xAC00) % 28 > 0
은 = lambda a: a + ("은" if 받침(a) else "는")
이 = lambda a: a + ("이" if 받침(a) else "가")
와 = lambda a: a + ("과" if 받침(a) else "와")
건 = lambda n: f"{n}건"


def 이은해(n):
    a = 난수.randrange(len(해들) - n + 1)
    return 해들[a:a + n]


시도설립 = lambda n=6: 표("시도", 난수.sample(큰시도, n), "설립", ["공립", "사립"])
시도종 = lambda n=6: 표("시도", 난수.sample(큰시도, n), "종", 종들)
해설립 = lambda n=6: 표("해", 이은해(n), "설립", ["공립", "사립"])
해종 = lambda n=6: 표("해", 이은해(n), "종", 종들)
설립종 = lambda: 표("설립", 설립들, "종", 종들)
해시도 = lambda n=5: 표("해", 이은해(n), "시도", 난수.sample(["경기도", "강원특별자치도", "전남광주통합특별시", "경상남도", "충청남도", "경상북도"], 3))
시도해 = lambda n=5: 표("시도", 난수.sample(큰시도, n), "해", 이은해(3))
해건수 = lambda n=7: 표("해", 이은해(n))
해사립종 = lambda n=6: 표("해", 이은해(n), "종", 종들, ("설립", "사립"))
시도사립종 = lambda n=6: 표("시도", 난수.sample(큰시도, n), "종", 종들, ("설립", "사립"))
해공립종 = lambda n=6: 표("해", 이은해(n), "종", 종들, ("설립", "공립"))
시도건수 = lambda n=7: 표("시도", 난수.sample(큰시도, n))


def 옆줄(t, l):
    """l 줄에 가까운 줄부터."""
    i = t.줄.index(l)
    return sorted((x for x in t.줄 if x != l), key=lambda x: abs(t.줄.index(x) - i))


def 고르기(답, 후보, 꼴=건):
    """후보(가까운 것부터)에서 답과도 서로도 다른 셋."""
    셋 = [v for v in dict.fromkeys(후보) if v != 답][:3]
    확인(len(셋) == 3)
    return 꼴(답), [꼴(v) for v in 셋]


칸말 = lambda t, c: "인허가 건수" if c == "건수" else f"{c} 건수" if c in 설립들 + 종들 else f"{c} 인허가 건수"


# 종류마다 (물음 말, 정답, 틀린 보기 셋, 난이도)를 돌려준다.
def 한칸(t):
    l, c = 난수.choice(t.줄), 난수.choice(t.칸)
    a = t(l, c)
    확인(a > 0)
    후보 = [t(l, d) for d in t.칸 if d != c] + [t(x, c) for x in 옆줄(t, l)]
    return (f"표에서 {l}의 {은(칸말(t, c))} 몇 건인가?", *고르기(a, 후보), "쉬움")


def 더하기(t):
    l, m = 난수.sample(t.줄, 2)
    c = 난수.choice(t.칸)
    확인(t(l, c) and t(m, c))
    후보 = [t(l, d) + t(m, d) for d in t.칸 if d != c] + [t(l, c) + t(x, c) for x in 옆줄(t, l) if x != m]
    후보 += [t(m, c) + t(x, c) for x in 옆줄(t, m) if x != l]
    return (f"표에서 {와(l)} {m}의 {은(칸말(t, c))} 더하면 몇 건인가?".replace("건수는 더하면", "건수를 더하면"),
            *고르기(t(l, c) + t(m, c), 후보), "보통")


def 빼기(t):
    l = 난수.choice(t.줄)
    c, d = 난수.sample(t.칸, 2)
    a = t(l, c) - t(l, d)
    확인(a > 0 and t(l, d))
    후보 = [abs(t(x, c) - t(x, d)) for x in 옆줄(t, l)] + [t(l, c), t(l, d)]
    return f"표에서 {l}의 {은(칸말(t, c))} {칸말(t, d)}보다 몇 건 더 많은가?", *고르기(a, 후보), "보통"


def 끝줄(t, 많은):
    c = 난수.choice(t.칸)
    순 = sorted(t.줄, key=lambda l: -t(l, c) if 많은 else t(l, c))
    확인(t(순[0], c) != t(순[1], c))
    # 틀린 보기: 다른 칸에서 으뜸인 줄, 그다음 순위의 줄
    후보 = [(max if 많은 else min)(t.줄, key=lambda l: t(l, d)) for d in t.칸 if d != c] + 순[1:]
    갈 = {"시도": "시도는 어디", "해": "해는 언제", "설립": "설립 구분은 무엇"}[t.줄갈래]
    return (f"표에서 {이(칸말(t, c))} 가장 {'많은' if 많은 else '적은'} {갈}인가?",
            *고르기(순[0], 후보, str), "쉬움")


def 백분(위, 아래):
    """소수 첫째 자리까지 반올림한 값의 10배(정수 셈). 딱 반이면 다시 뽑는다."""
    확인(아래 and (위 * 2000 + 아래) % (2 * 아래))
    return (위 * 2000 + 아래) // (2 * 아래)


def 몫고르기(a, 후보):
    남 = []
    for v in 후보:
        if 0 < v < 1000 and all(abs(v - u) >= 10 for u in [a] + 남):
            남.append(v)
    return 고르기(a, 남, lambda v: f"{v // 10}.{v % 10}%")


def 몫세로(t):
    l, c = 난수.choice(t.줄), 난수.choice(t.칸)
    합 = {d: sum(t(x, d) for x in t.줄) for d in t.칸}
    확인(t(l, c) >= 2)
    a = 백분(t(l, c), 합[c])
    후보 = [백분(t(l, d), 합[d]) for d in t.칸 if d != c] + [백분(t(x, c), 합[c]) for x in 옆줄(t, l)]
    return (f"표에 실린 {len(t.줄)}개 줄의 {은(칸말(t, c))} 모두 더했을 때, {이(l)} 차지하는 몫은 몇 %인가? "
            "(소수 둘째 자리에서 반올림)").replace("건수는 모두", "건수를 모두"), *몫고르기(a, 후보), "어려움"


def 몫가로(t):
    l, c = 난수.choice(t.줄), 난수.choice(t.칸)
    줄합 = lambda x: sum(t(x, d) for d in t.칸)
    확인(t(l, c) >= 2 and 줄합(l) >= 5 and all(줄합(x) for x in t.줄))
    a = 백분(t(l, c), 줄합(l))
    후보 = [백분(t(x, c), 줄합(x)) for x in 옆줄(t, l)] + [백분(t(l, d), 줄합(l)) for d in t.칸 if d != c]
    return (f"표에서 {l} 줄의 {와(t.칸[0])} {은(t.칸[1])} 더한 건수 가운데 {이(c)} 차지하는 몫은 몇 %인가? "
            "(소수 둘째 자리에서 반올림)").replace("종는 더한", "종을 더한").replace("은 더한", "을 더한").replace("는 더한", "를 더한"), \
        *몫고르기(a, 후보), "어려움"


변화 = lambda v: "변화 없음" if v == 0 else f"{abs(v)}건 {'늘었다' if v > 0 else '줄었다'}"


def 늘고줆(t):
    i, j = sorted(난수.sample(range(len(t.줄)), 2))
    c = 난수.choice(t.칸)
    차 = lambda p, q, d: t(t.줄[q], d) - t(t.줄[p], d)
    a = 차(i, j, c)
    확인(a)
    후보 = [차(i, j, d) for d in t.칸 if d != c] + [-a]
    후보 += [차(i, q, c) for q in range(i + 1, len(t.줄)) if q != j] + [차(p, j, c) for p in range(j) if p != i]
    return (f"표에서 {은(칸말(t, c))} {t.줄[i]}에 견주어 {t.줄[j]}에 어떻게 달라졌는가?", *고르기(a, 후보, 변화), "보통")


def 큰변화(t, 늘):
    """바로 앞 해보다 가장 많이 늘어난(줄어든) 해."""
    c = 난수.choice(t.칸)
    부 = 1 if 늘 else -1
    차 = {t.줄[k]: 부 * (t(t.줄[k], c) - t(t.줄[k - 1], c)) for k in range(1, len(t.줄))}
    순 = sorted(차, key=lambda l: -차[l])
    확인(차[순[0]] > 0 and 차[순[0]] != 차[순[1]])
    으뜸 = max(차, key=lambda l: t(l, c) * 부)  # 값 자체가 가장 큰(작은) 해
    return (f"표에서 {이(칸말(t, c))} 바로 앞 해보다 가장 많이 {'늘어난' if 늘 else '줄어든'} 해는 언제인가?",
            *고르기(순[0], [으뜸] + 순[1:], str), "어려움")


짤 = [(한칸, 시도설립), (한칸, 해종), (한칸, 설립종), (한칸, 해시도), (한칸, 시도해),
     (더하기, 시도종), (더하기, 해설립), (더하기, 시도건수), (더하기, 시도해),
     (빼기, 시도설립), (빼기, 해종), (빼기, 시도사립종),
     (lambda t: 끝줄(t, True), 시도종), (lambda t: 끝줄(t, True), 해설립), (lambda t: 끝줄(t, True), 해시도),
     (lambda t: 끝줄(t, False), 시도건수), (lambda t: 끝줄(t, False), 해건수), (lambda t: 끝줄(t, False), 시도설립),
     (몫세로, 시도건수), (몫세로, 해설립), (몫세로, 시도사립종),
     (몫가로, 시도종), (몫가로, 해종), (몫가로, 시도설립),
     (늘고줆, 해건수), (늘고줆, 해시도), (늘고줆, 해사립종), (늘고줆, 해공립종),
     (lambda t: 큰변화(t, True), 해건수), (lambda t: 큰변화(t, False), 해설립)]
assert len(짤) == 30
난수.shuffle(짤)
자리들 = [1, 2, 3, 4] * 7 + 난수.sample([1, 2, 3, 4], 2)
난수.shuffle(자리들)

나감, 쓴표 = [], set()
for n, ((종류, 표짓기), 자리) in enumerate(zip(짤, 자리들), 1):
    for _ in range(3000):
        try:
            t = 표짓기()
            확인(t.열쇠 not in 쓴표)
            말, 답, 틀린, 난이도 = 종류(t)
            break
        except 다시:
            continue
    else:
        raise SystemExit(f"{n}번 문항을 뽑지 못함")
    쓴표.add(t.열쇠)
    난수.shuffle(틀린)
    보기 = 틀린[:자리 - 1] + [답] + 틀린[자리 - 1:]
    assert len(set(보기)) == 4 and 보기[자리 - 1] == 답
    나감.append({"번호": f"통계-박물관-1117-{n:03d}", "물음": t.물음(말), "보기": 보기, "정답": 자리, "근거": t.근거(),
               "갈래": "통계", "난이도": 난이도, "원천": "공개", "이용조건": meta["이용조건"], "기준일": "2026-12-08",
               "만든이": "1226-1117-P1", "검증": "미검증"})

assert not any("곳" in o["물음"] + "".join(o["보기"]) + o["근거"] for o in 나감)
나갈곳.write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in 나감), encoding="utf-8")
print(f"2016년부터 {len(건들)}건, 문항 {len(나감)}줄, 정답 자리 {sorted(Counter(o['정답'] for o in 나감).items())}, "
      f"난이도 {dict(Counter(o['난이도'] for o in 나감))}")
