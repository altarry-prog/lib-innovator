# 검증원 4 (2026-12-23 12:21) — C127-01 을 주장 문장만 보고 다시 센다.
# 쓰기: python3 code/검증_1223_1221_4.py [gov-lib-data 경로]
# ㉮ 문장대로: list.csv + 시군구-명단.csv   ㉯ 명단을 쓰지 않고 자치법규 본문에서 직접 '대출'을 찾아 센다
import csv, random, re, sys
from pathlib import Path
G = Path(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data')
L = Path(__file__).resolve().parent.parent
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))
합침 = lambda s: '전남광주통합특별시' if s.strip() in ('전라남도', '광주광역시') else s.strip()

rows = rd(G / 'data/reading-rooms/list.csv')
누리집 = {(합침(r['ctpvNm']), r['sggNm'].strip()) for r in rows if '.' in r['siteUrlAddr'].strip()}
전체 = {(합침(r['ctpvNm']), r['sggNm'].strip()) for r in rows}
print('도서관 줄', len(rows), '시군구', len(전체), '누리집 주소 있는 시군구', len(누리집), '빠진 곳', sorted(전체 - 누리집))

명단 = rd(L / '출품/시연/도서관-규칙-답하기/시군구-명단.csv')
가 = {(r['광역(합친 이름)'], r['기초']) for r in 명단 if int(r['대출이 든 볼 문서 수'] or 0) >= 1}

뺄 = '작은도서관 학교도서관 위원회 기금 장애 점자 등록'.split()
def 볼(n): return '도서관' in n and not any(w in n for w in 뺄)
나, 못찾음 = set(), []
for r in rd(G / 'data/ordinance/index.csv'):
    if not 볼(r['자치법규명']): continue
    p = G / 'data/ordinance/text' / (r['경로'] + '.md')
    if not p.exists(): 못찾음.append(r['경로']); continue
    t = p.read_text(encoding='utf-8')
    if t.startswith('---'): t = t.split('\n---', 1)[1]
    if '대출' in t: 나.add((합침(r['광역']), r['기초']))
print('본문 못 찾은 문서', len(못찾음), 못찾음[:5])

for 이름, 법 in (('㉮ 명단', 가), ('㉯ 본문에서 직접', 나)):
    m = sorted(k for k in 누리집 & 법 if k[1] != '부천시')
    s = random.Random(127).sample(m, len(m))
    print(이름, '| 법규 있는 시군구', len(법), '| 남은 곳', len(m), '| 첫 다섯', s[:5], '| 25째', s[24])
    print('   앞 25곳에 든 여덟:', [k[1] for k in s[:25] if k[1] in ('보령시','원주시','기장군','포천시','춘천시','이천시','마포구','당진시')])
    print('   누리집은 있으나 빠진 곳:', sorted(누리집 - set(m)))
print('시군구-명단과 직접 센 것의 차이', sorted(가 ^ 나))
