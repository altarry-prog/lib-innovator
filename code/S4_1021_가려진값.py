#!/usr/bin/env python3
"""C100-03·04, C110-04 를 문장의 정의만으로 다시 셈(P100_바닥선.py·P110_꾸러미.py 를 쓰지 않음). 2026-12-23 10:21 S4
쓰는 법: python3 code/S4_1021_가려진값.py <gov-lib-data> <lbrry latest.csv.gz> <by_sigungu.csv C110 판> <비공개 묶음 셋을 푼 폴더> [--값]
기본은 맞음/아님만 찍는다. --값 은 수를 화면에 찍는다: 국가도서관통계의 이용조건이 "확인 필요"라 그 수를 저장소 글에 옮기지 않는다."""
import csv, glob, gzip, os, re, sys
from collections import defaultdict
csv.field_size_limit(10**9)
A = [a for a in sys.argv[1:] if a != '--값']; 보임 = '--값' in sys.argv
G, 표준, 통합, 원 = A[:4]
def 읽(p): return csv.DictReader(gzip.open(p, 'rt', encoding='utf-8-sig') if p.endswith('.gz') else open(p, encoding='utf-8-sig'))
시도 = dict(zip('서울특별시 부산광역시 대구광역시 인천광역시 광주광역시 대전광역시 울산광역시 세종특별자치시 경기도 강원도 강원특별자치도 충청북도 충청남도 전라북도 전북특별자치도 전라남도 경상북도 경상남도 제주특별자치도'.split(),
              '서울 부산 대구 인천 광주 대전 울산 세종 경기 강원 강원 충북 충남 전북 전북 전남 경북 경남 제주'.split()))
합 = '전남광주통합특별시'; 광주구 = set('동구 서구 남구 북구 광산구'.split())
def 짧(s, g): return ('광주' if g in 광주구 else '전남') if s == 합 else 시도.get(s, s)
꼴 = lambda g: re.fullmatch('[가-힣]+[시군구]', g) and g not in 시도 and g != 합
def 결론(말, 참): print('  ', '맞음' if 참 else '아님', '—', 말)

# ---- C100
이름 = set()
for r in 읽(표준):
    if r['LBRRY_SE'] == '공공도서관':
        g = (r['SIGNGU_NM'].split() or [''])[0]; s = 짧(r['CTPRVN_NM'], g)
        if s == '세종': g = '세종시'
        if 꼴(g) and g != '깅화군': 이름.add((s, g))
있 = {g for _, g in 이름}; 더 = set('중구 동구 서구 남구 북구 강서구 고성군'.split())
for r in 읽(G + '/data/unified/by_sigungu.csv'):
    s, g, c = r['시도'], r['시군구'], r['시군구코드']
    if re.fullmatch(r'\d{4}0', c) and 꼴(g) and (s in 시도 or s == 합) and (g not in 있 or g in 더): 이름.add((짧(s, g), g))
이름.add(('세종', '세종시'))
def 묶(k):
    if k[0] == '인천': return ('인천', {'중구': 1, '동구': 1, '제물포구': 1, '영종구': 1, '서구': 2, '서해구': 2, '검단구': 2}.get(k[1], k[1]))
    return k
곳 = defaultdict(set)
for s, g in 이름: 곳[g].add(s)
찾 = re.compile('(?<![가-힣])(?:' + '|'.join(sorted(곳, key=len, reverse=True)) + ')')
def 뽑(t):
    s있 = {v for k, v in 시도.items() if k in t} | ({'광주', '전남'} if 합 in t else set())
    for g in 찾.findall(t):
        c = 곳[g] & s있 if s있 or len(곳[g]) > 1 else 곳[g]
        if len(c) == 1: return 묶((next(iter(c)), g))
정 = set()
for r in 읽(glob.glob(원 + '/**/facilities.csv', recursive=True)[0]):
    if r['실적연도'] == '2025' and r['개관년도'] in ('2023', '2024', '2025') and r['설립주체'] != '사립':
        g = (r['시군구'].split() or [''])[0]; s = 짧(r['시도'].strip(), g); 정.add(묶((s, '세종시' if s == '세종' else g)))
가, 나 = set(), set()
for r in 읽(G + '/data/g2b_culture/works.csv'):
    n = r['cnstwkNm']
    if not r['cntrctDate'] or r['cntrctDate'] > '2022-12-31' or not ('건립' in n or '신축' in n): continue
    수 = ' '.join(x.split('^')[2] for x in re.findall(r'\[([^\]]*)\]', r['dminsttList']) if x.count('^') >= 2)
    k = 뽑(수) or 뽑(r['cntrctInsttNm']) or 뽑(n)
    if not k: continue
    가.add(k)
    if r['ttalCcmpltDate'] > '2022-12-31' and not re.search('작은도서관|학교|대학', re.sub(r'\s', '', n + 수)): 나.add(k)
모 = {묶(k) for k in 이름}
f = lambda P: (len(P & 정) / len(P), len(P & 정) / len(정))
print('C100 짚은 시군구 수(공개): 나', len(나), '가', len(가), '모두', len(모))
결론('맞게 짚음: 나 > 가 > 모두', f(나)[0] > f(가)[0] > f(모)[0]); 결론('찾음: 모두 > 가 > 나', f(모)[1] > f(가)[1] > f(나)[1])
결론('정답 시군구가 모두 이름표 안', 정 <= 모)
if 보임: print('   [값] 정답', len(정), {n: (len(P & 정), round(f(P)[0]*100, 1), round(f(P)[1]*100, 1)) for n, P in (('나', 나), ('가', 가), ('모두', 모))})

# ---- C110
칸 = {('libsta', '공공도서관 수(국가도서관통계)', '2025년 실적'): 0, ('facility_space', '공공도서관(총람) 수', '2023년'): 1, ('library_facility', '공공도서관 수', '2025년 실적'): 2}
v = defaultdict(lambda: [[], [], []]); nm = {}
for r in 읽(통합):
    i = 칸.get((r['자료id'], r['항목'], r['기준일']))
    if i is not None and r['시군구코드']: v[r['시군구코드']][i].append(float(r['값'])); nm[r['시군구코드']] = (r['시도'], r['시군구'])
온 = [c for c in v if all(len(x) == 1 for x in v[c])]; 갈 = [c for c in 온 if len({x[0] for x in v[c]}) > 1]
print('C110 견준', len(온), '갈림', len(갈))
def 셈(잇기):
    표 = {}
    for y in ('2023', '2025'):
        표[y] = {r['도서관코드']: (r['지역'][:2] + '-' + r['시군구'].split(' ')[0], r['구분']) for r in 읽(glob.glob(f'{원}/**/{y}_원자료_분석용.csv.gz', recursive=True)[0]) if r['도서관코드']}
    파 = {os.path.basename(p)[:-4]: {r['libCode'] for r in 읽(p)} for p in glob.glob(f'{원}/**/data/libsta/2025/*.csv', recursive=True)}
    걸 = []
    for c in 갈:
        k = 짧(*nm[c]) + '-' + nm[c][1].split(' ')[0]
        t = lambda y, k=k: {x for x, (q, _) in 표[y].items() if q == k or 잇기 and ((k, q) == ('인천-서해구', '인천-서구') or k[:2] == q[:2] == '세종')}
        F = 파.get('세종-' if 잇기 and k[:2] == '세종' else k, set()); T = t('2025'); 빠 = T - F
        어 = {x for x in 빠 if '어린이' in 표['2025'][x][1]}
        걸.append((k, ''.join(n for n, b in (('1', len(T) != len(t('2023'))), ('2', 어), ('3', 빠 - 어), ('4', F - T)) if b)))
    return 걸
R = {b: 셈(b) for b in (True, False)}
for b, z in R.items():
    print(' 세종·서해구', '이어 줌(문장의 정의)' if b else '이름 그대로(민감도)')
    n1, a1, a2 = sum(x == '1' for _, x in z), sum('1' in x for _, x in z), sum('2' in x for _, x in z); 없 = sum(x == '' for _, x in z)
    결론('①만 걸린 곳은 갈린 곳의 80% 에 못 미침', n1 < .8 * len(z))
    결론('②가 걸린 곳 > ①이 걸린 곳 > ①만 걸린 곳', a2 > a1 > n1)
    if 보임: print('   [값]', n1, a1, a2, 없)
if 보임: print('   [갈리는 곳]', [(a, b) for a, b in zip(*R.values()) if a != b])
