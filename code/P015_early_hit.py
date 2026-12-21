#!/usr/bin/env python3
"""P015 신간 수요 조기 예측 — 두 시점(작년 11월·올해 11월) 정보나루 묶음으로 하는 작은 시험.
사용: python3 -I P015_early_hit.py <옛 묶음 폴더(*.csv.gz)> <새 묶음 폴더> <신간 시작 YYYY-MM> <신간 끝 YYYY-MM> [N]
원자료는 인자로만 받고 저장소에 넣지 않는다. 출력은 요약 숫자뿐(책·도서관별 표 없음).
신호 S = 옛 시점까지 책(ISBN, 모든 관 합계) 누적대출 / 첫 등록 뒤 지난 달 수.  목표 T = 새 시점 누적 − 옛 시점 누적(그 뒤 1년 대출).
바닥선: 옛 시점 누적대출 그대로(나이 보정 없음), 가진 관 수.
"""
import csv, glob, gzip, io, sys, random
from collections import defaultdict

def load(d):
    b = defaultdict(lambda: [0, "9999", 0, set()])  # 대출합, 첫 등록, 권수, 관
    for f in sorted(glob.glob(d + "/*.csv.gz")):
        lib = f.split("/")[-1].split(".")[0]
        t = gzip.open(f, "rt", encoding="utf-8-sig", errors="replace").read()
        for r in csv.DictReader(io.StringIO(t)):
            isbn = (r["ISBN"] or "").strip()
            if len(isbn) < 10: continue
            reg = (r["등록일자"] or "")[:7]
            try: n = int((r["대출건수"] or "0").replace(",", ""))
            except ValueError: n = 0
            x = b[isbn]; x[0] += n
            if reg and reg < x[1]: x[1] = reg
            x[2] += 1; x[3].add(lib)
    return b

def months(a, b): return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])

def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2
        i = j + 1
    return r

def spearman(a, b):
    ra, rb = rank(a), rank(b); n = len(a); ma = sum(ra) / n; mb = sum(rb) / n
    c = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return c / (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** .5

def main():
    old, new, s, e = sys.argv[1:5]; N = int(sys.argv[5]) if len(sys.argv) > 5 else 50
    A, B = load(old), load(new)
    snap_old = sys.argv[6] if len(sys.argv) > 6 else "2025-11"
    ids = [i for i, x in A.items() if s <= x[1] <= e and i in B]
    print("옛 시점 책(ISBN) 수", len(A), "/ 새 시점", len(B), "/ 신간 표본", len(ids))
    print("옛 총대출", sum(x[0] for x in A.values()), "새 총대출", sum(x[0] for x in B.values()))
    neg = sum(B[i][0] < A[i][0] for i in ids)
    print("누적이 줄어든 책(오류 점검)", neg)
    S = [A[i][0] / max(1, months(A[i][1], snap_old)) for i in ids]
    Cum = [A[i][0] for i in ids]; Lib = [len(A[i][3]) for i in ids]
    T = [B[i][0] - A[i][0] for i in ids]
    def hit(sig, k):
        top = set(sorted(range(len(ids)), key=lambda i: -sig[i])[:k]); tgt = set(sorted(range(len(ids)), key=lambda i: -T[i])[:k])
        return len(top & tgt) / k
    rnd = random.Random(1)
    print(f"N={N} 우연 기대 적중 {N/len(ids):.3f}")
    for name, sig in [("신호(월평균)", S), ("바닥선 누적", Cum), ("바닥선 가진 관 수", Lib), ("무작위(평균)", None)]:
        if sig is None:
            h = sum(hit([rnd.random() for _ in ids], N) for _ in range(20)) / 20
            print(name, f"{h:.3f}"); continue
        print(name, f"적중 {hit(sig, N):.3f}", f"Spearman {spearman(sig, T):.3f}")
    # 가진 관 수 ≥ 3 으로 좁힌 표본(한두 관만 가진 책의 잡음 제거)
    k3 = [i for i in range(len(ids)) if Lib[i] >= 3]
    if len(k3) > N * 2:
        T3 = [T[i] for i in k3]
        def hit3(sig):
            top = set(sorted(range(len(k3)), key=lambda i: -sig[k3[i]])[:N]); tg = set(sorted(range(len(k3)), key=lambda i: -T3[i])[:N]); return len(top & tg) / N
        print("가진 관≥3 표본", len(k3), "신호", f"{hit3(S):.3f}", "누적", f"{hit3(Cum):.3f}", "우연", f"{N/len(k3):.3f}")
main()
