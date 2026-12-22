#!/usr/bin/env python3
"""쉬운 강좌 안내(P096): 읽는 AI 의 답을 표의 값과 맞댄다. 규칙은 출품/시연/쉬운-강좌-안내/시험.md 5절.

  이어붙임 <표본.csv> <낼 파일.md>                       바닥선 ㄱ 만들기
  꾸러미 <표본.csv> <낼 폴더> 해법=<md> 그냥=<md> 이어=<md>  읽는 AI 셋에게 줄 글 1~3.md 와 열쇠.csv(가릴 것)
  견줌 <표본.csv> <낼 폴더> [--열쇠 열쇠.csv] <답.csv>...   자동판정.csv, 검증원용.csv
  집계 <낼 폴더> [--열쇠 열쇠.csv] [--판정 판정.csv]         쪽마다 맞음·빠짐·바뀜
"""
import csv, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from importlib import import_module
안내문읽기 = import_module("시연_쉬운강좌_쉬움검사").안내문읽기

칸들 = ["강좌 이름", "시작일", "요일", "시작 시각", "장소", "대상", "수강료", "접수 방법"]
없음 = re.compile(r"^\s*$|안내문에\s*없|알\s*수\s*없|모름|^없음$")
주 = "월화수목금토일"


def 날짜(s):
    m = re.search(r"(\d{4})\s*[년.\-/]\s*(\d{1,2})\s*[월.\-/]\s*(\d{1,2})", s)
    return tuple(map(int, m.groups())) if m else None


def 시각(s):
    m = re.search(r"(\d{1,2})\s*(?::\s*(\d{2})|시\s*(?:(\d{1,2})\s*분|(반))?)", s)
    if not m:
        return None
    시, 분 = int(m[1]), int(m[2] or m[3] or (30 if m[4] else 0))
    앞 = s[:m.start()]
    if re.search("오후|저녁|밤|낮", 앞):
        시 = 시 + 12 if 시 < 12 and not ("낮" in 앞 and 시 == 11) else 시
    elif re.search("오전|아침|새벽", 앞):
        시 = 0 if 시 == 12 else 시
    elif 1 <= 시 <= 12 and not re.search(r"\b0\d:|\b1[0-2]:\d\d", m[0]):
        return None  # 오전·오후를 알 수 없음
    return 시, 분


def 돈(s):
    """(값, 금액이 하나인가)"""
    t = re.sub(r"(?<=\d),(?=\d{3})", "", s)
    값들 = set()
    for m in re.finditer(r"(\d+)\s*만\s*(?:(\d+)\s*천)?\s*(\d+)?\s*원|(\d+)\s*천\s*원|(\d+)\s*원|^\s*(\d+)\s*$", t):
        if m[1]:
            값들.add(int(m[1]) * 10000 + int(m[2] or 0) * 1000 + int(m[3] or 0))
        else:
            값들.add(int(m[4]) * 1000 if m[4] else int(m[5] or m[6]))
    if re.search(r"무료|공짜|돈을?\s*(안|내지)", t):
        값들.add(0)
    return (next(iter(값들)), True) if len(값들) == 1 else (None, not 값들)


def 요일(s):
    t = re.sub(r"\([^)]*\)", "", s)
    묶 = set()
    if re.search("매일|날마다", t): 묶 |= set(주)
    if "평일" in t: 묶 |= set(주[:5])
    if "주말" in t: 묶 |= set(주[5:])
    t = re.sub("매일|요일|평일|주말|매주|일주일", " ", t)
    for a, b in re.findall(rf"([{주}])\s*(?:~|-|∼|〜|부터)\s*([{주}])", t):
        i, j = 주.index(a), 주.index(b)
        묶 |= set(주[i:j + 1] if i <= j else 주[i:] + 주[:j + 1])
    묶 |= set("".join(re.findall(rf"(?<![가-힣0-9])[{주}]+(?![가-힣])", t)))
    return 묶


def 민(s):
    return re.sub(r"[^0-9A-Za-z가-힣]", "", s).lower()


def 판정(칸, 참, 답):
    if 없음.search(답) and not (칸 == "수강료" and 돈(답)[0] == 0):
        return "빠짐"
    if 칸 == "시작일":
        a = 날짜(답); return "빠짐" if a is None else "맞음" if a == 날짜(참) else "바뀜"
    if 칸 == "시작 시각":
        a = 시각(답); return "빠짐" if a is None else "맞음" if a == tuple(map(int, 참.split(":"))) else "바뀜"
    if 칸 == "수강료":
        a, 하나 = 돈(답)
        return ("빠짐" if 하나 else "검증원") if a is None else "맞음" if a == int(참) else "바뀜"
    if 칸 == "요일":
        return "맞음" if 요일(답) and 요일(답) == 요일(참) else "검증원"
    return "맞음" if 민(답) == 민(참) else "검증원"


def 읽기(길):
    return list(csv.DictReader(open(길, encoding="utf-8-sig")))


def 쓰기(길, 머리, 줄들):
    with open(길, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(머리); w.writerows(줄들)


def 옵션(인자, 이름):
    if 이름 in 인자:
        i = 인자.index(이름); 값 = 인자[i + 1]; del 인자[i:i + 2]
        return 값


def main():
    인자 = sys.argv[1:]
    if not 인자:
        sys.exit(__doc__)
    일 = 인자.pop(0)
    열쇠길, 판정길 = 옵션(인자, "--열쇠"), 옵션(인자, "--판정")
    if 일 == "이어붙임":
        with open(인자[1], "w", encoding="utf-8") as f:
            for r in 읽기(인자[0]):
                f.write(f"### {r['번호']}\n" + ", ".join(f"{k}: {r[k]}" for k in 칸들) + "\n\n")
    elif 일 == "꾸러미":
        번호 = [r["번호"] for r in 읽기(인자[0])]
        쪽들 = {k: 안내문읽기(v) for k, v in (a.split("=", 1) for a in 인자[2:])}
        이름 = list(쪽들)
        for k, g in 쪽들.items():
            if set(g) != set(번호):
                sys.exit(f"{k}: 안내문 번호가 표본과 다름 {sorted(set(번호) ^ set(g))}")
        난수 = random.Random(96); 섞 = 번호[:]; 난수.shuffle(섞)
        폴더 = Path(인자[1]); 폴더.mkdir(parents=True, exist_ok=True)
        # 라틴 방진: 읽는 이마다 강좌는 한 번씩, 세 쪽을 고루. 같은 강좌를 두 번 보지 않는다.
        줄, 코드 = [], [f"N{i:03d}" for i in range(1, len(번호) * len(이름) + 1)]
        난수.shuffle(코드)
        for 읽 in range(len(이름)):
            묶 = [(코드.pop(), n, 이름[(i + 읽) % len(이름)]) for i, n in enumerate(섞)]
            난수.shuffle(묶)
            with open(폴더 / f"{읽 + 1}.md", "w", encoding="utf-8") as f:
                for c, n, k in 묶:
                    f.write(f"### {c}\n{쪽들[k][n]}\n\n")
            줄 += [(c, n, k, 읽 + 1) for c, n, k in 묶]
        쓰기(폴더 / "열쇠.csv", ["코드", "번호", "쪽", "읽는이"], sorted(줄))
    elif 일 == "견줌":
        표 = {r["번호"]: r for r in 읽기(인자[0])}
        열쇠 = {r["코드"]: r["번호"] for r in 읽기(열쇠길)} if 열쇠길 else {n: n for n in 표}
        답 = {}
        for 길 in 인자[2:]:
            for r in 읽기(길):
                if r["번호"] in 답 or r["번호"] not in 열쇠:
                    sys.exit(f"번호가 겹치거나 모르는 번호: {r['번호']} ({길})")
                답[r["번호"]] = r
        if set(답) != set(열쇠):
            print("답이 없는 번호(여덟 칸 모두 빠짐으로 셈):", sorted(set(열쇠) - set(답)))
        줄 = []
        for c in sorted(열쇠):
            for k in 칸들:
                참, 값 = 표[열쇠[c]][k], (답.get(c, {}).get(k) or "").strip()
                줄.append((c, k, 참, 값, 판정(k, 참, 값)))
        폴더 = Path(인자[1]); 폴더.mkdir(parents=True, exist_ok=True)
        쓰기(폴더 / "자동판정.csv", ["코드", "칸", "표의 값", "읽은 답", "판정"], 줄)
        쓰기(폴더 / "검증원용.csv", ["코드", "칸", "표의 값", "읽은 답", "판정", "까닭"], [(*x[:4], "", "") for x in 줄 if x[4] == "검증원"])
        print(Counter(x[4] for x in 줄))
        for x in 줄:
            if x[4] in ("빠짐", "바뀜"):
                print(*x, sep=" | ")
    elif 일 == "집계":
        폴더 = Path(인자[0])
        쪽 = {r["코드"]: r["쪽"] for r in 읽기(열쇠길)} if 열쇠길 else {}
        사람 = {(r["코드"], r["칸"]): r["판정"].strip() for r in 읽기(판정길)} if 판정길 else {}
        셈, 칸셈 = defaultdict(Counter), defaultdict(Counter)
        for r in 읽기(폴더 / "자동판정.csv"):
            p = r["판정"] if r["판정"] != "검증원" else 사람.get((r["코드"], r["칸"]), "판정 안 됨")
            if p not in ("맞음", "빠짐", "바뀜", "판정 안 됨"):
                sys.exit(f"모르는 판정: {r['코드']} {r['칸']} {p!r}")
            s = 쪽.get(r["코드"], "전체"); 셈[s][p] += 1
            if p != "맞음":
                칸셈[s][r["칸"] + " " + p] += 1
        for s, c in 셈.items():
            n = sum(c.values())
            print(f"{s}: {n}칸 | 맞음 {c['맞음']}({c['맞음'] / n:.1%}) 빠짐 {c['빠짐']} 바뀜 {c['바뀜']} 판정 안 됨 {c['판정 안 됨']} | {dict(칸셈[s])}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
