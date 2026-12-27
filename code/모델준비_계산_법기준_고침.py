#!/usr/bin/env python3
"""법 기준 셈 학습(계산-법기준-1판·2판)과 고칠 것 10줄을 한 번에 손본다 (2026-12-27 12:17 바퀴, 심화 03:25 의 단계 1).

  python3 code/모델준비_계산_법기준_고침.py            # 세기만
  python3 code/모델준비_계산_법기준_고침.py --쓰기      # 학습 두 파일을 고치고, 고칠 것 10줄은 대기/검증 으로

하는 일
 1. 물음의 "운영 중인 공공도서관이" → "운영 중인 공공도서관(작은도서관과 어린이도서관등은 뺀 수)이"
    (별표 5 비고 제1호·별표 1 비고 제1호: 법 제4조제2항제1호 각 목의 도서관을 뺀다. 수는 그대로).
 2. 풀이의 소수가 버림으로 두 자리까지 적힌 것에 줄임표(…)를 붙인다("= 3.71" → "= 3.71…"). 딱 떨어지는 값은 그대로.
 3. 면적이 330제곱미터에 못 미치는 가정 6줄은 면적에 330을 더해 다시 셈한다(국공립 공공도서관 시설 기준 아래의 가정을 없앰).
값은 넣은 수에서 다시 셈하고, 따로 `모델준비_계산_법기준_따로셈.py` 와 검증 자리가 본다.
"""
import json, re, sys
from fractions import Fraction as F

올린 = ["모델준비/학습/계산-법기준-1판.jsonl", "모델준비/학습/계산-법기준-2판.jsonl"]
고칠 = ["모델준비/대기/학습-고칠것-1717.jsonl", "모델준비/대기/학습-고칠것-1917.jsonl"]
옛말, 새말 = "운영 중인 공공도서관이 ", "운영 중인 공공도서관(작은도서관과 어린이도서관등은 뺀 수)이 "


def 값(s):
    s = s.replace(",", "").replace("명", "")
    return int(s[:-1]) * 10000 if s.endswith("만") else int(s)


def 두자리(x):  # 버림 두 자리 + 딱 안 떨어지면 줄임표
    n = (x * 100).__floor__()
    return f"{n // 100}.{n % 100:02d}" + ("" if x * 100 == n else "…")


def 줄임표(답, 광역):
    def 식(m):
        x = F(값(m.group(1)) - 값(m.group(2)), 값(m.group(3)))
        assert m.group(4) == 두자리(x).rstrip("…"), (m.group(0), 두자리(x))
        return m.group(0)[: m.start(4) - m.start(0)] + 두자리(x)
    답 = re.sub(r"\(([\d,]+명?) − ([\d,만]+명?)\) ÷ ([\d,만]+명?) = (\d+\.\d\d)(?!…)", 식, 답)

    def 이면(m):
        x = F(값(m.group(1)) - (3300 if 광역 else 330), 330)
        assert m.group(2) == 두자리(x).rstrip("…"), m.group(0)
        return f"{m.group(1)}제곱미터이면 {두자리(x)}"
    return re.sub(r"([\d,]+)제곱미터이면 (\d+\.\d\d)(?!…)", 이면, 답)


def 손보기(d):
    바뀜 = []
    if 옛말 in d["질문"]:
        d["질문"] = d["질문"].replace(옛말, 새말); 바뀜.append("물음")
    넣 = d.get("넣은수", {})
    if d.get("틀") == "사서" and isinstance(넣.get("면적"), int) and 넣["면적"] < 330:
        옛, 새 = 넣["면적"], 넣["면적"] + 330
        당 = F(넣["인구"], 넣["관수"])
        가 = int((당 - 20000) // 20000) if 당 >= 20000 else 0
        나 = (새 - 330) // 330
        assert 나 == 0 and 4 + 가 == 넣["값"]
        d["질문"] = d["질문"].replace(f"도서관 면적이 {옛}제곱미터입니다", f"도서관 면적이 {새}제곱미터입니다")
        옛글 = "도서관 면적이 330제곱미터에 못 미치므로 면적에 따른 추가 사서는 없습니다."
        assert 옛글 in d["답"] and f"{새}제곱미터" in d["질문"]
        d["답"] = d["답"].replace(옛글, f"면적은 330제곱미터 이상이지만 ({새} − 330) ÷ 330 = {두자리(F(새 - 330, 330)).rstrip('…')}이고 소수점 이하를 버리면 0이므로 면적에 따른 추가 사서는 없습니다.")
        넣["면적"] = 새; 바뀜.append("면적")
    새답 = 줄임표(d["답"], "광역대표" in d["질문"])
    if 새답 != d["답"]:
        d["답"] = 새답; 바뀜.append("줄임표")
    return 바뀜


if __name__ == "__main__":
    쓰기 = "--쓰기" in sys.argv
    세 = {}
    for f in 올린:
        줄 = [json.loads(l) for l in open(f, encoding="utf-8")]
        for d in 줄:
            for b in 손보기(d): 세[("올린", b)] = 세.get(("올린", b), 0) + 1
        if 쓰기:
            open(f, "w", encoding="utf-8").write("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in 줄))
    다시 = []
    for f in 고칠:
        줄 = [json.loads(l) for l in open(f, encoding="utf-8")]
        남김 = []
        for d in 줄:
            if "계산-법기준" in d["id"]:
                for b in 손보기(d): 세[("고칠 것", b)] = 세.get(("고칠 것", b), 0) + 1
                d["옛흠"] = d.pop("흠", ""); d["검증"] = "미검증(1227-1217 다시 찍음)"; 다시.append(d)
            else:
                남김.append(d)
        if 쓰기:
            open(f, "w", encoding="utf-8").write("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in 남김))
    if 쓰기:
        open("모델준비/대기/검증/계산-법기준-다시찍음-1217.jsonl", "w", encoding="utf-8").write("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in 다시))
    print("바뀐 곳", 세, "· 다시 찍은 줄", len(다시))
