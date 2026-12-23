#!/usr/bin/env python3
"""P120 그냥 AI 에게 줄 꾸러미와 채점. 정의는 시험.md 와 P120_문지기.py 와 같다.
만들기: python3 -I code/P120_꾸러미.py 만들기 <culture-files> <꾸러미 폴더> <열쇠 폴더>   (둘 다 저장소 밖)
채점:   python3 -I code/P120_꾸러미.py 채점 <열쇠 폴더> <답.csv>   (답: 칸 '번호' 하나, 빈자리일 듯한 차례로 413줄)"""
import csv, gzip, sys, os, random
def 줄들(뿌리):
    with gzip.open(f"{뿌리}/data/15061655/latest.csv.gz", "rt", encoding="utf-8-sig") as f:
        R = list(csv.DictReader(f))
    return [r for r in R if r["상태"] == "마감" and int(r["총인원"]) >= 1]
def 쓰기(길, 칸, 줄):
    with open(길, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, 칸, extrasaction="ignore"); w.writeheader(); w.writerows(줄)
if sys.argv[1] == "만들기":
    _, _, 뿌리, 방, 열쇠방 = sys.argv
    os.makedirs(방, exist_ok=True); os.makedirs(열쇠방, exist_ok=True)
    R = 줄들(뿌리); 칸 = [k for k in R[0] if k != "상태"]
    익 = [r for r in R if r["교육기간"][:10] <= "2017-12-31"]
    시 = [r for r in R if r["교육기간"][:10] > "2017-12-31"]
    random.Random(120).shuffle(시)
    for n, r in enumerate(시, 1):
        r["번호"] = n; r["정답"] = int(int(r["접수인원"]) < int(r["총인원"]) * .5); r["영"] = int(int(r["접수인원"]) == 0)
    쓰기(f"{방}/지난강좌.csv", 칸, 익)
    쓰기(f"{방}/새강좌.csv", ["번호"] + [k for k in 칸 if k != "접수인원"], 시)
    쓰기(f"{열쇠방}/정답.csv", ["번호", "정답", "영"], 시)
    print(len(익), len(시), sum(r["정답"] for r in 시))
else:
    _, _, 열쇠방, 답 = sys.argv
    K = {r["번호"]: r for r in csv.DictReader(open(f"{열쇠방}/정답.csv", encoding="utf-8"))}
    A = [r["번호"] for r in csv.DictReader(open(답, encoding="utf-8-sig"))]
    if sorted(A) != sorted(K): sys.exit("답의 번호가 시험 몫과 다름")
    for 이름, B in (("모두", A), ("0명 뺌", [a for a in A if K[a]["영"] == "0"])):
        P = sum(K[a]["정답"] == "1" for a in B); k = len(B) // 5
        h = sum(K[a]["정답"] == "1" for a in B[:k])
        print(f"{이름}: 위 {k} 짚음, 맞음 {h}/{P}, 찾은 몫 {h/P:.1%}")
