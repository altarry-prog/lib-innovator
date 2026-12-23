#!/usr/bin/env python3
"""P121 정답: 검증원 값 표(31곳 x 7칸)에서 물음 25개의 답을 낸다. 말뜻은 model/시험/여러-도시-묻기/꾸러미/물음.md.
푸는 쪽 답을 열기 전에 짰다. 애매한 칸을 다시 정한 결과는 답/애매-정함_1223_1221.md (바꾼 칸 없음).
쓰기: python3 code/P121_1223_1221_정답.py  ->  답/정답_1223_1221.csv"""
import csv, os, statistics
자리 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'model/시험/여러-도시-묻기/답')
표 = list(csv.DictReader(open(f'{자리}/값표_검증원.csv', encoding='utf-8-sig')))
assert len(표) == 31 and len({r['곳'] for r in 표}) == 31
바꿈 = {}  # {(곳, 칸): 값} 애매 칸을 다시 정해 바꾼 것
for (곳, 칸), v in 바꿈.items(): next(r for r in 표 if r['곳'] == 곳)[칸] = v
def n(r, 칸): return int(r[칸]) if r[칸].isdigit() else None
def 곳들(f): return sorted(r['곳'] for r in 표 if f(r))
def 큰(f):
    m = max(v for v in map(f, 표) if v is not None)
    return m, 곳들(lambda r: f(r) == m)
권, 합, 기, 연, 기다 = (lambda r: n(r, '권수')), (lambda r: n(r, '합산')), (lambda r: n(r, '기간')), (lambda r: n(r, '연장')), (lambda r: n(r, '기다림'))
연체 = lambda r: r['연체만큼'] == 'Y'
예약 = lambda r: r['예약단서'] == 'Y'
열 = lambda r: 권(r) is not None and 권(r) >= 10
수 = lambda f: (len(곳들(f)), [])
이름 = lambda f: (len(곳들(f)), 곳들(f))
가운데 = statistics.median(권(r) for r in 표 if 권(r) is not None)
답 = {
 1: 수(lambda r: 권(r) is not None), 2: 큰(권), 3: 이름(lambda r: 권(r) == 5), 4: 수(lambda r: 권(r) == 7), 5: 수(열),
 6: 이름(lambda r: 권(r) is None), 7: 수(lambda r: 합(r) is not None), 8: 이름(lambda r: 합(r) == 30),
 9: 이름(lambda r: 권(r) is not None and 합(r) is not None and 합(r) >= 4 * 권(r)),
 10: 수(lambda r: 기(r) is not None), 11: 이름(lambda r: 기(r) not in (None, 14)),
 12: 큰(lambda r: 기(r) + 연(r) if None not in (기(r), 연(r)) else None), 13: 수(lambda r: 연(r) == 7),
 14: 이름(lambda r: r['연장'] == '?'), 15: 이름(lambda r: r['연장'] == '-'), 16: 수(예약),
 17: 이름(lambda r: 연(r) is not None and not 예약(r)), 18: 수(연체), 19: 이름(lambda r: not 연체(r)),
 20: 이름(lambda r: 기다(r) is not None), 21: 큰(기다), 22: 수(lambda r: 열(r) and 연(r) == 7 and 연체(r)),
 23: 이름(lambda r: 권(r) == 7 and 기다(r) is not None), 24: 이름(lambda r: 열(r) and not 연체(r)),
 25: (int(가운데) if 가운데 == int(가운데) else 가운데, []),
}
with open(f'{자리}/정답_1223_1221.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['번호', '값', '이름'])
    for k, (v, s) in 답.items(): w.writerow([k, v, ';'.join(s)])
