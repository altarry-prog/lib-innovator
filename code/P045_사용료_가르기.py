# -*- coding: utf-8 -*-
"""P045 둘째 바퀴 — 도서관 조례의 '사용료' 조가 공간 대관인지 복사 실비인지 가르기.
규칙은 lab/board/P045/2026-12-22-0721-연구원.md 머리(세기 전에 적음).
쓰는 법: python3 code/P045_사용료_가르기.py [자료 폴더=/home/claude] [-v 표본 읽기]"""
import csv, os, random, re, sys
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_a = [x for x in sys.argv[1:] if x[0] != '-']; V = '-v' in sys.argv; SEED = 47 if '-3' in sys.argv else 46 if '-2' in sys.argv else 45
BASE = _a[0] if _a else '/home/claude'
sys.argv = ['x', BASE + '/gov-lib-data']
import P023_엄격판_2221 as P
FEE = re.compile('사용료|이용료|대관료|수수료')
SPACE = re.compile('대관|시설물?등?[의을를]?(?:사용|이용)|사용허가|강당|회의실|세미나실|강의실|동아리실|문화교실|다목적실|공연장|전시실|전시장|시청각실|연습실|공간[의을]?(?:사용|이용)')
COST = re.compile('복사|복제|인쇄|출력|프린트|팩스|제본|우편|택배|(?:회원증|대출증|이용증|열람증).{0,10}(?:재발급|재교부|발급|교부)')
clean = lambda x: re.sub(r'\s', '', re.sub(r'<[^>]*>', '', x))
# 둘째 판(표본 30곳을 읽은 뒤 고침): 공간 낱말을 찾기 전에 아래 문장을 버린다. 문장 = 줄바꿈 또는 '다.' 로 끊음
#  (a) '무료'·'무상' 이 든 문장  (b) 복사·인쇄용 시설·장비·기기를 말하는 문장
DROP = re.compile('무료|무상|(?:복사|인쇄|출력)(?:[을를]?하기위(?:하여|한|해))?(?:도서관)?(?:의|용)?(?:시설|장비|기기|복사기)')
# 셋째 판(새 표본 25곳을 읽은 뒤 고침): 둘째 판에 더해
#  (c) 제목에 '정의' 가 든 조는 사용료 낱말이 든 줄만 읽는다(공간·실비 모두)  (d) (a)(b) 문장을 버린 뒤 조에 사용료 낱말이 남지 않으면 공간으로 치지 않는다
def space(t, v):
    if v == 1: return bool(SPACE.search(t))
    t = '\n'.join(x for x in re.split(r'\n|(?<=다\.)', t) if not DROP.search(x))
    return bool(SPACE.search(t)) and (v == 2 or bool(FEE.search(t)))
clean2 = lambda x: '\n'.join(re.sub(r'\s', '', y) for y in re.sub(r'<[^>]*>', '', x).split('\n'))
def kind(s, c): return '둘 다' if s and c else '공간' if s else '실비' if c else '못 가름'
def load():
    g = defaultdict(list)
    for r in csv.DictReader(open(P.ROOT + 'index.csv', encoding='utf-8-sig')):
        n = r['자치법규명'].replace(' ', '')
        if r['기초'].startswith('_') or r['종류'] != '조례' or '도서관' not in n or P.NAME_OUT.search(n): continue
        raw = open(P.ROOT + 'text/' + r['경로'] + '.md', encoding='utf-8').read()
        head = raw[:raw.find('\n---', 3)] if raw.startswith('---') else ''
        g[(r['광역'], r['기초'])].append((r['자치법규명'], P.split_articles(P.strip_front(raw)), re.findall(r"제목: '(.*)'", head), raw))
    return {k: v for k, v in g.items() if any(P.RUN.search(ti) for _, a, _, _ in v for _, ti, _ in a)}
D = load()
bong = [k for k in D if any('봉사' in ti for _, a, _, _ in D[k] for _, ti, _ in a)]
print('분모', len(D), '경기', sum(k[0] == '경기도' for k in D), '| 봉사 조', len(bong), '경기', sum(k[0] == '경기도' for k in bong), '(C023-07 은 93 / 23)')
def judge(v):
    R, ARTS, by = {}, {}, Counter()
    for k in sorted(D):
        F = []
        for n, a, _, _ in D[k]:
            for no, ti, bd in a:
                t = clean(ti + ' ' + bd)
                if not FEE.search(t): continue
                L = clean2(ti + '\n' + bd)
                if v == 3 and '정의' in ti: L = '\n'.join(x for x in L.split('\n') if FEE.search(x)); t = L
                F.append((n, no, ti, t, kind(space(L if v > 1 else t, v), COST.search(t))))
        ARTS[k] = F
        if not F: R[k] = '사용료 조 없음'; continue
        r = kind(any(x[4] in ('공간', '둘 다') for x in F), any(x[4] in ('실비', '둘 다') for x in F))
        if r == '못 가름':
            t = clean(' '.join(x for _, _, b, _ in D[k] for x in b if v < 3 or FEE.search(clean(x)))); r = kind(SPACE.search(t), COST.search(t))
            if r != '못 가름': by[r] += 1
        R[k] = r
    return R, ARTS, by
R1, A1, _ = judge(1); R2, A2, _ = judge(2); R, ARTS, by = judge(3)
print('첫 판', dict(Counter(R1.values())), '부천', R1[('경기도', '부천시')], '| 둘째 판', dict(Counter(R2.values())), '| 둘째→셋째 바뀐 곳', [(*k, R2[k], R[k]) for k in R if R[k] != R2[k]])
def tab(t, ks):
    c = Counter(R[k] for k in ks); print(t, len(ks), dict(c), '| 사용료 조 있음', len(ks) - c['사용료 조 없음'])
tab('전국', list(R)); tab('경기', [k for k in R if k[0] == '경기도'])
print('별표 제목으로 가른 곳', dict(by), '| 부천', R[('경기도', '부천시')], [(x[1], x[2], x[4]) for x in ARTS[('경기도', '부천시')]])
print("'사용료' 낱말만", sum(any('사용료' in x[3] for x in F) for F in ARTS.values()))
print('조 머리를 하나도 못 나눈 조례', [(k, n) for k in D for n, a, _, _ in D[k] if not a])
print('조 밖에만 사용료 낱말', [k for k in D if R[k] == '사용료 조 없음' and any(FEE.search(clean(P.strip_front(raw))) for *_, raw in D[k])])
print('0 이어야(무료라고만 적은 곳은 빼고): 제목에 대관·시설사용 이 든 사용료 조인데 공간이 아닌 것',
      [(*k, x[1], x[2]) for k, F in ARTS.items() for x in F if re.search('대관|시설사용', clean(x[2])) and x[4] not in ('공간', '둘 다')])
isS = lambda k: R[k] in ('공간', '둘 다')
FR = re.compile('(?:시설|대관)[^\n]*?(?:무료|무상)|(?:무료|무상)[^\n]*?(?:시설|대관)')
free = [k for k in R if not isS(k) and any(any(FR.search(y) for y in re.split('(?<=다[.])', x[3])) for x in ARTS[k])]
print('대관 사용료 없는 곳', sum(not isS(k) for k in R), '| 그중 시설 사용이 무료라고 적은 곳', len(free), free)
T = re.compile('대관|시설물?등?[의을]?(?:사용|이용)|사용허가')
perm = [k for k in R if not isS(k) and any(T.search(clean(ti)) for _, a, _, _ in D[k] for _, ti, _ in a)]
print('대관 사용료 없지만 조 제목에 대관·시설 사용(이용)·사용허가 가 있는 곳', len(perm), [(*k, [ti for _, a, _, _ in D[k] for _, ti, _ in a if T.search(clean(ti))]) for k in perm])
# ---- 표준데이터(P045 엄격판)와 맞대기. 시군구 이름은 P045 첫 바퀴의 key() 와 같은 규칙
GJ = {'동구', '서구', '남구', '북구', '광산구'}
def key(a, b):
    if a == '전남광주통합특별시': a = '광주광역시' if b in GJ else '전라남도'
    if a == '인천광역시':
        b = {'서해구': '서구', '검단구': '서구'}.get(b, b)
        if b in ('제물포구', '영종구', '중구', '동구'): b = '중구+동구'
    return {'강원도': '강원특별자치도', '전라북도': '전북특별자치도'}.get(a, a), b
U = defaultdict(list)
for k in R: U[key(*k)].append(k)
print('새 이름으로 합치면', len(U), '겹친 것', [v for v in U.values() if len(v) > 1])
BD = os.path.join(HERE, '../lab/board/P045/')
up = {(r['시도'], r['시군구']) for r in csv.DictReader(open(BD + 'P045_시군구별_엄격판.csv', encoding='utf-8-sig'))}
print('오른 시군구', len(up), '그중 조례 분모 밖', sorted(up - set(U)))
def two(name, f):
    c = Counter((any(f(k) for k in v), u in up) for u, v in U.items())
    a, b, cc, d = c[1, 1], c[1, 0], c[0, 1], c[0, 0]
    print(f'{name}: 있음·오름 {a} 있음·안오름 {b} | 없음·오름 {cc} 없음·안오름 {d} | 오른 비율 {a/(a+b):.1%} vs {cc/(cc+d):.1%}')
two('셋째 판(본)', isS); # 규칙이 공간으로 쳤지만 글을 읽어 보니 대관 사용료가 아닌 곳(성남·임실 = 시설 사용료 무료, 양주·금산 = 복사·인쇄 이야기). 규칙 값은 그대로 두고 따로 낸다
HAND = {('경기도', '성남시'), ('경기도', '양주시'), ('충청남도', '금산군'), ('전북특별자치도', '임실군')}
print('손으로 넷을 빼면 대관 사용료 있는 곳', sum(isS(k) and k not in HAND for k in R), [(*k, R[k], key(*k) in up) for k in HAND])
two('손으로 넷 고친 판', lambda k: isS(k) and k not in HAND)
two('첫 판', lambda k: R1[k] in ('공간', '둘 다'))
gg = {u: v for u, v in U.items() if u[0] == '경기도'}; print('경기', Counter((any(map(isS, v)), u in up) for u, v in gg.items()))
print('없음·오름', [(*u, R[v[0]]) for u, v in U.items() if u in up and not any(map(isS, v))])
with open(BD + 'P045_사용료_가르기.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['광역', '기초', '판정', '첫판_판정', '사용료조', '표준데이터에_도서관공간_오름'])
    for k in sorted(R): w.writerow([*k, R[k], R1[k], ' / '.join(f'{x[1]}({x[2]}):{x[4]}' for x in ARTS[k]), int(key(*k) in up)])
if V:
    have = [k for k in sorted(R) if ARTS[k]]
    for i, k in enumerate(random.Random(SEED).sample(have, 30), 1):
        print(f'\n#{i}', *k, '=>', R[k])
        for n, no, ti, t, q in ARTS[k]:
            w = [m.group() for m in SPACE.finditer(t)]; c = [m.group() for m in COST.finditer(t)]
            m = FEE.search(t); print('  ', n, no, ti, q, sorted(set(w)), sorted(set(c)), '|', t[max(0, m.start()-110):m.start()+130])
