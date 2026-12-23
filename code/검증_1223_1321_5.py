"""C114-07 표본 2 둘째 읽기(검증원-5, 2026-12-23 13:21). X = 표본2-읽을것.csv 의 차례 번호 가운데 어긋남으로 읽은 것, 모 = 못 가름. 정답-2.csv 는 읽기를 마친 뒤 처음 맞댐.
돌리기(저장소 맨 위에서): python3 -I code/검증_1223_1321_5.py"""
import csv,collections,re
X={1,3,7,8,11,13,14,15,17,18,21,22,24,25,26,29,31,33,34,37,38,39,42,43,46,47,49,53,56,57,58,59,61,62,63,68,70,72,73,75,76,77,79,80,82,83,84,85,87,92,94,95,96,97,101,107,108,109,116,117}
모={100}
b='출품/시연/조례-속-법-조항/'
R=list(csv.DictReader(open(b+'표본2-읽을것.csv',encoding='utf-8-sig')))
k=lambda r:(r['원천주소'],r['조'],r['법영'],r['번호'])
내={k(r):('못 가름' if int(r['차례']) in 모 else '어긋남' if int(r['차례']) in X else '맞음') for r in R}
print(len(내),collections.Counter(내.values()))
A=list(csv.DictReader(open(b+'정답-2.csv',encoding='utf-8-sig'))); print(list(A[0]),len(A))
ac=next(c for c in A[0] if c.startswith('정답'))
답={k(r):r[ac] for r in A}
print('번호 차',len(set(답)^set(내)), collections.Counter(답.values()))
차={int(r['차례']):(내[k(r)],답.get(k(r)),r['번호']) for r in R if 내[k(r)]!=답.get(k(r))}
print('갈림',len(차),차)
