#!/usr/bin/env python3
"""P017 — gpt 검증(2026-12-22 09시)과 값이 다른 곳을 가른다 (2026-12-22 09:21, 연구원)
  python3 code/P017_gpt값맞춤_0921.py <자료 저장소들이 든 폴더>
 ① C017-16 답 파일의 칸별 채운 수 ② C017-18 학교 잇기를 줄로 셈/학교코드 하나씩 셈 ③ C017-21 '넣음'만/'넣음+뺌'
학교코드 하나씩: gg(시군구 자료)와 schoollib(초등) 모두 학교코드마다 (책 수, 학생 수) 짝의 묶음을 만들고, 두 쪽에 다 있는 코드 가운데
  두 쪽 짝이 하나라도 같으면 '같음'. 한 코드에 서로 다른 짝이 있는지도 센다.
"""
import collections, csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P017_칸색인 as K  # noqa: E402
뿌리 = sys.argv[1]
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def 읽(p): return list(csv.DictReader(open(p, encoding='utf-8-sig')))
r = 읽(os.path.join(L, 'lab/board/P017/시험3단계_눈가림_답_v3_0121.csv'))
print('① 줄', len(r), {k: sum(bool((x[k] or '').strip()) for x in r) for k in r[0]})
빈 = collections.Counter(x['판정'] for x in r if not x['경로'].strip()); print('   경로 빈칸의 판정', 빈)
G = os.path.join(뿌리, 'gov-lib-data/data')
gg = 읽(os.path.join(G, 'gg/Schoollibrrydatahold/list.csv'))
def 묶(rows, 코드, a, b):
    d = collections.defaultdict(list)
    for x in rows: d[x[코드]].append((x[a].strip().replace(',', ''), x[b].strip().replace(',', '')))
    return d
for 알, 해 in ((2024, 2024), (2025, 2025), (2024, 2023)):
    s = 묶(읽(os.path.join(G, f'schoollib/{알}/초등_자료보유.csv')), 'SCHUL_CODE', 'GNRL_BOKS_FGR', 'PBAN_YR_ALL_STDNT_FGR')
    g = 묶([x for x in gg if x['STD_YY'] == str(해)], 'INFO_PBLNTF_SCHOOL_CD', 'BOOK_DATA_CNT', 'ALL_STDNT_CNT')
    c = set(s) & set(g)
    print(f'② schoollib {알} ↔ STD_YY {해}: 고유 코드', len(c), '같음', sum(bool(set(s[k]) & set(g[k])) for k in c),
          '| gg 줄로', sum(len(g[k]) for k in c), '같음', sum(z in s[k] for k in c for z in g[k]),
          '| 줄이 둘 이상인 코드 gg', sum(len(g[k]) > 1 for k in c), 'schoollib', sum(len(s[k]) > 1 for k in c),
          '| 짝이 서로 다른 코드', sum(len(set(g[k])) > 1 for k in c), sum(len(set(s[k])) > 1 for k in c))
표 = K.만들기(뿌리); 앎 = [x for x in 표 if x['칸']]
넣 = [x for x in 앎 if any(K.넣음.search(re.sub(r'\s+', '', k)) for k in x['칸'])]
둘 = [x for x in 앎 if x['시각']]
for 이름, S in (("'넣음'만", 넣), ("'넣음'에 걸리고 '뺌'에 안 걸림", 둘)):
    print('③', 이름, len(S), '제목에 없음', sum(not x['제목'] for x in S))
