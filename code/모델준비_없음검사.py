#!/usr/bin/env python3
"""'근거에 없음' 시험 묶음의 꼴 검사 (2026-12-24 15:25 심화가 설계).

쓰는 법: python3 code/모델준비_없음검사.py 모델준비/대기/시험-없음-1판.jsonl
설계 글: lab/board/_모델준비/2026-12-24-1525-심화-감사와-없음시험.md

문항 꼴(시험 꼴에 칸 셋을 더함):
  "꼴": "근거에 없음",  "지문": "<조문 한 조 그대로>",
  "없음_정답": true|false   (true = '알 수 없다' 보기가 정답, false = 짝 문항: 지문에 답이 있음)
  "짝": "<같은 지문을 쓰는 다른 문항의 번호>"  (1판)
  또는 "지문묶음": "<같은 지문을 쓰는 문항들이 함께 갖는 값>"  (2판부터)
검사(하나라도 어긋나면 종료값 1):
  1) 모든 문항에 '알 수 없다' 보기가 꼭 하나 있다(정답일 때만 나오면 눈치로 맞힌다).
  2) 없음_정답 true 는 정답이 그 보기, false 는 정답이 다른 보기.
  3) true 의 비율이 30~40%.
  4) '알 수 없다' 보기의 자리가 네 자리에 고루(어느 자리도 40% 넘지 않음).
  5) (2026-12-24 21:25 심화가 바꿈) true 문항: 수가 든 틀린 보기가 있으면 그 가운데 하나 이상은
     지문에 나오는 수여야 한다(지문 속 '다른 사항'의 수 = 미끼). 예전 규칙(지문에 없어야 한다)은
     "지문에 나오는 수를 고르고 없으면 '알 수 없다'"는 요령에 70% 넘게 뚫렸다.
     미끼가 물음의 답으로도 읽히지 않는지는 검증 자리가 지문을 읽고 본다(기계로 못 본다).
  6) false 문항: 정답 보기의 수가 지문에 나온다(수가 없는 보기는 건너뜀). 그리고 수가 든 틀린 보기가
     있으면 그 가운데 하나 이상도 지문에 나오는 수여야 한다(미끼).
  요령에 뚫리는 정도는 code/모델준비_요령검사.py 가 따로 잰다. 둘 다 0으로 끝나야 검증에 넘긴다.
  7) 짝이 묶음 안에 있고, 짝끼리 지문이 같고, 없음_정답이 서로 다르다.
     "짝" 칸이 없고 "지문묶음" 칸이 있으면: 같은 묶음끼리 지문이 같은지만 본다.
"""
import json, re, sys, collections

없음말 = ("알 수 없다", "정해져 있지 않다", "정하고 있지 않다", "나와 있지 않다")

def 수(s):
    return set(re.findall(r"\d+(?:[.,]\d+)*", s.replace(",", "")))

def 검사(items):
    흠 = []
    by = {str(d.get("번호")): d for d in items}
    자리 = collections.Counter(); 참 = 0
    묶음지문 = {}
    for d in items:
        n = d.get("번호"); 보기 = d.get("보기", []); 지문 = d.get("지문", "")
        where = [i for i, b in enumerate(보기, 1) if any(w in b for w in 없음말)]
        if len(보기) != 4 or len(where) != 1:
            흠.append((n, "1) '알 수 없다' 보기가 꼭 하나가 아님")); continue
        k = where[0]; 자리[k] += 1
        t = d.get("없음_정답")
        if t not in (True, False) or not 지문:
            흠.append((n, "칸 빠짐(없음_정답·지문)")); continue
        if t != (d.get("정답") == k):
            흠.append((n, "2) 없음_정답과 정답 자리가 어긋남"))
        지문수 = 수(지문)
        if t:
            참 += 1
            틀린수 = [b for i, b in enumerate(보기, 1) if i != k and 수(b)]
            if 틀린수 and not any(수(b) <= 지문수 for b in 틀린수):
                흠.append((n, "5) 틀린 보기에 지문 속 수(미끼)가 하나도 없음 — 요령에 뚫림"))
        else:
            b = 보기[d["정답"] - 1]
            if 수(b) and not (수(b) <= 지문수):
                흠.append((n, "6) 정답 보기의 수가 지문에 없음"))
            틀린수 = [x for i, x in enumerate(보기, 1) if i != k and i != d["정답"] and 수(x)]
            if 틀린수 and not any(수(x) <= 지문수 for x in 틀린수):
                흠.append((n, "6) 틀린 보기에 지문 속 수(미끼)가 하나도 없음 — 요령에 뚫림"))
        if "짝" not in d and d.get("지문묶음"):
            if 묶음지문.setdefault(d["지문묶음"], 지문) != 지문:
                흠.append((n, "7) 같은 지문묶음인데 지문이 다름"))
            continue
        m = by.get(str(d.get("짝")))
        if m is None:
            흠.append((n, "7) 짝이 묶음에 없음"))
        elif m.get("지문") != 지문 or m.get("없음_정답") == t:
            흠.append((n, "7) 짝의 지문이 다르거나 둘 다 같은 쪽"))
    N = len(items)
    if N and not (0.30 <= 참 / N <= 0.40):
        흠.append(("묶음", f"3) 없음 정답 비율 {참}/{N}"))
    for k, v in 자리.items():
        if N >= 12 and v / N > 0.40:
            흠.append(("묶음", f"4) '알 수 없다' 보기가 {k}번 자리에 {v}/{N}"))
    return 흠, 참, 자리

if __name__ == "__main__":
    if len(sys.argv) > 1:
        items = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    else:  # 스스로 보기: 지어낸 조문 두 개로 틀만 시험한다(실제 법규가 아님)
        g = "제0조(본보기) ① 대출 기간은 14일 이내로 한다."
        items = [
            {"번호": "a", "지문": g, "보기": ["7일", "14일", "21일", "위 조문만으로는 알 수 없다"], "정답": 2, "없음_정답": False, "짝": "b"},  # 미끼 없음 -> 6)
            {"번호": "b", "지문": g, "보기": ["3권", "위 조문만으로는 알 수 없다", "5권", "10권"], "정답": 2, "없음_정답": True, "짝": "a"},
            {"번호": "c", "지문": g, "보기": ["위 조문만으로는 알 수 없다", "14일", "21일", "30일"], "정답": 1, "없음_정답": True, "짝": "a"},
        ]
        흠, 참, 자리 = 검사(items)
        assert any("5)" in h[1] for h in 흠) and any("6)" in h[1] for h in 흠) and any("3)" in h[1] for h in 흠), 흠
        print("스스로 보기 통과(일부러 넣은 흠 셋을 잡음)"); sys.exit(0)
    흠, 참, 자리 = 검사(items)
    print(f"문항 {len(items)} · 없음 정답 {참} · '알 수 없다' 자리 {dict(자리)} · 흠 {len(흠)}")
    for h in 흠: print(" ", *h)
    sys.exit(1 if 흠 else 0)
