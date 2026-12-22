#!/usr/bin/env python3
"""쉬운 강좌 안내(P096) 쉬움 규칙 검사. 규칙은 출품/시연/쉬운-강좌-안내/시험.md 6절.

  python3 code/시연_쉬운강좌_쉬움검사.py <안내문.md> <표본.csv> [--자세히]
안내문 파일 꼴: '### D01' 처럼 번호 제목 아래에 안내문.
"""
import csv, datetime, re, sys

낱말들 = """접수 선착순 수강료 수강 대상 기간내 모집 정원 개강 종강 휴강 강좌 운영 실시 소정 구비 지참 제출 문의 해당
성인 지역주민 온라인 오프라인 유선 추첨 당일 잔여 별도 재료비""".split()
assert len(낱말들) == 30
찾기 = re.compile("|".join(r"\s*".join(w) if w in ("기간내", "지역주민", "재료비") else w + ("(?!간)" if w == "실시" else "")
                         for w in sorted(낱말들, key=len, reverse=True)))
달력 = re.compile(r"(?:(\d{4})\s*년\s*)?(\d{1,2})\s*월\s*(\d{1,2})\s*일|(\d{4})[.\-/]\s*(\d{1,2})[.\-/]\s*(\d{1,2})")


def 안내문읽기(길):
    글, 지금 = {}, None
    for 줄 in open(길, encoding="utf-8"):
        m = re.match(r"###\s+([A-Z]\d+)\s*$", 줄)
        if m:
            지금 = m[1]
            if 지금 in 글:
                sys.exit(f"번호가 두 번 나옴: {지금}")
            글[지금] = ""
        elif 지금:
            글[지금] += 줄
    return {k: v.strip() for k, v in 글.items()}


def 이름가리기(글, 표):
    for 칸 in ("강좌 이름", "장소"):
        식 = r"\s*".join(re.escape(c) for c in re.sub(r"\s", "", 표[칸]))
        글 = re.sub(식, "이름", 글)
    return 글


def 문장들(글):
    나눈 = [s.strip(" -*#>\t") for 줄 in 글.splitlines() for s in re.split(r"(?<=[.?!])\s+", 줄)]
    return [s for s in 나눈 if re.search(r"[가-힣A-Za-z0-9]", s)]


def 어절수(문장):
    return sum(bool(re.search(r"[가-힣A-Za-z0-9]", t)) for t in 문장.split())


def 풀이남음(글):
    """풀이 없이 남은 낱말 목록. 낱말마다 처음 나온 자리만 본다."""
    남음, 본 = [], set()
    for m in 찾기.finditer(글):
        w = re.sub(r"\s", "", m[0])
        if w in 본:
            continue
        본.add(w)
        뒤 = 글[m.end():]
        괄호 = re.match(r"\s*\(([^)]*)\)", 뒤)
        풀이 = 괄호[1] if 괄호 else ""
        if not 풀이:
            둘 = " ".join(문장들(뒤)[:2])
            말 = re.search(re.escape(w) + r"[은는]\s+(.+?)(?:뜻|말이에요|말입니다)", w + 둘)
            풀이 = 말[1] if 말 else ""
        if len(re.findall("[가-힣]", 풀이)) < 4 or 찾기.search(풀이):
            남음.append(w)
    return 남음


def 날짜흠(글, 표):
    흠, 수 = [], 0
    for m in 달력.finditer(글):
        수 += 1
        해, 달, 날 = (m[1], m[2], m[3]) if m[2] else (m[4], m[5], m[6])
        요 = re.match(r"\s*[(,]?\s*([월화수목금토일])(?:요일|\))", 글[m.end():])
        try:
            맞는 = "월화수목금토일"[datetime.date(int(해 or 표["시작일"][:4]), int(달), int(날)).weekday()]
        except ValueError:
            흠.append("없는 날짜 " + m[0]); continue
        if not 요:
            흠.append("요일 없음 " + m[0])
        elif 요[1] != 맞는:
            흠.append(f"요일 틀림 {m[0]} {요[1]}(달력은 {맞는})")
    return 흠 if 수 else ["날짜 없음"]


def 검사(글, 표):
    글 = 이름가리기(글, 표)
    수들 = [어절수(s) for s in 문장들(글)] or [999]
    return {"평균": sum(수들) / len(수들), "가장 긴": max(수들), "문장": len(수들), "낱말": 풀이남음(글), "날짜": 날짜흠(글, 표)}


def main():
    인자 = [a for a in sys.argv[1:] if not a.startswith("--")]
    글들 = 안내문읽기(인자[0])
    표들 = {r["번호"]: r for r in csv.DictReader(open(인자[1], encoding="utf-8"))}
    if set(글들) - set(표들):
        sys.exit(f"표본에 없는 번호: {sorted(set(글들) - set(표들))}")
    결과 = {k: 검사(g, 표들[k]) for k, g in 글들.items()}
    넘음 = [k for k, r in 결과.items() if r["평균"] <= 12 and not r["낱말"] and not r["날짜"]]
    if "--자세히" in sys.argv:
        for k, r in 결과.items():
            print(k, f"평균 {r['평균']:.1f} 가장 긴 {r['가장 긴']} 문장 {r['문장']}", "낱말:", r["낱말"], "날짜:", r["날짜"])
    n = max(len(결과), 1)
    print(f"안내문 {len(결과)} (표본 {len(표들)}) | 셋 다 지킴 {len(넘음)} | 평균 12어절 넘음 {sum(r['평균'] > 12 for r in 결과.values())}"
          f" | 풀이 없는 낱말 {sum(len(r['낱말']) for r in 결과.values())} | 날짜 어김 {sum(bool(r['날짜']) for r in 결과.values())}"
          f" | 안내문 평균의 평균 {sum(r['평균'] for r in 결과.values()) / n:.2f}어절, 가장 긴 문장 {max((r['가장 긴'] for r in 결과.values()), default=0)}어절")


if __name__ == "__main__":
    main()
