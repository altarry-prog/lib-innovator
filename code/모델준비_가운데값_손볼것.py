#!/usr/bin/env python3
"""가운데값 요령을 없애려고 틀린 보기 하나를 바꿀 문항을 고른다(2027-01-03 심화).

정답은 건드리지 않는다. 정답이 크기 순서로 2번째면 "정답보다 작은 보기"를 정답보다 큰 값으로,
3번째면 "정답보다 큰 보기 가운데 가장 큰 것"을 정답보다 작은 값으로 바꾸면 정답이 맨 끝 값이 된다.
고르는 법은 정해져 있다(번호 순서로 하나 건너 하나) — 손으로 고르지 않는다.

쓰는 법: python3 code/모델준비_가운데값_손볼것.py > 모델준비/도움/가운데값-손볼것.csv
"""
import collections
import csv
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from 모델준비_크기순위검사 import 수  # noqa: E402

# 묶음: (이름, 파일 고르기, 가운데 몫 목표)
통계판 = ['통계-나라장터-용역-1판.jsonl', '통계-박물관-1판.jsonl', '통계-인구-1판.jsonl', '통계-인구-2판.jsonl']
목표 = 0.52


def main():
    묶음 = collections.defaultdict(list)
    for p in sorted(glob.glob('모델준비/시험/*.jsonl')):
        f = os.path.basename(p)
        for 줄 in open(p, encoding='utf-8'):
            if not 줄.strip():
                continue
            o = json.loads(줄)
            값 = [수(b) for b in o['보기']]
            if None in 값 or len({v[1] for v in 값}) != 1 or len({v[0] for v in 값}) != 4:
                continue
            r = sorted(v[0] for v in 값).index(값[o['정답'] - 1][0]) + 1
            if f == '법령-1판.jsonl':  # 모델 일감이 만든 본보기 40문항 — 연구실이 고치지 않는다
                continue
            갈래 = o.get('갈래', '법령')
            if 갈래 in ('법령', '실무', '조례'):
                열쇠 = '갈래:' + 갈래
            elif f in 통계판 or f == '계산-과태료-1판.jsonl':
                열쇠 = '판:' + f
            else:
                continue
            묶음[열쇠].append((f, str(o['번호']), r, o))
    w = csv.writer(sys.stdout)
    w.writerow(['묶음', '파일', '번호', '정답의 크기 순위(지금)', '바꾼 뒤 순위', '바꿀 보기 자리', '어떻게'])
    for 열쇠 in sorted(묶음):
        줄들 = sorted(묶음[열쇠], key=lambda x: (x[0], x[1]))
        n = len(줄들)
        if 열쇠 == '판:계산-과태료-1판.jsonl':
            # 2번째가 10/20 — 다섯을 옮겨 5·5·5·5 로: 2→1 둘, 2→3 둘, 2→4 하나
            둘째 = [x for x in 줄들 if x[2] == 2][::2][:5]
            for (f, 번호, r, o), 새 in zip(둘째, [1, 3, 1, 3, 4]):
                값 = [수(b)[0] for b in o['보기']]
                if 새 == 1:
                    자리, 말 = 값.index(min(값)) + 1, '정답보다 큰 값으로(별표의 다른 배수·줄이기 전 금액 같은 흔한 실수)'
                else:
                    자리, 말 = 값.index(max(값)) + 1, '정답보다 작은 값으로' + ('' if 새 == 3 else ' — 그리고 남은 큰 보기 하나도 작은 값으로')
                w.writerow([열쇠, f, 번호, r, 새, 자리, 말])
            continue
        가운데 = [x for x in 줄들 if x[2] in (2, 3)]
        옮길 = max(0, len(가운데) - int(n * 목표))
        for f, 번호, r, o in 가운데[::2][:옮길] + 가운데[1::2][:max(0, 옮길 - len(가운데[::2]))]:
            값 = [수(b)[0] for b in o['보기']]
            if r == 2:
                자리, 새, 말 = 값.index(min(값)) + 1, 1, '정답보다 큰 값으로'
            else:
                자리, 새, 말 = 값.index(max(값)) + 1, 4, '정답보다 작은 값으로'
            w.writerow([열쇠, f, 번호, r, 새, 자리, 말])


if __name__ == '__main__':
    main()
