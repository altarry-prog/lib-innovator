# -*- coding: utf-8 -*-
"""P028·P023 1121 — ① 교육위원회 소관 안(C028-10 고침) ② 출판문화산업 진흥법 개정안 둘과 지금 법의 낱말(C028-06 고침)
③ 204곳 판으로 아직 다시 내지 않은 표의 줄들(C023-08·12·13·16·19·20).
쓰는 법: python3 code/P028_조례법_1121.py [gov-lib-data 경로]
원천: data/assembly/culture_bills.csv·summaries.csv(국회사무처 열린국회정보), data/law/출판문화산업 진흥법/20251001_276403.md,
      data/ordinance/index.csv·text/(국가법령정보센터 자치법규). 앞 코드(P023_*.py)는 불러 쓰지 않는다.

정의(세기 전에 적음. 다만 앞 바퀴의 값은 이미 본 뒤라 눈가림은 아니다)
① PROPOSE_DT <= 2026-12-20. COMMITTEE 칸이 글자 그대로 '교육위원회'. 그중 BILL_NAME 에 '도서관'. 법 이름은 BILL_NAME 앞부분.
② 요약 = SUMMARY 의 이어진 공백을 한 칸으로. 낱말은 글자 그대로. 지금 법 = 위 파일에서 첫 '## 부칙' 줄 앞까지, 공백을 모두 지우고 찾음.
③ 분모·조 나누기는 C023-22 문장, 낱말은 C023-08·12·13·16·19·20 문장 그대로.
"""
import csv, re, sys
from collections import Counter, defaultdict
R = (sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data').rstrip('/') + '/data/'
rd = lambda f: list(csv.DictReader(open(R + f, encoding='utf-8-sig')))
sq = lambda s: re.sub(r'\s+', '', s)

print('== ①')
raw = rd('assembly/culture_bills.csv')
S = {r['BILL_NO']: re.sub(r'\s+', ' ', r['SUMMARY']).strip() for r in rd('assembly/summaries.csv')}
B = [r for r in raw if r['PROPOSE_DT'] <= '2026-12-20']
have = [r for r in B if S.get(r['BILL_NO'])]
LAW = re.compile(r'^(도서관법|작은도서관 진흥법|독서문화진흥법) ')
rest = [r for r in B if not LAW.search(r['BILL_NAME'])]
ga = [r for r in rest if '도서관' in r['BILL_NAME']]
na = [r for r in rest if '도서관' not in r['BILL_NAME'] and '도서관' in S.get(r['BILL_NO'], '')]
law = lambda r: re.sub(r' (일부|전부)개정법률안.*$', '', r['BILL_NAME'])
edu = [r for r in B if r['COMMITTEE'] == '교육위원회']
print('안', len(raw), '→', len(B), '요약', len(have), '세 법', len(B) - len(rest))
print('(가)', len(ga), sorted(Counter((law(r), r['COMMITTEE']) for r in ga).items()))
print('(나)', len(na), Counter(law(r) for r in na), '빈칸', sorted(r['BILL_NO'] for r in na if not r['PROC_RESULT']))
print('판정', Counter(r['판정'] for r in B), Counter(r['COMMITTEE'] for r in B if r['판정'] == '문체위'))
print('교육위', len(edu), Counter(r['판정'] for r in edu), '도서관 든 이름', sorted((law(r), r['BILL_NO']) for r in edu if '도서관' in r['BILL_NAME']))

print('== ②')
W = ['우선구매', '인증', '전자출판물은 제외', '점검ㆍ공표', '위임', '분리하여 발주', '대가 산정 기준을 고시', '보고하도록']
for no in ('2220139', '2224040'):
    r = next(x for x in raw if x['BILL_NO'] == no)
    print(no, r['BILL_NAME'], r['PROPOSE_DT'], 'PROC_RESULT', repr(r['PROC_RESULT']), 'CMT_PRESENT_DT', repr(r['CMT_PRESENT_DT']), {w: w in S[no] for w in W})
t = open(R + 'law/출판문화산업 진흥법/20251001_276403.md', encoding='utf-8').read()
main = sq(re.split(r'(?m)^## 부칙', t)[0])
print('지금 법 본문', len(main), '자', {w: main.count(w) for w in ('우선구매', '인증', '협동조합', '분리하여', '발주', '용역', '지역서점을이용하도록독려하여야한다')})
print([x[:20] for x in re.findall(r'제\d+조(?:의\d+)?\([^)]*\)', main) if x.startswith(('제7조', '제22조'))])

print('== ③')
OUT = re.compile('작은|장난감|사립|기증|위탁|이동|학교|점자|장애|사용료|수수료|대출|명예|재활용|사람책|일부개정조례')
RUN = re.compile('명칭|위치|휴관|개관|대출|이용|열람|기능|업무|설치|직무|사무|관장')
HD = re.compile(r'^[#\s]*제\s*\d+\s*조(?:\s*의\s*\d+)?\s*[(（]([^)）\n]{1,50})[)）]', re.M)
G = defaultdict(list)
for r in rd('ordinance/index.csv'):
    nm = sq(r['자치법규명'])
    if r['종류'] != '조례' or r['기초'].startswith('_') or '도서관' not in nm or OUT.search(nm): continue
    k = (r['광역'], r['기초'])
    if k in (('인천광역시', '중구'), ('인천광역시', '동구')): continue
    if k[0] in ('전라남도', '광주광역시'): k = ('전남광주통합특별시', k[1])
    x = open(R + 'ordinance/text/' + r['경로'] + '.md', encoding='utf-8').read()
    x = re.sub(r'\A---.*?\n---', '', x, count=1, flags=re.S)
    x = re.split(r'(?m)^#{1,6}\s*부\s*칙', x)[0]
    h = list(HD.finditer(x))
    G[k].append([(a.group(1).strip(), x[a.end():(h[i + 1].start() if i + 1 < len(h) else len(x))]) for i, a in enumerate(h)])
G = {k: [a for d in v if True for a in d] for k, v in G.items() if any(RUN.search(ti) for d in v for ti, _ in d)}
def T(p, no=None): return {k for k, a in G.items() if any(re.search(p, ti) and not (no and re.search(no, ti)) for ti, _ in a)}
def X(p, squeeze=False, fl=0): return {k for k, a in G.items() if any(re.search(p, sq(ti + ' ' + bd) if squeeze else ti + ' ' + bd, fl) for ti, bd in a)}
KO = '전자책|전자도서|디지털(?:자료|도서관|콘텐츠)|온라인(?:회원|서비스|대출|열람)'
en = X(r'(?<![A-Za-z])e-?books?(?![A-Za-z])', fl=re.I)
give, recv = set(), set()
for k, a in G.items():
    for ti, bd in a:
        if not re.search('기증|기부', ti): continue
        f = re.split(r'다\.|②', re.sub(r'\s+', ' ', bd))[0] + '다.'
        g = re.search(r'(개인|기관|단체|주민|신청자).{0,40}기증할\s*수\s*있다|무상으로\s*기증할\s*수\s*있다', f) and not re.search(r'누구나|하고자|하려는|도서관에\s*(자료를\s*)?기증', f)
        (give if g else recv).add(k)
V = {'분모': set(G), '봉사 조': T('봉사'), '기증·기부 조': T('기증|기부'), ' 받는 조': recv, ' 주는 조': give, ' 둘 다': give & recv,
     '상호대차': X('상호대차', True), '독서동아리 공백무시': X('독서동아리(?!실|방)', True), '독서동아리 붙여쓴': X('독서동아리(?!실|방)'),
     '장애·취약계층 조': T('장애|취약계층|소외', '감면|사용료|수수료|면제'), '장애인 본문': X('장애인.{0,15}(?:열람|자료|서비스|편의|대체|독서)', fl=re.S),
     '장애인 본문(같은 줄만)': X('장애인.{0,15}(?:열람|자료|서비스|편의|대체|독서)'),
     '이용자 참여 조': T(r'참여|이용자\s*위원|주민\s*도서|도서\s*선정|희망\s*도서|의견|모니터|만족도|서포터즈'), '어린이·청소년 조': T('어린이|청소년|유아|아동'),
     '디지털 조': T('전자|디지털|정보화|온라인|멀티미디어', '복사|인쇄'), '디지털 본문 공백무시': X(KO, True) | en, '디지털 본문 붙여쓴': X(KO) | en}
for n, s in V.items():
    print(n, len(s), f'{len(s)/len(G):.1%}', '경기', sum(k[0] == '경기도' for k in s), '부천', ('경기도', '부천시') in s, [k[1] for k in sorted(s)] if len(s) <= 12 else '')

# 덧붙임(본 값 아님): '상호대차'가 어떤 제목의 조에 있나 — C023-09 의 "대부분 업무 조 한 줄"이 맞는지 보려고
c = Counter(); own = set(); lst = set()
for k, a in G.items():
    for ti, bd in a:
        if '상호대차' in sq(ti): own.add(k)
        if '상호대차' in sq(ti + ' ' + bd):
            c[sq(ti)] += 1
            if re.search('업무|기능|직무|사무|사업|역할', ti): lst.add(k)
print("'상호대차' 조 제목", c.most_common(12), '/ 제목에 상호대차', len(own), '/ 업무·기능·직무·사무·사업·역할 조에 있는 곳', len(lst))
