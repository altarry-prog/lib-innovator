#!/usr/bin/env python3
"""P111 그냥 AI 에게 줄 방 만들기·채점 (출품/시연/유찰-미리-알림/시험.md 3·4·8절).
만들기: python3 -I code/P111_방.py 만들기 <저장소 밖 새 폴더> [gov-lib-data 폴더]
  → 가-1~3/(과제.md, 시험몫.csv)  나-1~3/(과제.md, 시험몫.csv, 익히는몫.csv)  띄울말-*.md
  정답 파일은 만들지 않는다. 채점할 때 원자료에서 다시 셈한다.
채점:   python3 -I code/P111_방.py 채점 <gov-lib-data 폴더> 이름=<답.csv> …   (답.csv: 줄번호,점수 — 클수록 유찰될 것 같음)
시키는 글의 "할 일"은 code/P105_꾸러미.py 의 것을 읽어 낱말만 바꾼다(바꾼 짝은 아래 '바꿈')."""
import csv, os, random, sys
from collections import defaultdict
여기 = os.path.dirname(os.path.abspath(__file__)); 뿌리 = os.path.dirname(여기)
def 빌림(f, 끊=None):
    s = open(os.path.join(여기, f), encoding="utf-8").read(); g = {"__name__": "빌림", "__file__": os.path.join(여기, f)}
    exec(s.split(끊)[0] if 끊 else s, g); return g
M = 빌림("P111_문지기.py"); P = 빌림("P105_꾸러미.py", "if len(sys.argv) == 4")

칸 = {  # 원래 칸: 방에서 쓰는 이름 (모두 공고를 내기 전에 정하는 것, 차수 000 줄의 값)
 "bidNtceNm": "공고이름", "dminsttNm": "수요기관", "ntceInsttNm": "공고기관", "bidNtceDt": "공고일시", "bidBeginDt": "입찰시작",
 "bidClseDt": "입찰마감", "opengDt": "개찰예정", "bidMethdNm": "입찰방식", "cntrctCnclsMthdNm": "계약방법", "sucsfbidMthdNm": "낙찰방법",
 "sucsfbidLwltRate": "낙찰하한율", "presmptPrce": "추정가격", "asignBdgtAmt": "배정예산", "srvceDivNm": "용역구분",
 "pubPrcrmntLrgClsfcNm": "품목_대", "pubPrcrmntMidClsfcNm": "품목_중", "pubPrcrmntClsfcNm": "품목_소",
 "rgnLmtBidLocplcJdgmBssNm": "지역제한기준", "indstrytyLmtYn": "업종제한", "prdctClsfcLmtYn": "품목제한", "bidPrtcptLmtYn": "참가제한",
 "cmmnSpldmdMethdNm": "공동수급방식", "cmmnSpldmdCorpRgnLmtYn": "공동수급지역제한", "techAbltEvlRt": "기술평가비율", "bidPrceEvlRt": "가격평가비율",
 "pqEvalYn": "PQ심사", "arsltCmptYn": "실적경쟁", "dsgntCmptYn": "지명경쟁", "intrbidYn": "국제입찰", "infoBizYn": "정보화사업",
 "prearngPrceDcsnMthdNm": "예정가격방식", "rbidPermsnYn": "재입찰허용"}
정의 = """# 과제
공고를 내기 전에 정하는 칸만 보고, 유찰될 용역 공고를 미리 짚는다.
- 유찰 = 개찰 결과가 "유찰"로 끝난 것(응찰이 없거나, 한 곳뿐이거나, 맞는 곳이 없음). 아니면 "개찰완료".
- 재는 값: 시험 몫 공고 전체의 10%(올림)를 점수 높은 순으로 짚어, 짚은 공고 가운데 정말 유찰된 공고의 비율.
- 자료는 문화·도서관 분야 용역의 첫 공고다(재공고는 뺐다). 시험 몫은 2023년 1월 뒤에 낸 공고다. 금액은 원이다. Y/N 칸은 예/아니오이고 빈칸은 적지 않은 것이다.
"""
바꿈 = [("`배우는몫.csv`(정답 칸 `멈춤` 이 있음)", "`익히는몫.csv`(2022년까지의 공고, 정답 칸 `유찰` 이 있음)"), ("멈출 것 같은 곳이다", "유찰될 것 같은 공고다")]
def 할일(k):
    s = P[k][len(P["정의"]):]
    for a, b in 바꿈: s = s.replace(a, b)
    assert "멈" not in s and "배우는몫" not in s; return s

def 만들기(밖, 자료="/home/claude/gov-lib-data"):
    밖 = os.path.realpath(밖)
    if (밖 + "/").startswith("/home/claude/") or (밖 + "/").startswith(뿌리 + "/"): sys.exit("방은 저장소 밖에 만든다")
    if os.path.exists(밖) and os.listdir(밖): sys.exit("빈 새 폴더를 달라")
    익힘, 시험, _, _ = M["표본"](자료)
    차례 = lambda v: sorted(v, key=lambda r: M["h"]("섞기" + r["bidNtceNo"]))
    값 = lambda r: [" ".join(r[c].split()) for c in 칸]
    for i in "123":
        for k in "가나":
            d = f"{밖}/{k}-{i}"
            P["쓰기"](d + "/시험몫.csv", ["줄번호", *칸.values()], [[n, *값(r)] for n, r in enumerate(차례(시험), 1)])
            if k == "나": P["쓰기"](d + "/익히는몫.csv", ["줄번호", *칸.values(), "유찰"], [[n, *값(r), r["_유찰"]] for n, r in enumerate(차례(익힘), 1)])
            open(d + "/과제.md", "w", encoding="utf-8").write(정의 + 할일(k) + "\n칸 이름: " + ", ".join(칸.values()) + "\n")
    글 = open(os.path.join(뿌리, "출품/시연/유찰-미리-알림/띄울말.md"), encoding="utf-8").read().split("```")
    for k, t in zip("가나", (글[1], 글[3])):
        open(f"{밖}/띄울말-{k}.md", "w", encoding="utf-8").write(t.strip().replace("{방}", 밖) + "\n")
    print("만듦: 시험 몫", len(시험), "익히는 몫", len(익힘), "칸", len(칸))

def 채점(자료, *답들):
    익힘, 시험, _, _ = M["표본"](자료)
    줄번호 = {r["bidNtceNo"]: str(n) for n, r in enumerate(sorted(시험, key=lambda r: M["h"]("섞기" + r["bidNtceNo"])), 1)}
    점 = dict(M["방법들"](익힘)); 쉬운 = list(점)
    for x in 답들:
        이름, 길 = x.split("=", 1)
        p = {r["줄번호"].strip(): float(r["점수"]) for r in csv.DictReader(open(길, encoding="utf-8-sig"))}
        if set(p) != set(줄번호.values()): sys.exit(f"{이름}: 줄번호가 시험 몫과 다르다")
        점[이름] = lambda r, p=p: p[줄번호[r["bidNtceNo"]]]
    몫 = {"전체": 시험, "도서관·독서": [r for r in 시험 if "도서관" in r["bidNtceNm"] or "독서" in r["bidNtceNm"]]}
    율 = lambda v: sum(r["_유찰"] for r in v) / len(v)
    짚 = {(a, m): M["짚기"](v, s) for a, v in 몫.items() for m, s in 점.items()}
    for (a, m), v in 짚.items(): print(a, m, len(v), sum(r["_유찰"] for r in v), "%.4f" % 율(v))
    센 = max(쉬운, key=lambda m: 율(짚["전체", m]))
    기관 = sorted({r["dminsttCd"] for r in 시험})
    for m in 점:
        if m in 쉬운: continue
        c = defaultdict(lambda: [0, 0, 0, 0])
        for j, q in ((0, m), (2, 센)):
            for r in 짚["전체", q]: c[r["dminsttCd"]][j] += 1; c[r["dminsttCd"]][j + 1] += r["_유찰"]
        rnd = random.Random(111); 차 = []
        for _ in range(1000):
            s = [sum(t) for t in zip(*(c[k] for k in rnd.choices(기관, k=len(기관)) if k in c))]
            차.append(s[1] / s[0] - s[3] / s[2])
        차.sort(); print(f"{m} − {센}: {100*(율(짚['전체', m])-율(짚['전체', 센])):+.1f}%p, 다시 뽑기 2.5% 값 {100*차[24]:+.1f}%p, 0 넘은 몫 {sum(x > 0 for x in 차)/1000:.3f}")

if len(sys.argv) >= 3 and sys.argv[1] in ("만들기", "채점"): globals()[sys.argv[1]](*sys.argv[2:])
else: sys.exit(__doc__)
