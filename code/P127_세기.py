"""P127 문지기 세기. 물음.csv(푸는 쪽에 줄 수 있음)와 조문표시.csv(정답 쪽·푸는 쪽에 주지 않음)를 읽는다."""
import csv, collections
from pathlib import Path
방 = Path(__file__).resolve().parent.parent / 'model/시험/진짜-물음'
읽 = lambda n: list(csv.DictReader(open(방/n, encoding='utf-8-sig')))
물, 표, 도 = 읽('물음.csv'), {r['번호']: r for r in 읽('조문표시.csv')}, 읽('누리집.csv')
assert len(표) == len(물) and all(r['번호'] in 표 for r in 물)
print('본 도시', len(도), collections.Counter(r['결과'] for r in 도))
print('넣은 물음', len(물))
for k in ('다루는 조', '답 내용까지'):
    print(k, sum(표[r['번호']][k] == '있음' for r in 물))
for c in dict.fromkeys(r['도시'] for r in 물):
    xs = [표[r['번호']] for r in 물 if r['도시'] == c]
    print(c, len(xs), *(sum(x[k] == '있음' for x in xs) for k in ('다루는 조', '답 내용까지')))
