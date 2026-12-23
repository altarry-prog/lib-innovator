#!/usr/bin/env python3
"""P120 빈자리 강좌 미리 알림 — 문지기 ㄱ(쉬운 방법). 정의는 출품/시연/빈자리-강좌-미리-알림/시험.md
쓰는 법: python3 -I code/P120_문지기.py <culture-files 폴더>"""
import csv, gzip, re, sys, random
from collections import defaultdict

뿌리 = sys.argv[1]
def 읽기(번호):
    with gzip.open(f"{뿌리}/data/{번호}/latest.csv.gz", "rt", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))
def 열쇠(s):
    앞 = None
    while 앞 != s:
        앞, s = s, re.sub(r"\([^()]*\)|\[[^\[\]]*\]", "", s)
    return re.sub(r"\s", "", s)
평균 = lambda v: sum(v) / len(v)

def 포천():
    나온 = []
    for i, r in enumerate(읽기("15061655")):
        if r["상태"] != "마감" or int(r["총인원"]) < 1: continue
        a, m = int(r["접수인원"]), int(r["총인원"])
        나온.append(dict(i=i, 이름=열쇠(r["교육명"]), 갈래=r["프로그램"], 시작=r["교육기간"][:10],
            접시=r["접수기간"][:10], 접끝=r["접수기간"][-10:], 값=min(1, a / m), 답=a < m * .5, 영=a == 0))
    return 나온
def 성남():
    나온 = []
    for i, r in enumerate(읽기("15037126")):
        여, 남 = r["수강인원(여성)"], r["수강인원(남성)"]
        if 여 == "" and 남 == "": continue
        n = int(여 or 0) + int(남 or 0)
        나온.append(dict(i=i, 이름=열쇠(r["강좌명"]), 갈래=r["기관명"], 시작=r["강좌시작일"],
            접시=r["강좌접수시작일"], 접끝=r["강좌접수종료"], 값=n, 답=n <= 5, 영=n == 0))
    return 나온

def 점수(모두, x):
    지난 = [p for p in 모두 if p["접끝"] < x["접시"]]
    같은 = [p for p in 지난 if p["이름"] == x["이름"]]
    갈래 = [p["값"] for p in 지난 if p["갈래"] == x["갈래"]]
    다 = 평균(갈래) if 갈래 else 평균([p["값"] for p in 지난]) if 지난 else 0
    가 = 평균([p["값"] for p in 같은]) if 같은 else 다
    나 = 가
    if 같은:
        끝 = max(p["시작"] for p in 같은)
        나 = 평균([p["값"] for p in 같은 if p["시작"] == 끝])
    return {"가 같은 이름 평균": 가, "나 바로 앞 한 번": 나, "다 갈래 평균": 다, "라 처음 먼저": 1 if 같은 else 0}

def 재기(제목, 모두, 금):
    시험 = [x for x in 모두 if x["시작"] > 금]
    for x in 시험: x["점"] = 점수(모두, x)
    print(f"\n## {제목}: 익히는 몫 {len(모두)-len(시험)}, 시험 몫 {len(시험)}")
    print("익히는 몫 정답", sum(x["답"] for x in 모두 if x["시작"] <= 금))
    for 이름, 몫 in (("모두", 시험), ("0명 뺌", [x for x in 시험 if not x["영"]])):
        P = sum(x["답"] for x in 몫)
        처음 = [x for x in 몫 if x["점"]["라 처음 먼저"] == 0]
        print(f"[{이름}] 강좌 {len(몫)}, 정답 {P} ({P/len(몫):.1%}); 처음 여는 강좌 {len(처음)}, 그 정답 {sum(x['답'] for x in 처음)}")
        for 방법 in 시험[0]["점"]:
            차례 = sorted(몫, key=lambda x: (x["점"][방법], x["시작"], x["i"]))
            줄 = []
            for q in (10, 20):
                k = len(몫) * q // 100
                h = sum(x["답"] for x in 차례[:k])
                줄.append(f"위 {q}%({k}): 맞음 {h}, 찾은 몫 {h/P:.1%}, 맞은 몫 {h/k:.1%}")
            print("  ", 방법, "|", " | ".join(줄))

재기("포천(으뜸)", 포천(), "2017-12-31")
재기("성남(곁)", 성남(), "2025-08-31")
