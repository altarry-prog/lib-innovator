#!/usr/bin/env python3
"""P051 — 문 닫는 시간이 없는 전자책은 언제 빌리나 (부천, 합산만).

  python3 -I code/P051_전자책시각.py [culture-files 경로] [나올 폴더]

사람 단위 줄이 든 자료다. 줄·아이디·도서명은 찍지도 저장하지도 않는다.
서로 다른 사람이 50명 아래인 칸은 '가림' 으로 낸다.

먼저 정한 규칙(본 추정)
  대상   : 대출일시가 2019년, 월~금, 2019년 공휴일(아래 목록) 뺌
  빼는 줄: 대출일시 00:00:00~00:09:59 (예약 자동 대출로 보이는 묶음)
  값     : 18:00:00~21:59:59 비중, 20:00:00~21:59:59 비중 (대출 건 기준)
민감도: 공휴일 넣음 / 0시 묶음 넣음 / 하루 종일 자동 대출 의심 줄 뺌 / 같은 사람·책·날 한 번만
        / 한 사람 한 표 / 0시대 전체 뺌 / 2020 / 2021
"""
import bisect, csv, gzip, sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import numpy as np

CF = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/culture-files")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "/home/claude/lib-innovator/lab/board/P051")
휴일 = set("2019-01-01 2019-02-04 2019-02-05 2019-02-06 2019-03-01 2019-05-06 2019-06-06 2019-08-15 "
         "2019-09-12 2019-09-13 2019-10-03 2019-10-09 2019-12-25".split())  # 평일에 걸린 것만
가림기준 = 50
씨 = 20261222


def 읽기(번호):
    with gzip.open(CF / f"data/{번호}/latest.csv.gz", "rt", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def 몫(S, a, b):
    return sum(a <= r["t"].hour < b for r in S) / len(S)


def 구간(S, a, b, 열쇠, n=1000):
    """열쇠(사람 또는 날)를 통째로 다시 뽑는 95% 구간."""
    z, m = Counter(), Counter()
    for r in S:
        k = 열쇠(r); m[k] += 1; z[k] += a <= r["t"].hour < b
    ks = sorted(m); M = np.array([m[k] for k in ks]); Z = np.array([z[k] for k in ks])
    g = np.random.default_rng(씨); v = []
    for _ in range(n):
        i = g.integers(0, len(ks), len(ks)); v.append(Z[i].sum() / M[i].sum())
    return np.percentile(v, [2.5, 97.5])


R = 읽기("15111938")
for r in R:
    r["t"] = datetime.fromisoformat(r["대출일시"])
    r["b"] = datetime.fromisoformat(r["반납일시"]) if r["반납일시"] else None
    r["p"], r["책"] = r["아이디"], (r["도서명"], r["출판사명"])
묶음0 = lambda r: r["t"].hour == 0 and r["t"].minute < 10
평일 = lambda r: r["t"].weekday() < 5
공휴 = lambda r: str(r["t"].date()) in 휴일

# 자동 대출 의심: 같은 책을 '다른 사람'이 반납한 뒤 10초 안에 나간 대출. 가짜 견줌은 대출 뒤 10초 안 반납.
반납 = defaultdict(list)
for r in R:
    if r["b"]: 반납[r["책"]].append((r["b"], r["p"]))
for v in 반납.values(): v.sort()


def 곁(r, 뒤=False, 초=10):
    v = 반납[r["책"]] if r["책"] in 반납 else []
    i = bisect.bisect_right(v, (r["t"], "\uffff"))
    칸 = range(i, len(v)) if 뒤 else range(i - 1, -1, -1)
    for j in 칸:
        if abs((v[j][0] - r["t"]).total_seconds()) > 초: return False
        if v[j][1] != r["p"]: return True
    return False


for r in R: r["자동"] = 곁(r)
print("== 1. 칸 확인", len(R), "줄")
for 이름, S in (("0시 0~9분", [r for r in R if 묶음0(r)]), ("그 밖", [r for r in R if not 묶음0(r)])):
    print(f" {이름}: {len(S)}줄 | 같은 책 남이 반납한 뒤 10초 안 {100*sum(r['자동'] for r in S)/len(S):.1f}%"
          f" (거꾸로 10초 {100*sum(곁(r, True) for r in S)/len(S):.1f}%)"
          f" | 5분 안 {100*sum(곁(r, 초=300) for r in S)/len(S):.1f}% (거꾸로 {100*sum(곁(r, True, 300) for r in S)/len(S):.1f}%)")

기본 = [r for r in R if r["t"].year == 2019 and 평일(r) and not 공휴(r) and not 묶음0(r)]
print("\n== 2. 본 추정(2019)", len(기본), "건,", len({r['p'] for r in 기본}), "명,", len({r['t'].date() for r in 기본}), "일")
for a, b in ((18, 22), (20, 22)):
    print(f" {a}~{b}시 {100*몫(기본,a,b):.2f}%  사람 구간 {100*구간(기본,a,b,lambda r:r['p'])}  날 구간 {100*구간(기본,a,b,lambda r:r['t'].date())}  고르게라면 {100*(b-a)/24:.2f}%")
print(f" 3~5시(03:00~05:59) {100*몫(기본,3,6):.2f}%  고르게라면 12.50%")
q = Counter(r["t"].minute // 15 for r in 기본); print(" 분 네 토막(고르면 25%):", [round(100*q[i]/len(기본), 2) for i in range(4)])


def 한표(S, a, b):
    z = defaultdict(list)
    for r in S: z[r["p"]].append(a <= r["t"].hour < b)
    return sum(sum(v)/len(v) for v in z.values()) / len(z)


print("\n== 3. 민감도")
Y = lambda y: [r for r in R if r["t"].year == y and 평일(r) and not 묶음0(r)]
본 = set(); 한번 = []
for r in sorted(기본, key=lambda r: r["대출일시"]):
    k = (r["p"], r["책"], r["t"].date())
    if k not in 본: 본.add(k); 한번.append(r)
판 = [("본 추정", 기본), ("공휴일 넣음", Y(2019)),
     ("0시 묶음 넣음", [r for r in R if r["t"].year == 2019 and 평일(r) and not 공휴(r)]),
     ("0시대 전체 뺌", [r for r in 기본 if r["t"].hour]),
     ("자동 대출 의심 뺌", [r for r in 기본 if not r["자동"]]),
     ("같은 사람·책·날 한 번", 한번),
     ("2019 주말", [r for r in R if r["t"].year == 2019 and not 평일(r) and not 묶음0(r)]),
     ("2020 평일(공휴일 넣음)", Y(2020)), ("2021 평일(공휴일 넣음, 12-02까지)", Y(2021))]
표 = [("판", "건수", "18~22시_%", "20~22시_%", "03~06시_%")]
for 이름, S in 판: 표.append((이름, len(S), *(f"{100*몫(S,*c):.2f}" for c in ((18, 22), (20, 22), (3, 6)))))
표.append(("한 사람 한 표(본 추정 줄)", len({r["p"] for r in 기본}), *(f"{100*한표(기본,*c):.2f}" for c in ((18, 22), (20, 22), (3, 6)))))
for x in 표: print(" ", *x, sep=" | ")
for c in "STW":
    S = [r for r in 기본 if r["대출코드"] == c]
    print(f"  코드 {c} | {len(S)} | {100*몫(S,18,22):.2f} | {100*몫(S,20,22):.2f}")
요 = [[r for r in 기본 if r["t"].weekday() == d] for d in range(5)]
print("  월~금 18~22:", [round(100*몫(S,18,22), 1) for S in 요], "20~22:", [round(100*몫(S,20,22), 1) for S in 요])

print("\n== 4. 연령(2019 본 추정 줄)")
띠이름 = lambda a: "10세 미만" if a < 10 else "70세 이상" if a >= 70 else f"{a//10*10}대"
띠 = defaultdict(list)
for r in 기본: 띠[띠이름(int(r["대출연령"]))].append(r)
연 = [("연령대", "사람", "건수", "18~22시_%", "18~22시_95%", "20~22시_%", "20~22시_95%")]
for k in ["10세 미만"] + [f"{d}대" for d in range(10, 70, 10)] + ["70세 이상"]:
    S = 띠[k]; n = len({r["p"] for r in S})
    if n < 가림기준: 연.append((k, "가림", "가림", "", "", "", "")); continue
    c = [구간(S, a, 22, lambda r: r["p"]) * 100 for a in (18, 20)]
    연.append((k, n, len(S), f"{100*몫(S,18,22):.1f}", f"{c[0][0]:.1f}~{c[0][1]:.1f}", f"{100*몫(S,20,22):.1f}", f"{c[1][0]:.1f}~{c[1][1]:.1f}"))
for x in 연: print(" ", *x, sep=" | ")

print("\n== 5. 경남 재현(같은 규칙, 2020-01-06~10-27, 공휴일 넣음)")
G = [r for r in 읽기("15097804") if r["대출일"]]
for r in G: r["t"] = datetime.fromisoformat(r["대출일"])
m = Counter(r["t"].minute for r in G if r["t"].hour == 0); n0 = sum(m.values())
print(" 줄", len(G), min(r["t"] for r in G), max(r["t"] for r in G), "| 0시", n0, "0~9분", sum(m[i] for i in range(10)), "많은 분", m.most_common(3))
E_ = [r for r in G if 평일(r) and not 묶음0(r)]
끝 = max(r["t"] for r in G); 처음 = min(r["t"] for r in G)
B_ = [r for r in Y(2020) if 처음 <= r["t"] <= 끝]
for 이름, S in (("경남", E_), ("부천 같은 기간", B_)):
    print(f"  {이름} | {len(S)} | 18~22 {100*몫(S,18,22):.2f} | 20~22 {100*몫(S,20,22):.2f} | 3~5시 {100*몫(S,3,6):.2f}")

시 = [("시", "부천2019평일_%", "부천2019주말_%", "부천2020평일_%", "부천2021평일_%", "경남2020평일_%")]
S5 = [기본, 판[6][1], 판[7][1], 판[8][1], E_]
for h in range(24):
    칸 = []
    for i, S in enumerate(S5):
        T = [r for r in S if r["t"].hour == h]
        적음 = len(T) < 가림기준 or (i < 4 and len({r["p"] for r in T}) < 가림기준)
        칸.append("가림" if 적음 else f"{100*len(T)/len(S):.2f}")
    시.append((h, *칸))
print("\n== 6. 시각별"); [print(" ", *x, sep=" | ") for x in 시]
OUT.mkdir(parents=True, exist_ok=True)
for 이름, t in (("P051_시각별_비중", 시), ("P051_민감도", 표), ("P051_연령대", 연)):
    with open(OUT / f"{이름}.csv", "w", newline="", encoding="utf-8") as f: csv.writer(f).writerows(t)
