#!/usr/bin/env python3
"""불일치·정의 모자란 주장을 고쳐 내려고 다시 센 것 (2026-12-23 13:21, M3).
앞 코드(P122_문지기.py·P125_문지기.py·S4_1021_가려진값.py)를 부르지 않고, 새 주장 문장에 적은 규칙만으로 새로 짰다.
다만 앞 코드와 검증 글을 읽은 뒤에 짰으므로 '모르고 다시 센 것'은 아니다.
쓰는 법: python3 -I code/M3_고침_1223_1321.py <gov-lib-data> [122 | 125 | 100 <표준데이터 latest.csv.gz> [facilities.csv]]
C100 은 이용조건 때문에 견준 결론의 맞음/아님만 찍는다(값은 안 찍는다). 관 이름도 찍지 않는다."""
import csv, glob, gzip, os, random, re, sys, unicodedata
from collections import Counter, defaultdict
csv.field_size_limit(10**9)
G, 일 = sys.argv[1], sys.argv[2]
def 읽(p):
    with (gzip.open(p, 'rt', encoding='utf-8-sig') if p.endswith('.gz') else open(p, encoding='utf-8-sig')) as f: return list(csv.DictReader(f))
def 자(p): return 읽(G + '/data/' + p)
줄임 = dict(zip('서울특별시 부산광역시 대구광역시 인천광역시 광주광역시 대전광역시 울산광역시 세종특별자치시 경기도 강원특별자치도 강원도 충청북도 충청남도 전북특별자치도 전라북도 전라남도 경상북도 경상남도 제주특별자치도'.split(),
              '서울 부산 대구 인천 광주 대전 울산 세종 경기 강원 강원 충북 충남 전북 전북 전남 경북 경남 제주'.split()))
글자만 = lambda s: ''.join(c for c in unicodedata.normalize('NFKC', s) if c.isalnum())

# ------------------------------------------------------------ C122
def 다듬(이름, 도, 군, 남길=4):
    """남길 = 지역 이름을 뗀 뒤 남아야 하는 글자 수(문장의 규칙은 4). 0 이면 이 규칙이 없는 판"""
    s = 글자만(re.sub(r'\([^)]*\)|\[[^\]]*\]', '', unicodedata.normalize('NFKC', 이름)))
    고장 = [k for k, v in 줄임.items() if v == 도] + [도 + '시', 도 + '도', 군] + ([군[:-1]] if len(군) >= 3 else [])
    립 = ['시립', '구립', '군립', '도립', '립']
    while True:
        앞 = s
        for p in 고장 + 립[:4]:
            if s.startswith(p) and len(s) - len(p) >= max(남길, 1): s = s[len(p):]
        for p in 립:
            if s.startswith(p) and len(s) - len(p) >= (3 if 남길 else 1): s = s[len(p):]
        if s == 앞: return s
def 열쇠(도말, 군말, 이름, 남길):
    도 = 줄임.get(도말.strip(), 도말.strip()[:2])
    군 = '세종시' if 도 == '세종' else (군말.split() or [''])[0]
    m = re.fullmatch('(.+?시).+구', 군)          # '성남시분당구'처럼 붙여 쓴 일반구
    군 = m[1] if m else 군
    return 도, 군, 다듬(이름, 도, 군, 남길)
def p122():
    편, 총, 계 = 자('access_facility/library.csv'), 자('chongram-lib/list.csv'), []
    for p in sorted(glob.glob(G + '/data/g2b_culture/contract*.csv')) + [G + '/data/g2b_culture/works.csv']:
        계 += [(글자만(r.get('cntrctNm') or r.get('cnstwkNm') or ''), 글자만(r.get('cntrctInsttNm') or '')) for r in 읽(p)]
    돌봄 = [(n, g) for n, g in 계 if '도서관' in n and re.search('(승강기|엘리베이터|엘레베이터).*(유지|보수|관리|점검|교체|수리)', n) and not re.search('덤웨이터|화물|도서용', n)]
    print('편의시설 줄', len(편), '계약 줄', len(계), '승강기 돌봄 계약', len(돌봄))
    본 = {}
    for 남길 in (4, 0):
        for r in 편: r['k'] = 열쇠(r['시도'], r['시군구'], r['시설명'], 남길)
        for r in 총:
            w = r['instAddr'].split() + ['', '']; r['k'] = 열쇠(w[0], w[1], r['lbrryNm'], 남길)
        받 = [r for r in 편 if r['기구표확인'].strip()]
        a, b, 온 = Counter(r['k'] for r in 받), Counter(r['k'] for r in 총), {r['k'] for r in 편}
        이어 = [r for r in 받 if a[r['k']] == 1 and b[r['k']] == 1]
        있, 없, 뺀 = [], 0, 0
        for r in 이어:
            도, 군, 이 = r['k']; 줄기 = 군[:-1] if len(군) >= 3 else 군
            if 이.startswith('도서관'): 뺀 += 1;
            else:
                끝 = (군, 줄기, 도, 도 + '시', 도 + '도', *[k for k, v in 줄임.items() if v == 도], '교육청', '립', '년', '년도')
                if any((줄기 in n or 줄기 in g) and any(m.start() == 0 or not re.match('[가-힣]', n[m.start() - 1]) or n[:m.start()].endswith(끝) for m in re.finditer(f'(?={re.escape(이)})', n)) for n, g in 돌봄):
                    있.append((도, 군, r['시설명'])); 없 += '승강기' not in [x.strip() for x in r['기구표'].split(',')]
        print(f'[네 글자 규칙 {"있음(문장)" if 남길 else "없음"}] 이어진 관 {len(이어)} · 도서관으로 시작해 뺀 관 {뺀} · 승강기 있다고 볼 곳 {len(있)} · 기구표에 승강기 없음 {없}')
        본[남길] = set(있)
        하나 = [r for r in 총 if b[r['k']] == 1 and r['k'][0] not in ('광주', '전남')]
        def 큰(r):
            try: return float(r['fcar'].replace(',', '')) >= 1000
            except ValueError: return False
        print(f'    열쇠 하나 {len(하나)} 가운데 못 찾음 {sum(r["k"] not in 온 for r in 하나)} · 1,000㎡ 이상 {sum(map(큰, 하나))} 가운데 {sum(큰(r) and r["k"] not in 온 for r in 하나)}')
    print('  규칙이 있을 때만 드는 곳(시군구만)', [x[:2] for x in 본[4] - 본[0]], '없을 때만', [x[:2] for x in 본[0] - 본[4]])

# ------------------------------------------------------------ C125
def p125():
    r = [x for x in 자('reading-rooms/list.csv') if x['loanPsbltyBkmtrCnt'].strip() and x['loanPsbltyDayCnt'].strip()]
    r.sort(key=lambda x: (x['lclgvNm'], x['pblibNm'], x['pblibRoadNmAddr'])); S = random.Random(125).sample(r, 80)
    def 폴(x):
        a = x['lclgvNm'].split()
        return a[0] + '/' + ('_교육청' if '교육청' in x['operInstNm'] else a[1])
    def 파일(x, 시립남김):
        for p in sorted(glob.glob(f"{G}/data/ordinance/text/{폴(x)}/*/*.md")):
            n = os.path.basename(p)
            if '도서관' not in n or '학교' in n: continue
            if '작은도서관' in n and x['pblibTypeNm'] != '작은도서관' and not (시립남김 and '시립도서관' in n): continue
            yield p
    def 쉬운(x, 시립남김):
        모 = {'권': set(), '일': set()}
        for p in 파일(x, 시립남김):
            for d in re.split(r'(?m)^(?=[#\s]*\**제\s*\d+조)', open(p, encoding='utf-8').read()):
                if '대출' in d:
                    모['권'] |= set(map(int, re.findall(r'(\d+)\s*(?:권|책|점)', d))); 모['일'] |= set(map(int, re.findall(r'(\d+)\s*일', d)))
        c = ['없음' if not s else '맞음' if int(x[k]) in s else '다름' for k, s in (('loanPsbltyBkmtrCnt', 모['권']), ('loanPsbltyDayCnt', 모['일']))]
        return '다름' if '다름' in c else '맞음' if '맞음' in c else '없음'
    # 정답: 조문을 읽어 낸 판정. 앞 연구원 판과 검증원 3 의 판이 같게 읽은 곳은 그대로 두고, 갈린 원주와 '없음' 4 폴더를 M3 이 원문에서 다시 읽었다
    없음 = {'경기도/광명시', '경상북도/_교육청', '서울특별시/양천구', '전북특별자치도/전주시'}
    def 정답(x):
        if 폴(x) == '강원특별자치도/고성군': return '다름'
        if 폴(x) == '강원특별자치도/원주시':  # 시행규칙 제12조 제1항 6책 이내, 제13조 제1항 14일 이내
            return '맞음' if (int(x['loanPsbltyBkmtrCnt']), int(x['loanPsbltyDayCnt'])) == (6, 14) else '확인'
        return '없음' if 폴(x) in 없음 else '맞음'
    정 = [정답(x) for x in S]
    print('두 칸 찬 줄', len(r), '정답', Counter(정), '원주', sum('원주' in 폴(x) for x in S))
    for 남 in (False, True):
        쉬 = [쉬운(x, 남) for x in S]
        print("시립도서관 함께 든 파일", '봄' if 남 else '안 봄(앞 문장의 거르기)', Counter(쉬), '맞힘', sum(a == b for a, b in zip(정, 쉬)))
    print("거르기가 달라지는 폴더", {폴(x) for x in S if set(파일(x, True)) != set(파일(x, False))}, '모두 맞음이라 답하면', 정.count('맞음'))

# ------------------------------------------------------------ C100
def p100(표준, 정답판=None):
    합 = '전남광주통합특별시'; 광 = '동구 서구 남구 북구 광산구'.split(); 도들 = set(줄임) | {합}
    도 = lambda s, g: ('광주' if g in 광 else '전남') if s == 합 else 줄임.get(s, s)
    def 이름표(ㄱ뺌):
        T = set()
        for r in 읽(표준):
            if r['LBRRY_SE'] != '공공도서관': continue
            g = (r['SIGNGU_NM'].split() or [''])[0]
            if re.fullmatch('[가-힣]+[시군구]', g) and g != '깅화군' and not (ㄱ뺌 and g in 도들): T.add((도(r['CTPRVN_NM'].strip(), g), g))
        있 = {g for _, g in T}; 겹 = set('중구 동구 서구 남구 북구 강서구 고성군'.split())
        for r in 자('unified/by_sigungu.csv'):
            g = r['시군구']
            if re.fullmatch(r'\d{4}0', r['시군구코드']) and re.fullmatch('[가-힣]+[시군구]', g) and g not in 도들 and r['시도'] in 도들 and (g not in 있 or g in 겹): T.add((도(r['시도'], g), g))
        return {k for k in T if k[0] != '세종'} | {('세종', '세종시')}
    def 묶(k):
        if k[0] == '인천': k = ('인천', '중·동' if k[1] in ('중구', '동구', '제물포구', '영종구') else '서' if k[1] in ('서구', '서해구', '검단구') else k[1])
        return k
    일 = 자('g2b_culture/works.csv')
    for ㄱ뺌 in (True, False):
        T = 이름표(ㄱ뺌); 곳 = defaultdict(set)
        for s, g in T: 곳[g].add(s)
        꼴 = re.compile('(?<![가-힣])(' + '|'.join(sorted(곳, key=lambda x: (-len(x), x))) + ')')
        def 찾(글):
            든 = {v for k, v in 줄임.items() if k in 글} | ({'광주', '전남'} if 합 in 글 else set())
            for g in 꼴.findall(글):
                후 = 곳[g] if len(곳[g]) == 1 and not 든 else 곳[g] & 든
                if len(후) == 1: return 묶((*후, g))
        가, 나 = set(), set()
        for r in 일:
            n = r['cnstwkNm']
            if not r['cntrctDate'] or r['cntrctDate'] > '2022-12-31' or not re.search('건립|신축', n): continue
            수 = ' '.join(c.split('^')[2] for c in re.findall(r'\[(.*?)\]', r['dminsttList']) if c.count('^') > 1)
            k = 찾(수) or 찾(r['cntrctInsttNm']) or 찾(n)
            if k:
                가.add(k)
                if r['ttalCcmpltDate'] > '2022-12-31' and not re.search('작은도서관|학교|대학', (n + 수).replace(' ', '')): 나.add(k)
        모 = {묶(k) for k in T}
        print('ㄱ 에서 시도 이름', '뺌(새 문장)' if ㄱ뺌 else '안 뺌(옛 문장)', '| 모두', len(모), '가', len(가), '나', len(나), '| 시도 이름이 든 줄', sorted(g for _, g in T if g in 도들))
        if 정답판:
            정 = set()
            for r in 읽(정답판):
                if r['실적연도'] == '2025' and r['개관년도'] in ('2023', '2024', '2025') and r['설립주체'] != '사립':
                    g = (r['시군구'].split() or [''])[0]; s = 도(r['시도'].strip(), g); 정.add(묶((s, '세종시' if s == '세종' else g)))
            p = lambda P: len(P & 정) / len(P); q = lambda P: len(P & 정)
            print('    맞게 짚음 나>가>모두:', p(나) > p(가) > p(모), '| 찾음 모두>가>나:', q(모) > q(가) > q(나), '| 정답이 모두 이름표 안:', 정 <= 모)
if 일 == '122': p122()
if 일 == '125': p125()
if 일 == '100': p100(*sys.argv[3:])
