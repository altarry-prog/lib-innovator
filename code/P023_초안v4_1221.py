# -*- coding: utf-8 -*-
"""P023 1221 — 초안 v4 에 쓸 셈 셋: ① C023-20 다시(자르는 규칙을 못박음) ② 부천 다섯 자치법규의 상호대차 옆 조항 ③ '상호대차'가 든 조의 제목.
쓰는 법: python3 code/P023_초안v4_1221.py [gov-lib-data 경로]
원천: data/ordinance/index.csv·text/(국가법령정보센터 자치법규, 수집 2026-12-21, 공공저작물·변환본 MIT)

정의(세기 전에 적음. ①·③은 앞 바퀴 값을 이미 본 뒤라 눈가림은 아니다)
분모·조 나누기: C023-22 문장 그대로(204곳). 206곳 판은 인천 옛 중구·동구를 넣고 전라남도·광주광역시를 합치지 않은 것.
① 조 제목에 '기증' 또는 '기부'. 조 본문의 이어진 공백을 빈칸 하나로. 첫 토막 = 맨 앞에서 시작해, 첫 '다.'의 마침표까지(그 두 글자를 넣음)와
   첫 '②'의 바로 앞까지 가운데 먼저 끝나는 쪽. 첫 토막에 GIVE 가 있고 NOTG 가 없으면 주는 조, 나머지는 모두 받는 조.
② index.csv 의 부천시 줄 다섯(조례 4·규칙 1). 머리·부칙을 뺀 본문에서 공백을 지우고 낱말 수를 센다. 옆 조항은 조 번호·글자로 확인.
③ 공백을 지운 (조 제목+본문)에 '상호대차'가 든 조. 제목에 업무·기능·직무·사무·사업·역할이 드는지로 가름. 한 곳에 하나라도 있으면 센다.
"""
import csv, re, sys
from collections import Counter, defaultdict
R = (sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data').rstrip('/') + '/data/ordinance/'
sq = lambda s: re.sub(r'\s+', '', s)
OUT = re.compile('작은|장난감|사립|기증|위탁|이동|학교|점자|장애|사용료|수수료|대출|명예|재활용|사람책|일부개정조례')
RUN = re.compile('명칭|위치|휴관|개관|대출|이용|열람|기능|업무|설치|직무|사무|관장')
HD = re.compile(r'^[#\s]*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*[(（]([^)）\n]{1,50})[)）]', re.M)
rows = list(csv.DictReader(open(R + 'index.csv', encoding='utf-8-sig')))

def text(r):
    x = open(R + 'text/' + r['경로'] + '.md', encoding='utf-8').read()
    x = re.sub(r'\A---.*?\n---', '', x, count=1, flags=re.S)
    return re.split(r'(?m)^#{1,6}\s*부\s*칙', x)[0]

def arts(x):
    h = list(HD.finditer(x))
    return [(a[1] + ('의' + a[2] if a[2] else ''), a[3].strip(), x[a.end():(h[i + 1].start() if i + 1 < len(h) else len(x))]) for i, a in enumerate(h)]

def group(new):
    G = defaultdict(list)
    for r in rows:
        nm = sq(r['자치법규명'])
        if r['종류'] != '조례' or r['기초'].startswith('_') or '도서관' not in nm or OUT.search(nm): continue
        k = (r['광역'], r['기초'])
        if new:
            if k in (('인천광역시', '중구'), ('인천광역시', '동구')): continue
            if k[0] in ('전라남도', '광주광역시'): k = ('전남광주통합특별시', k[1])
        G[k] += arts(text(r))
    return {k: a for k, a in G.items() if any(RUN.search(t) for _, t, _ in a)}

GIVE = re.compile(r'(개인|기관|단체|주민|신청자).{0,40}기증할\s*수\s*있다|무상으로\s*기증할\s*수\s*있다')
NOTG = re.compile(r'누구나|하고자|하려는|도서관에\s*(자료를\s*)?기증')
CUT = {'문장대로': r'\A.*?(?:다\.|(?=②)|\Z)', '다. 앞에서 자름(틀린 읽기)': r'\A.*?(?=다\.|②|\Z)'}
gg = lambda s: sum(k[0] == '경기도' for k in s)
BC = ('경기도', '부천시')
for new in (True, False):
    G = group(new)
    print('== ①', len(G), '곳 · 경기', gg(G))
    for name, cut in CUT.items():
        give, recv, ng, nr = set(), set(), 0, 0
        for k, a in G.items():
            for no, ti, bd in a:
                if not re.search('기증|기부', ti): continue
                f = re.match(cut, re.sub(r'\s+', ' ', bd), re.S)[0]
                if GIVE.search(f) and not NOTG.search(f): give.add(k); ng += 1
                else: recv.add(k); nr += 1
        print(' ', name, '| 제목', len(give | recv), gg(give | recv), '| 받는', len(recv), gg(recv), '| 주는', len(give), gg(give), sorted(k[1] for k in give),
              '| 둘 다', len(give & recv), '| 주는 것만', sorted(k[1] for k in give - recv), '| 조 수', nr, ng, '| 부천 받는', BC in recv, '주는', BC in give)

print('== ②')
for r in rows:
    if (r['광역'], r['기초']) != BC or not re.search('도서관|독서', r['자치법규명']): continue
    x = text(r); s = sq(x)
    print(r['종류'], r['자치법규명'], r['공포일자'], {w: s.count(w) for w in ('상호대차', '책이음', '책바다', '교환또는이관', '협력')})
    for no, ti, bd in arts(x):
        if re.search('교환또는이관|협력', sq(ti + bd)): print('   제' + no + '조', ti, [m for m in re.findall(r'[^\n]*(?:교환 또는 이관|협력)[^\n]*', bd)][:4])

print('== ③')
G = group(True); LIST = re.compile('업무|기능|직무|사무|사업|역할')
c, has, inlist, own = Counter(), set(), set(), set()
for k, a in G.items():
    for no, ti, bd in a:
        if '상호대차' in sq(ti): own.add(k)
        if '상호대차' in sq(ti + ' ' + bd):
            has.add(k); c[sq(ti)] += 1
            if LIST.search(ti): inlist.add(k)
print('있는 곳', len(has), gg(has), '· 늘어놓은 조', len(inlist), gg(inlist), '· 제목에 상호대차', len(own), '· 그 밖의 조에만', len(has - inlist))
print(c.most_common())
print({k[1]: [ti for _, ti, bd in G[k] if '상호대차' in sq(ti + bd)] for k in sorted(has - inlist)})
print('분모 확인 — 성주', any(k[1] == '성주군' for k in G), '해남', any(k[1] == '해남군' for k in G), '수성', any(k[1] == '수성구' for k in G))
