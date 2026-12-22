"""P089 시험 셋째 — 가상 관 표를 새 계산기(계산기.html)에 넣어 답 파일을 쓴다. 칸을 그대로 옮기고 뺄셈도 계산기가 한다.
쓰는 법: python3 code/P089_시험3_계산기답.py <가상관24.csv> <답 파일.csv>   (node 필요. 채점 전에는 답을 저장소에 두지 않는다)"""
import csv, os, subprocess, sys, tempfile
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../출품/시연/법기준-계산기/표로-돌리기.js")
칸 = "관,설립,종류,도서관면적,연면적,사서,장서,서비스,시도인구,관수,작은,어린이등,쉬는관".split(",")
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f: 줄 = list(csv.reader(f))[1:]
with tempfile.TemporaryDirectory() as t:
    p = os.path.join(t, "넣은값.csv")
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(칸)
        for x in 줄: w.writerow([x[0], x[1], x[2], x[11], x[10], x[13], "", x[12], x[4], x[5], x[6], x[7], x[8]])
    subprocess.run(["node", D, p, sys.argv[2]], check=True)
