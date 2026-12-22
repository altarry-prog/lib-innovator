"""P073 발행년 규칙을 글만 보고 다시 짜서 맞대기 · 꼬리표 규칙 넓히기 · 영어를 따로 본 갈래 순위.
정의: lab/board/P073/정의_1921_연구원_P073.md
쓰는 법: python3 code/P073_꼬리표넓힘_영어따로_1921_연구원_P073.py [자료 저장소들이 있는 폴더, 기본 /home/claude]
원천은 모두 공개(culture-files '제한 없음', 총람 공공누리 1유형)."""
import contextlib, io, os, re
from collections import Counter, defaultdict
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))


def 부르기(f):
    g = {'__name__': 'p', '__file__': f'{HERE}/{f}'}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(open(f'{HERE}/{f}', encoding='utf-8').read(), f, 'exec'), g)
    return g


가 = 부르기('P073_주제나이_1821_연구원_P073가.py')
나 = 부르기('P073_어린이일반_1821_연구원_P073나.py')
앞 = 가['P']; read, OUT, year, r1, mid = 앞['read'], 앞['OUT'], 앞['year'], 가['r1'], 가['mid']


# ---- 1. 발행년: 정의 글 1절만 따라 정규식 없이 한 글자씩 다시 짠 것
def 해(s):
    s = (s or '').strip(); n = len(s)
    덩 = []; i = 0
    while i < n:  # 이어진 숫자 덩어리
        if '0' <= s[i] <= '9':
            j = i
            while j < n and '0' <= s[j] <= '9': j += 1
            덩.append((i, s[i:j])); i = j
        else: i += 1
    딱 = [(p, d) for p, d in 덩 if len(d) == 4]
    앞말 = lambda p, w: s[:p].rstrip().endswith(w)
    for p, d in 딱:
        if 앞말(p, '실은'): return int(d), 1
    for p, d in 딱:
        if 1500 <= int(d) <= 2099: return int(d), 2
    for p, d in 딱:
        if d[0] == '4' and 앞말(p, '단기'): return int(d) - 2333, 3
    if len(덩) == 1 and len(덩[0][1]) == 8 == n and 1500 <= int(s[:4]) <= 2099: return int(s[:4]), 4
    return None, 5


보기 = {'2020.3': 2020, 'c2019': 2019, '[2005]': 2005, '2005(2007 3쇄)': 2005, '1998-2001': 1998, '2010 [실은 2011]': 2011, '1009, 2009': 2009,
      '단기 4290': 1957, '20190315': 2019, '201903': None, '20199': None, '98': None, '199': None, '[발행년불명]': None, '': None, '4290': None}
assert all(year(k) == v == 해(k)[0] for k, v in 보기.items())
규, 다름, 줄 = Counter(), Counter(), 0
for i in [l[0] for l in 앞['L']]:
    R, _ = read(i); c = [k for k in R[0] if re.search('발행년|발행연|출판년|출판연', k)][0]
    for v, n in Counter(r[c] for r in R).items():
        y, k = 해(v); 줄 += n; 규[k] += n
        if y != year(v): 다름[v] += n
print('[1] 줄', 줄, '맞은 규칙별 줄', dict(sorted(규.items())), '| 두 셈이 다른 줄', sum(다름.values()), list(다름)[:5])

# ---- 2. 꼬리표
어, 일 = '어', '일'
def 방가름(kid, adult): return lambda b: 어 if re.search(kid, b) else 일 if re.search(adult, b) else None
규칙 = {  # 번호: (① 어린이, ② 일반, ③ 못 가름, 방)
    '15091295': ('^(아동|유아|세종아동|세종유아)', '^청소년', '^서고', 방가름('아동|유아', '일반|종합|청소년|큰글자')),
    '15053055': ('^(아|유|이아)', '^(종|청)', '^서(?!산)', 방가름('아동|유아', '^(?!.*서고)')),
    '15088655': ('아동|그림책|빅북', '^청소년$|종합', '(?!)', 방가름('어린이', '종합자료실|문학자료실')),
    '15112366': ('^(C(?!T)|B)', '^P', '(?!)', 방가름('아동|유아', '학부모'))}
관들 = [('15091295', '대화도서관'), ('15091295', '진부도서관'), ('15091295', '봉평도서관'), ('15053055', '서산시립도서관'), ('15088655', '수영구도서관'), ('15088655', '망미도서관'), ('15112366', None)]


def 앞머리(s): return re.match(r'[^0-9]*', (s or '').strip())[0].strip()


def 가름(i, r, 방):
    a, b, c, d = 규칙[i]; p = 앞머리(r['청구기호'])
    return 어 if re.search(a, p) else 일 if re.search(b, p) else None if re.search(c, p) else d(r[방] or '')


캐, 새 = {}, []
for i, nm in 관들:
    if i not in 캐: 캐[i] = read(i)[0]
    R = 캐[i]; col = next(l[1] for l in 앞['L'] if l[0] == i); 방 = '자료실' if i == '15088655' else '자료실명'
    yc = [k for k in R[0] if re.search('발행년|발행연|출판년|출판연', k)][0]
    o = next(o for o in 앞['res'] if o['i'] == i and (nm is None or o['name'].endswith(nm))); 기준 = o['base']
    seen, Q = set(), []
    for r in R:
        if nm and r[col] != nm: continue
        g = r['등록번호']
        if g and g in seen: continue
        seen.add(g)
        if any(OUT.search(r.get(c) or '') for c in ('자료실', '자료실명', '배가상태')): continue
        Q.append(r)
    assert len(Q) == o['flt'], (i, len(Q), o['flt'])
    C03 = Q
    if i == '15088655': Q = [r for r in Q if 앞머리(r['청구기호']) not in ('전자책', 'DVD')]
    def 재기(S, f):
        G = defaultdict(list); 못 = 0
        for r in S:
            k = f(r)
            if k is None: 못 += 1; continue
            y = 해(r[yc])[0]
            if y is not None and y <= 기준 + 1: G[k].append(max(0, 기준 - y))
        return {k: (len(G[k]), Fr(100 * sum(a > 10 for a in G[k]), len(G[k]) or 1), sorted(G[k])[(len(G[k]) - 1) // 2] if G[k] else None) for k in (어, 일)}, 못
    f = lambda r: 가름(i, r, 방)
    c = Counter(f(r) for r in Q)
    판 = {'본': 재기(Q, f), '방': 재기(Q, lambda r: 규칙[i][3](r[방] or '')), '서고 뺌': 재기([r for r in Q if '서고' not in r[방]], f),
         'C03': 재기(C03, lambda r: 어 if re.search('어린이|아동|유아', r[방]) else 일)}
    새.append(dict(i=i, n=len(Q), c=c, 판=판, 됨=c[None] * 5 <= len(Q) and min(c[어], c[일]) >= 1000))
print('\n[2] 새 일곱 관 가운데 넓힐 수 있는 관', sum(x['됨'] for x in 새), '못 가름 몫 %', sorted(float(r1(Fr(100 * x['c'][None], x['n']))) for x in 새))
차 = lambda v: v[어][1] - v[일][1]
모두 = [dict(새=True, 용두=x['i'] == '15112366', **{t: 차(x['판'][t][0]) for t in x['판']}, 값=x['판']['본'][0], 됨=x['됨']) for x in 새]
이름 = {'본': '본', '방': '방 판', '서고 뺌': '서고 뺌', 'C03': 'C073-03 재현'}
for i, v in 나['결'].items():
    모두.append(dict(새=False, 용두=False, 됨=True, 값={k: (v['본'][j]['읽음'], Fr(v['본'][j]['원'] * 100), v['본'][j]['가운데']) for k, j in ((어, 0), (일, 1))}, **{t: Fr((v[z][0]['원'] - v[z][1]['원']) * 100) for t, z in 이름.items()}))
print('C073-03 재현: 12관 중 어린이가 큰 관', sum(x['C03'] > 0 for x in 모두), '/', len(모두))
for x in sorted(모두, key=lambda x: -x['본']):
    if x['됨']: print('  ', '새' if x['새'] else '앞', '어린이/일반', r1(x['값'][어][1]), r1(x['값'][일][1]), '가운데 나이', x['값'][어][2], x['값'][일][2], '권', x['값'][어][0], x['값'][일][0], '| 차이', {t: r1(x[t]) for t in 이름})
def 요약(t, X):
    s = [tuple(x[k] > 0 for k in ('본', '방', '서고 뺌')) for x in X]
    print(f'  [{t}] 관 {len(X)}: 어린이가 오래된 쪽 본 {sum(a[0] for a in s)} · 방 {sum(a[1] for a in s)} · 서고 뺌 {sum(a[2] for a in s)} | 세 판 모두 오래된 쪽 {sum(all(a) for a in s)}, 모두 새것 쪽 {sum(not any(a) for a in s)}, 갈림 {sum(any(a) and not all(a) for a in s)}',
          '| 가운데 어린이', r1(Fr(mid([x['값'][어][1] for x in X]))), '일반', r1(Fr(mid([x['값'][일][1] for x in X]))), '차이 범위', r1(min(x['본'] for x in X)), r1(max(x['본'] for x in X)), '가운데 차이', r1(Fr(mid([x['본'] for x in X]))))
X = [x for x in 모두 if x['됨']]
요약('새', [x for x in X if x['새']]); 요약('합', X); 요약('합, 용두 뺌', [x for x in X if not x['용두']]); 요약('새, 용두 뺌', [x for x in X if x['새'] and not x['용두']])

# ---- 3. 영어를 따로
N, NM = 가['N'], dict(가['NM'], E='영어')
def 판갈래(z, x):
    c, d2 = x[0], x[1][:2]
    if c == '-': return None
    if d2 == '74': return {'ㄱ': '7', 'ㄴ': None, 'ㄷ': 'E', 'ㄹ': None}[z]
    if d2 == '84' and z == 'ㄹ': return None
    return c
print('\n[3] 관', len(N))
for z in 'ㄱㄴㄷㄹ':
    TT = [가['topics']([(k,) + tuple(x[1:]) for x in o['L'] for k in [판갈래(z, x)] if k]) for o in N]
    for s in ('o10', 'med'):
        P = {k: [가['rank'](T, k, s) for T in TT] for k in ('0123456789E' if z == 'ㄷ' else '0123456789')}
        print(z, s, '| 1위', {NM[k]: v.count(1) for k, v in P.items() if v.count(1)}, '| 1·2위', {NM[k]: v.count(1) + v.count(2) for k, v in P.items() if v.count(1) + v.count(2)}, '| 순위 없음', {NM[k]: v.count(None) for k, v in P.items() if None in v}, '| 언어', Counter(map(str, P['7'])).most_common())
    print('   가운데 몫', {NM[k]: r1(Fr(mid([T[k]['o10'] for T in TT if k in T]))) for k in P if any(k in T for T in TT)})
# 저자 글자. load() 는 청구기호를 남기지 않아 다시 읽는다
RX = re.compile(r'(?<![0-9])([0-9]{3})(?![0-9])[0-9.]*[\s-]*(.?)')
짝, 몫모름 = [], []
for i in dict.fromkeys(o['i'] for o in N):
    R, _ = read(i); col, mp = next((l[1], l[2]) for l in 앞['L'] if l[0] == i)
    yc = [k for k in R[0] if re.search('발행년|발행연|출판년|출판연', k)][0]
    sc = [c for c in R[0] if re.match('자료실|서가$|배가상태$|자료상태$', c)]
    for o in [o for o in N if o['i'] == i]:
        기준 = next(x['base'] for x in 앞['res'] if (x['i'], x['name']) == (i, o['name'])); seen, G, n = set(), defaultdict(list), 0
        for r in R:
            if col and (r[col] not in mp or mp[r[col]][1] != o['name']): continue
            g = r.get('등록번호')
            if g:
                if g in seen: continue
                seen.add(g)
            if any(OUT.search(r[c] or '') for c in sc): continue
            n += 1; m = RX.search(r['청구기호'] or ''); y = 해(r[yc])[0]
            if not m or m[1][:2] != '74' or y is None or y > 기준 + 1: continue
            t = m[2]; G['로' if re.match('[A-Za-z]', t) else '한' if re.match('[가-힣ㄱ-ㅎ]', t) else '모'].append(max(0, 기준 - y))
        assert n == len(o['L'])
        assert sum(map(len, G.values())) == sum(x[1][:2] == '74' and x[2] is not None for x in o['L'])
        몫모름.append(Fr(100 * len(G['모']), sum(map(len, G.values())) or 1))
        if min(len(G['로']), len(G['한'])) >= 300: 짝.append([Fr(100 * sum(a > 10 for a in G[k]), len(G[k])) for k in '로한'] + [len(G['로']), len(G['한'])])
print('[3-2] 영어 책 저자 글자: 두 쪽 300 이상인 관', len(짝), '로마자가 더 큰 관', sum(a[0] > a[1] for a in 짝), '| 로마자', *(r1(Fr(g([a[0] for a in 짝]))) for g in (min, mid, max)), '| 한글', *(r1(Fr(g([a[1] for a in 짝]))) for g in (min, mid, max)), '| 권', sum(a[2] for a in 짝), sum(a[3] for a in 짝), '| 모름 몫 %', [r1(a) for a in sorted(몫모름)])
for a in sorted(짝, key=lambda a: a[1] - a[0]): print('   ', r1(a[0]), r1(a[1]), a[2], a[3])
