#!/usr/bin/env python3
"""가린 옛 값이 다른 줄에 남았나: git 이력에서 가려지기 전 숫자를 뽑아 지금 글에서 같은 숫자를 찾는다.
code/가림검사.py(눈가림 꾸러미에 답이 샜나)의 짝. 저쪽은 '넘기기 전 꾸러미', 이쪽은 '공개 규칙으로 이미 가린 줄'을 본다.

  python3 code/가림검사_1223_1221.py [--쓰기 후보.md] [--모두] [--시험]

- 가린 표시는 ▢ (2026-12-23 08시 바퀴부터 이 저장소가 실제로 쓰는 것). 커밋마다 ▢ 가 늘어난 줄을 같은 덩이의 지운 줄과 짝지어 옛 숫자를 뽑는다.
- 지금 읽는 곳: 작업 폴더의 lab/ 출품/ model/ 글 파일(git 이 아는 것과 새 파일).
- 숫자는 화면에도 파일에도 찍지 않는다. 파일:줄 번호와 까닭만 낸다.
- 세기(가린 줄과 지금 줄을 하나씩 견줌):
    가  옛 숫자가 같고, 가린 줄과 같은 문제 번호(P000·C000)를 말하거나 같은 폴더(claims 는 뺌)이면서 두 글자 넘는 낱말도 둘 이상 겹침
    나  한 줄에 옛 숫자 둘 이상이 함께 있음, 또는 네 자리 넘는 옛 숫자가 낱말 둘 이상과 함께 있음
    다  숫자만 같음 — 우연이 많아 --모두 를 줄 때만 낸다
- 안 보는 숫자: 세 자리 미만 정수, 연도(1990~2035)·연월(202610 꼴)·바퀴 시각(1021 꼴)·파일 이름 속 수, 1·2·5 에 0 만 붙은 수. 소수는 0 아닌 자리가 셋 이상일 때만.
- 못 잡는 것: 두 자리 이하 값, 반올림·한글로 바꿔 적은 값, 말로 새는 값, ▢ 없이 문장째 지운 값, 처음부터 못 보고 지나간 줄.
  옛 줄과 짝을 못 지은 ▢ 줄은 수를 따로 알린다. 후보는 눈으로 본다 — 이 도구는 아무것도 고치지 않는다.
종료 코드: 0 후보 없음 / 1 후보 있음 / 2 하지 못함
"""
import collections, difflib, os, re, subprocess, sys
from pathlib import Path

표 = "▢"
수꼴 = re.compile(r"(?<![\d.,A-Za-z])\d+(?:,\d{3})*(?:\.\d+)?(?![\d]|,\d{3})")
글꼴 = {".md", ".txt", ".json", ".jsonl", ".yaml", ".yml", ".csv", ".html", ".py", ""}
곳 = ("lab/", "출품/", "model/")
자리글 = re.compile(r"https?://\S+|[\w가-힣./\-]+\.(?:py|md|csv|ya?ml|jsonl?|gz|html|txt)\b|\b12-\d{2}[ -]\d{4}\b|(?<![\d,.])(?:[01]\d|2[0-3])(?:2[15])(?![\d,.%])|(?<![\d,.])20[0-3]\d(?:0[1-9]|1[0-2])(?!\d)|\b(?:19|20)\d{2}-\d{2}(?:-\d{2})?|\b[0-9a-f]{12,}\b|\b[PC]\d{3}(?:-\d+)*|제\s*\d+\s*조|\.py:\d+")


def git(*a):
    r = subprocess.run(["git", "-c", "core.quotepath=false", *a], capture_output=True)
    if r.returncode:
        sys.exit("git 이 안 됨: " + r.stderr.decode(errors="replace")[:200])
    return r.stdout.decode("utf-8", "replace")


def 고른수(s):
    v = s.replace(",", "")
    if "." in v:
        v = v.rstrip("0").rstrip(".")
        return v if "." in v and len(v.replace(".", "").lstrip("0")) >= 3 else (고른수(v) if "." not in v else None)
    v = v.lstrip("0")
    if len(v) < 3 or re.fullmatch(r"[125]0+", v) or (len(v) == 4 and 1990 <= int(v) <= 2035 and "," not in s):
        return None
    return v


def 수들(줄):
    return {n for m in 수꼴.finditer(자리글.sub(" ", 줄)) if (n := 고른수(m[0]))}


def 낱말(줄):
    return {w for w in re.findall(r"[가-힣]{2,}", 줄)}


def 옛수(새, 옛):
    """옛 줄에 있었는데 새 줄에서 없어진(또는 줄어든) 숫자. 새 줄에 그대로 보이는 숫자는 가린 값이 아니다."""
    def 다(줄): return collections.Counter(n for m in 수꼴.finditer(자리글.sub(" ", 줄)) if (n := 고른수(m[0])))
    return set(다(옛) - 다(새))


def 짝짓기(지움, 더함):
    """한 덩이 안에서 ▢ 가 든 새 줄마다 가장 닮은 옛 줄(숫자·▢ 를 뺀 글로 견줌)."""
    def 뼈(s): return re.sub(r"[\d.,▢]+", "#", s)
    남 = list(지움)
    for 새 in 더함:
        if 표 not in 새:
            continue
        점 = [(difflib.SequenceMatcher(None, 뼈(새), 뼈(o), autojunk=False).ratio(), i) for i, o in enumerate(남) if o.count(표) < 새.count(표)]
        r, i = max(점, default=(0, -1))
        yield 새, (남.pop(i) if r >= .6 else None)


def 이력(부름=git):
    """[(파일, 가린 줄, 옛 숫자)], 짝 못 지은 줄 수, 옛 숫자가 모두 '안 보는 숫자'인 줄 수"""
    out, 홀, 작음 = [], 0, 0
    for c in 부름("log", "--format=%H", "--reverse", "-G" + 표, "--", *곳).split():
        파일, 지움, 더함 = None, [], []

        def 닫기():
            nonlocal 홀, 작음
            for 새, 옛 in 짝짓기(지움, 더함):
                if 옛 is None:
                    홀 += 1; continue
                ns = 옛수(새, 옛)
                if ns: out.append((파일, 새, ns))
                else: 작음 += 1
        for 줄 in 부름("show", "--format=", "--unified=0", "--no-color", "--no-renames", c, "--", *곳).split("\n"):
            if 줄.startswith(("diff --git", "@@")):
                닫기(); 지움, 더함 = [], []
                속 = 줄.startswith("@@")
            elif not 속:
                if 줄.startswith("+++ b/"): 파일 = 줄[6:].rstrip("\t")
            elif 줄.startswith("-"): 지움.append(줄[1:])
            elif 줄.startswith("+"): 더함.append(줄[1:])
        닫기()
    return out, 홀, 작음


def 번호(파일, 줄=""):
    return set(re.findall(r"[PC](\d{3})(?!\d)", 파일 + " " + 줄))


def 훑기(가린, 줄들):
    """줄들: [(파일, 줄 번호, 글)] → {(파일, 줄 번호): (세기, 가린 파일)}"""
    나온 = {}
    속 = [(f, 줄, ns, 번호(f, 줄), 낱말(줄)) for f, 줄, ns in 가린]
    드묾 = collections.Counter(n for *_, 글 in 줄들 for n in 수들(글))
    for f, i, 글 in 줄들:
        ns = 수들(글)
        if not ns: continue
        for gf, gl, gn, gb, gw in 속:
            겹 = ns & gn
            if not 겹: continue
            말 = len(gw & 낱말(글))
            폴더 = os.path.dirname(f)  # claims 는 모든 문제가 한 폴더라 '같은 폴더'로 치지 않는다
            가까움 = (gb & 번호(f, 글)) or (폴더 == os.path.dirname(gf) and not 폴더.startswith("lab/claims"))
            세기 = "가" if 가까움 and 말 >= 2 else "나" if (len(겹) >= 2 and (말 or 가까움)) or (말 >= 2 and any(len(n.replace(".", "").lstrip("0")) >= 4 for n in 겹)) else "다"
            if (f, i) not in 나온 or 세기 < 나온[f, i][0]:
                나온[f, i] = (세기, gf, len(겹), min(드묾[n] for n in 겹))
    return 나온


def 지금줄():
    for f in sorted(set(git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *곳).split("\0"))):
        p = Path(f)
        if f and p.suffix.lower() in 글꼴 and p.is_file():
            for i, 줄 in enumerate(p.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
                yield f, i, 줄


def 시험():
    """지어낸 값만 쓴다."""
    새, 옛 = "- P999 관 ▢곳 가운데 ▢%가 월요일 휴관", "- P999 관 7,431곳 가운데 38.46%가 월요일 휴관"
    ns = 옛수(새, 옛)
    봄 = [("새 줄에 그대로 보이는 숫자는 가린 값이 아님", 옛수("관 ▢곳, 표본 8,642곳", "관 7,431곳, 표본 8,642곳") == {"7431"}),
         ("같은 값이 두 번 있다 하나만 가려도 잡음", 옛수("▢곳, 다시 7,431곳", "7,431곳, 다시 7,431곳") == {"7431"}),
         ("옛 숫자 둘을 뽑음", ns == {"7431", "38.46"}),
         ("짝짓기", list(짝짓기(["딴 줄 이야기 12345", 옛], [새, "표시 없는 줄"])) == [(새, 옛)]),
         ("닮은 옛 줄이 없으면 짝 없음", list(짝짓기(["전혀 다른 글"], [새]))[0][1] is None),
         ("두 자리·연도·둥근 수는 안 봄", 수들("38곳 2024년 1,000개 200 2026-12-23 C088-123 제123조 1021 202610 P1_1021.csv") == set()),
         ("쉼표 없는 꼴도 같은 수", 수들("7431곳") == {"7431"}),
         ("더 긴 수의 토막이 아님", "431" not in 수들("7,431곳") and "431" not in 수들("17431"))]
    r = 훑기([("lab/board/P999/a.md", 새, ns)], [("lab/claims/P999.yaml", 3, "휴관 관 7431곳 월요일"), ("출품/b.md", 4, "딴 이야기 7431"),
                                          ("출품/c.md", 5, "월요일 7,431 38.46"), ("출품/d.md", 6, "월요일 휴관 5,555")])
    봄 += [("같은 문제·같은 낱말은 가", r[("lab/claims/P999.yaml", 3)][0] == "가"), ("숫자만 같으면 다", r[("출품/b.md", 4)][0] == "다"),
          ("둘이 함께면 나", r[("출품/c.md", 5)][0] == "나"), ("다른 숫자는 안 나옴", ("출품/d.md", 6) not in r)]
    for n, ok in 봄: print("통과" if ok else "틀림", n)
    return 0 if all(ok for _, ok in 봄) else 1


def main():
    if "--시험" in sys.argv: return 시험()
    os.chdir(git("rev-parse", "--show-toplevel").strip())
    가린, 홀, 작음 = 이력()
    if not 가린:
        print("가린 줄의 옛 숫자를 하나도 못 뽑음", file=sys.stderr); return 2
    나온 = 훑기(가린, list(지금줄()))
    셈 = collections.Counter(v[0] for v in 나온.values())
    머리 = f"가린 줄 {len(가린)}개에서 옛 숫자를 뽑음, 짝 못 지은 줄 {홀}, 옛 숫자가 짧아 안 본 줄 {작음}. 후보 줄: 가 {셈['가']}·나 {셈['나']}·다 {셈['다']}"
    print(머리)
    고른 = "가나다" if "--모두" in sys.argv else "가나"
    묶 = collections.defaultdict(list)
    for (f, i), (s, gf, k, d) in sorted(나온.items()):
        if s in 고른: 묶[s, f].append((i, gf, k, d))
    줄 = [f"| {s} | `{f}` | {', '.join(str(i) for i, *_ in v)} | {', '.join(sorted({'`' + g + '`' for _, g, *_ in v}))} |" for (s, f), v in sorted(묶.items())]
    표글 = "| 세기 | 파일 | 줄 | 어느 가린 줄의 옛 값인가(파일) |\n|---|---|---|---|\n" + "\n".join(줄) + "\n"
    if "--쓰기" in sys.argv:
        Path(sys.argv[sys.argv.index("--쓰기") + 1]).write_text("# 가림 후보\n\n" + 머리 + "\n\n" + 표글, encoding="utf-8")
    else: print(표글)
    return 1 if 줄 else 0


if __name__ == "__main__":
    sys.exit(main())
