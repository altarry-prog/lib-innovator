"""P084 두 역(7호선 상동·신중동) 작은도서관의 여는 시간을 엇갈릴 때, 한 곳이라도 열려 있는 동안 서는 운행 수.
원천(공개): gov-lib-data data/subway_timetable/bucheon.json (3c41e54c, 공공누리 1유형, 서울 열린데이터광장)
            culture-standard data/lbrry/latest.csv.gz (9632840f, 공공누리 1유형 원칙, 공공데이터포털)
사용: python3 code/P084_엇갈림_2121_연구원_P084.py <bucheon.json> <latest.csv.gz>
정의: lab/board/P084/정의_2121_연구원_P084.md
"""
import csv, gzip, json, sys
from collections import Counter

H = 3600
NAMES = ("상동역칙칙폭폭작은도서관", "신중동역칙칙폭폭작은도서관")

def stop(st, si):
    for k, (i, a, d) in enumerate(st):
        if i == si:
            return a if a >= 0 else (d if k == 0 and d >= 0 else None)

def count(runs, a, b, w=9 * H):
    """(한 곳이라도, 두 곳 모두, 상동, 신중동)"""
    A = [a <= s < a + w for _, s, _ in runs]
    B = [b <= t < b + w for _, _, t in runs]
    return (sum(x or y for x, y in zip(A, B)), sum(x and y for x, y in zip(A, B)), sum(A), sum(B))

def f(t): return f"{int(t)//H:02d}:{int(t)%H//60:02d}"

def search(runs, lo, hi, step, lab):
    starts = range(lo, hi - 9 * H + 1, step)
    R = {(a, b): count(runs, a, b) for a in starts for b in starts}
    rank = sorted(R, key=lambda p: (-R[p][0], -R[p][1], p))
    top = R[rank[0]][0]
    print(f"\n[{lab}] 짝 {len(R)}, 최대 {top}, 같은 최대 {sum(v[0]==top for v in R.values())}짝")
    for p in rank[:6]: print("  상동", f(p[0]), "신중동", f(p[1]), R[p])
    same = sorted((p for p in R if p[0] == p[1]), key=lambda p: (-R[p][0], p))
    print("  같은 시각끼리:", [(f(p[0]), R[p]) for p in same[:3]])
    return R

def main(tt, lb):
    L = json.load(open(tt, encoding="utf-8"))["lines"]["7"]
    si, sj = L["stations"].index("상동"), L["stations"].index("신중동")
    runs, one, keys = [], 0, Counter()
    for io in "12":
        for no, _, _, st in L["days"]["1"][io]:
            keys[io, no] += 1
            s, t = stop(st, si), stop(st, sj)
            if s is not None and t is not None: runs.append((io, s, t))
            elif s is not None or t is not None: one += 1
    print("평일 7호선 줄", sum(keys.values()), "겹친 열쇠", sum(v > 1 for v in keys.values()),
          "두 역 모두", len(runs), dict(Counter(r[0] for r in runs)), "한 역만", one)
    print("두 역 사이 초", min(abs(s-t) for _, s, t in runs), max(abs(s-t) for _, s, t in runs))
    rows = {r["LBRRY_NM"]: r for r in csv.DictReader(gzip.open(lb, "rt", encoding="utf-8-sig")) if r["SIGNGU_NM"] == "부천시"}
    for n in NAMES: print(n, rows[n]["WEEKDAY_OPER_OPEN_HHMM"], rows[n]["WEEKDAY_OPER_COLSE_HHMM"], rows[n]["CLOSE_DAY"], rows[n]["REFERENCE_DATE"])
    print("지금 11/11", count(runs, 11*H, 11*H))
    print("보기 10/12", count(runs, 10*H, 12*H), "뒤집기 12/10", count(runs, 12*H, 10*H))
    R = search(runs, 7*H, 22*H, H, "본 값 07~22 정각")
    print("지금보다 작은·같은·큰 짝", Counter((v[0] > R[11*H, 11*H][0]) - (v[0] < R[11*H, 11*H][0]) for v in R.values()))
    dif = {}
    for (a, b), v in R.items(): dif.setdefault(abs(a-b)//H, []).append(v[0])
    print("시작 차이(시간)별 한 곳이라도 최소~최대", {k: (min(v), max(v)) for k, v in sorted(dif.items())})
    search(runs, 5*H, 25*H, H, "05~25 정각")
    search(runs, 7*H, 22*H, H//2, "07~22 30분")
    print("시간대별 상동 정차", dict(sorted(Counter(s//H for _, s, _ in runs).items())))

if __name__ == "__main__": main(*sys.argv[1:3])
