#!/usr/bin/env python3
"""P111 유찰 미리 알림 — 쉬운 방법과 문지기 (출품/시연/유찰-미리-알림/시험.md 2~6절 그대로).
쓰기: python3 -I code/P111_문지기.py [gov-lib-data 폴더]
업체가 든 칸(opengCorpInfo)은 읽자마자 버린다. 수요기관별 유찰률은 찍지 않는다."""
import csv, glob, hashlib, math, os, re, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
csv.field_size_limit(10**9)
h = lambda s: hashlib.sha256(("P111|" + s).encode()).hexdigest()
이름꼴 = lambda s: "".join(c for c in s if c.isalnum())
때 = lambda s: datetime.strptime(s[:10], "%Y-%m-%d")
def 수(v):
    try: return float(v.replace(",", ""))
    except ValueError: return 0.0

def 표본(자료):
    """(익힘, 시험, 거른 수, 재공고가 가리킨 번호) — 줄은 차수 000 공고 줄에 _유찰 을 붙인 것"""
    길 = os.path.join(자료, "data/g2b_culture")
    공고, 결과 = [], {}
    for f in sorted(glob.glob(길 + "/bid*.csv")):
        with open(f, encoding="utf-8-sig", newline="") as fp: 공고 += list(csv.DictReader(fp))
    for f in sorted(glob.glob(길 + "/result*.csv")):
        with open(f, encoding="utf-8-sig", newline="") as fp:
            for r in csv.DictReader(fp): 결과[r["bidNtceNo"]] = (r["progrsDivCdNm"], r["opengDt"])
    가리킴 = {r["befBidBbancNo"] for r in 공고 if r["befBidBbancNo"]}
    첫줄 = {}
    for r in 공고:
        n = r["bidNtceNo"]
        if n not in 첫줄 or r["_id"] < 첫줄[n]["_id"]: 첫줄[n] = r
    같은 = defaultdict(list)
    for n, r in 첫줄.items(): 같은[r["dminsttCd"], 이름꼴(r["bidNtceNm"])].append((r["bidNtceDt"], n))
    거름, 익힘, 시험 = Counter(), [], []
    for n, r in 첫줄.items():
        t = r["bidNtceDt"]
        if not (r["_id"].endswith("-000") and r["ntceKindNm"] == "등록공고" and r["reNtceYn"] == "N" and not r["befBidBbancNo"]): 거름["1 첫 공고 아님"] += 1; continue
        if re.search("재공고|재입찰|재공모", r["bidNtceNm"]): 거름["2 이름에 재공고"] += 1; continue
        if any(m != n and u < t and 때(t) - 때(u) <= timedelta(180) for u, m in 같은[r["dminsttCd"], 이름꼴(r["bidNtceNm"])]): 거름["3 180일 안 같은 이름"] += 1; continue
        if r["bidMethdNm"].startswith("전자시담") or r["sucsfbidMthdNm"].startswith("수의시담"): 거름["4 시담"] += 1; continue
        if 결과.get(n, ("",))[0] not in ("유찰", "개찰완료"): 거름["5 결과 없음"] += 1; continue
        r["_유찰"] = int(결과[n][0] == "유찰")
        if t >= "2023": 시험.append(r)
        elif 결과[n][1] < "2023": 익힘.append(r)
        else: 거름["6 해를 걸침"] += 1
    return 익힘, 시험, 거름, 가리킴

def 유찰률(익힘, 열쇠):
    기 = sum(r["_유찰"] for r in 익힘) / len(익힘); c = defaultdict(lambda: [0, 0])
    for r in 익힘: c[열쇠(r)][0] += r["_유찰"]; c[열쇠(r)][1] += 1
    return lambda r: (c[열쇠(r)][0] + 10 * 기) / (c[열쇠(r)][1] + 10) if 열쇠(r) in c else 기
def 방법들(익힘):
    return {"① 수요기관": 유찰률(익힘, lambda r: r["dminsttCd"]),
            "② 품목×낙찰 방법": 유찰률(익힘, lambda r: (r["pubPrcrmntClsfcNm"], r["sucsfbidMthdNm"])),
            "③ 금액 큰 순": lambda r: 수(r["presmptPrce"])}
def 짚기(줄, 점): return sorted(줄, key=lambda r: (-점(r), h(r["bidNtceNo"])))[:math.ceil(len(줄) / 10)]

def main():
    익힘, 시험, 거름, 가리킴 = 표본(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gov-lib-data")
    print("거름", dict(sorted(거름.items())))
    유 = lambda v: sum(r["_유찰"] for r in v)
    넓 = lambda v: sum(r["_유찰"] or r["bidNtceNo"] in 가리킴 for r in v)
    도 = lambda r: "도서관" in r["bidNtceNm"] or "독서" in r["bidNtceNm"]
    print(f"익힘 {len(익힘)} 유찰 {유(익힘)} ({유(익힘)/len(익힘):.4f})")
    점 = 방법들(익힘)
    for 이름, 줄 in (("시험 전체", 시험), ("도서관·독서", [r for r in 시험 if 도(r)])):
        print(f"\n[{이름}] {len(줄)} 유찰 {유(줄)} 무작위 {유(줄)/len(줄):.4f} | 넓힌 정답 {넓(줄)} ({넓(줄)/len(줄):.4f})")
        for m, s in 점.items():
            v = 짚기(줄, s); print(f"  {m}: 짚음 {len(v)} 맞음 {유(v)} {유(v)/len(v):.4f} (무작위보다 {100*(유(v)/len(v)-유(줄)/len(줄)):+.1f}%p) | 넓힌 정답 {넓(v)/len(v):.4f}")
    print("\n시험 몫 해마다", {y: (len(v), 유(v)) for y in ("2023", "2024", "2025", "2026") for v in [[r for r in 시험 if r["bidNtceDt"][:4] == y]]})
    본 = {r["dminsttCd"] for r in 익힘}
    print("시험 몫 중 익힘에 있던 수요기관", sum(r["dminsttCd"] in 본 for r in 시험))
    for a, v in (("익힘", 익힘), ("시험", 시험)):
        b = [r for r in v if "부천" in r["dminsttNm"]]; print("부천", a, len(b), "유찰", 유(b), "도서관·독서", sum(map(도, b)))
if __name__ == "__main__": main()
