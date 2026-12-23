#!/usr/bin/env python3
"""P121: 사라진 M3 정답의 지문(꾸러미/정답-지문.txt)과 지금 남은 값 표·정답을 맞댄다. 채점 뒤에 돌렸다.
줄 끝을 CRLF(파이썬 csv 기본)로 다시 쓰고, 정답은 25번 값을 7.0(파이썬 median 이 내는 꼴)으로 쓴다. 답 셋이 서로 같은지도 본다."""
import csv, hashlib, io, os, re
자리 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'model/시험/여러-도시-묻기')
읽 = lambda p: list(csv.reader(open(f'{자리}/{p}', encoding='utf-8-sig')))
def 지문(줄):
    f = io.StringIO(); csv.writer(f, lineterminator='\r\n').writerows(줄); return hashlib.sha256(f.getvalue().encode()).hexdigest()
적힌 = {n: h for h, n in re.findall(r'^([0-9a-f]{64})\s+(\S+)', open(f'{자리}/꾸러미/정답-지문.txt', encoding='utf-8').read(), re.M)}
값표, 정답 = 읽('답/값표_검증원.csv'), 읽('답/정답_1223_1221.csv')
print('값 표 지문 같음', 지문(값표) == 적힌['값표.csv'], len(값표) - 1, '줄')
print('정답 지문 같음', 지문([[r[0], '7.0' if r[0] == '25' else r[1], r[2]] for r in 정답]) == 적힌['정답.csv'], len(정답) - 1, '줄')
답 = {x: 읽(f'답/답_{x}.csv') for x in '가나다'}
print('답 칸까지 같음 가=나', 답['가'] == 답['나'], '나=다', 답['나'] == 답['다'])
꼴 = lambda v: {'없음': '-', '': '-'}.get(v.strip(), v.strip())
다 = {r[0]: [꼴(r[i]) for i in range(1, 15, 2)] for r in 읽('답/표_다.csv')[1:]}
다른 = [(r[0], 값표[0][i], r[i], 다[r[0]][i - 1]) for r in 값표[1:] for i in range(1, 8) if r[i] != 다[r[0]][i - 1]]
from collections import Counter
print('값 표와 표_다 의 글자가 다른 칸', len(다른), Counter((c, a, b) for _, c, a, b in 다른))
