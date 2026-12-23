#!/usr/bin/env python3
"""C088-26 을 고친 문장대로 처음부터 다시 셈(P088_중소도시한장.py 를 쓰지 않음). 2026-12-23 10:21 S4
쓰는 법: python3 code/S4_1021_경주다시셈.py <전국도서관표준데이터 latest.csv.gz> <gov-lib-data 폴더>"""
import csv, glob, gzip, itertools, re, sys
from math import asin, cos, radians, sin, sqrt
줄 = [r for r in csv.DictReader(gzip.open(sys.argv[1], 'rt', encoding='utf-8-sig')) if r['LBRRY_SE'] == '공공도서관']
인구 = {(r['시도'], r['시군구']): int(float(r['총인구'])) for r in csv.DictReader(open(sys.argv[2] + '/data/population/by_sigungu.csv', encoding='utf-8-sig')) if r['총인구']}
묶, 줄수 = {}, {}
for r in 줄:
    k = tuple((r['RDNMADR'].split() + ['', ''])[:2])
    줄수[k] = 줄수.get(k, 0) + 1
    묶.setdefault(k, {})[r['LBRRY_NM'], r['RDNMADR']] = r  # 이름+주소가 같으면 한 관
def 쉼(s):
    s = re.split(r'국가지정공휴일|법정공휴일|공휴일', s)[0]
    if not s.strip() or '연중무휴' in s and '월' not in s or re.search(r'[첫둘셋넷]째|격주|마지막|\d주', s): return None
    return ''.join(sorted(set(re.findall('[월화수목금토일]', re.sub('요일|매주|휴관일', '', s)))))
def 평일하나(rs):
    v = [쉼(r['CLOSE_DAY']) for r in rs]
    if None in v: return None
    w = {''.join(c for c in x if c in '월화수목금') for x in v}
    return w.pop() if len(w) == 1 and len(next(iter(w))) == 1 else None
print('이름+주소로 묶어 5관 이상, 규칙에 맞는 곳')
for k, m in sorted(묶.items(), key=lambda x: -len(x[1])):
    if len(m) < 5 or not (k[1].endswith('군') or k[1].endswith('시') and 인구.get(k, 10**9) < 300000): continue
    d = 평일하나(m.values())
    if d and glob.glob(f'{sys.argv[2]}/data/ordinance/text/{k[0]}/{k[1]}/조례/*도서관*.md'): print(' ', *k, len(m), '관 /', 줄수[k], '줄', d, 인구.get(k))
G = sorted(묶['경상북도', '경주시'].values(), key=lambda r: r['LBRRY_NM']); N = [r['LBRRY_NM'] for r in G]; I = range(len(G))
P = [(radians(float(r['LATITUDE'])), radians(float(r['LONGITUDE']))) for r in G]
def 거리(i, j):
    a, b = P[i], P[j]
    return 2 * 6371 * asin(sqrt(sin((a[0]-b[0])/2)**2 + cos(a[0])*cos(b[0])*sin((a[1]-b[1])/2)**2))
쌍 = {frozenset((i, min((j for j in I if j != i), key=lambda j: 거리(i, j)))) for i in I}
외 = next(i for i in I if '외동' in N[i])
def 값(옮):
    남 = sum(len(p & 옮) in (0, 2) for p in 쌍)
    d = [min((거리(i, j) for j in I if (j in 옮) != (i in 옮)), default=None) for i in I]
    return 남, (None if None in d else (round(max(d), 2), round(sum(d) / len(d), 2)))
print([(N[i], 쉼(G[i]['CLOSE_DAY'])) for i in I]); print('쌍', len(쌍), '지금', 값(set()))
시 = [i for i in I if i != 외]
for k in (1, 2):
    print(k, '관', min((값(set(s))[1], [N[i] for i in s], 값(set(s))[0]) for s in itertools.combinations(시, k)))
def 차례(이름, 열쇠):
    옮 = set(); print(이름)
    while 값(옮)[0]:
        i = min((i for i in 시 if i not in 옮), key=lambda i: (열쇠(옮, i), N[i])); 새 = 옮 | {i}
        if 값(새)[0] >= 값(옮)[0]: print('  더 안 줄어듦', N[i]); break
        옮 = 새; print('  +', N[i], 값(옮))
차례('[고친 규칙] 옮겼을 때 남는 쌍이 가장 적은 관부터', lambda 옮, i: 값(옮 | {i})[0])
차례('[옛 글대로] 남은 쌍에 가장 많이 걸린 관부터', lambda 옮, i: -sum(i in p and len(p & 옮) in (0, 2) for p in 쌍))
