"""P117 「통계 내기 전 한 번 더」 문지기 ①② — 정의는 출품/시연/통계-내기-전/시험.md
쓰는 법: python3 code/P117_문지기.py <gov-lib-data> <총람 2023 판 csv(커밋 56124fd)> [<표준데이터 latest.csv.gz>] [--안쪽]
표준데이터(기관별 확인)로 센 수는 넘음/못 넘음만 찍는다. --안쪽 은 저장소 밖에서만 쓴다(그 수를 저장소에 옮기지 않는다).
관 이름은 어디에도 찍지 않는다."""
import csv, gzip, hashlib, io, math, re, statistics, sys, unicodedata
from collections import Counter, defaultdict

안쪽 = '--안쪽' in sys.argv
인자 = [a for a in sys.argv[1:] if not a.startswith('--')]
뿌리, 옛판 = 인자[0], 인자[1]
표준 = 인자[2] if len(인자) > 2 else None

줄임 = {'서울특별시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천', '광주광역시': '광주',
      '대전광역시': '대전', '울산광역시': '울산', '세종특별자치시': '세종', '경기도': '경기', '강원특별자치도': '강원', '강원도': '강원',
      '충청북도': '충북', '충청남도': '충남', '전북특별자치도': '전북', '전라북도': '전북', '전라남도': '전남', '경상북도': '경북',
      '경상남도': '경남', '제주특별자치도': '제주'}
def 시도(s): s = s.strip(); return 줄임.get(s, s[:2])
def 읽기(길):
    b = open(길, 'rb').read()
    if 길.endswith('.gz'): b = gzip.decompress(b)
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def 수(s):
    try: v = float(str(s).replace(',', ''))
    except ValueError: return None
    return v if v >= 10 else None
def 시군구(s):  # 일반구가 붙으면 시까지만
    s = s.strip().split(' ')[0]
    m = re.match(r'(.+?시)(.+구)$', s)
    return m.group(1) if m else s
def 이름(s, 도, 군):
    s = unicodedata.normalize('NFKC', s)
    s = re.sub(r'\(.*?\)|\[.*?\]', '', s)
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
def 표(줄들, 꼴):
    칸 = defaultdict(list)
    for r in 줄들:
        도, 군, 이, 값 = 꼴(r)
        칸[(도, 군, 이름(이, 도, 군))].append((값, r))
    return {k: v[0] for k, v in 칸.items() if len(v) == 1}
def 총람꼴(r):
    t = r['instAddr'].split()
    도 = 시도(t[0]) if t else ''
    군 = '세종시' if 도 == '세종' else (시군구(t[1]) if len(t) > 1 else '')
    return 도, 군, r['lbrryNm'], 수(r['fcar'])
def 군맞춤(도, 군): return '세종시' if 도 == '세종' else 시군구(군)

가줄, 나줄 = 읽기(뿌리 + '/data/chongram-lib/list.csv'), 읽기(옛판)
assert {r['crtrYr'] for r in 가줄} == {'2024'}, '총람 판이 다름'
가, 나이름 = 표(가줄, 총람꼴), 표(나줄, 총람꼴)
c = Counter(r['instId'] for r in 나줄 if r['instId'])
나번호 = {r['instId']: 수(r['fcar']) for r in 나줄 if r['instId'] and c[r['instId']] == 1}
다 = 표(읽기(뿌리 + '/data/building/library_building.csv'),
      lambda r: (시도(r['시도']), 군맞춤(시도(r['시도']), r['시군구']), r['이름'], 수(r['연면적㎡'])))
라 = 표([r for r in 읽기(표준)], lambda r: (시도(r['CTPRVN_NM']), 군맞춤(시도(r['CTPRVN_NM']), r['SIGNGU_NM']), r['LBRRY_NM'], 수(r['BULD_AR']))) if 표준 else {}

관 = {}
for k, (v, r) in 가.items():
    앞 = 나번호[r['instId']] if r['instId'] in 나번호 else (나이름[k][0] if k in 나이름 else None)
    관[k] = dict(가=v, 나=앞, 다=다[k][0] if k in 다 else None, 라=라[k][0] if k in 라 else None, r=r)
print('이음: 총람 2024', len(가줄), '줄, 열쇠 하나뿐', len(가), '/ 앞 해', sum(g['나'] is not None for g in 관.values()),
      '/ 대장', sum(k in 다 for k in 가), '(대장', len(다), ')')

def 갈래(x, y, z, 같=.01, 다름=.05):
    """세 값 → '셋 같음' / 0·1·2(홀로 다른 자리) / '셋 다름' / '모호'"""
    def d(p, q): return abs(p - q) / max(p, q)
    ds = [d(y, z), d(x, z), d(x, y)]  # i 를 뺀 짝
    if all(t <= 같 for t in ds): return '셋 같음'
    if any(같 < t <= 다름 for t in ds): return '모호'
    s = [t <= 같 for t in ds]
    if sum(s) == 1: return s.index(True)
    return '셋 다름' if not any(s) else '모호'

주체 = defaultdict(list)
for g in 관.values():
    if g['가']: 주체[g['r']['lbrryFndnMnbdNm']].append(math.log(g['가']))
주체 = {k: statistics.median(v) for k, v in 주체.items()}
좌석비 = {k: math.log(g['가'] / 좌) for k, g in 관.items() if g['가'] and (좌 := float(g['r']['fcltLbceCnt'] or 0)) > 0}
좌석중 = statistics.median(좌석비.values())
def 점수(k):
    g = 관[k]
    ㄱ = abs(math.log(g['가'] / g['나'])) if g['나'] else 0.0
    ㄴ = abs(math.log(g['가']) - 주체[g['r']['lbrryFndnMnbdNm']])
    ㄷ = abs(좌석비[k] - 좌석중) if k in 좌석비 else 0.0
    return {'ㄱ 앞 해': (ㄱ,), 'ㄴ 설립 주체': (ㄴ,), 'ㄷ 좌석': (ㄷ,), 'ㄹ ㄱ 다음 ㄷ': (ㄱ, ㄷ)}

def 문지기(라벨, 짜임, 싣기):
    print('\n==', 라벨)
    for 같, 다름 in ((.01, .05), (.005, .02), (.02, .10)):
        갈 = {k: 갈래(*(g[s] for s in 짜임), 같, 다름) for k, g in 관.items() if all(g[s] for s in 짜임)}
        셈 = Counter(짜임[v] + ' 홀로 다름' if isinstance(v, int) else v for v in 갈.values())
        수틀 = sum(n for t, n in 셈.items() if '홀로' in t and not t.startswith('다'))
        판정1 = 수틀 >= 100
        if 싣기 or 안쪽: print(f'[{같:.1%}/{다름:.0%}] 셋 이어짐 {len(갈)}', dict(셈), '→ 센 칸', 수틀, '①', '넘음' if 판정1 else '못 넘음')
        else: print(f'[{같:.1%}/{다름:.0%}] ①', '넘음' if 판정1 else '못 넘음', '(값 안 실음)')
        if (같, 다름) != (.01, .05): continue
        if 싣기:  # 대장이 홀로 다른 것의 결, 앞 해와 견준 변화
            대 = [k for k, v in 갈.items() if isinstance(v, int) and 짜임[v] == '다']
            print('   대장 홀로 다름', len(대), '가운데 대장이 더 큼', sum(관[k]['다'] > 관[k]['가'] for k in 대),
                  '/ 건물 고른 방법', dict(Counter(다[k][1]['건물 고른 방법'] for k in 대)), '(이어진 전체', dict(Counter(다[k][1]['건물 고른 방법'] for k in 갈)), ')')
            둘 = [g for g in 관.values() if g['가'] and g['나']]
            print('   총람 두 해가 다 있는 관', len(둘), '가운데 5% 넘게 바뀜', sum(abs(g['가'] - g['나']) / max(g['가'], g['나']) > .05 for g in 둘))
        틀림 = {k for k, v in 갈.items() if v == 0}
        표본 = [k for k, v in 갈.items() if v == '셋 같음' or (isinstance(v, int) and 짜임[v] != '다')]
        n = math.ceil(len(표본) * .05)
        몫 = {}
        for 이 in 점수(표본[0]):
            순 = sorted(표본, key=lambda k: (tuple(-t for t in 점수(k)[이]), hashlib.sha256(('P117|' + '|'.join(k)).encode()).hexdigest()))
            맞 = sum(k in 틀림 for k in 순[:n]); 몫[이] = 맞 / min(len(틀림), n) if 틀림 else float('nan')
            if 싣기 or 안쪽: print('   ②', 이, f'{맞}/{min(len(틀림), n)} = {몫[이]:.1%}', f'(표본 {len(표본)}, 가 틀림 {len(틀림)}, 짚음 {n})')
        print('   ②', '넘음(80% 미만)' if max(몫.values()) < .8 else '못 넘음(80% 이상)')
        if 싣기 or 안쪽:
            꼴 = Counter()
            for k, v in 갈.items():
                if not isinstance(v, int) or 짜임[v] == '다': continue
                x, y = 관[k][짜임[v]], 관[k]['다']; q = max(x, y) / min(x, y)
                부지 = 수(관[k]['r']['siar'])
                꼴['10·100·1000배' if any(abs(q / t - 1) <= .02 for t in (10, 100, 1000)) else '평/㎡' if abs(q / 3.3058 - 1) <= .02
                  else '부지 면적과 같음' if 짜임[v] == '가' and 부지 and abs(x / 부지 - 1) <= .01 else '2배 넘게' if q > 2 else '5%~2배'] += 1
            print('   실수 꼴(대장과 견준 배수)', dict(꼴))

문지기('정의 1: 총람 2024·총람 2023·대장', '가나다', True)
if 표준: 문지기('정의 2: 총람 2024·대장·표준데이터', '가다라', False)
