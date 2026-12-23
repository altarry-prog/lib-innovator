#!/usr/bin/env python3
"""P111 검증원 셈 (2026-12-23 14:21 바퀴): C111-12·13·14 를 원천에서 따로 다시 센다.
연구원의 채점 코드를 부르지 않는다. 시험받는 풀이 코드(나-1~3)만 그대로 돌린다.
  python3 code/검증_P111_1223_1421.py 방 <gov-lib-data> <작업 폴더>     해마다 입력 두 장과 정답(작업 폴더에만)
  python3 code/검증_P111_1223_1421.py 돌림 <작업 폴더> <일꾼 수>        풀이 코드를 해마다 돌림(끝난 것은 건너뜀)
  python3 code/검증_P111_1223_1421.py 셈 <작업 폴더>                   쉬운 방법 여덟과 견줌"""
import csv, glob, hashlib, math, os, pickle, subprocess, sys, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
풀이곳 = 뿌리 + "/출품/시연/유찰-미리-알림/그냥AI-1121/"
칸 = """bidNtceNm 공고이름 dminsttNm 수요기관 ntceInsttNm 공고기관 bidNtceDt 공고일시 bidBeginDt 입찰시작 bidClseDt 입찰마감
opengDt 개찰예정 bidMethdNm 입찰방식 cntrctCnclsMthdNm 계약방법 sucsfbidMthdNm 낙찰방법 sucsfbidLwltRate 낙찰하한율 presmptPrce 추정가격
asignBdgtAmt 배정예산 srvceDivNm 용역구분 pubPrcrmntLrgClsfcNm 품목_대 pubPrcrmntMidClsfcNm 품목_중 pubPrcrmntClsfcNm 품목_소
rgnLmtBidLocplcJdgmBssNm 지역제한기준 indstrytyLmtYn 업종제한 prdctClsfcLmtYn 품목제한 bidPrtcptLmtYn 참가제한 cmmnSpldmdMethdNm 공동수급방식
cmmnSpldmdCorpRgnLmtYn 공동수급지역제한 techAbltEvlRt 기술평가비율 bidPrceEvlRt 가격평가비율 pqEvalYn PQ심사 arsltCmptYn 실적경쟁
dsgntCmptYn 지명경쟁 intrbidYn 국제입찰 infoBizYn 정보화사업 prearngPrceDcsnMthdNm 예정가격방식 rbidPermsnYn 재입찰허용""".split()
칸 = list(zip(칸[::2], 칸[1::2])); assert len(칸) == 32
비움 = {"techAbltEvlRt", "bidPrceEvlRt"}
해들 = range(2019, 2026)
sha = lambda s: hashlib.sha256(("P111|" + s).encode()).hexdigest()

def 읽기(본):
    for f in sorted(glob.glob(본)):
        with open(f, encoding="utf-8-sig", newline="") as h: yield from csv.DictReader(h)

def 표본(자료):
    d = 자료 + "/data/g2b_culture/"
    결과 = {r["bidNtceNo"]: r for r in 읽기(d + "result*.csv") if r["progrsDivCdNm"] in ("유찰", "개찰완료")}
    첫, 영 = {}, {}
    for r in 읽기(d + "bid*.csv"):
        no = r["bidNtceNo"]; 차 = int(r["_id"].rsplit("-", 1)[1])
        if no not in 첫 or 차 < 첫[no][0]: 첫[no] = (차, r)
        if r["_id"].endswith("-000"): 영[no] = r
    때 = lambda r: datetime.fromisoformat(r["bidNtceDt"])
    열쇠 = lambda r: (r["dminsttCd"], "".join(c for c in r["bidNtceNm"] if c.isalnum()))
    모둠 = defaultdict(list)
    for no, (_, r) in 첫.items():
        if r["bidNtceDt"]: 모둠[열쇠(r)].append((때(r), no))
    답 = []
    for no, r in 영.items():
        if no not in 결과 or r["ntceKindNm"] != "등록공고" or r["reNtceYn"] != "N" or r["befBidBbancNo"].strip(): continue
        if any(w in r["bidNtceNm"] for w in ("재공고", "재입찰", "재공모")): continue
        if r["bidMethdNm"].startswith("전자시담") or r["sucsfbidMthdNm"].startswith("수의시담"): continue
        t = 때(r)
        if any(n != no and u < t and t - u <= timedelta(days=180) for u, n in 모둠[열쇠(r)]): continue
        r["_y"] = int(결과[no]["progrsDivCdNm"] == "유찰"); r["_열"] = 결과[no]["opengDt"]; 답.append(r)
    return 답

def 방(자료, 밖):
    s = 표본(자료)
    익 = [r for r in s if r["bidNtceDt"][:10] <= "2022-12-31" and r["_열"][:10] <= "2022-12-31"]
    시 = [r for r in s if r["bidNtceDt"] >= "2023-01-01"]
    print("표본", len(s), "익힘", len(익), sum(r["_y"] for r in 익), "시험", len(시), sum(r["_y"] for r in 시))
    for Y in 해들:
        배 = [r for r in s if r["bidNtceDt"][:4] < str(Y) and r["_열"][:4] < str(Y)]
        볼 = [r for r in s if r["bidNtceDt"][:4] == str(Y)]
        d = f"{밖}/{Y}"; os.makedirs(d, exist_ok=True)
        for 이름, v, 정답 in (("익히는몫", 배, 1), ("시험몫", 볼, 0)):
            v.sort(key=lambda r: sha("섞기" + r["bidNtceNo"]))
            with open(f"{d}/{이름}.csv", "w", encoding="utf-8", newline="") as h:
                w = csv.writer(h); w.writerow(["줄번호", *(k for _, k in 칸), *(["유찰"] if 정답 else [])])
                for n, r in enumerate(v, 1):
                    w.writerow([n, *("" if c in 비움 else " ".join(r[c].split()) for c, _ in 칸), *([r["_y"]] if 정답 else [])])
        pickle.dump((배, 볼), open(d + "/정답.pkl", "wb")); print(Y, len(배), len(볼), sum(r["_y"] for r in 볼), flush=True)

def 돌림(밖, 일꾼):
    일 = [(k, Y) for Y in (2023, 2024, 2025) for k in "123"] + [(k, Y) for Y in (2019, 2020, 2021, 2022) for k in "12"]
    def 하나(x):
        k, Y = x; 답 = f"{밖}/{Y}/나-{k}.csv"
        if os.path.exists(답): return
        t = time.time()
        p = subprocess.run([sys.executable, 풀이곳 + f"나-{k}-풀이.py", f"{밖}/{Y}/익히는몫.csv", f"{밖}/{Y}/시험몫.csv", 답 + ".tmp"],
                           capture_output=True, text=True, cwd=밖)
        if p.returncode: print(k, Y, "멈춤", p.stderr[-500:], flush=True); return
        os.rename(답 + ".tmp", 답); print(f"나-{k} {Y} {time.time()-t:.0f}초", flush=True)
    with ThreadPoolExecutor(int(일꾼)) as e: list(e.map(하나, 일))

def 셈(밖):
    합 = defaultdict(dict); 센값 = {}; 수 = {}
    for Y in 해들:
        배, 볼 = pickle.load(open(f"{밖}/{Y}/정답.pkl", "rb"))
        p0 = sum(r["_y"] for r in 배) / len(배); K = math.ceil(len(볼) / 10); 수[Y] = K
        def 표(*c):
            t = defaultdict(lambda: [0, 0])
            for r in 배: a = t[tuple(r[x] for x in c)]; a[0] += r["_y"]; a[1] += 1
            율 = {k: (a + 10 * p0) / (n + 10) for k, (a, n) in t.items()}
            return lambda r: 율.get(tuple(r[x] for x in c), p0)
        ㄱ, ㄴ, ㄹ = 표("dminsttCd"), 표("pubPrcrmntClsfcNm", "sucsfbidMthdNm"), 표("bidMethdNm", "prearngPrceDcsnMthdNm")
        쉬운 = dict(ㄱ=ㄱ, ㄴ=ㄴ, ㄷ=lambda r: float(r["presmptPrce"] or 0), ㄹ=ㄹ, ㅁ=lambda r: ㄱ(r) + ㄴ(r), ㅂ=lambda r: ㄱ(r) * ㄴ(r),
                  ㅅ=lambda r: ㄱ(r) + ㄹ(r), ㅇ=lambda r: ㄱ(r) * ㄹ(r))
        짚 = lambda f: sorted(볼, key=lambda r: (-f(r), sha(r["bidNtceNo"])))[:K]
        맞 = {m: sum(r["_y"] for r in 짚(f)) for m, f in 쉬운.items()}; 센값[Y] = max(맞.values())
        글 = f"{Y} 짚음 {K} 쉬운 {맞} 가장 센 {센값[Y]}"
        번 = {r["bidNtceNo"]: n for n, r in enumerate(sorted(볼, key=lambda r: sha("섞기" + r["bidNtceNo"])), 1)}
        for m in ("나-1", "나-2", "나-3"):
            f = f"{밖}/{Y}/{m}.csv"
            if not os.path.exists(f): continue
            점 = {int(r["줄번호"]): float(r["점수"]) for r in csv.DictReader(open(f, encoding="utf-8-sig"))}
            assert set(점) == set(번.values())
            합[m][Y] = sum(r["_y"] for r in 짚(lambda r: 점[번[r["bidNtceNo"]]]))
            글 += f" | {m} {합[m][Y]} ({100*합[m][Y]/K:.1f}%, {100*(합[m][Y]-센값[Y])/K:+.1f}%p)"
        print(글)
    합["쉬운"] = 센값
    for 이름, 해 in (("세 해", (2023, 2024, 2025)), ("일곱 해", 해들)):
        n = sum(수[Y] for Y in 해)
        print(이름, n, {m: (sum(v[Y] for Y in 해), round(100 * sum(v[Y] for Y in 해) / n, 1)) for m, v in 합.items() if all(Y in v for Y in 해)})

{"방": 방, "돌림": 돌림, "셈": 셈}[sys.argv[1]](*sys.argv[2:])
