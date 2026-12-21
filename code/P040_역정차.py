"""P040 역 안 작은도서관 운영 시각 × 지하철 정차 시각.

사용: python3 code/P040_역정차.py <bucheon.json 경로> <lbrry latest.csv.gz 경로>

정의
- 시간표: gov-lib-data data/subway_timetable/bucheon.json (서울 열린데이터광장, 공공누리 1유형, 기준 2026-12-21).
  lines[노선].days[요일][방향] = [[열차번호, 급행표시, 종착역, [[역순번, 도착초, 출발초], ...]], ...]
  요일 '1' 평일 · '2' 토 · '3' 휴일, 방향 '1' 상행(서울 쪽) · '2' 하행 — 수집기 설명(collectors/subway_timetable.py).
  초는 그날 0시부터, 새벽 3시 전 시각은 24시를 더함. -1 은 원천의 00:00:00(없음).
- 정차: 그 열차의 역 줄에서 도착초 >= 0 이거나, 도착초가 -1 이어도 그 열차의 첫 역(시발)이면 정차.
  첫 역이 아닌데 도착초가 -1 인 줄은 '통과'(1호선 급행이 서지 않는 역)로 보고 세지 않는다.
  정차 시각 = 도착초(>=0)이면 도착초, 아니면 출발초.
- 열려 있음: 정차 시각 t 가 [여는 시각, 닫는 시각) 안. 운영 시각은 전국도서관표준데이터 평일 칸.
  표준데이터 휴관일이 '토+일+국가지정공휴일' 이면 요일 '2'·'3' 은 닫힘.
- 옮기기: 같은 길이(닫는-여는)의 창을 05:00 부터 30분씩 밀어(끝이 25:00 넘지 않게) 겹침 최대 창.
"""
import csv, gzip, json, sys

LIBS = {  # 도서관 이름 -> (노선, 역 이름)
    "상동역칙칙폭폭작은도서관": ("7", "상동"),
    "신중동역칙칙폭폭작은도서관": ("7", "신중동"),
    "소사칙칙폭폭도서관": ("1", "소사"),
}

def hm(s):
    h, m = s.split(":"); return int(h) * 3600 + int(m) * 60

def stops(L, day, dirs, si):
    out = []
    for io in dirs:
        for no, x, e, st in L["days"].get(day, {}).get(io, []):
            for k, (i, a, d) in enumerate(st):
                if i != si: continue
                if a >= 0: out.append(a)
                elif k == 0 and d >= 0: out.append(d)
    return out

def f(t): return f"{t//3600:02d}:{t%3600//60:02d}"

def main(tt, lb):
    D = json.load(open(tt, encoding="utf-8"))
    n = sum(len(v) for L in D["lines"].values() for d in L["days"].values() for v in d.values())
    print("열차 운행 수", n)
    rows = {r["LBRRY_NM"]: r for r in csv.DictReader(gzip.open(lb, "rt", encoding="utf-8-sig")) if r["SIGNGU_NM"] == "부천시"}
    # 알려진 값: 역별 요일·방향 정차 수, 첫차·막차
    for ref, L in D["lines"].items():
        for si, nm in enumerate(L["stations"]):
            for day in "123":
                s = sorted(stops(L, day, "12", si))
                if s: print(f"{L['name']} {nm} 요일{day} 정차 {len(s)} 첫 {f(s[0])} 막 {f(s[-1])}")
    print()
    for name, (ref, st) in LIBS.items():
        r = rows[name]; L = D["lines"][ref]; si = L["stations"].index(st)
        o, c = hm(r["WEEKDAY_OPER_OPEN_HHMM"]), hm(r["WEEKDAY_OPER_COLSE_HHMM"])
        print(name, L["name"], st, "평일", f(o), "~", f(c), "휴관", r["CLOSE_DAY"])
        for lab, dirs in (("양방향", "12"), ("하행(서울에서 오는 쪽)", "2"), ("상행", "1")):
            for day in "123":
                s = stops(L, day, dirs, si)
                op = (day == "1") or ("토" not in r["CLOSE_DAY"] if day == "2" else False)
                k = sum(o <= t < c for t in s) if op else 0
                print(f"  {lab} 요일{day}: 열린 동안 {k}/{len(s)} = {k/len(s)*100:.1f}%")
            s = stops(L, "1", dirs, si); w = c - o
            best = max(((sum(b <= t < b + w for t in s), b) for b in range(5*3600, 25*3600 - w + 1, 1800)), key=lambda z: (z[0], -z[1]))
            k0 = sum(o <= t < c for t in s)
            print(f"  {lab} 평일 옮기기: 최대 {best[0]} ({f(best[1])}~{f(best[1]+w)}) 지금 {k0} → +{best[0]-k0} ({(best[0]-k0)/len(s)*100:.1f}%p)")
            # 저녁 20~22시 정차
            print(f"  {lab} 평일 20~22시 정차 {sum(72000 <= t < 79200 for t in s)}, 18~20시 {sum(64800 <= t < 72000 for t in s)}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
