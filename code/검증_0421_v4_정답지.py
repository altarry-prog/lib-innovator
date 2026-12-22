"""검증원-4 C092-04 — 정답지와 네 답 맞대기 (주장 문장만 보고 새로 짬)."""
import csv, re
B = '/home/claude/lib-innovator/출품/시연/도서관-규칙-답하기/채점/둘째/'
rd = lambda p: list(csv.DictReader(open(B+p, encoding='utf-8-sig')))
doc = lambda s: re.sub(r'[\sㆍ·]', '', s.split('/')[-1])
doc_a = lambda s: re.sub(r'[\sㆍ·]', '', s)
def art(s):
    m = re.search(r'제\s*\d+\s*조(?:\s*의\s*\d+)?', s); return re.sub(r'\s', '', m[0]) if m else ''
G = {}
for r in rd('정답.csv'): G.setdefault((r['차례'], r['물음']), []).append(r)
print('정답 줄', sum(map(len, G.values())), '문항', len(G))
for f in ('ㄷ', '해법', 'ㄱ', 'ㄴ'):
    A = rd('답/답_'+('해법' if f == '해법' else '바닥선'+f)+'.csv'); ok = 0; bad = []
    assert len({(a['차례'], a['물음']) for a in A}) == len(A) == 120
    for a in A:
        g = G[a['차례'], a['물음']]
        h = any(doc(x['문서']) == doc_a(a['문서']) and art(x['조']) == art(a['조']) and (a['물음'] not in ('Q2', 'Q3', 'Q4') or x['값'] == a['값']) for x in g)
        ok += h
        if not h: bad.append((a['차례'], a['기초'], a['물음'], a['문서'][-14:], a['조'], a['값'], '정답:', [(x['문서'][-14:], x['조'], x['값']) for x in g]))
    print(f, ok)
    if f in ('ㄷ', '해법'):
        for b in bad: print('  ', b)
