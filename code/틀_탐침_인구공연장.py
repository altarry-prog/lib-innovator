#!/usr/bin/env python3
"""탐침 '인구-공연장-잇기' 꾸러미와 정답 열쇠. 길 1: 이름·주소로 이음 / 길 2: 행정기관코드·개방자치단체코드로 이음.
쓰기: python3 code/틀_탐침_인구공연장.py <gov-lib-data 경로>
"""
import collections, csv, pathlib, re, sys
S = pathlib.Path(sys.argv[1]) / 'data'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'model/시험/탐침/인구-공연장-잇기'
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))
P22, P26 = rd(S/'population/by_sigungu_202212.csv'), rd(S/'population/by_sigungu.csv')
HALL, CINE = rd(S/'localdata-performance_halls/list.csv'), rd(S/'localdata-movie_theaters/list.csv')
새이름 = {'전라북도': '전북특별자치도', '강원도': '강원특별자치도', '광주광역시': '전남광주통합특별시', '전라남도': '전남광주통합특별시'}
시도들 = {x['시도'] for x in P26} | set(새이름)
뺄문항 = {8, 13}  # 첫 계산(2026-12-23)에서 두 길이 달랐던 문항. 까닭을 찾은 뒤에도 되살리지 않는다
일반구시 = {x['시군구'].split()[0] for x in P26 if ' ' in x['시군구']}

def 자름(a):
    """주소는 시·군·구(일반구)까지만 남긴다"""
    t = a.split()
    if not t or t[0] not in 시도들: return ''
    if t[0] == '세종특별자치시': return t[0]
    n = 3 if len(t) > 2 and t[1] in 일반구시 and t[2].endswith('구') else 2
    return ' '.join(t[:n])

def 꾸러미():
    k = OUT/'꾸러미'
    for P, n in ((P22, '인구_202212.csv'), (P26, '인구_202610.csv')):
        cols = ['시도', '시군구', '행정기관코드', '총인구'] + [f'{s}{a}AgeNmprCnt' for s in ('male', 'feml') for a in range(0, 101, 10)]
        with open(k/n, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, cols, extrasaction='ignore'); w.writeheader(); w.writerows(P)
    for R, n in ((HALL, '공연장.csv'), (CINE, '영화상영관.csv')):
        with open(k/n, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f); w.writerow(['관리번호', '개방자치단체코드', '도로명주소(시군구까지)', '지번주소(시군구까지)', '인허가일자', '영업상태', '상세영업상태', '폐업일자'])
            for x in R: w.writerow([x['MNG_NO'], x['OPN_ATMY_GRP_CD'], 자름(x['ROAD_NM_ADDR']), 자름(x['LOTNO_ADDR']), x['LCPMT_YMD'], x['SALS_STTS_NM'], x['DTL_SALS_STTS_NM'], x['CLSBIZ_YMD']])

영업 = lambda x: x['SALS_STTS_NM'] == '영업/정상'
노인 = lambda x: sum(int(x[f'{s}{a}AgeNmprCnt'] or 0) for s in ('male', 'feml') for a in (70, 80, 90, 100))

def 표1():
    """길 1: 이름으로. 일반구 줄은 시군구 칸에 빈칸이 든 줄"""
    f = lambda P: {(x['시도'], x['시군구']): (int(x['총인구']), 노인(x)) for x in P if ' ' not in x['시군구']}
    a, b = f(P22), f(P26)
    def reg(x):
        t = (자름(x['ROAD_NM_ADDR']) or 자름(x['LOTNO_ADDR'])).split()
        return None if not t else (새이름.get(t[0], t[0]), t[1] if len(t) > 1 else '')
    def 옛(k):
        s, g = k
        if s == '전남광주통합특별시':
            c = [q for q in a if q[0] in ('광주광역시', '전라남도') and q[1] == g]; assert len(c) == 1, k; return c[0]
        if g == '군위군': return ('경상북도', g)
        return k if k in a else None
    짝 = {k: a[옛(k)][0] for k in b if 옛(k)}
    cnt = lambda R: collections.Counter(reg(x) for x in R if 영업(x))
    return {k: v[0] for k, v in b.items()}, {k: v[1] for k, v in b.items()}, 짝, cnt(HALL), cnt(CINE), sum(v[0] for v in a.values()), a

def 표2():
    """길 2: 코드로. 일반구 = 다섯 자리 코드가 0으로 끝나지 않고 앞 넷+0 이 '시'로 있는 줄. 시설은 기관코드의 가장 많은 주소로"""
    def f(P):
        c = {x['행정기관코드'][:5]: x for x in P}
        return {k: x for k, x in c.items() if not (k[-1] != '0' and k[:4]+'0' in c and c[k[:4]+'0']['시군구'].endswith('시'))}
    a, b = f(P22), f(P26)
    nm = {k: (x['시도'], x['시군구']) for k, x in b.items()}
    합 = lambda x: sum(int(v or 0) for q, v in x.items() if re.fullmatch(r'(male|feml)\d+AgeNmprCnt', q))
    옛이름 = {(x['시도'][:2], x['시군구']): k for k, x in a.items()}
    짝 = {}
    for k, x in b.items():
        옛코드 = {'51': '42', '52': '45'}.get(k[:2], k[:2]) + k[2:]  # 강원·전북은 2022-12 표에 옛 코드
        if 옛코드 in a and a[옛코드]['시군구'] == x['시군구']: o = 옛코드
        elif k in a and a[k]['시군구'] == x['시군구']: o = k
        elif k[:2] == '12': o = 옛이름.get(('광주', x['시군구'])) or 옛이름.get(('전라', x['시군구']))
        elif x['시군구'] == '군위군': o = '47720'
        else: o = None
        if o: 짝[nm[k]] = 합(a[o])
    m = collections.defaultdict(collections.Counter)
    for x in HALL + CINE:
        for c in ('LOTNO_ADDR', 'ROAD_NM_ADDR'):
            if 자름(x[c]):
                t = (자름(x[c]).split() + [''])[:2]; m[x['OPN_ATMY_GRP_CD']][(새이름.get(t[0], t[0]), t[1])] += 1
    g = {c: v.most_common(1)[0][0] for c, v in m.items()}
    cnt = lambda R: collections.Counter(g.get(x['OPN_ATMY_GRP_CD']) for x in R if 영업(x))
    return {nm[k]: 합(x) for k, x in b.items()}, {nm[k]: 노인(x) for k, x in b.items()}, 짝, cnt(HALL), cnt(CINE), sum(합(x) for x in a.values()), {(x['시도'], x['시군구']): (합(x),) for x in a.values()}

def 답(t):
    pop, old, 짝, H, C, 옛합, a = t
    s = lambda f: sum(v for k, v in pop.items() if f(k)); 이름 = lambda k: ' '.join(k).strip()
    증 = {k: (pop[k] - 짝[k]) / 짝[k] for k in 짝}
    밀 = {k: H[k] / pop[k] * 1e5 for k in pop}
    무 = [k for k in pop if not H[k]]; 무영 = [k for k in pop if not C[k]]; 둘 = [k for k in 무 if not C[k]]
    인 = lambda *n: sum(a[('인천광역시', x)][0] for x in n)
    r = sorted(밀, key=밀.get, reverse=True); 큰 = [k for k in pop if pop[k] >= 500000]; 작 = min(큰, key=밀.get)
    return {1: s(lambda k: 1), 2: len(pop), 3: sum(v < 100000 for v in pop.values()), 4: 옛합,
        5: s(lambda k: k[0] == '전남광주통합특별시') - sum(v[0] for k, v in a.items() if k[0] in ('광주광역시', '전라남도')),
        6: s(lambda k: k[0] == '대구광역시') - sum(v[0] for k, v in a.items() if k[0] == '대구광역시' or k[1] == '군위군'),
        7: s(lambda k: k[0] == '인천광역시' and k[1] in ('제물포구', '영종구', '서해구', '검단구')) - 인('중구', '동구', '서구'),
        8: f'{len(증)} / {sum(v > 0 for v in 증.values())}', 9: f'{이름(min(증, key=증.get))} / {min(증.values())*100:.1f}%',
        10: sum(old[k] / pop[k] >= .3 for k in pop), 11: sum(H.values()), 12: len(무), 13: len(무영), 14: len(둘), 15: sum(pop[k] for k in 둘),
        16: f'{이름(r[1])} / {밀[r[1]]:.2f}', 17: f'{이름(작)} / {밀[작]:.2f}', 18: sum(H[k] for k in pop if k[1] in 일반구시),
        19: sum(영업(x) and '2023' <= x['LCPMT_YMD'][:4] <= '2025' for x in HALL),
        20: sum(1 for k in 증 if 증[k] < 0 and not H[k] and not C[k])}

if __name__ == '__main__':
    꾸러미(); A, B = 답(표1()), 답(표2())
    with open(OUT/'열쇠/정답.csv', 'w', encoding='utf-8', newline='') as f, open(OUT/'열쇠/뺀문항.csv', 'w', encoding='utf-8', newline='') as h:
        w, v = csv.writer(f), csv.writer(h); w.writerow(['문항', '정답', '길1', '길2']); v.writerow(['만들 때 번호', '길1', '길2']); n = 0
        for q in A:
            if q in 뺄문항 or A[q] != B[q]: v.writerow([q, A[q], B[q]]); print('뺌', q, A[q], B[q]); continue
            n += 1; w.writerow([n, B[q], A[q], B[q]]); print(n, B[q])
    for t in (표1(), 표2()): print('못 붙인 영업 줄', t[3][None], t[4][None], '인구 표에 없는 곳', [k for k in t[3]|t[4] if k not in t[0]])
