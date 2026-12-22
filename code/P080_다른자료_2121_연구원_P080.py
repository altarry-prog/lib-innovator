#!/usr/bin/env python3
"""P080 둘째 바퀴: 지자체 목록·전국 작은도서관통계·총람 공공도서관에서 문턱 둘레의 몰림.
정의: lab/board/P080/정의_2121_연구원_P080.md  (관 이름은 찍지 않는다)
원천: culture-files 9def356d, culture-standard 9632840f, gov-lib-data 3c41e54c (모두 공개)
쓰는 법: python3 code/P080_다른자료_2121_연구원_P080.py [자료 저장소들이 있는 폴더]"""
import os, re, sys
import pandas as pd
from scipy.stats import binom
뿌리 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
읽 = lambda p: pd.read_csv(os.path.join(뿌리, p), dtype=str, keep_default_na=False, encoding='utf-8-sig')
수 = lambda s: pd.to_numeric(s.str.replace(r'[^0-9.]', '', regex=True), errors='coerce')
INF = float('inf')
줄임 = {'서울특별시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천', '광주광역시': '광주', '대전광역시': '대전', '울산광역시': '울산',
       '세종특별자치시': '세종', '경기도': '경기', '강원특별자치도': '강원', '충청북도': '충북', '충청남도': '충남', '전북특별자치도': '전북', '전라남도': '전남',
       '경상북도': '경북', '경상남도': '경남', '제주특별자치도': '제주'}


def 곳(시도, 시군구):
    g = 시군구.replace('\u3000', ' ').strip().removeprefix('서울특별시 ').strip()
    if 시도 == '전남광주통합특별시':
        a = '광주' if g in ('동구', '서구', '남구', '북구', '광산구') else '전남'
    else:
        a = 줄임.get(시도, 시도)
    if a == '세종': return '세종|'
    if a == '인천': g = {'서해구': '서구', '검단구': '서구', '동구': '중구', '제물포구': '중구', '영종구': '중구'}.get(g, g)
    return a + '|' + g


def 고정(x, T, w): return int(((x >= T - w) & (x < T)).sum()), int(((x >= T) & (x < T + w)).sum())
def 비례(x, T, k): return int(((x >= T / k) & (x < T)).sum()), int(((x >= T) & (x < T * k)).sum())
def 비(ab): return ab[1] / ab[0] if ab[0] else (INF if ab[1] else 0)


def 재기(말, x, 묶음, T, 거짓, 자들):
    """자들: [(이름, 셈 함수, 너비)] 첫째가 본"""
    print(f'\n== {말}: 값 있음 {len(x)}, 문턱 아래 {int((x < T).sum())}, 딱 문턱 {int((x == T).sum())}, 가운데 {x.median():.1f}, 묶음 {묶음.nunique()}')
    조1 = True
    for 이름, f, w in 자들:
        z = {t: f(x, t, w) for t in 거짓}
        큰 = max(거짓, key=lambda t: 비(z[t]))
        참 = f(x, T, w)
        조1 &= 비(참) > 비(z[큰])
        print(f'  [{이름}] 아래/위 {참} 비 {비(참):.2f} | 거짓 최대 {비(z[큰]):.2f} (T={큰} {z[큰]})', {t: (z[t], round(비(z[t]), 2)) for t in 거짓} if 이름 == 자들[0][0] else '')
        if 이름 == 자들[0][0]:
            n = sum(참); R = 비(z[큰])
            p = 1.0 if R == INF else binom.sf(참[1] - 1, n, R / (1 + R))
    _, f, w = 자들[0]
    끝 = []
    for g in 묶음.unique():
        y = x[묶음 != g]
        끝.append((비(f(y, T, w)), max(비(f(y, t, w)) for t in 거짓), g))
    조3 = all(a > b for a, b, _ in 끝)
    print(f'  조건1 {조1} / 조건2 이항 p={p:.3g} {p < .05} / 조건3 {조3} (하나씩 뺀 비 {min(e[0] for e in 끝):.2f}~{max(e[0] for e in 끝):.2f}, 거짓 최대 {max(e[1] for e in 끝):.2f})',
          '=> ', '설명되지 않는다' if 조1 and p < .05 and 조3 else '가를 수 없었다')


면T = [49, 66, 82, 99, 132, 165, 50, 60, 70, 80, 90, 100, 120, 150]
책T = [1500, 2000, 2500, 3000, 4000, 5000, 6000, 7000, 8000, 10000]
면자 = [('5㎡', 고정, 5), ('3㎡', 고정, 3)]; 책자 = [('500권', 고정, 500), ('250권', 고정, 250)]

표 = 읽('culture-standard/data/lbrry/latest.csv.gz')
작 = 표[표.LBRRY_SE == '작은도서관']
표곳 = {곳(a, b) for a, b in zip(작.CTPRVN_NM, 작.SIGNGU_NM)}
print('표준 줄', len(표), '작은', len(작), '시군구', len(표곳))

# (가)
면목 = {'15116763': '부산|동래구', '15090273': '부산|영도구', '15138303': '경남|통영시', '15129731': '경기|가평군', '15137513': '경기|용인시', '15062405': '대전',
      '15142656': '광주|남구', '15119894': '경기|화성시', '3044643': '경기|파주시', '15074091': '경남|양산시', '15095054': '충남', '15055697': '전북'}
책목 = {k: v for k, v in 면목.items() if k not in ('15116763', '15119894', '15095054')} | {'15093866': '충남|계룡시', '15105913': '경기|하남시', '15114791': '충남|보령시'}
전북군 = {'완주', '진안', '무주', '장수', '임실', '순창', '고창', '부안'}


def 시군구(d, 뜻):
    if 뜻 == '충남': return '충남|' + d['지역'].str.strip()
    if 뜻 == '전북': return d['구 분'].str.strip().map(lambda t: '전북|' + t + ('군' if t in 전북군 else '시'))
    if 뜻 == '대전': return '대전|' + d['소 재 지'].str.split().str[1]
    return pd.Series(뜻, index=d.index)


def 모으기(목, 종류):
    out = []
    for pk, 뜻 in 목.items():
        d = 읽(f'culture-files/data/{pk}/latest.csv.gz')
        if 종류 == '면적':
            c = [c for c in d if '면적' in c and '부지' not in c] or [c for c in d if '규모' in c]
        else:
            c = [c for c in d if '장서' in c] or [c for c in d if c in ('도서', '도서(권)', '도서수', '자료수(도서)')]
        t = pd.DataFrame({'v': 수(d[c[0]]), '곳': 시군구(d, 뜻), '목록': pk})
        t = t[t.v > 0]
        print('  ', pk, 뜻, c[0], len(d), '값', len(t), '겹치지 않는 줄', int((~t.곳.isin(표곳)).sum()))
        out.append(t)
    return pd.concat(out, ignore_index=True)


for 종류, 목, T, 거, 자 in (('면적', 면목, 33, 면T, 면자), ('장서', 책목, 1000, 책T, 책자)):
    print('\n(가)', 종류)
    a = 모으기(목, 종류); b = a[~a.곳.isin(표곳)]
    print('  겹치지 않는 시군구', sorted(b.곳.unique()))
    재기(f'(가) {종류} 겹치지 않는 곳', b.v, b.목록, T, 거, 자)
    재기(f'(가) {종류} 모두', a.v, a.목록, T, 거, 자)

# (나)
n = 읽('culture-files/data/15072349/latest.csv.gz')
n['v'] = 수(n['장서수']); n['곳'] = [곳(a, b) for a, b in zip(n['행정구역'], n['시군구'])]
print('\n(나) 줄', len(n), '시군구', n.곳.nunique(), '표준 시군구 가운데 전국 자료에 없는 것', sorted(표곳 - set(n.곳)))
m = n[n.v > 0]
재기('(나) 전국 장서', m.v, m['행정구역'], 1000, 책T, 책자)
q = m[~m.곳.isin(표곳)]
재기('(나) 표준에 없는 시군구만', q.v, q['행정구역'], 1000, 책T, 책자)

# (다)
공T = [495, 661, 826, 991, 1322, 1652, 500, 600, 700, 800, 900, 1000, 1200, 1500, 2000]
공자 = [('k1.15', 비례, 1.15), ('k1.30', 비례, 1.30), ('50㎡', 고정, 50)]
c = 읽('gov-lib-data/data/chongram-lib/list.csv'); c['v'] = pd.to_numeric(c.fcar, errors='coerce')
u = c[c.lbrryFndnMnbdNm.isin(['지자체', '교육청']) & (c.v > 0)]
print('\n(다) 총람 줄', len(c), '국공립', int(c.lbrryFndnMnbdNm.isin(['지자체', '교육청']).sum()))
재기('(다) 총람 국공립 330㎡', u.v, u.sggCd.str[:2], 330, 공T, 공자)
for k, s in u.groupby('lbrryFndnMnbdNm'): print('  ', k, len(s), '330 아래', int((s.v < 330).sum()), 비례(s.v, 330, 1.15), 비례(s.v, 330, 1.3))
print('  칸별(k1.15)', [(round(330 * 1.15 ** i), int(((u.v >= 330 * 1.15 ** i) & (u.v < 330 * 1.15 ** (i + 1))).sum())) for i in range(-6, 14)])
g = 표[표.LBRRY_SE == '공공도서관'].copy(); g['nm'] = g.LBRRY_NM.str.replace(r'\s', '', regex=True); g['i'] = range(len(g))
g = g.sort_values(['REFERENCE_DATE', 'i'], ascending=[False, True]).drop_duplicates(['CTPRVN_NM', 'SIGNGU_NM', 'nm'])
g['v'] = pd.to_numeric(g.BULD_AR, errors='coerce'); print('  표준 공공 겹침 지운 뒤', len(g)); g = g[g.v > 0]
재기('(다) 견줌: 표준 공공도서관 330㎡', g.v, g.CTPRVN_NM, 330, 공T, 공자)
