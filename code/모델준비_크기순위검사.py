#!/usr/bin/env python3
"""시험 문항의 보기가 모두 수일 때, 정답이 크기 순서로 몇 번째인지 센다(2027-01-03 심화).

정답 자리(①~④)를 고루 섞어도, "둘째로 작은 값이 정답"처럼 크기 순위가 쏠리면
물음을 읽지 않고 맞힐 수 있다. 요령검사가 보지 않는 꼴이라 따로 둔다.

쓰는 법: python3 code/모델준비_크기순위검사.py [파일 …]   (없으면 모델준비/시험/*.jsonl)
종료값: 아래 둘 가운데 하나라도 걸리면 1, 아니면 0.
  ㉠ 수 보기 문항이 20개 이상인 파일에서 한 순위가 40%를 넘는다.
  ㉡ 갈래를 합쳐(수 보기 12문항 이상) 정답이 가운데 둘(2·3번째)인 몫이 65%를 넘는다
     — 요령검사 마)와 같은 문턱. 요령검사는 파일별로만 재어 문항이 적은 판이 빠진다.
"""
import collections
import glob
import json
import os
import re
import sys

문턱 = 0.40
가운데문턱 = 0.65
최소 = 20
단위 = {'만원': 10_000, '억원': 100_000_000, '천원': 1_000}


def 수(글):
    글 = 글.replace(',', '').strip()
    m = re.fullmatch(r'(?:약 )?(-?\d+(?:\.\d+)?)\s*(만원|억원|천원)?\s*([가-힣%㎡]*)', 글)
    if not m:
        return None
    return float(m.group(1)) * 단위.get(m.group(2), 1), m.group(3)


def main():
    파일들 = sys.argv[1:] or sorted(glob.glob('모델준비/시험/*.jsonl'))
    나쁨 = 0
    갈래합 = collections.defaultdict(collections.Counter)
    for p in 파일들:
        순위 = collections.Counter()
        for 줄 in open(p, encoding='utf-8'):
            if not 줄.strip():
                continue
            o = json.loads(줄)
            값 = [수(b) for b in o['보기']]
            if None in 값 or len({v[1] for v in 값}) != 1 or len({v[0] for v in 값}) != 4:
                continue
            r = sorted(v[0] for v in 값).index(값[o['정답'] - 1][0]) + 1
            순위[r] += 1
            갈래합[o.get('갈래', '(없음)')][r] += 1
        n = sum(순위.values())
        if not n:
            continue
        큰 = max(순위.values()) / n
        표시 = ''
        if n >= 최소 and 큰 > 문턱:
            나쁨 += 1
            표시 = '  ← 쏠림'
        print(f"{os.path.basename(p)}: 수 보기 {n}문항 · 크기 순위(1=가장 작음) "
              f"{[순위.get(i, 0) for i in (1, 2, 3, 4)]} · 가장 큰 몫 {큰:.0%}{표시}")
    갈래나쁨 = 0
    for k, c in sorted(갈래합.items()):
        n = sum(c.values())
        가운데 = (c.get(2, 0) + c.get(3, 0)) / n
        표시 = ''
        if n >= 12 and 가운데 > 가운데문턱:
            갈래나쁨 += 1
            표시 = '  ← 가운데 쏠림'
        print(f"[갈래 합] {k}: {n}문항 {[c.get(i, 0) for i in (1, 2, 3, 4)]} · 가운데 둘 {가운데:.0%}{표시}")
    print(f"쏠린 파일 {나쁨} · 쏠린 갈래 {갈래나쁨}")
    return 1 if (나쁨 or 갈래나쁨) else 0


if __name__ == '__main__':
    sys.exit(main())
