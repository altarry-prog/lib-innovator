#!/usr/bin/env python3
"""P089 시험 둘째 채점 — 통과선은 lab/board/P089/2026-12-22-2321-시험-둘째.md 5절.
쓰는 법: python3 code/P089_시험2_채점.py <검증원1 답> <검증원2 답> <계산기 답> <조문만 받은 쪽 답> [갈래.csv]
정답 = 두 검증원이 같은 칸만."""
import csv, re, sys
from collections import Counter
센칸, 참고칸 = ["사서_기준", "장서_기준"], ["모자란_사서", "모자란_장서"]


def 고름(s):
    s = re.sub(r"[\s,]", "", s or ""); s = re.sub(r"(명|점|권)$", "", s)
    if s in ("해당없음", "대상아님"): return "해당없음"
    return f"{float(s):g}" if re.fullmatch(r"-?\d+(\.\d+)?", s) and float(s) < 1e5 else s


def 읽기(p):
    L = list(csv.DictReader(open(p, encoding="utf-8-sig", newline="")))
    D = {x["관"].strip(): {k: 고름(x.get(k)) for k in 센칸 + 참고칸} for x in L}
    관 = {f"가상{i:02d}" for i in range(1, 21)}
    if len(L) != 20 or set(D) != 관: sys.exit(f"{p}: 관 20곳이 틀과 다름")
    return D


def 견줌(A, B, C, N, 칸들):
    정, 갈, 틀 = 0, [], {"계산기": [], "조문만": []}
    for g in sorted(A):
        for k in 칸들:
            a, b = A[g][k], B[g][k]
            if a != b or not re.fullmatch(r"해당없음|-?[\d.]+", a): 갈.append((g, k, a, b, C[g][k], N[g][k])); continue
            정 += 1
            for 이, D in (("계산기", C), ("조문만", N)):
                if D[g][k] != a: 틀[이].append((g, k, a, D[g][k]))
    return 정, 갈, 틀


def 판정(정, 계, 조):
    if 정 < 36: return "시험 무효 — 조문이 갈리게 읽힌다"
    if 계 >= 1: return "통과 아님 — 계산기가 틀린다"
    if 조 <= 1: return "통과 아님 — 조문만 읽어도 충분하다"
    return "통과(계산기 0, 조문만 2칸 이상 틀림) — 단, 계산기가 시험보다 먼저 있었으므로 해법 성공으로 세지 않음"


def main(a):
    A, B, C, N = map(읽기, a[:4])
    갈래 = {x["관"]: x["갈래"] for x in csv.DictReader(open(a[4], encoding="utf-8-sig"))} if len(a) > 4 else {}
    for 이름, 칸들 in (("세는 칸", 센칸), ("참고(모자란 수)", 참고칸)):
        정, 갈, 틀 = 견줌(A, B, C, N, 칸들)
        print(f"[{이름}] 정답 칸 {정}/40 · 계산기 틀림 {len(틀['계산기'])} · 조문만 틀림 {len(틀['조문만'])}")
        for 이, L in 틀.items():
            for g, k, 답, 낸 in L: print(f"  {이} {g}({갈래.get(g, '?')}) {k}: 정답 {답}, 낸 답 {낸 or '빈칸'}")
        for g, k, *v in 갈: print(f"  갈린 칸 {g}({갈래.get(g, '?')}) {k}: 검증원1 {v[0]} / 검증원2 {v[1]} / 계산기 {v[2]} / 조문만 {v[3]}")
        if 갈래: print("  갈래별 틀림:", {이: dict(Counter(갈래[g] for g, *_ in L)) for 이, L in 틀.items()})
        if 칸들 is 센칸: print("판정:", 판정(정, len(틀["계산기"]), len(틀["조문만"])))


if __name__ == "__main__":
    if len(sys.argv) not in (5, 6): sys.exit(__doc__)
    main(sys.argv[1:])
