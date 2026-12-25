#!/usr/bin/env python3
"""지문 붙인 학습 묶음에서 "근거 자료에 없음"이 지문의 겉꼴(길이·조 수)만으로 갈리는지 잰다 (심화 2026-12-26 03:25 가 만듦).

  python3 code/모델준비_지문꼴검사.py            # 학습-지문/ 전체를 재고 표를 찍는다(늘 종료값 0 — 재는 도구다)

왜: 학습은 지문을 함께 넣는 방식으로 간다. 그러면 모델이 보는 것은 물음과 지문이다.
    없음 쌍의 지문은 길고(법규 전체·관련 조 여럿) 답 있는 쌍의 지문은 짧으면(조항 하나),
    모델은 지문을 읽지 않고 "짧은 지문이면 답이 있다"를 배운다. 실제로 쓸 때는 찾아 준 짧은 조항에
    답이 없는 일이 흔하다(검색이 옆 조를 가져옴). 그때 지어내게 된다.
재는 것 (표가 물음에 든 통계 묶음은 따로 센다 — 지문이 곧 표라서 길이 문제가 다르다)
 1) 길이 구간마다 없음의 몫
 2) 지문 길이만으로 가르는 AUC (0.5 = 못 가름)
 3) 지문에 든 조의 수(한 조뿐 / 여러 조)마다 없음의 몫
 4) "짧은 지문인데 없음"(빗나간 지문 꼴)이 몇 쌍인가 — 이 수가 답 있는 짧은 쌍의 열에 하나쯤은 돼야 한다
화면에는 수와 id 만 찍는다.
"""
import glob
import json
import os
import re

뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
짧음 = 800  # 글자. 조항 하나짜리 지문의 대부분이 이 아래다


def auc(점수, 참):
    짝 = sorted(zip(점수, 참))
    n1 = sum(참)
    n0 = len(참) - n1
    if not n1 or not n0:
        return float("nan")
    # 같은 값은 평균 순위
    순위합, i = 0.0, 0
    while i < len(짝):
        j = i
        while j < len(짝) and 짝[j][0] == 짝[i][0]:
            j += 1
        평균 = (i + 1 + j) / 2
        순위합 += 평균 * sum(t for _, t in 짝[i:j])
        i = j
    return (순위합 - n1 * (n1 + 1) / 2) / (n1 * n0)


def main():
    줄 = []
    for f in sorted(glob.glob(os.path.join(뿌리, "모델준비", "학습-지문", "*.jsonl"))):
        for l in open(f, encoding="utf-8"):
            if l.strip():
                줄.append(json.loads(l))
    글 = [j for j in 줄 if j.get("지문범위") != "물음안표"]
    표 = [j for j in 줄 if j.get("지문범위") == "물음안표"]
    없음 = lambda j: j["답"].startswith("근거 자료에 없음")
    조수 = lambda j: len(re.findall(r"(?m)^제\d+조(?:의\d+)?\s?\(", j["지문"]))
    print(f"지문 붙은 줄 {len(줄)} · 글 지문 {len(글)}(없음 {sum(map(없음, 글))}) · 표 지문 {len(표)}(없음 {sum(map(없음, 표))})")
    print("1) 지문 길이 구간마다 없음의 몫(글 지문)")
    for 이름, 고름 in [(f"{짧음}자 아래", lambda n: n < 짧음), (f"{짧음}~1,999자", lambda n: 짧음 <= n < 2000), ("2,000자 위", lambda n: n >= 2000)]:
        묶 = [j for j in 글 if 고름(len(j["지문"]))]
        k = sum(map(없음, 묶))
        print(f"   {이름}: {len(묶)}쌍 가운데 없음 {k} ({100 * k / max(1, len(묶)):.1f}%)")
    print(f"2) 지문 길이만으로 가르는 AUC {auc([len(j['지문']) for j in 글], [1 if 없음(j) else 0 for j in 글]):.2f} (0.5 = 못 가름)")
    print("3) 지문에 든 조의 수마다 없음의 몫(글 지문)")
    for 이름, 고름 in [("한 조 아래", lambda n: n <= 1), ("두 조 위", lambda n: n >= 2)]:
        묶 = [j for j in 글 if 고름(조수(j))]
        k = sum(map(없음, 묶))
        print(f"   {이름}: {len(묶)}쌍 가운데 없음 {k} ({100 * k / max(1, len(묶)):.1f}%)")
    짧은없음 = [j for j in 글 if 없음(j) and len(j["지문"]) < 짧음]
    짧은있음 = [j for j in 글 if not 없음(j) and len(j["지문"]) < 짧음]
    print(f"4) 짧은 지문인데 없음(빗나간 지문 꼴): {len(짧은없음)}쌍 · 짧은 지문에 답 있음: {len(짧은있음)}쌍 · 견줌 {100 * len(짧은없음) / max(1, len(짧은있음)):.1f}% (목표 10% 안팎)")
    for j in 짧은없음[:20]:
        print("   ", j["id"])
    갈 = {}
    for j in 글:
        a = 갈.setdefault(j["갈래"], [0, 0, 0, 0])
        짧 = len(j["지문"]) < 짧음
        a[(0 if 짧 else 2) + (1 if 없음(j) else 0)] += 1
    print("5) 갈래마다 [짧고 답 있음, 짧고 없음, 길고 답 있음, 길고 없음]")
    for g in sorted(갈):
        print("   ", g, 갈[g])


if __name__ == "__main__":
    main()
