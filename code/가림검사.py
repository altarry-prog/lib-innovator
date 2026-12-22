#!/usr/bin/env python3
"""가림 검사: 눈가림으로 넘길 꾸러미에 답이 남아 있는지, 다른 꼴로 적힌 것까지 찾는다.

  python3 code/가림검사.py <꾸러미 폴더나 파일> --주장 lab/claims/P089.yaml [--번호 C089-03 …] [--값 755 …] [--허용 330 …]

- 답은 주장 파일의 '연구원_계산' 칸에서 읽는다. --번호 를 안 주면 그 파일의 모든 주장을 본다
  (옆 주장의 답이 새는 일이 있어 이쪽을 권한다). 칸에 없는 답은 --값 으로 더한다(--값 은 연도·파일 이름 속도 본다).
- 찾는 꼴: 쉼표 있음/없음, % ↔ 소수, 반올림, "1천 296"·"천이백구십육", "약 1,300", 합에서 뺀 나머지·두 답의 차, 합에 대한 몫(%).
- 연도·날짜·시각·조문 번호·주장 번호·파일 이름·주소 속 수는 답으로 보지 않는다.
- "?" 줄은 작은 수가 셈으로 맞아떨어졌거나, 합에 견줘 아주 작은 답의 나머지거나, 1·10·100 같은 수라 막지 않고 알려만 준다.
- 정의에 꼭 있어야 하는 수가 우연히 답과 같으면 눈으로 보고 --허용 에 적는다(허용한 값은 화면에 남는다).
- 못 잡는 것: 말로 새는 답("절반을 넘는다"), 한 자리 수, 그림·엑셀 속 값(그런 파일이 있으면 알려 주고 막는다),
  위에 없는 셈으로 나오는 값. 통과는 "이 꼴로는 안 남았다"는 뜻이지 다 가렸다는 보증이 아니다.
- 화면에 답이 찍힌다. 결과를 검증원에게 보이지 않는다.
종료 코드: 0 남은 것 없음 / 1 남았거나 못 읽은 파일 있음 / 2 하지 않음(인자·답 없음)
"""
import argparse
import re
import sys
import unicodedata
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal
from pathlib import Path

확장자 = r"(?:csv|md|py|jsonl?|ya?ml|txt|xlsx?|gz|html|pdf|hwpx?|toml)"
지울꼴 = re.compile("|".join([
    r"https?://[^\s)>\]가-힣]+",
    rf"[\w가-힣./\-]+\.{확장자}\b",
    r"\b(?:19|20)\d{2}[-./]\d{1,2}(?:[-./]\d{1,2})?(?!\d)",
    r"(?<![\d,.])(?:19|20)\d{2}\s?년", r"\d{1,2}월(?:\s?\d{1,2}일)?", r"(?<!\d)\d{1,2}:\d{2}(?!\d)",
    r"제\s?\d+\s?(?:조|항|호|장|절|편|목|유형)(?:의\s?\d+)?", r"별표\s?\d+(?:·\d+)*",
    r"\b[A-Z]{1,3}\d{2,}(?:-\d+)*", r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,}\b",
]))
한글값 = {c: i for i, c in enumerate("영일이삼사오육칠팔구")}
단위 = {"십": 10, "백": 100, "천": 1000, "만": 10**4, "억": 10**8}
수꼴 = r"\d+(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?"
한수 = rf"(?:{수꼴}|[일이삼사오육칠팔구])"
한글꼴 = re.compile(rf"(?<![\w.,])(?:{한수}?\s?[십백천만억]\s?)+{한수}?")
숫자꼴 = re.compile(rf"(?<![A-Za-z_\d.,])({수꼴})(?!\d)(\s?(?:%|퍼센트))?")


class 수:
    def __init__(self, 값, 백분율, 글, 앞, 뒤):
        self.값, self.백분율, self.글, self.앞, self.뒤 = 값, 백분율, 글.strip(), 앞, 뒤
        self.자리 = max(0, -값.as_tuple().exponent)
        self.어림 = bool(re.search(r"(약|대략|거의|어림잡아)\s?$", 앞) or re.match(r"\S{0,2}\s?(쯤|가량|남짓|안팎|정도)", 뒤))


def 한글풀기(s):
    합 = 마디 = Decimal(0)
    쌓인 = None
    for t in re.findall(rf"{수꼴}|\S", s):
        if t in 단위 and 단위[t] < 10**4:
            마디 += (1 if 쌓인 is None else 쌓인) * 단위[t]
            쌓인 = None
        elif t in 단위:
            합 += (마디 + (쌓인 or 0) or 1) * 단위[t]
            마디, 쌓인 = Decimal(0), None
        else:
            쌓인 = Decimal(한글값[t]) if t in 한글값 else Decimal(t.replace(",", ""))
    return 합 + 마디 + (쌓인 or 0)


def 수들(글, 지움=True):
    글 = unicodedata.normalize("NFKC", 글)
    if 지움:
        글 = 지울꼴.sub(lambda m: " " * len(m[0]), 글)
    나온 = []

    def 넣기(m, 값, 백분율):
        나온.append(수(값, 백분율, m[0], 글[max(0, m.start() - 6):m.start()], 글[m.end():m.end() + 8]))
        return " " * len(m[0])
    남은 = 한글꼴.sub(lambda m: 넣기(m, 한글풀기(m[0]), False), 글)
    for m in 숫자꼴.finditer(남은):
        넣기(m, Decimal(m[1].replace(",", "")), bool(m[2]))
    return 나온


def 반올림(v, 자리, 식=ROUND_HALF_UP):
    return v.quantize(Decimal(1).scaleb(-자리), rounding=식)


def 유효(v):
    return len(str(abs(v)).replace(".", "").lstrip("0"))


def 딱떨어짐(v):
    """1·10·100·1,000 처럼 정의에 흔히 나오는 수."""
    return v.normalize().as_tuple().digits == (1,)


def 정수냐(v):
    return v == v.to_integral_value()


def 같은꼴(답, n):
    """n 이 답을 다르게 적은 것이면 어떤 꼴인지, 아니면 None."""
    if n.값 == 답.값:
        return "같은 값"
    # % 와 소수를 한 잣대로: 어느 한쪽만 % 이면 100 을 곱하거나 나눈다
    if 답.백분율 != n.백분율:
        a, 꼴 = (답.값 / 100, "%를 소수로") if 답.백분율 else (답.값 * 100, "소수를 %로")
        if not 답.백분율 and not 0 < 답.값 < 1:
            return None
    else:
        a, 꼴 = 답.값, ""
    if n.값 == a:
        return 꼴
    if not (정수냐(답.값) and not 답.백분율):
        if (n.자리 or n.백분율) and 유효(n.값) >= 2 and 반올림(a, n.자리) == n.값:
            return (꼴 + " 반올림").strip()
        답자리 = max(0, -a.as_tuple().exponent)
        if n.자리 > 답자리 and 반올림(n.값, 답자리) == a:
            return (꼴 + " 더 자세한 값").strip()
    elif n.어림 and 답.값 >= 100 and not n.백분율:
        for k in range(1, len(str(int(답.값))) - 1):
            if n.값 in (반올림(답.값, -k), 반올림(답.값, -k, ROUND_DOWN)):
                return "어림수"
    return None


나머지말 = re.compile(r"나머지|빼|뺀|제외|아닌|않|밖|남은|그 외|못 ")
포인트 = re.compile(r"\s?(?:포인트|[pP]\b)")  # %포인트는 두 몫의 차라 "합에 대한 몫"이 아니다
차말 = re.compile(r"차이|더 [많적]|많다|적다|늘었|늘어|줄었|줄어")


약함 = ", 합에 견줘 아주 작은 답"


def 셈으로(답들, n, 줄, 둘레):
    """둘레(앞뒤 한 줄까지)의 합 T 와 답으로 나오는 값인지."""
    큰수 = {t.값 for t in 둘레 if not t.백분율 and 정수냐(t.값) and t.값 >= 20}
    for a in 답들:
        if a.백분율 or a.자리 or a.값 < 10:
            continue
        for T in 큰수:
            if T <= a.값:
                continue
            if n.백분율 and n.자리 and not 포인트.match(n.뒤) and 유효(n.값) >= 2 and 반올림(a.값 / T * 100, n.자리) == n.값:
                return a, f"몫({a.값}÷{T})"
            if not n.백분율 and n.값 >= 10 and n.값 == T - a.값 and 나머지말.search(줄):
                # 답이 합의 50분의 1도 안 되면 줄지은 코드끼리(4127−14=4113) 우연히 맞는 일이 많아 알려만 준다
                return a, f"나머지({T}−{a.값})" + (약함 if a.값 * 50 < T else "")
        if not n.백분율 and n.값 >= 10 and 차말.search(줄):
            for b in 답들:
                if not b.백분율 and not b.자리 and b.값 - a.값 == n.값:
                    return a, f"두 답의 차({b.값}−{a.값})"
    return None


def 답읽기(글):
    글 = re.sub(rf"\([^()]*(?:\.{확장자}\b|--)[^()]*\)", " ", 글)  # (code/….py --전국) 같은 것
    return 수들(글)


def 멈춤(말):
    print("하지 않음:", 말, file=sys.stderr)
    sys.exit(2)


def main():
    p = argparse.ArgumentParser(description="가림 꾸러미에 남은 답 찾기")
    p.add_argument("꾸러미", type=Path)
    p.add_argument("--주장", type=Path, nargs="*", default=[])
    p.add_argument("--번호", nargs="*", default=[])
    p.add_argument("--값", nargs="*", default=[])
    p.add_argument("--허용", nargs="*", default=[])
    x = p.parse_args()
    if not x.꾸러미.exists():
        멈춤(f"꾸러미가 없다: {x.꾸러미}")

    답들, 본번호 = [], set()
    if x.주장:
        import yaml
        for f in x.주장:
            for c in yaml.safe_load(f.read_text(encoding="utf-8")) or []:
                if x.번호 and c.get("id") not in x.번호:
                    continue
                본번호.add(c.get("id"))
                답들 += 답읽기(str(c.get("연구원_계산") or ""))
    if set(x.번호) - 본번호:
        멈춤(f"주장 파일에 없는 번호: {sorted(set(x.번호) - 본번호)}")
    꼭 = [n for v in x.값 for n in 수들(v, 지움=False)]
    허용 = {n.값 for v in x.허용 for n in 수들(v, 지움=False)}
    답들 = list({(n.값, n.백분율): n for n in 답들 + 꼭}.values())
    작은것 = [n for n in 답들 if n.값 < 10 and 정수냐(n.값)]
    답들 = [n for n in 답들 if n not in 작은것 and n.값 not in 허용]
    print(f"답 {len(답들)}개로 찾음. 못 보는 답(한 자리): {[str(n.글) for n in 작은것]}. 허용한 값: {sorted(map(str, 허용))}")
    if not 답들:
        멈춤("찾을 답이 없다(답 칸이 비었거나 한 자리 수뿐) — 눈으로 본다")

    남음, 의심, 못읽음 = [], [], []
    파일들 = [x.꾸러미] if x.꾸러미.is_file() else sorted(f for f in x.꾸러미.rglob("*") if f.is_file())
    if not 파일들:
        멈춤("꾸러미가 비었다")
    for f in 파일들:
        이름 = f.name if f == x.꾸러미 else str(f.relative_to(x.꾸러미))
        try:
            글 = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            못읽음.append(이름)
            글 = ""
        줄들 = [re.sub(r"[_./\-]", " ", 이름)] + 글.split("\n")
        값들 = [수들(줄) for 줄 in 줄들]
        for i, (줄, 것들) in enumerate(zip(줄들, 값들)):
            둘레 = [n for j in (i - 1, i, i + 1) if 1 <= j < len(줄들) for n in 값들[j]]
            for n in 것들:
                걸린 = next(((a, 꼴) for a in 답들 if (꼴 := 같은꼴(a, n))), None) or (셈으로(답들, n, 줄, 둘레) if i else None)
                if 걸린 and n.값 not in 허용:
                    # 셈으로 나온 100 아래 수와 1·10·100 같은 수는 우연히 맞는 일이 많아 알려만 준다
                    (의심 if ("−" in 걸린[1] and n.값 < 100) or 걸린[1].endswith(약함) or 딱떨어짐(n.값) else 남음).append((이름, i, n.글, 걸린[0].글, 걸린[1]))
            for a in 꼭:
                if a.값 not in 허용 and any(n.값 == a.값 for n in 수들(줄, 지움=False)) and not any(n.값 == a.값 for n in 것들):
                    남음.append((이름, i, a.글, a.글, "연도·번호 자리"))
    for 이름, i, 본, 답, 꼴 in dict.fromkeys(남음):
        print(f"- {이름}:{i or '파일 이름'}: '{본}' ← 답 {답} ({꼴})")
    for 이름, i, 본, 답, 꼴 in dict.fromkeys(의심):
        print(f"? {이름}:{i or '파일 이름'}: '{본}' ← 답 {답} ({꼴}) — 우연일 수 있음, 막지 않음, 눈으로 볼 것")
    for 이름 in 못읽음:
        print(f"- {이름}: 글로 읽을 수 없는 파일 — 눈으로 볼 것")
    if 남음 or 못읽음:
        print("가림 검사 막힘 — 가리고 다시 돌린다. 정의에 꼭 있어야 하는 수면 --허용")
        return 1
    print("가림 검사 통과(이 도구가 아는 꼴로는 남은 답이 없음)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
