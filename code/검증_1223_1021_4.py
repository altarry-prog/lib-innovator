#!/usr/bin/env python3
"""검증원-4(12-23 10:21): C111-06 을 주장·원천 문장만 보고 처음부터 다시 셈한다.
쓰는 법: python3 code/검증_1223_1021_4.py <gov-lib-data 폴더>   (읽기만 한다)"""
import csv, glob, os, sys, datetime as dt
from collections import defaultdict, Counter
csv.field_size_limit(10**9)
D = os.path.join(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data', 'data/g2b_culture')

def rows(kind):
    for p in sorted(glob.glob(f'{D}/{kind}*.csv')):
        with open(p, encoding='utf-8-sig', newline='') as f:
            r = csv.DictReader(f); cols.setdefault(kind, r.fieldnames)
            assert cols[kind] == r.fieldnames, p
            yield from r
cols = {}
ids, first, zero = set(), {}, {}
dup = 0
for r in rows('bid'):
    if r['_id'] in ids: dup += 1; continue
    ids.add(r['_id'])
    n = r['bidNtceNo']; o = r['_id'][len(n)+1:]
    if n not in first or o < first[n][0]:
        first[n] = (o, r['dminsttCd'], ''.join(c for c in r['bidNtceNm'] if c.isalnum()), r['bidNtceDt'])
    if r['_id'].endswith('-000'): zero[n] = r
res = defaultdict(list)
for r in rows('result'):
    res[r['bidNtceNo']].append((r['_id'], r['progrsDivCdNm'], r['opengDt'], r['rbidNo'], r['bidClsfcNo']))
print('공고 줄', len(ids), '겹친 _id', dup, '000 줄', len(zero), '결과 번호', len(res),
      '결과 여러 줄인 번호', sum(len(v) > 1 for v in res.values()))
day = lambda s: dt.date.fromisoformat(s[:10])
grp = defaultdict(list)
for n, (o, c, nm, d) in first.items():
    if d.strip(): grp[c, nm].append((d, n))

def earlier(n, r):
    k = (r['dminsttCd'], ''.join(c for c in r['bidNtceNm'] if c.isalnum()))
    me = r['bidNtceDt']
    return any(m != n and d < me and (day(me) - day(d)).days <= 180 for d, m in grp[k])

base = {}
for n, r in zero.items():
    if r['ntceKindNm'] != '등록공고' or r['reNtceYn'] != 'N' or r['befBidBbancNo'].strip(): continue
    if any(w in r['bidNtceNm'] for w in ('재공고', '재입찰', '재공모')): continue
    if r['bidMethdNm'].startswith('전자시담') or r['sucsfbidMthdNm'].startswith('수의시담'): continue
    if not r['bidNtceDt'].strip() or earlier(n, r): continue
    if n in res: base[n] = r

def pick(rule):
    out = {}
    for n, r in base.items():
        v = sorted(x for x in res[n] if x[1] in ('유찰', '개찰완료'))
        if not v: continue
        x = {'첫': v[0], '끝': v[-1]}.get(rule)
        y = any(t[1] == '유찰' for t in v) if rule == '하나라도' else all(t[1] == '유찰' for t in v) if rule == '모두' else x[1] == '유찰'
        od = max(t[2] for t in v) if x is None else x[2]
        out[n] = (y, od)
    return out
E22 = '2022-12-31 99'
for rule in ('첫', '끝', '하나라도', '모두'):
    p = pick(rule)
    a = [n for n, (y, od) in p.items() if zero[n]['bidNtceDt'] <= E22 and od[:10] <= '2022-12-31' and od.strip()]
    b = [n for n in p if zero[n]['bidNtceDt'] >= '2023']
    print(rule, '익히는 몫', len(a), sum(p[n][0] for n in a), '시험 몫', len(b), sum(p[n][0] for n in b))
    if rule == '첫': Y = {n: p[n][0] for n in a}

G = defaultdict(list)
for n in Y:
    r = zero[n]; G['전체'].append(n)
    G[r['bidMethdNm'], r['prearngPrceDcsnMthdNm'], r['srvceDivNm']].append(n)
print('무리(전체 빼고)', len(G) - 1, '칸', len(cols['bid']), '100건 이상 무리', sum(len(v) >= 100 for v in G.values()) - 1)
out = []
for g, ns in G.items():
    for c in cols['bid']:
        e = [Y[n] for n in ns if not zero[n][c].strip()]; f = [Y[n] for n in ns if zero[n][c].strip()]
        if len(e) >= 100 and len(f) >= 100:
            out.append((abs(sum(e)/len(e) - sum(f)/len(f))*100, c, g, sum(e), len(e), sum(f), len(f)))
out.sort(key=lambda x: -x[0])
print('잴 수 있던 (칸,무리)', len(out), '칸', len({x[1] for x in out}), '전체에서 잰 칸', sum(x[2] == '전체' for x in out),
      '무리에서 잰 칸', len({x[1] for x in out if x[2] != '전체'}))
print('50%p 이상:'); [print('  %.2f' % x[0], *x[1:]) for x in out if x[0] >= 50]
print('차례 앞 12:'); [print('  %.2f' % x[0], *x[1:]) for x in out[:12]]
t = [x for x in out if x[2] == '전체']
print('전체 앞 5:'); [print('  %.2f' % x[0], *x[1:]) for x in t[:5]]
print('전체 techAbltEvlRt:'); [print('  %.2f' % x[0], *x[1:]) for x in t if x[1] in ('techAbltEvlRt', 'bidPrceEvlRt')]
