#!/usr/bin/env python3
"""시험과 학습을 원천 단위로 가른다. 쓰는 법: python3 code/모델준비_나눔.py <gov-lib-data 경로>
- 나라 법령: 홀수 조 학습, 짝수 조 시험(가지 조는 본조). 시험/법령-1판 이 쓴 조는 시험.
- 조례: 색인(data/ordinance/index.csv)의 '광역/기초' 이름을 sha1 로 줄 세워 앞 30곳은 시험에만.
  (색인에 시군구 코드가 없어 이름의 해시로 뽑는다 — 누가 돌려도 같은 30곳이 나온다. _교육청·_본청 같은 광역 몫은 뽑지 않는다.)
"""
import csv, hashlib, json, re, sys, pathlib
root = pathlib.Path(sys.argv[1])
pairs = set()
for r in csv.DictReader(open(root/'data/ordinance/index.csv', encoding='utf-8-sig')):
    if not r['기초'].startswith('_'):
        pairs.add(r['광역']+'/'+r['기초'])
order = sorted(pairs, key=lambda s: hashlib.sha1(s.encode()).hexdigest())
test = sorted(order[:30])
used = {}
for l in open('모델준비/시험/법령-1판.jsonl', encoding='utf-8'):
    g = json.loads(l)['근거']
    name = g.split('(')[0]; m = re.search(r'\)\s*제(\d+)조', g)
    used.setdefault(name, set()).add(int(m.group(1)))
out = {'조례_시험_시군구': test, '조례_시군구_모두': len(pairs),
       '법령_1판이_쓴_조': {k: sorted(v) for k, v in used.items()}}
json.dump(out, open('모델준비/나눔.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
