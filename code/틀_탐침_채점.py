#!/usr/bin/env python3
"""탐침 채점: python3 code/틀_탐침_채점.py <열쇠/정답.csv> <답.csv>. 정수는 똑같아야, '이름 / 값'은 이름과 값이 모두 같아야 맞음."""
import csv, re, sys
def rd(p): return {x['문항'].strip(): (x.get('정답') or x.get('답') or '') for x in csv.DictReader(open(p, encoding='utf-8-sig'))}
def 꼴(s): return tuple(re.sub(r'[\s,%명곳일관]|(?<=\d)개', '', p) for p in s.split('/'))
K, A = rd(sys.argv[1]), rd(sys.argv[2]); 맞 = 0
for q, k in K.items():
    ok = 꼴(k) == 꼴(A.get(q, '')); 맞 += ok
    if not ok: print(f'문항 {q}: 정답 {k} | 답 {A.get(q, "(없음)")}')
print(f'맞음 {맞} / {len(K)}')
