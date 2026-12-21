"""P056 풀기표와 겹친 줄 표 만들기. 다시 돌리기: python3 code/P056_표만들기.py (전화·주소·좌표 칸은 싣지 않음)"""
import collections as C, csv, os
from P056_박물관휴관일 import HERE, WEEK, dedup_M, load_museum, parse_m
OUT = os.path.join(HERE, '..', 'lab', 'board', 'P056')
rows = load_museum()
a, b = dedup_M(rows)
A, B = {r['_i'] for r in a}, {r['_i'] for r in b}
j = lambda q: ''.join(d for d in WEEK if d in q)
with open(os.path.join(OUT, 'P056_휴관일_풀기표.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['꼴(RSTDE_INFO 원문)', '줄 수(1,073줄 중)', '매주 요일', '일부 주 요일', '모름'])
    for k, n in C.Counter(r['RSTDE_INFO'] for r in rows).most_common():
        p = parse_m(k); w.writerow([k, n, j(p['매주']), j(p['일부주']), '모름' if p['모름'] else ''])
with open(os.path.join(OUT, 'P056_겹친줄_뺀것.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['시도', '시군구', '시설 이름', '기준일', '어느 단계'])
    w.writerows([*r['_k'], r['FCLTY_NM'], r['REFERENCE_DATE'], 1 if r['_i'] not in A else 2] for r in rows if r['_i'] not in B)
print(len(rows), len(b))
