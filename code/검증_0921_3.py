"""검증원 3 (2026-12-22 0921): C039-09·C039-10 을 주장 문장만 보고 새로 계산. C028-08 의 48건 묶음 산수도 확인."""
import csv, re, os, json
from collections import Counter, defaultdict
G = os.environ.get('GOVLIB', '/home/claude/gov-lib-data') + '/data/'
csv.field_size_limit(10**9)
rd = lambda p: list(csv.DictReader(open(G + p, encoding='utf-8-sig')))
nsp = lambda s: re.sub(r'\s+', '', s)

# ---------- C028 ----------
S = {r['BILL_NO']: r for r in rd('assembly/summaries.csv')}
B = [r['BILL_NO'] for r in rd('assembly/culture_bills.csv') if re.match('도서관법|작은도서관 진흥법|독서문화진흥법', r['BILL_NAME'])]
B48 = {b for b in B if S.get(b, {}).get('SUMMARY', '').strip()}
# 내가 요약을 읽고 매긴 것. 새: 하는 쪽이 '~가/~는/~이/~로 하여금' 꼴. 별로: '시ㆍ도별로 … 지정·설립하여 운영할 수 있도록'(주어 없음)
새 = '2102222 2103020 2103707 2105253 2109931 2113417 2114438 2117328 2117629 2119335 2120117 2201659 2205784 2217373'.split()
별로 = '2120911 2206235'.split()
장소상대 = '2201633 2208583'.split()
역할 = ['2223523']
주어없음 = '2108459 2203074 2121763 2217294'.split()
넓힘 = '2110585 2223194'.split()
아니오 = B48 - set(새 + 별로 + 장소상대 + 역할 + 주어없음 + 넓힘)
print('C028', len(B), len(B48), dict(새=len(새), 별로=len(별로), 장소상대=2, 역할=1, 주어없음=len(주어없음), 넓힘=2, 아니오=len(아니오)))
assert set(새 + 별로 + 장소상대 + 역할 + 주어없음 + 넓힘) <= B48
print(' 아니오', sorted(아니오))

# ---------- C039 ----------
A = [r for r in rd('ordinance/index.csv') if r['종류'] == '조례']
P0 = [r for r in A if '작은도서관' in nsp(r['자치법규명'])]
gone = lambda r: r['광역'] == '인천광역시' and r['기초'] in ('중구', '동구')
P = [r for r in P0 if not gone(r)]
raw = [r for r in A if '작은도서관' in r['자치법규명']]
print('판', len(P0), len(P), '곳', len({(r['광역'], r['기초']) for r in P}), '본청', sum(r['기초'] == '_본청' for r in P),
      '붙여쓴 이름', len(raw), len([r for r in raw if not gone(r)]), [(r['광역'], r['기초']) for r in P if r not in raw])

LAW = r'「\s*(도\s*서\s*관\s*법|작\s*은\s*도\s*서\s*관\s*진\s*흥\s*법)\s*」'
ART = r'\s*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?'
Q = '"“”„‟\'‘’'
OLD_D = {'12': ['도서관정보정책위원회'], '18': ['국립중앙도서관'], '30': ['운영위원회'], '33': ['사용료', '이용료'], '38': ['학교도서관']}
G_ = {'36': ['등록', '폐관'], '38': ['등록', '폐관'], '37': ['평가'], '34': ['운영위원회'], '48': ['사용료', '이용료', '복사'], '11': ['국가도서관위원회'],
      '45': ['시설', '사서', '자료'], '43': ['사서'], '46': ['개인정보'], '47': ['기부', '기증'], '32': ['업무']}
I_ = {'14': ['종합계획'], '15': ['시행계획'], '35': ['지원'], '43': ['자격요건']}
S_ = {'2': ['도서관'], '3': ['책무', '지원', '시책'], '5': ['설치', '운영', '지원'], '6': ['위원회', '운영'], '7': ['협력'], '8': ['시범지구'],
      '9': ['대부', '재산'], '10': ['후원', '기부'], '12': ['조사'], '13': ['협회'], '14': ['포상']}
has = lambda ws, *t: any(w in x for w in ws for x in t)

def judge(law, n, d, t):
    if law == '작':
        if '목적' in t:
            return ('현행', 's') if n == '12' and '조사' in d else ('목적 조', '')
        return ('현행', 's') if has(S_.get(n, []), d, t) else ('모름', '')
    if n == '2' and re.match(r'제\d+호', d): return '옛', 'a'
    if n in ('31', '31의2') and has(['등록', '폐관'], d, t): return '옛', 'b'
    if n in ('5', '6') and has(['시설', '사서'], d) and '기준' in d: return '옛', 'c'
    if has(OLD_D.get(n, []), d): return '옛', 'd'
    if n == '4' and ((re.match('제[12]항', d) and '도서관' in d) or '주민의참여와자치' in d): return '현행', 'e'
    if n == '3' and re.match(r'제\d+호', d) and has(['도서관', '자료', '사서'], d): return '현행', 'f'
    if has(G_.get(n, []), d, t) or (n == '29' and d.startswith('제1항') and has(['설립', '설치'], d)): return '현행', 'g'
    if has(I_.get(n, []), d, t): return '현행', 'i'
    return ('목적 조', '') if '목적' in t else ('모름', '')

def body(r):
    t = open(G + 'ordinance/text/' + r['경로'] + '.md', encoding='utf-8').read()
    t = re.sub(r'\A---\n.*?\n---\n', '', t, count=1, flags=re.S)
    return re.split(r'^## 부칙', t, maxsplit=1, flags=re.M)[0]

rank = {'옛': 0, '현행': 1, '모름': 2, '목적 조': 3}
cites, bodies = {}, {}
for r in P:
    k = r['경로']; b = bodies[k] = body(r); spots = []
    kind = lambda s: '작' if nsp(s).startswith('작은') else '도'
    for m in re.finditer(LAW + r'\s*(?:\([^()]*\))?' + ART, b): spots.append((kind(m[1]), m))
    for a in re.finditer(LAW + r'\s*\(\s*이하\s*[' + Q + r']\s*([^' + Q + r']+?)\s*[' + Q + ']', b):
        for m in re.finditer(r'(?<![가-힣])()' + re.escape(a[2]) + ART, b):
            spots.append((kind(a[1]), m))
    heads = [(h.start(), nsp(h[1])) for h in re.finditer(r'^#+\s*제\s*\d+\s*조(?:\s*의\s*\d+)?\s*\((.*)\)', b, flags=re.M)]
    for law, m in spots:
        n = m[2] + ('의' + m[3] if m[3] else '')
        t = ([x for p, x in heads if p <= m.start()] or [''])[-1]
        cites.setdefault((k, law, n), []).append(judge(law, n, nsp(b[m.end():m.end() + 120])[:70], t))
final = {c: min(v, key=lambda j: (rank[j[0]], j[1] == 'i')) for c, v in cites.items()}
cnt = Counter((c[1], j[0]) for c, j in final.items())
old = {c[0] for c, j in final.items() if j[0] == '옛'}
print('C039-09 인용 조례', len({c[0] for c in final}), '인용', len(final), dict(cnt))
print(' 옛 번호별', Counter(c[2] for c, j in final.items() if j[0] == '옛'), '옛 조례', len(old))
print(' 모름', [(c, j) for c, j in final.items() if j[0] == '모름'])

st = defaultdict(set)
for c, j in final.items():
    if c[1] == '도' and j[0] in ('옛', '현행') and j[1] != 'i': st[c[0]].add(j[0])
tab = defaultdict(Counter)
for r in P:
    d = r['공포일자']; s = st.get(r['경로'], set())
    g = ('뒤 ' + r['제개정구분']) if d >= '2022-12-08' else ('사이' if d >= '2021-12-07' else '전')
    tab[g]['전체'] += 1
    if s: tab[g]['가를 수 있음'] += 1; tab[g]['+'.join(sorted(s))] += 1
    if g == '사이' and s == {'현행'}: print('  사이 현행', r['광역'], r['기초'])
for g in tab: print('C039-10', g, dict(tab[g]))
B_ = {k: nsp(b) for k, b in bodies.items()}
for name, rx in dict(국공립='국공립작은도서관', 국점공립='국[ㆍ·・･‧∙•,，、]공립작은도서관', 제36조1항3호='제36조제1항제3호', 공립='공립작은도서관').items():
    print(' 낱말', name, sum(bool(re.search(rx, x)) for x in B_.values()))
# 인천 두 구가 191개 판에서 어느 칸이었나
print([(r['기초'], r['공포일자']) for r in P0 if gone(r)])
