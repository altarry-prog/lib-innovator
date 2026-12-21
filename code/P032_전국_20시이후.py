#!/usr/bin/env python3
"""전국 시도별 '평일 폐관 시각 > 20:00 인 공공도서관 비율' (전국도서관표준데이터, 평일 운영시간 칸 = 열람실 시간일 수 있음).
규칙: LBRRY_SE='공공도서관'. WEEKDAY_OPER_COLSE_HHMM 을 HH:MM 으로 읽어 > 20:00 이면 '20시 넘어 엶'. 00:00(=24:00 또는 빈 값 표기)·빈칸·읽기 실패는 '이상/빈칸'으로 따로 센다(분모에서 뺌).
쓰는 법: python3 -I code/P032_전국_20시이후.py <latest.csv.gz>"""
import sys, csv, gzip, collections
c = collections.defaultdict(lambda: [0, 0, 0]); bc = collections.defaultdict(lambda: [0, 0, 0])
for r in csv.DictReader(gzip.open(sys.argv[1], 'rt', encoding='utf-8-sig')):
    if r['LBRRY_SE'] != '공공도서관': continue
    s = r['WEEKDAY_OPER_COLSE_HHMM'].strip()
    try: h, m = map(int, s.split(':')[:2]); v = h * 60 + m
    except Exception: v = None
    k = 2 if (v is None or v == 0 or v > 24 * 60) else (1 if v > 1200 else 0)
    for d, key in ((c, r['CTPRVN_NM']), (c, '전국')): d[key][k] += 1
    if r['RDNMADR'].startswith('경기도 '):
        bc[r['SIGNGU_NM']][k] += 1
print('시도,20시넘어엶,20시까지,이상빈칸,비율%')
for k, (a, b, x) in sorted(c.items(), key=lambda t: -t[1][1] / max(1, t[1][0] + t[1][1])):
    print(f'{k},{b},{a},{x},{100*b/max(1,a+b):.1f}')
g = sorted(((100 * v[1] / max(1, v[0] + v[1]), k, v) for k, v in bc.items() if v[0] + v[1] >= 3), reverse=True)
print('경기 시군(3관 이상) 중 부천 순위:', [i + 1 for i, t in enumerate(g) if t[1] == '부천시'], '/', len(g), [t for t in g if t[1] == '부천시'])
