# -*- coding: utf-8 -*-
"""P023 1021 — ① 독서동아리 범위 B 를 204곳에서 처음부터 다시 셈(앞 코드를 불러 쓰지 않음) ② 대출 권수·기간이 숫자로 적힌 조례 수.
쓰는 법: python3 code/P023_대출권수_1021.py [gov-lib-data 경로] [보기]   정의: lab/board/P028/2026-12-22-1021-정의.md
원천: gov-lib-data data/ordinance (국가법령정보센터 자치법규, 수집 2026-12-21, 공공저작물·변환본 MIT)
"""
import csv, re, sys
from collections import defaultdict
R = (sys.argv[1] if len(sys.argv) > 1 else '/home/claude/pub/gov-lib-data').rstrip('/') + '/data/ordinance/'
GJ = '전남광주통합특별시'
OUT = '작은 장난감 사립 기증 위탁 이동 학교 점자 장애 사용료 수수료 대출 명예 재활용 사람책 일부개정조례'.split()
RUN = re.compile('명칭|위치|휴관|개관|대출|이용|열람|기능|업무|설치|직무|사무|관장')
ART = re.compile(r'^[#\s*]*제\s*(\d+)\s*조(?:의\s*(\d+))?\s*\(([^)]*)\)', re.M)
def body(p):
    t = open(R + 'text/' + p + '.md', encoding='utf-8').read()
    t = re.sub(r'\A\ufeff?---\n.*?\n---\n', '', t, flags=re.S)
    return re.split(r'^## 부칙', t, maxsplit=1, flags=re.M)[0]
def arts(t):
    m = list(ART.finditer(t))
    return [(x.group(1) + ('의' + x.group(2) if x.group(2) else ''), x.group(3), t[x.end():(m[i + 1].start() if i + 1 < len(m) else len(t))]) for i, x in enumerate(m)]
big, small, rule, wide = (defaultdict(list) for _ in range(4))
for r in csv.DictReader(open(R + 'index.csv', encoding='utf-8-sig')):
    k = (GJ if r['광역'] in ('전라남도', '광주광역시') else r['광역'], r['기초'])
    if k[1].startswith('_') or k in (('인천광역시', '중구'), ('인천광역시', '동구')): continue
    n = re.sub(r'\s', '', r['자치법규명'])
    if '도서관' not in n and '독서' not in n: continue
    t = body(r['경로'])
    if r['종류'] == '조례':
        wide[k].append(t)
        if '작은도서관' in n: small[k].append((n, arts(t)))
        elif '도서관' in n and not any(w in n for w in OUT): big[k].append((n, arts(t)))
    elif '도서관' in n: rule[k].append((n, arts(t)))
big = {k: v for k, v in big.items() if any(RUN.search(a[1]) for _, x in v for a in x)}
gg = lambda s: sum(k[0] == '경기도' for k in s); BC = ('경기도', '부천시')
club = re.compile('독서동아리(?!실|방)')
sq = {k for k in big if any(club.search(re.sub(r'\s', '', t)) for t in wide[k])}
rw = {k for k in big if any(club.search(t) for t in wide[k])}
print('공공', len(big), gg(big), '· 독서동아리 범위 B 공백무시', len(sq), gg(sq), '· 붙여쓴', len(rw), gg(rw), '· 공백무시에만', sorted(k[1] for k in sq - rw), '· 영광', (GJ, '영광군') in rw, '· 부천', BC in sq)
Q = re.compile(r'\d+(?:권|책)(?:\([^)]*\))?(?:이내|이하|까지|을초과|를초과|으로)')
D = re.compile(r'\d+(?:일|주)(?:간)?(?:\([^)]*\))?(?:이내|이하|까지|간|으로|로|,|을|이며|이고)')
BAD = re.compile('연체|정지|반납하지|독촉|분실|변상|전까지')
def look(v):
    q, d = [], []
    for n, x in v:
        for no, ti, b in x:
            if '대출' not in re.sub(r'\s', '', ti + b): continue
            for s in re.split(r'\n|(?<=다\.)', b):
                s = re.sub(r'\s', '', s)
                if Q.search(s): q.append((n, no, ti, s))
                if D.search(s) and re.search('대출|기간', s) and not BAD.search(s): d.append((n, no, ti, s))
    return q, d
for nm, g in (('공공 조례', big), ('작은도서관 조례', small), ('도서관 규칙(참고)', rule)):
    L = {k: look(v) for k, v in g.items()}
    q = {k for k in L if L[k][0]}; d = {k for k in L if L[k][1]}; w = {k for k, v in g.items() if any('대출' in re.sub(r'\s', '', a[1] + a[2]) for _, x in v for a in x)}
    print(f"{nm}: 곳 {len(g)}(경기 {gg(g)}) · '대출' 낱말 {len(w)} · 권수 {len(q)}(경기 {gg(q)}) · 기간 {len(d)}(경기 {gg(d)}) · 둘 다 {len(q & d)} · 하나라도 {len(q | d)} · 부천 권수 {BC in q} 기간 {BC in d}")
    g_ = q | d
    if nm[0] == '공': QB = g_
    if nm[0] == '작': print('   공공·작은 둘 다 조례에 숫자가 있는 곳', len(QB & g_), sorted(k[1] for k in QB & g_))
    if len(sys.argv) > 2:
        for k in sorted(g_):
            for t, l in zip('권일', L[k]):
                for n, no, ti, s in l: print('  ', nm[:2], t, k[0][:2], k[1], f'제{no}조({ti})', s[:130])
    if len(sys.argv) > 2 and nm[0] != '도':
        for k in sorted(set(g) - (q & d)):
            for n, x in g[k]:
                for no, ti, b in x:
                    c = re.sub(r'\s', '', b)
                    if '대출' in ti + c and re.search(r'[\d한두세네섯]+(?:권|책|일|주)', c):
                        for s in re.split(r'\n|(?<=다\.)', c):
                            if re.search(r'[\d한두세네섯]+(?:권|책|일|주)', s): print('   남음', nm[:2], '권' * (k in q) + '일' * (k in d), k[0][:2], k[1], f'제{no}조({ti})', s[:110])
