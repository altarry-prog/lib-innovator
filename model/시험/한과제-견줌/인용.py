"""「도서관법」 인용을 읽는 공통 조각. 심기.py · 채점.py · P094 세기(code/P094_옛인용_세기.py)가 함께 쓴다.

두 가지로 읽는다.
- 좁게(`식`): 「도서관법」 바로 뒤에(사이에 괄호 하나까지 허용) 제○조가 붙은 것만. P094 세기에 쓴다.
- 넓게(`인용들`): 여기에 "법 제○조"(그 조례가 「도서관법」을 "법"으로 줄였을 때), "같은 법 제○조", "및 제○조"까지. 견줌에 쓴다.
어느 쪽도 치지 않는 것: 「도서관법 시행령」, "및 제○항"처럼 조 없이 이어 쓴 것, "각 호"·"각 목".
"""
import re

번호식 = (r"제\s*(?P<조>\d+)\s*조(?:\s*의\s*(?P<조의>\d+))?(?:\s*제\s*(?P<항>\d+)\s*항)?(?:\s*제\s*(?P<호>\d+)\s*호)?"
        r"(?:\s*(?P<목>[가나다라마바사아자차카타파하])\s*목)?")
이름식 = r"「\s*도서관법\s*」\s*(?:[(（][^)）]*[)）]\s*)?"
식 = re.compile(이름식 + 번호식)                     # 좁게: 「도서관법」 바로 뒤만 (P094 세기)
_번호 = re.compile(번호식)
_머리 = re.compile(이름식 + r"(?=제\s*\d+\s*조)|(?<![가-힣])같은\s*법\s*(?=제\s*\d+\s*조)|(?<![가-힣])법\s*(?=제\s*\d+\s*조)")
_이음 = re.compile(r"\s*(?:,|및|ㆍ|·|와|과|또는)\s*(?=제\s*\d+\s*조)")
_줄임 = re.compile(r"「([^」]*)」\s*[(（]\s*이하\s*[“\"'‘]?\s*법\s*[”\"'’]?\s*(?:이)?라")


def 인용들(글월):
    """넓게(한 과제 견줌): 「도서관법」 제○조 + 그 조례가 「도서관법」을 "법"으로 줄인 뒤의 "법 제○조"
    + 바로 앞에 나온 법이 「도서관법」인 "같은 법 제○조" + "및 제○조"로 이어 쓴 뒷부분. 번호 부분의 match 를 차례로 준다."""
    줄임 = _줄임.findall(글월)
    법은도서관법 = bool(줄임) and all(re.sub(r"\s", "", x) == "도서관법" for x in 줄임)
    것 = []
    for h in _머리.finditer(글월):
        말 = h.group(0).strip()
        if 말.startswith("같은"):
            앞 = re.findall(r"「([^」]*)」", 글월[max(0, h.start() - 200):h.start()])
            if not 앞 or re.sub(r"\s", "", 앞[-1]) != "도서관법":
                continue
        elif 말 == "법" and not 법은도서관법:
            continue
        m = _번호.match(글월, h.end())
        while m:
            것.append(m)
            이 = _이음.match(글월, m.end())
            m = _번호.match(글월, 이.end()) if 이 else None
    return 것


def 열쇠(m):
    조 = m["조"] + ("의" + m["조의"] if m["조의"] else "")
    return (조, m["항"], m["호"], m["목"])


def 글(k):
    조, 항, 호, 목 = k
    a, _, b = 조.partition("의")
    return f"제{a}조" + (f"의{b}" if b else "") + (f"제{항}항" if 항 else "") + (f"제{호}호" if 호 else "") + (f"{목}목" if 목 else "")


def 법읽기(길):
    """법 본문(부칙 앞)을 {조: (제목, {(항, 호, 목), ...})} 로."""
    t = open(길, encoding="utf-8").read()
    t = t[t.index("제1조(목적)"):]
    t = re.split(r"(?m)^(?:#+\s*)?부\s*칙|^제1조\(시행일\)", t)[0]
    법 = {}
    for m in re.finditer(r"(?ms)^제(\d+)조(?:의(\d+))?\(([^)]*)\)(.*?)(?=^제\d+조(?:의\d+)?\(|\Z)", t):
        항, 호, 있음 = None, None, {(None, None, None)}
        for 줄 in m[4].split("\n"):
            줄 = 줄.strip()
            if re.match("[①-⑳]", 줄):
                항, 호 = str(ord(줄[0]) - 0x245F), None
                있음.add((항, None, None))
                줄 = 줄[1:].strip()
            if h := re.match(r"(\d+)\. ", 줄):
                호 = h[1]
                있음.add((항, 호, None))
            if (g := re.match(r"([가-하])\. ", 줄)) and 호:
                있음.add((항, 호, g[1]))
        법[m[1] + ("의" + m[2] if m[2] else "")] = (m[3], 있음)
    return 법


def 없는것(법, k):
    """그 번호가 법에 있으면 '', 없으면 무엇이 없는지. 항을 안 적었으면 어느 항에 있든 있는 것으로 친다."""
    조, 항, 호, 목 = k
    if 조 not in 법:
        return "조 없음"
    S = [s for s in 법[조][1] if not 항 or s[0] == 항]
    if not S:
        return "항 없음"
    if 호 and not any(s[1] == 호 for s in S):
        return "호 없음"
    if 목 and not any(s[1] == 호 and s[2] == 목 for s in S):
        return "목 없음"
    return ""


# ── 조례 안 인용: 법 이름 없이 "제○조"라고 적어 그 조례 자신의 조문을 가리키는 것 ──
_제목 = re.compile(r"(?m)^#+\s*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*\(([^)]*)\)")
_남의것 = re.compile(r"(?:[」)）]|법|영|령|률|조례|규칙|규정|지침|기준|및|,|ㆍ|·|와|과|또는|부터|내지|종전|\[|이동)\s*(?:의\s*)?$")


def 조례조문(글월):
    """{조: (제목, 있는 항들, 시작, 끝)} — 같은 번호가 두 번 나오면 뺀다."""
    머리 = list(_제목.finditer(글월))
    부칙 = re.search(r"(?m)^#*\s*부\s*칙", 글월)
    끝막음 = 부칙.start() if 부칙 else len(글월)
    조, 겹친 = {}, set()
    for i, m in enumerate(머리):
        if m.start() >= 끝막음:
            break
        이름 = m[1] + ("의" + m[2] if m[2] else "")
        끝 = min(머리[i + 1].start() if i + 1 < len(머리) else len(글월), 끝막음)
        if 이름 in 조:
            겹친.add(이름)
        조[이름] = (m[3], {str(ord(c) - 0x245F) for c in re.findall("(?m)^\\s*([①-⑳])", 글월[m.end():끝])}, m.start(), 끝)
    return {k: v for k, v in 조.items() if k not in 겹친}


def 조례안인용들(글월):
    """부칙 앞에서, 뒤에 "에 따른·에 따라·의·에서"가 붙고 앞에 다른 법·조례 이름이나 이음말이 없는 "제○조(제○항)"."""
    조 = 조례조문(글월)
    if not 조:
        return []
    법것 = {m.start() for m in 인용들(글월)}
    끝 = max(v[3] for v in 조.values())
    것 = []
    for m in _번호.finditer(글월, 0, 끝):
        줄머리 = 글월[글월.rfind("\n", 0, m.start()) + 1:m.start()]
        if m.start() in 법것 or 줄머리.startswith("#") or _남의것.search(글월[max(0, m.start() - 15):m.start()]):
            continue
        if 줄머리.count("<") > 줄머리.count(">") or 줄머리.count("[") > 줄머리.count("]"):
            continue
        if re.match(r"\s*(?:각\s*호)?\s*(?:에\s*따[른라]|에\s*의|의|에서)", 글월[m.end():m.end() + 12]):
            것.append(m)
    return 것
