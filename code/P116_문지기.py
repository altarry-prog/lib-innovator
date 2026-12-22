#!/usr/bin/env python3
"""P116 곧 바뀔 법 미리 알림 — 쉬운 방법과 문지기. 정의: 출품/시연/곧-바뀔-법/시험.md
쓰는 법: python3 code/P116_문지기.py [gov-lib-data 경로]"""
import collections, csv, datetime as dt, hashlib, math, re, sys

csv.field_size_limit(10**8)
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data'
rows = list(csv.DictReader(open(ROOT + '/data/assembly/culture_bills.csv', encoding='utf-8-sig')))
END = {'20': '2018-12-06', '21': '2022-12-06', '22': '2025-06-30'}
OK = {'원안가결', '수정가결', '대안반영폐기'}
day = dt.date.fromisoformat

for r in rows:
    m = re.search(r' (일부개정|전부개정|폐지)법률안$', r['BILL_NAME'])
    r['종류'] = m.group(1) if m else '그밖'
    r['법'] = r['BILL_NAME'][:m.start()] if m else r['BILL_NAME']
    r['d'] = day(r['PROPOSE_DT'])
    r['걸린'] = (day(r['PROC_DT']) - r['d']).days if r['PROC_DT'] else None
    r['y'] = int(r['PROC_RESULT'] in OK and r['걸린'] is not None and r['걸린'] <= 540)

part = {a: [r for r in rows if r['AGE'] == a and r['PROPOSE_DT'] <= e] for a, e in END.items()}
train, test = part['20'] + part['21'], part['22']
base = sum(r['y'] for r in train) / len(train)


def rate(key):
    n, k = collections.Counter(), collections.Counter()
    for r in train:
        n[r[key]] += 1
        k[r[key]] += r['y']
    return lambda r: (k[r[key]] + 10 * base) / (n[r[key]] + 10)


def crowd(r):
    return sum(q['AGE'] == r['AGE'] and q['법'] == r['법'] and 0 < (r['d'] - q['d']).days <= 365 for q in rows)


def top(score, pool, share=0.2):
    k = math.ceil(len(pool) * share)
    key = lambda r: (-score(r), hashlib.sha256(('P116|' + r['BILL_NO']).encode()).hexdigest())
    s = sorted(pool, key=key)[:k]
    return sum(r['y'] for r in s), k


for name, p in [('익힘 20대', part['20']), ('익힘 21대', part['21']), ('익힘', train), ('시험', test)]:
    y = sum(r['y'] for r in p)
    print(f'{name}: {len(p)}건 반영 {y} ({y/len(p):.1%})')
print('시험 결과 갈래:', collections.Counter((r['PROC_RESULT'] or '빈칸') + ('' if r['y'] or r['PROC_RESULT'] not in OK else '(540일 넘음)') for r in test))
res = {}
for name, f in [('① 법 이름', rate('법')), ('② 붐비는 법', crowd), ('③ 종류', rate('종류'))]:
    h, k = top(f, test)
    res[name] = h / k
    print(f'{name}: {h}/{k} = {h/k:.1%}')
rand = sum(r['y'] for r in test) / len(test)
best = max(res, key=res.get)
print(f'무작위 {rand:.1%}, 가장 나은 {best} {res[best]:.1%}, 차이 {100*(res[best]-rand):.1f}%p')
print('문지기 ㄱ', res[best] - rand >= .05, 'ㄴ', sum(r['y'] for r in test) >= 60, 'ㄷ', res[best] <= .8)
lib = [r for r in test if re.search('도서관|독서', r['BILL_NAME'])]
print('도서관·독서', len(lib), '반영', sum(r['y'] for r in lib))
