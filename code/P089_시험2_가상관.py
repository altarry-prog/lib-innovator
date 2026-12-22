#!/usr/bin/env python3
"""P089 시험 둘째 — 가상 관 20곳과 꾸러미 만들기. 시험 글: lab/board/P089/2026-12-22-2321-시험-둘째.md
쓰는 법: python3 code/P089_시험2_가상관.py <만들 폴더> <gov-lib-data 폴더>
모두 지어낸 관이다(씨앗 20261222). 정답은 계산하지 않는다.
<폴더>/꾸러미/ 만 에이전트에게 준다. <폴더>/갈래.csv 는 주지 않는다."""
import csv, os, random, sys
from fractions import Fraction as F
R = random.Random(20261222)
머리 = ["관", "설립", "종류", "시도_총인구", "시도_공공도서관_수(작은도서관·어린이도서관등 포함)", "그중_작은도서관(법 제4조제2항제1호가목)", "그중_어린이도서관등(법 제4조제2항제1호나목)",
      "건물_연면적_㎡", "도서관_면적_㎡(연면적 중 도서관서비스에 쓰는 부분)", "지금_사서_수", "지금_장서_수"]


def 보통인구(): return 20000 * (R.randint(1, 3) + R.uniform(.3, .45))      # 26,000~69,000, 2만·5만 문턱과 떨어짐
def 보통면적(): return round(330 * (R.randint(3, 12) + R.uniform(.25, .75)), 1)


def 관(갈래, q=None, 면적=None, 모자람=0, 가=0, 나=0, n=None, 사립=False):
    n = n or R.randint(60, 300)                                          # 뺄 것을 뺀 관 수
    q = 보통인구() if q is None else q
    p = round(n * q) - 모자람
    a = 보통면적() if 면적 is None else 면적
    설립, 종류 = ("사립", "공공도서관") if 사립 else R.choice(([("지자체", "공공도서관")] * 3 + [("교육청", "공공도서관"), ("지자체", "어린이도서관")])[:5 if 나 else 4])  # 그 시·도에 어린이도서관이 0곳이면 이 관도 어린이도서관일 수 없음
    return 갈래, [설립, 종류, p, n + 가 + 나, 가, 나, round(a * R.uniform(1.2, 1.7), 1), a, R.randint(2, 16), R.randint(6000, 90000)]


def 빼야넘음(T, 작은):
    n = R.randint(60, 200); q = T * R.uniform(1.01, 1.03); p = round(n * q)
    if not 작은: 가, 나 = 0, R.randint(-(-n * 5 // 100), n // 10)            # 나목만 빼면 넘음
    else:
        나 = R.randint(1, 3); 가 = R.randint(n // 4, n // 2)                # 나목만 빼면 아직 아래, 둘 다 빼야 넘음
        assert F(p, n + 가) < T
    assert F(p, n) >= T > F(p, n + 가 + 나)
    return 관("다", q=q, 가=가, 나=나, n=n)


def 만들기():
    L = [관("가", q=T, 모자람=m) for T in (20000, 40000, 50000) for m in (0, 1)]
    k = R.randint(5, 12); j = R.randint(5, 12)
    L += [관("나", 면적=a) for a in (330, 660, 330 * k, round(330 * j - .1, 1))]
    L += [빼야넘음(T, 작) for T, 작 in ((20000, 0), (40000, 0), (50000, 0), (60000, 1), (50000, 1))]
    L += [관("라", q=20000 * (R.randint(1, 3) + .6), 면적=round(330 * (R.randint(3, 9) + .7), 1), 가=R.randint(1, 9), 나=R.randint(1, 9)) for _ in range(2)]
    L += [관("마", 사립=True, 나=R.randint(0, 5)) for _ in range(2)]
    L += [관("바", 가=R.randint(1, 9), 나=R.randint(1, 9))]
    for i in (10, -1): L[i][1][:2] = ["지자체", "어린이도서관"]              # 시험 글 3절: 어린이도서관도 섞음(뽑기에서 하나도 안 나와 두 곳을 정해 줌)
    R.shuffle(L); assert len(L) == 20
    return [(g, [f"가상{i:02d}"] + r) for i, (g, r) in enumerate(L, 1)]


def 쓰기(p, 줄):
    with open(p, "w", encoding="utf-8-sig", newline="") as f: csv.writer(f).writerows(줄)


def main(밖, 자료):
    꾸 = os.path.join(밖, "꾸러미"); os.makedirs(os.path.join(꾸, "조문"), exist_ok=True)
    L = 만들기()
    쓰기(os.path.join(꾸, "가상관20.csv"), [머리] + [r for _, r in L])
    쓰기(os.path.join(꾸, "답-틀.csv"), [["관", "사서_기준", "장서_기준", "모자란_사서", "모자란_장서"]] + [[r[0], "", "", "", ""] for _, r in L])
    쓰기(os.path.join(밖, "갈래.csv"), [["관", "갈래"]] + [[r[0], g] for g, r in L])
    법 = open(os.path.join(자료, "data/law/도서관법 시행령/20261203_292191.md"), encoding="utf-8").read()
    for n in (5, 6):
        글 = 법[법.index(f"\n## 별표 {n} ") + 1:법.index(f"\n## 별표 {n + 1} ")]
        open(os.path.join(꾸, "조문", f"별표{n}.md"), "w", encoding="utf-8").write(글.strip() + "\n")
    글 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lab/board/P089/시험2-꾸러미.md"), encoding="utf-8").read()
    open(os.path.join(꾸, "꾸러미.md"), "w", encoding="utf-8").write(글)
    print("만듦:", 꾸)


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(*sys.argv[1:])
