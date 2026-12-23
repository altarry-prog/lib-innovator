"""P122 「편의시설 다시 볼 곳」 문지기 — 정의는 출품/시연/편의시설-다시-볼-곳/시험.md
쓰는 법: python3 code/P122_문지기.py <gov-lib-data>
관 이름은 찍지 않는다(집계 수만)."""
import csv, re, statistics, sys, unicodedata
from collections import Counter, defaultdict
csv.field_size_limit(10**9)
뿌리 = sys.argv[1] + '/data/'
줄임 = {'서울특별시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천', '광주광역시': '광주',
      '대전광역시': '대전', '울산광역시': '울산', '세종특별자치시': '세종', '경기도': '경기', '강원특별자치도': '강원', '강원도': '강원',
      '충청북도': '충북', '충청남도': '충남', '전북특별자치도': '전북', '전라북도': '전북', '전라남도': '전남', '경상북도': '경북',
      '경상남도': '경남', '제주특별자치도': '제주'}
다섯 = ['접근로', '주차', '높이차이', '문', '화장실']
def 읽기(p): return csv.DictReader(open(뿌리 + p, encoding='utf-8-sig'))
def 시도(s): s = s.strip(); return 줄임.get(s, s[:2])
def 시군구(도, s):
    if 도 == '세종': return '세종시'
    s = (s.strip().split(' ') or [''])[0]
    m = re.match(r'(.+?시)(.+구)$', s)
    return m.group(1) if m else s
def 이름(s, 도, 군):  # P117_문지기.py 와 같음
    s = re.sub(r'\(.*?\)|\[.*?\]', '', unicodedata.normalize('NFKC', s))
    s = ''.join(c for c in s if c.isalnum())
    앞말 = [k for k, v in 줄임.items() if v == 도] + [군, '시립', '구립', '군립', '도립']
    if len(군) > 2: 앞말.append(군[:-1])
    앞말 += [도 + '시', 도 + '도']
    바뀜 = True
    while 바뀜:
        바뀜 = False
        for p in 앞말:
            if p and s.startswith(p) and len(s) - len(p) >= 4: s, 바뀜 = s[len(p):], True
        for p in ('시립', '구립', '군립', '도립', '립'):
            if s.startswith(p) and len(s) - len(p) >= 3: s, 바뀜 = s[len(p):], True
    return s
def 수(s):
    try: v = float(str(s).replace(',', ''))
    except ValueError: return None
    return v if v >= 10 else None
def 칸들(s):
    out = set()
    for w in s.split(','):
        w = w.replace(' ', '')
        for k, p in (('접근로', '접근로'), ('주차', '주차구역'), ('높이차이', '높이차이'), ('화장실', '화장실'), ('승강기', '승강기'), ('안내', '안내설비')):
            if p in w: out.add(k)
        if w in ('주출입구(문)', '주출입문'): out.add('문')
    return out
def 표(줄, 꼴):
    d = defaultdict(list)
    for r in 줄:
        도, 군, 이 = 꼴(r); d[(도, 군, 이름(이, 도, 군))].append(r)
    return d
def 총람꼴(r):
    t = r['instAddr'].split(); 도 = 시도(t[0]) if t else ''
    return 도, 시군구(도, t[1] if len(t) > 1 else ''), r['lbrryNm']
def 보통꼴(칸): return lambda r: (시도(r['시도']), 시군구(시도(r['시도']), r['시군구']), r[칸])

기록줄 = list(읽기('access_facility/library.csv'))
받음 = [r for r in 기록줄 if r['기구표확인']]
print('기록', len(기록줄), '기구표 받음', len(받음), '시도', len({r['시도'] for r in 받음}))
print('받은 곳의 시도', dict(Counter(r['시도'] for r in 받음)))
기록 = 표(받음, 보통꼴('시설명')); 총 = 표(읽기('chongram-lib/list.csv'), 총람꼴); 대 = 표(읽기('building/library_building.csv'), 보통꼴('이름'))
관 = {}
for k, v in 기록.items():
    if len(v) == 1 and len(총.get(k, [])) == 1:
        b = 대[k][0] if len(대.get(k, [])) == 1 else None
        관[k] = dict(칸=칸들(v[0]['기구표']), 면적=(수(b['연면적㎡']) if b else None) or 수(총[k][0]['fcar']), 대장=bool(b), 해=수(b['사용승인연도']) if b else None)
두줄 = [v for v in 기록.values() if len(v) > 1]
print('같은 열쇠로 두 번 넘게 적힌 곳', len(두줄), '그 가운데 칸이 서로 다른 곳', sum(len({frozenset(칸들(r['기구표'])) for r in v}) > 1 for v in 두줄))
큰 = {k: g for k, g in 관.items() if g['면적'] and g['면적'] >= 1000}
def 빈(g): return [c for c in 다섯 if c not in g['칸']]
for 라벨, 무리 in (('이어진 관', 관), ('큰 곳', 큰)):
    n = Counter(c for g in 무리.values() for c in 빈(g))
    print(라벨, len(무리), '(대장', sum(g['대장'] for g in 무리.values()), ') 다섯 칸', 5 * len(무리), '기록에 없음', sum(n.values()), dict(n),
          '/ 하나라도 빈 관', sum(bool(빈(g)) for g in 무리.values()), '/ 관마다 빈칸 수', sorted(Counter(len(빈(g)) for g in 무리.values()).items()),
          '/ 승강기 기록 없음', sum('승강기' not in g['칸'] for g in 무리.values()))

# 정답 대신: 계약 이름. 계약 기관 이름·주소에 시군구가 들어 있고 계약 이름에 관 이름(다듬은 것)이 들어 있을 때만 잇는다
def 글(s): return ''.join(c for c in unicodedata.normalize('NFKC', s) if c.isalnum())
import glob, os
계약 = {}
for f in sorted(glob.glob(뿌리 + 'g2b_culture/contract*.csv')) + [뿌리 + 'g2b_culture/works.csv']:
    for r in csv.DictReader(open(f, encoding='utf-8-sig')):
        n = r.get('cntrctNm') or r.get('cnstwkNm') or ''
        if '도서관' in n: 계약[(os.path.basename(f)[:5], r['_id'])] = (글(n), 글(r.get('cntrctInsttNm', '')), r.get('cntrctDate', ''))
print('이름에 도서관이 든 계약', len(계약))
있음말 = re.compile(r'(승강기|엘리베이터|엘레베이터).*(유지|보수|관리|점검|교체|수리)')
덤 = re.compile(r'덤웨이터|화물|도서용')
공사말 = {'승강기 설치·증설': re.compile(r'(승강기|엘리베이터|엘레베이터).*(설치|증설|신설)'), '화장실': re.compile(r'장애인.*화장실'), '경사로': re.compile(r'경사로'), '편의시설': re.compile(r'(장애인|편의)시설|장애인편의|무장애|배리어프리')}
print('승강기 돌봄 계약', sum(bool(있음말.search(n) and not 덤.search(n)) for n, _, _ in 계약.values()), {k: sum(bool(p.search(n)) for n, _, _ in 계약.values()) for k, p in 공사말.items()})
def 앞맞음(n, 이, 끝말):  # 관 이름 바로 앞이 처음·한글 아닌 글자·지역 이름·'립'·'년'·'교육청' 이어야 함(장안어린이도서관을 어린이도서관으로 잘못 잇지 않게)
    i = n.find(이)
    while i >= 0:
        앞 = n[:i]
        if not 앞 or not re.match('[가-힣]', 앞[-1]) or 앞.endswith(끝말): return True
        i = n.find(이, i + 1)
    return False
def 찾기(k, p):
    도, 군, 이 = k; 고장 = 글(군[:-1] if len(군) > 2 else 군)
    if 이.startswith('도서관'): return []
    끝말 = tuple({글(군), 고장, 도, 도 + '시', 도 + '도', *[x for x, y in 줄임.items() if y == 도], '교육청', '립', '년', '년도'})
    return [d for n, 기, d in 계약.values() if p.search(n) and not 덤.search(n) and (고장 in 기 or 고장 in n) and 앞맞음(n, 이, 끝말)]
증거 = {k: 찾기(k, 있음말) for k in 관}
있다 = [k for k in 관 if 증거[k]]
print('계약으로 승강기가 있다고 볼 곳', len(있다), '그 가운데 기록에 승강기 없음', sum('승강기' not in 관[k]['칸'] for k in 있다))
for a, p in 공사말.items():
    ks = [k for k in 관 if 찾기(k, p)]
    print('공사·용역 이름:', a, len(ks))

# --- 여기부터는 문지기 결과를 본 뒤에 더 센 것(선에 쓰지 않음) ---
모두 = [c for r in 받음 for c in 다섯 if c not in 칸들(r['기구표'])]
print('[뒤에 셈] 받은 300곳 모두(작은도서관·다른 시설 포함) 빈칸', len(모두), dict(Counter(모두)))
print('[뒤에 셈] 큰 곳 한 관에 빈칸', round(sum(len(빈(g)) for g in 큰.values()) / len(큰), 3), '/ 총람 1,000㎡ 이상', sum((수(r['fcar']) or 0) >= 1000 for r in 읽기('chongram-lib/list.csv')))
온 = 표(기록줄, 보통꼴('시설명')); 안받은 = {'광주', '전남'}
열 = [k for k, v in 총.items() if len(v) == 1 and k[0] not in 안받은]
없 = [k for k in 열 if k not in 온]
큰열 = [k for k in 열 if (수(총[k][0]['fcar']) or 0) >= 1000]
print('[뒤에 셈] 목록을 다 받은 15개 시도의 총람 관(열쇠 하나뿐)', len(열), '가운데 편의시설 목록에서 같은 이름을 못 찾음', len(없), '/ 1,000㎡ 이상', len(큰열), '가운데', sum(k not in 온 for k in 큰열))
