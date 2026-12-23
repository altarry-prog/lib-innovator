#!/usr/bin/env python3
"""P111 — 그냥 AI 셋의 해마다 되풀이를 나란히 돌리는 겉 스크립트. 나눔·입력·채점은 앞 감싸개
code/P111_1223_1221_그냥AI_되풀이.py 를 그대로 부른다(풀이·감싸개·선 모두 안 고침). 이미 있는 답은 건너뛴다.
돌리기: python3 -I code/P111_되풀이_그냥AI_1223_1321.py <gov-lib-data> <저장소 밖 답 폴더> [나란히 몇 개=2]
채점:   python3 -I code/P111_1223_1221_그냥AI_되풀이.py 채점 <gov-lib-data> <답 폴더>
짚음:   python3 -I code/P111_되풀이_그냥AI_1223_1321.py 짚음 <gov-lib-data> <답 폴더> <낼 csv>   (해·풀이·짚은 공고 번호만, 바깥에서 세어 보게)
차례: AI 가 정답을 안 보고 짠 해(2025·2023·2024)를 세 코드 모두 먼저, 그다음 2019~2022년(나-1·나-2, 끝으로 나-3)."""
import csv, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
여기 = os.path.dirname(os.path.abspath(__file__))
일 = [(n, y) for y in ("2025", "2023", "2024") for n in ("나-3", "나-2", "나-1")]
일 += [(n, y) for y in ("2019", "2020", "2021", "2022") for n in ("나-1", "나-2")] + [("나-3", y) for y in ("2019", "2020", "2021", "2022")]
환경 = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}

def 짚음(자료, 밖, 낼):
    글 = open(f"{여기}/P111_1223_1221_그냥AI_되풀이.py", encoding="utf-8").read().split("\nif __name__")[0]
    g = {"__name__": "빌림", "__file__": f"{여기}/P111_1223_1221_그냥AI_되풀이.py"}; exec(글, g)
    온, _, _ = g["D"]["온표본"](자료); 줄 = []
    for Y in map(str, range(2019, 2026)):
        _, 볼 = g["나눔"](온, Y); 번 = {r["bidNtceNo"]: str(n) for n, r in enumerate(g["차"](볼), 1)}
        for 이 in ("나-1", "나-2", "나-3", "해법"):
            f = f"{밖}/{이}-{Y}.csv"
            if not os.path.exists(f): continue
            with open(f, encoding="utf-8-sig") as fp: p = {r["줄번호"]: float(r["점수"]) for r in csv.DictReader(fp)}
            뽑 = g["D"]["M"]["짚기"](볼, lambda r: p[번[r["bidNtceNo"]]])
            줄 += sorted((Y, 이, r["bidNtceNo"]) for r in 뽑)
            print(Y, 이, "짚음", len(뽑), "유찰", sum(int(r["_유찰"]) for r in 뽑))
    with open(낼, "w", encoding="utf-8", newline="") as fp:
        w = csv.writer(fp); w.writerow(["해", "풀이", "공고번호"]); w.writerows(줄)

def 하나(짝):
    초 = time.time()
    p = subprocess.run([sys.executable, "-I", f"{여기}/P111_1223_1221_그냥AI_되풀이.py", "돌림", 자료, 밖, *짝], env=환경, capture_output=True, text=True)
    print(time.strftime("%H:%M:%S"), *짝, "%d초" % (time.time() - 초), p.stdout.strip(), p.stderr[-300:] if p.returncode else "", flush=True)

if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == "짚음": sys.exit(짚음(*sys.argv[2:5]))
    자료, 밖 = sys.argv[1:3]; 몇 = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    with ThreadPoolExecutor(몇) as 줄: list(줄.map(하나, 일))
