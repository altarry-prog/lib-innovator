#!/usr/bin/env python3
"""P072 C072-07 — 놓친 이음의 기계 부분(모집단·후보·뽑힌 50권의 지문)과, 읽은 판정으로 어림한 몫. 정의: lab/board/P072/정의_1821_연구원_P066.md
사용: python3 code/P072_놓침다시_1821_연구원_P066.py [culture-files 경로] [--읽기]   (--읽기 는 책 제목을 화면에 찍는다 — 파일로 남기지 않음, Actions 금지)"""
import contextlib, hashlib, io, re, sys
from pathlib import Path
from scipy.stats import beta
뿌리 = Path(__file__).resolve().parent.parent
길 = 뿌리 / "code/P072_놓침_1621.py"
판 = {"__file__": str(길), "__name__": "p072b"}
with contextlib.redirect_stdout(io.StringIO()):   # 1621 의 읽기·열쇠·후보 거르기를 그대로 돌리고, 표본 찍는 부분만 뺌
    exec(compile(길.read_text(encoding="utf-8").split('if "--표본" in sys.argv:')[0], str(길), "exec"), 판)
모집, 후보, 색, 조각, 글자, 다듬, 권 = (판[k] for k in ("모집", "후보", "색", "조각", "글자", "다듬", "권"))
N, U, M = 판["N전"], len(모집), len(후보)
자리 = [int((i + .5) * M / 50) for i in range(50)]
표본 = [후보[j] for j in 자리]
지문 = hashlib.sha256("\n".join(f"{b['n']}:{b['r']}" for b in 표본).encode()).hexdigest()[:16]
print("기계: 신착", N, "이음", N - U, "모집단", U, "후보", M, f"{100 * M / U:.4f}%", "| 자리 처음·끝", 자리[:3], 자리[-1], "| 뽑힌 50권 지문", 지문)
print("  모두 놓친 것이라 칠 때의 위 끝", f"{100 * (N - U + M) / N:.4f}%")
같은 = [2, 5, 6, 9, 12, 15, 18, 19, 22, 27, 28, 30, 35, 36, 37, 38, 40, 42, 43, 46, 49, 50]   # 사람(에이전트)이 읽은 판정 — 기계 값이 아님
못정함 = [16, 23, 34, 48]
def 몫(k):
    p = (k / 50, beta.ppf(.025, k, 51 - k), beta.ppf(.975, k + 1, 50 - k))
    return k, [f"{M * x:.1f}" for x in p], [f"{100 * (N - U + M * x) / N:.4f}" for x in p]
print("읽은 판정(추정): 앞 연구원", 몫(19)); print("  이번·두 검증원", 몫(len(같은))); print("  못 정함까지 더하면", 몫(len(같은) + len(못정함)))
if "--읽기" in sys.argv:   # 저자를 안 보고 같은 관 신청 전부에서 다시 찾기: 같은 책이 아니라 한 것만
    for z, b in enumerate(표본, 1):
        if z in 같은 and z not in (5, 6, 18): continue
        I = 색[b["n"]]; v = 권.search(b["t"]); v = (v.group(1).lstrip("0") or "0") if v else ""
        print(f"[{z}] {b['t'][:70]} / {b['a'][:25]} / {b['p']} {b['y']}"); n = 0
        for j, w in I.찾(b["t"]):
            t = I.L[j]["서명"]; 수 = [x.lstrip("0") or "0" for x in re.findall(r"\d+", t)]
            if w[0] >= .6 and w[1] >= .3 and (not v or not 수 or v in 수) and n < 5: n += 1; print("     ", t[:70], "/", I.L[j]["저자"][:25], "/", I.L[j]["출판사"], f"{w[0]:.2f} {w[1]:.2f}")
