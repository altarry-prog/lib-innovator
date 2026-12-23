#!/usr/bin/env python3
"""P111 유찰 미리 알림 — 해마다 되풀이 (출품/시연/유찰-미리-알림/시험-되풀이.md 그대로).
쓰기: python3 -I code/P111_되풀이.py 쉬운 [gov-lib-data 폴더]     센 쉬운 방법만 해마다
      python3 -I code/P111_되풀이.py 모두 [gov-lib-data 폴더]     앞 채점 재현 + 쉬운 방법 + 굳힌 해법(code/P111_해법.py)
      python3 -I code/P111_되풀이.py 덧봄 <폴더> <씨앗> [개찰뺌]   (판정 뒤 덧봄) 해법의 씨앗을 바꾸거나, 개찰 예정일을 입찰 마감과 같게 놓아 그 칸의 몫을 없애면
업체가 든 칸은 쓰지 않는다. 수요기관별 유찰률은 찍지 않는다. 맨 끝에 json 한 줄(해마다 맞은 수)."""
import csv, glob, importlib.util, json, math, os, subprocess, sys, tempfile, time
여기 = os.path.dirname(os.path.abspath(__file__))
def 빌림(f, 끊=None):
    s = open(os.path.join(여기, f), encoding="utf-8").read(); g = {"__name__": "빌림", "__file__": os.path.join(여기, f)}
    exec(s.split(끊)[0] if 끊 else s, g); return g
M = 빌림("P111_문지기.py")
h, 수, 유찰률 = M["h"], M["수"], M["유찰률"]
맞 = lambda v: sum(r["_유찰"] for r in v)
도 = lambda r: "도서관" in r["bidNtceNm"] or "독서" in r["bidNtceNm"]

def 온표본(자료):
    """시험.md 2절 표본 전체. 문지기의 표본()은 해를 걸친 공고를 버리므로, 그 함수가 매긴 _유찰 을 붙잡아 되살린다."""
    잡음 = []
    class 줄(dict):
        def __setitem__(s, k, v):
            if k == "_유찰": 잡음.append(s)
            dict.__setitem__(s, k, v)
    class 읽개:
        def __getattr__(s, k): return getattr(csv, k)
        def DictReader(s, *a, **b): return (줄(r) for r in csv.DictReader(*a, **b))
    M["csv"] = 읽개()
    익힘, 시험, 거름, _ = M["표본"](자료)
    M["csv"] = csv
    개찰 = {}
    for f in sorted(glob.glob(os.path.join(자료, "data/g2b_culture/result*.csv"))):
        with open(f, encoding="utf-8-sig", newline="") as fp:
            for r in csv.DictReader(fp): 개찰[r["bidNtceNo"]] = r["opengDt"]
    for r in 잡음: dict.__setitem__(r, "_개찰", 개찰[r["bidNtceNo"]])
    assert len(잡음) == len(익힘) + len(시험) + 거름["6 해를 걸침"]
    return 잡음, 익힘, 시험

def 쉬운들(배):
    ㄱ = 유찰률(배, lambda r: r["dminsttCd"])
    ㄴ = 유찰률(배, lambda r: (r["pubPrcrmntClsfcNm"], r["sucsfbidMthdNm"]))
    ㄹ = 유찰률(배, lambda r: (r["bidMethdNm"], r["prearngPrceDcsnMthdNm"]))
    품 = 유찰률(배, lambda r: r["pubPrcrmntClsfcNm"])
    return {"ㄱ": ㄱ, "ㄴ": ㄴ, "ㄷ": lambda r: 수(r["presmptPrce"]), "ㄹ": ㄹ,
            "ㅁ": lambda r: (ㄱ(r) + ㄴ(r)) / 2, "ㅂ": lambda r: ㄱ(r) * ㄴ(r),
            "ㅅ": lambda r: (ㄱ(r) + ㄹ(r)) / 2, "ㅇ": lambda r: ㄱ(r) * ㄹ(r),
            "셋곱": lambda r: ㄱ(r) * ㄹ(r) * 품(r)}

def 해법점수(배, 볼):
    """굳힌 해법으로 익혀 점수를 매긴다. 방과 같은 칸·줄 차례의 임시 파일로 주고 정답은 볼 것에 넣지 않는다."""
    칸 = 방칸
    값 = lambda r: [" ".join(r["bidClseDt" if 개찰뺌 and c == "opengDt" else c].split()) for c in 칸]
    차 = lambda v: sorted(v, key=lambda r: h("섞기" + r["bidNtceNo"]))
    배, 볼 = 차(배), 차(볼)
    with tempfile.TemporaryDirectory() as t:
        for f, v, 답 in (("배.csv", 배, 1), ("볼.csv", 볼, 0)):
            with open(f"{t}/{f}", "w", encoding="utf-8", newline="") as fp:
                w = csv.writer(fp); w.writerow(["줄번호", *칸.values()] + ["유찰"] * 답)
                w.writerows([n, *값(r)] + [r["_유찰"]] * 답 for n, r in enumerate(v, 1))
        s = 해.익히기(해.읽기(f"{t}/배.csv"))(해.읽기(f"{t}/볼.csv"))
    p = {r["bidNtceNo"]: float(x) for r, x in zip(볼, s)}
    return lambda r: p[r["bidNtceNo"]]

def 재기(볼, 점, 고름=lambda r: True):
    v = [r for r in 볼 if 고름(r)]
    if not v: return None
    return {"건": len(v), "유찰": 맞(v), "짚음": math.ceil(len(v) / 10), **{m: 맞(M["짚기"](v, s)) for m, s in 점.items()}}

일 = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
자료 = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/gov-lib-data"
for a in ("HEAD", "HEAD:data/g2b_culture"): print("자료 판", a, subprocess.run(["git", "-C", 자료, "rev-parse", a], capture_output=True, text=True).stdout.strip())
온, 익힘, 시험 = 온표본(자료)
print(f"표본 {len(온)} | 익히는 몫 {len(익힘)}/{맞(익힘)} | 시험 몫 {len(시험)}/{맞(시험)}")
개찰뺌 = sys.argv[4:] == ["개찰뺌"]
if 일 in ("모두", "덧봄"):
    방칸 = 빌림("P111_방.py", "\nif len(sys.argv)")["칸"]
    sp = importlib.util.spec_from_file_location("haebeop", os.path.join(여기, "P111_해법.py")); 해 = importlib.util.module_from_spec(sp); sp.loader.exec_module(해)
if 일 == "덧봄": 해.씨앗 = int(sys.argv[3]); print("씨앗", 해.씨앗, "개찰뺌", 개찰뺌)
if 일 == "모두":
    r = 재기(시험, {"해법": 해법점수(익힘, 시험), "ㄱ": 쉬운들(익힘)["ㄱ"]})
    print("앞 채점 재현", r, "%.1f%% / %.1f%%" % (100 * r["해법"] / r["짚음"], 100 * r["ㄱ"] / r["짚음"]), flush=True)
    if abs(r["해법"] / r["짚음"] - .538) > .01: sys.exit("재현 안 됨 — 멈춤(시험-되풀이.md 5절)")
끝 = {}
for Y in map(str, range(2019, 2027)):
    배 = [r for r in 온 if r["bidNtceDt"][:4] < Y and r["_개찰"][:4] < Y]; 볼 = [r for r in 온 if r["bidNtceDt"][:4] == Y]
    점 = 쉬운들(배); 초 = time.time()
    if 일 != "쉬운": 점["해법"] = 해법점수(배, 볼)
    초 = time.time() - 초; 본 = {r["dminsttCd"] for r in 배}
    끝[Y] = {"배움": len(배), "초": round(초), "전체": 재기(볼, 점), "도서관독서": 재기(볼, 점, 도), "처음기관": 재기(볼, 점, lambda r: r["dminsttCd"] not in 본)}
    x = 끝[Y]["전체"]; 율 = {m: 100 * x[m] / x["짚음"] for m in 점}; 센 = max("ㄱㄴㄷㄹㅁㅂㅅㅇ", key=율.get)
    print(Y, "배움", len(배), "시험", x["건"], "유찰률 %.1f" % (100 * x["유찰"] / x["건"]), " ".join(f"{m} {v:.1f}" for m, v in 율.items()), "| 가장 센", 센,
          "| 해법−센 %+.2f, 해법−셋곱 %+.2f, %d초" % (율["해법"] - 율[센], 율["해법"] - 율["셋곱"], 초) if 일 != "쉬운" else "", flush=True)
print(json.dumps(끝, ensure_ascii=False))
