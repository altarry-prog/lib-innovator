#!/usr/bin/env python3
"""답 속의 수와 고유한 이름이 지문 안에 있는지 보는 공통 검사 (사용자 결정 2026-12-26, 2단계).

공개 묶음은 모델준비_지문붙이기.py 가, 보고서 묶음은 lib-model-data 의 code/지문꺼내기.py 가 함께 쓴다.
- 수: 답의 아라비아 수가 지문에 같은 값으로 있어야 한다(쉼표는 떼고 견준다). 물음이 준 수(가정한 값 따위)는 물음에 있으면 된다.
- 셈: 갈래가 계산·통계인 답은 지문·물음의 수에서 셈해 나온 수를 허용한다(더하기·빼기·곱하기·나누기·비율·개수).
- 이름: 따옴표·낫표 안 구절, 지역 이름, 기관·위원회·시설 이름, 영문 낱말이 지문(출처 이름 포함)에 있어야 한다. 물음에 나온 이름은 물음에 있으면 된다.
"""
import itertools
import re

원문자 = {c: str(i + 1) for i, c in enumerate("①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳")}
수식 = re.compile(r"\d+(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")
기관끝 = ("위원회|협의회|장관|청장|교육감|교육장|구청장|시장|군수|도지사|재단|센터|교육청|교육지원청|문화원|문학관|박물관|미술관|"
        "도서관|평생학습관|진흥원|연구원|연구소|정보원|협회|학회|공사|공단|대학교|문화관광부|체육관광부|교육부|행정안전부")
조사 = r"(?:은|는|이|가|을|를|의|에|에서|에게|과|와|도|로|으로|만|까지|부터|이나|나|이라|라|입니다|이며|이고|인|처럼|보다|마다|에는|에도|에서는|에서도|별로|별|들|장|장이|장은|장의|장에게|들이|들은|들의)?"
기관 = re.compile(rf"([가-힣A-Za-z0-9·ㆍ]*?(?:{기관끝})){조사}(?![가-힣])")
따옴표 = re.compile(r"‘([^’]{2,60})’|“([^”]{2,80})”|「([^」]{2,80})」|『([^』]{2,80})』|《([^》]{2,80})》|'([^'\n]{2,60})'|\"([^\"\n]{2,80})\"")
# 어디서나 쓰는 두루이름 — 고유한 이름이 아니므로 보지 않는다
두루 = {"도서관", "작은도서관", "공공도서관", "위원회", "협의회", "시장", "군수", "구청장", "교육감", "장관", "센터", "문학관", "박물관", "미술관",
      "학교도서관", "재단", "협회", "공사", "문화원", "평생학습관", "연구소", "진흥원", "대학교", "다른도서관", "전문도서관", "대학도서관", "도지사", "청장", "교육장"}


def 눌림(글):
    """띄어쓰기·가운뎃점·따옴표 차이를 지운다."""
    글 = "".join(원문자.get(c, c) for c in 글)
    return re.sub(r"[\s·ㆍ‧∙・,‘’“”'\"「」『』《》〈〉()\[\]<>\-–~∼]", "", 글)


def 수들(글):
    글 = "".join(" " + 원문자[c] + " " if c in 원문자 else c for c in 글)
    return [m.group(0).replace(",", "") for m in 수식.finditer(글)]


def _값(s):
    return round(float(s), 6)


def 셈으로나옴(목표글, 아는, 답글="", 좁은=()):
    """목표 수가 아는 수들에서 한두 번 셈해 나오는가. 소수 자릿수에 맞춰 반올림·버림·올림을 모두 본다."""
    목표 = float(목표글)
    자리 = len(목표글.split(".")[1]) if "." in 목표글 else 0
    단 = 10 ** -자리

    def 같음(v):
        return abs(v - 목표) < 단 * (1 - 1e-9) if 자리 == 0 and abs(v - round(v)) > 1e-9 else abs(v - 목표) <= 단 * 0.5000001 or (자리 > 0 and -1e-9 <= v - 목표 < 단)  # 소수도 버림을 받는다(1227-1217)

    수 = sorted(set(아는))
    if 자리 == 0 and 목표 <= 20:
        return True  # 개수·차례를 센 작은 수(세 곳, 2개 해 …)
    for a, b in itertools.permutations(수, 2):
        후보 = [a + b, a - b, a * b]
        if b:
            후보 += [a / b, a / b * 100, (a - b) / b * 100, a * b / 100, (a - b) / b]  # (면적 − 330) ÷ 330 꼴(1227-2017)
        if any(같음(abs(v)) for v in 후보):
            return True
    if len(수) <= 60:
        for a, b, c in itertools.permutations(수, 3):
            if c and (같음(a * b / c) or 같음(a / c - b / c) or 같음(abs(a / c - b / c) * 100)):
                return True
            if a <= b and (같음(a + b + c) or 같음(a + b - c)) or b <= c and 같음(a - b - c):
                return True
    elif 좁은 and len(set(좁은)) <= 60:  # 지문에 수가 많으면 물음·답의 수만으로 세 수 셈을 본다(1227-2017)
        for a, b, c in itertools.permutations(sorted(set(좁은)), 3):
            if c and (같음(a * b / c) or 같음(a / c - b / c)):
                return True
    작 = [v for v in 수 if v <= 목표]
    if len(작) <= 16:
        for r in range(3, len(작) + 1):
            if any(같음(sum(s)) for s in itertools.combinations(작, r)):
                return True
    return False


def 이름들(답, 지역이름=()):
    나온 = []
    for m in 따옴표.finditer(답):
        나온.append(next(g for g in m.groups() if g))
    for m in 기관.finditer(답):
        n = m.group(1).strip("·ㆍ")
        if 눌림(n) not in 두루:
            나온.append(n)
    나온 += re.findall(r"[A-Za-z][A-Za-z0-9+\-]{1,}", 답)
    for z in 지역이름:
        if z in 답:
            나온.append(z)
    return list(dict.fromkeys(나온))


def 검사(답, 지문, 질문, 갈래="", 지역이름=()):
    """없는 것 목록을 준다. 비면 통과. 돌려주는 값: (빠진 수, 빠진 이름, 물음에서 온 것, 셈으로 나온 것)"""
    지수, 물수 = {_값(x) for x in 수들(지문)}, {_값(x) for x in 수들(질문)}
    셈갈래 = 갈래 in ("계산", "통계")
    빠진수, 물음에서, 셈 = [], [], []
    아는 = set(지수) | set(물수)
    좁은 = set(물수) | {_값(x) for x in 수들(답)}
    if 셈갈래:  # "2만명"처럼 만 단위로 적은 수(1227-2017)
        만수 = {_값(str(int(m) * 10000)) for m in re.findall(r"(\d+)만", 지문 + 질문 + 답)}
        아는 |= 만수
        좁은 |= 만수
    남 = []
    for s in 수들(답):
        v = _값(s)
        if v in 지수:
            continue
        if v in 물수:
            물음에서.append(s)
            continue
        남.append(s)
    # 셈은 앞에서 나온 답이 뒤의 재료가 되므로 더 안 줄 때까지 되풀이한다
    while 남:
        새 = [s for s in 남 if 셈갈래 and (_값(s) in 아는 or 셈으로나옴(s, 아는, 좁은=좁은))]
        if not 새:
            break
        for s in 새:
            셈.append(s)
            아는.add(_값(s))
        남 = [s for s in 남 if s not in 새]
    빠진수 = 남
    ㅈ, ㅁ = 눌림(지문), 눌림(질문)
    빠진이름 = []
    for n in 이름들(답, 지역이름):
        k = 눌림(n)
        if k in ㅈ or re.search(r"(시장|군수|구청장)$", k) and re.sub(r"(장|수|청장)$", "", k) in ㅈ:  # 순창군수 ← 순창군
            continue
        if k.endswith("교육감") and k[:-1] + "청" in ㅈ:  # 충청남도교육감 ← 충청남도교육청
            continue
        토막 = [눌림(x) for x in re.split(r"[·ㆍ]", n)]  # 원미ㆍ심곡ㆍ…도서관 처럼 묶어 쓴 이름은 토막마다 본다
        if len(토막) > 1 and all(x in ㅈ for x in 토막[:-1]) and (토막[-1] in ㅈ or re.sub(r"도서관$", "", 토막[-1]) in ㅈ):
            continue
        if k in ㅁ:
            물음에서.append(n)
            continue
        빠진이름.append(n)
    return 빠진수, 빠진이름, 물음에서, 셈
