#!/usr/bin/env python3
"""출품 글(커밋된 판)의 주장 번호·숫자를 lab/claims 장부와 맞댄다. 읽기만 한다. 결과는 화면으로.
  python3 code/검증_맞대기_1223_1421.py [커밋=HEAD] [--번호없음]
한 줄(표는 한 칸)에 든 숫자마다, 같은 줄의 주장 번호 가운데 하나의 글(주장·계산·메모)에 같은 수가 있는지 본다.
없으면 '값없음' 후보로 낸다. 짝을 못 찾은 것은 눈으로 본다(뺄셈·반올림·한글 숫자는 못 잡는다).
"""
import re, subprocess, sys, yaml
인자 = [a for a in sys.argv[1:] if not a.startswith("--")]
판 = 인자[0] if 인자 else "HEAD"
글 = ["출품/한장-요약.md", "출품/본문.md", "출품/성적표.md", "출품/공모전별/해커톤.md", "출품/공모전별/ifla-i3.md", "출품/사용-설명서.md"]
def git(*a): return subprocess.run(["git", "-c", "core.quotepath=false", *a], capture_output=True, check=True).stdout.decode()
장부 = {}
for p in git("ls-tree", "--name-only", 판, "lab/claims/").split("\n"):
    if p.endswith(".yaml"):
        for c in yaml.safe_load(git("show", f"{판}:{p}")) or []:
            if isinstance(c, dict) and "id" in c: 장부[c["id"]] = c
번호꼴 = re.compile(r"\b(?:C[A-Z]?\d*|CE|CM|M)-\d+[가-힣a-z]?\b")
묶음꼴 = re.compile(r"\b(C\d{3}|C[A-Z]+)-(\d+)((?:\s*[·,~]\s*-?\d{2}(?!\d))+)")
수꼴 = re.compile(r"(?<![\w.,/-])\d+(?:,\d{3})*(?:\.\d+)?(?![\d-])")
def 펴기(s):
    def f(m):
        out, prev = [f"{m[1]}-{m[2]}"], int(m[2])
        for sep, n in re.findall(r"([·,~])\s*-?(\d{2})", m[3]):
            out += [f"{m[1]}-{k:02d}" for k in (range(prev + 1, int(n) + 1) if sep == "~" else [int(n)])]; prev = int(n)
        return " ".join(out)
    return 묶음꼴.sub(f, s)
def 수들(s):
    s = re.sub(r"https?://\S+|`[^`]*`|\b[CP][A-Z]*\d*-\d+|\bP\d{3}|\d{4}-\d\d(-\d\d)?|\d+:\d\d|\d+월(\s?\d+일)?|(?:19|20)\d\d(?=년|\D|$)|제?\s?\d+조|\d+(?:-\d+)?절", " ", s)
    return {x.replace(",", "") for x in 수꼴.findall(s)}
셈 = {}; 쓴 = set()
for g in 글:
    for i, l in enumerate(git("show", f"{판}:{g}").split("\n"), 1):
        편 = 펴기(l); ids = [x for x in dict.fromkeys(번호꼴.findall(편))]
        알 = [x for x in ids if x in 장부]; 쓴 |= set(알)
        for x in ids:
            if x not in 장부: print(f"장부에없음 | {g}:{i} | {x}")
            elif not str(장부[x].get("상태", "")).startswith("확인"): print(f"확인아님 | {g}:{i} | {x} | {str(장부[x].get('상태'))[:40]}")
        남 = 수들(l)
        if 알:
            있 = set()
            for x in 알: 있 |= {v.replace(",", "") for v in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", str(장부[x]))}
            없 = sorted(v for v in 남 - 있 if len(v.replace(".", "")) >= 2)
            if 없: print(f"값없음 | {g}:{i} | {' '.join(알)} | {없}")
        elif "--번호없음" in sys.argv:
            큰 = sorted(v for v in 남 if len(v.replace(".", "")) >= 2)
            if 큰: print(f"번호없음 | {g}:{i} | {큰} | {l[:150]}")
print("쓴 번호", len(쓴), "장부", len(장부), file=sys.stderr)
