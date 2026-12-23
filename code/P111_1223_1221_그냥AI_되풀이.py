#!/usr/bin/env python3
"""P111 — 그냥 AI 셋의 풀이.py 를 손대지 않고 해마다 돌리는 감싸개 (나눔·선: 출품/시연/유찰-미리-알림/시험-되풀이.md).
돌리기: python3 -I code/P111_1223_1221_그냥AI_되풀이.py 돌림 <gov-lib-data> <저장소 밖 답 폴더> <나-1,나-2,나-3,해법> <2019,…,2025>   (이미 있는 답은 건너뜀)
채점:   python3 -I code/P111_1223_1221_그냥AI_되풀이.py 채점 <gov-lib-data> <답 폴더>      (답이 있는 것만)
칸:     python3 -I code/P111_1223_1221_그냥AI_되풀이.py 칸                                (풀이마다 이름을 부르는 칸)
새는 칸(기술평가비율·가격평가비율)은 칸 이름만 두고 값을 모두 비워서 준다 — 풀이가 몰래 써도 배울 것이 없다.
시험 몫의 정답은 풀이에 주지 않는다. 업체 칸은 안 읽고 기관별 유찰률은 찍지 않는다."""
import ast, json, os, subprocess, sys, tempfile, time, csv
여기 = os.path.dirname(os.path.abspath(__file__)); 뿌리 = os.path.dirname(여기)
def 빌림(f, 끊):
    s = open(os.path.join(여기, f), encoding="utf-8").read(); assert 끊 in s
    g = {"__name__": "빌림", "__file__": os.path.join(여기, f)}; exec(s.split(끊)[0], g); return g
D = 빌림("P111_되풀이.py", "\n일 = sys.argv"); 칸 = 빌림("P111_방.py", "\nif len(sys.argv)")["칸"]
샌 = {"techAbltEvlRt", "bidPrceEvlRt"}
풀이길 = {f"나-{i}": f"{뿌리}/출품/시연/유찰-미리-알림/그냥AI-1121/나-{i}-풀이.py" for i in "123"}
쉬운 = "ㄱㄴㄷㄹㅁㅂㅅㅇ"; 차 = lambda v: sorted(v, key=lambda r: D["h"]("섞기" + r["bidNtceNo"]))

def 나눔(온, Y):
    return ([r for r in 온 if r["bidNtceDt"][:4] < Y and r["_개찰"][:4] < Y], [r for r in 온 if r["bidNtceDt"][:4] == Y])

def 돌림(자료, 밖, 누구, 해들):
    밖 = os.path.realpath(밖); assert not 밖.startswith(뿌리 + "/"), "답 폴더는 저장소 밖에"
    os.makedirs(밖, exist_ok=True); 온, _, _ = D["온표본"](자료)
    값 = lambda r: ["" if c in 샌 else " ".join(r[c].split()) for c in 칸]
    for 이 in 누구.split(","):
        for Y in 해들.split(","):
            답 = f"{밖}/{이}-{Y}.csv"
            if os.path.exists(답): continue
            배, 볼 = map(차, 나눔(온, Y)); 초 = time.time()
            with tempfile.TemporaryDirectory(dir=밖) as t:
                for f, v, 정 in (("익히는몫", 배, 1), ("시험몫", 볼, 0)):
                    with open(f"{t}/{f}.csv", "w", encoding="utf-8", newline="") as fp:
                        w = csv.writer(fp); w.writerow(["줄번호", *칸.values()] + ["유찰"] * 정)
                        w.writerows([n, *값(r)] + [r["_유찰"]] * 정 for n, r in enumerate(v, 1))
                명 = [f"{여기}/P111_해법.py", "답", t] if 이 == "해법" else [풀이길[이], f"{t}/익히는몫.csv", f"{t}/시험몫.csv"]
                p = subprocess.run([sys.executable, "-I", *명, f"{t}/답.csv"], capture_output=True, text=True, cwd=t)
                if p.returncode: print(이, Y, "안 됨", p.stderr[-600:], flush=True); continue
                os.replace(f"{t}/답.csv", 답)
            print(이, Y, "배움", len(배), "시험", len(볼), "%d초" % (time.time() - 초), flush=True)

def 채점(자료, 밖):
    온, _, _ = D["온표본"](자료); 끝 = {}
    for Y in map(str, range(2019, 2026)):
        배, 볼 = 나눔(온, Y); 점 = D["쉬운들"](배); 번 = {r["bidNtceNo"]: str(n) for n, r in enumerate(차(볼), 1)}
        for 이 in ("나-1", "나-2", "나-3", "해법"):
            f = f"{밖}/{이}-{Y}.csv"
            if not os.path.exists(f): continue
            with open(f, encoding="utf-8-sig") as fp: p = {r["줄번호"]: float(r["점수"]) for r in csv.DictReader(fp)}
            assert set(p) == set(번.values()), f
            점[이] = lambda r, p=p, 번=번: p[번[r["bidNtceNo"]]]
        x = D["재기"](볼, 점); 센 = max(쉬운, key=lambda m: x[m]); 끝[Y] = {**x, "센": 센, "도서관독서": D["재기"](볼, 점, D["도"])}
        print(Y, "건", x["건"], "유찰", x["유찰"], "짚음", x["짚음"], "| 센", 센, x[센], "%.1f" % (100 * x[센] / x["짚음"]), "|",
              "  ".join("%s %d %.1f(%+.2f)" % (m, x[m], 100 * x[m] / x["짚음"], 100 * (x[m] - x[센]) / x["짚음"]) for m in 점 if m not in 쉬운 and m != "셋곱"))
    for 이 in ("나-1", "나-2", "나-3", "해법"):
        해 = [Y for Y in 끝 if 이 in 끝[Y]]
        if not 해: continue
        넘 = [Y for Y in 해 if 20 * (끝[Y][이] - 끝[Y][끝[Y]["센"]]) > 끝[Y]["짚음"]]  # > 5.0%포인트 (정수로)
        판 = "아직(해가 모자람)" if len(해) < 7 else "① 쉬운 방법으로 충분" if len(넘) < 5 else "② 시킬 만함" if sum(Y >= "2023" for Y in 넘) >= 2 else "못 가름"
        print(이, "잰 해", len(해), "넘은 해", 넘, 판, "| 더한 값", sum(끝[Y][이] for Y in 해), "센", sum(끝[Y][끝[Y]["센"]] for Y in 해), "짚음", sum(끝[Y]["짚음"] for Y in 해))
    print(json.dumps(끝, ensure_ascii=False))

def 칸보기():
    for 이, f in {**풀이길, "해법": f"{여기}/P111_해법.py"}.items():
        본 = {n.value for n in ast.walk(ast.parse(open(f, encoding="utf-8").read())) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        print(이, "부름", [c for c in 칸.values() if c in 본], "| 안 부름", [c for c in 칸.values() if c not in 본])

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("돌림", "채점", "칸"): sys.exit(__doc__)
    {"돌림": 돌림, "채점": 채점, "칸": 칸보기}[sys.argv[1]](*sys.argv[2:])
