#!/usr/bin/env python3
"""P049 — 경기 자료실·열람실 시간 글 읽기(C049-12~14). 정의: lab/board/P049/자료실시간_정의_1121.md
쓰는 법: python3 code/P049_자료실시간_1121.py [자료 폴더=/home/claude] [관별 확인=1]
관 이름은 확인=1 일 때만 화면에 찍는다(파일로 남기지 않음)."""
import collections, csv, gzip, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from P044_휴관일풀기 import sig_key
import P041_중복정리_D as D
B = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'; SHOW = len(sys.argv) > 2
C = collections.Counter
RNG = re.compile(r'(\d{1,2})\s*(?::\s*(\d{2})|시)\s*[~\-∼～]\s*(\d{1,2})\s*(?::\s*(\d{2})|시)')
DAY = re.compile(r'평일|주말|법정공휴일|공휴일|휴일|(?<![0-9가-힣])[월화수목금토일](?:요일)?(?:\s?[~\-/ㆍ·,]?\s?[월화수목금토일](?:요일)?)*(?![가-힣])')
JOIN = re.compile(r'\s*(?:[,/·ㆍ.(]|및)?\s*')
SIDE = '어린이|아동|유아|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|일반열람실'
SPLIT = r'[,/·ㆍ]'

def groups(t, join=True):
    g = []
    for m in DAY.finditer(t):
        if join and g and JOIN.fullmatch(t[g[-1][1]:m.start()]): g[-1] = (g[-1][0], m.end())
        else: g.append((m.start(), m.end()))
    return [bool(re.search('[평월화수목금]', t[a:b])) for a, b in g]

def ranges(text, join=True):
    """[(평일인가, 시작, 끝, 방 글)]"""
    t = re.sub(r'\s+', ' ', text or ''); out = []; prev = 0
    for m in RNG.finditer(t):
        p = re.match(r'\s*\(+([^()]*)\)?', t[m.end():]); lab = p[1] if p else ''
        empty = not re.search('[가-힣]', re.sub('연중|동절기|하절기|동일|월', '', DAY.sub('', lab)))
        g = groups(lab, join) if p and empty else []
        if not g: g = groups(t[:m.start()], join)
        out.append((g[-1] if g else True, int(m[1]) * 60 + int(m[2] or 0), int(m[3]) * 60 + int(m[4] or 0), t[prev:m.start()] if empty else lab))
        prev = m.end() + (p.end() if p else 0)
    return out

def is_main(lab, side=SIDE, split=SPLIT):
    q = [x for x in re.split(split, lab) if re.search('[가-힣]', DAY.sub('', x).replace('및', ''))]
    return not q or any(not re.search(side, x) for x in q)

def read(text, side=SIDE, split=SPLIT, join=True):
    """None(모름) 또는 (20시에 엶, 평일 본 자료실 끝 시각)"""
    r = ranges(text, join)
    if not r: return None
    w = [(a, b) for d, a, b, lab in r if d and is_main(lab, side, split)]
    return any(a <= 1200 < b for a, b in w), max((b for _, b in w), default=None)

def yread(text):
    return max((b for d, a, b, _ in ranges(text) if d), default=None)

def hm(s):
    m = re.fullmatch(r'(\d{1,2}):(\d{2})', s or ''); return int(m[1]) * 60 + int(m[2]) if m else None
end = lambda v: 1440 if v == 1439 else v
n1 = lambda s: re.sub(r'\s', '', re.sub(r'\([^)]*\)', '', s))
def n2(s, c):
    s = re.sub(f'^({c}|{c[:-1]})(?=.{{2}})', '', n1(s)); s = re.sub('^(시립|군립)', '', s)
    return re.sub('도서관$', '', s) or s

def main():
    rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))
    G = rd(f'{B}/gov-lib-data/data/gg/TBGGIBLLBR/list.csv')
    ROWS = list(csv.DictReader(gzip.open(f'{B}/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
    x = [(i, r) for i, r in enumerate(ROWS) if r['LBRRY_SE'] in ('공공도서관', '어린이도서관')]; k = [len(ROWS), len(x)]
    for f in (D.nm, lambda r: ('교', D.HD.sub('', D.nm(r))) if D.HD.match(D.nm(r)) else ('', D.nm(r)), lambda r: (D.core(r), D.tail(r))): x = D.keep_latest(x, f)
    S = [r for _, r in x if sig_key(r)[0] == '경기도']
    for r in S:
        a, b = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])
        r['c'] = sig_key(r)[1]; r['e'] = end(b); r['n'] = a is not None and bool(b) and a <= 1200 < b; r['g'] = None
        r['wk'] = r['WEEKDAY_OPER_OPEN_HHMM'] + '-' + r['WEEKDAY_OPER_COLSE_HHMM']
    for g in G: g['c'] = g['시군구'].split()[0]; g['r'] = read(g['RECSROOM_OPEN_TM_INFO']); g['y'] = yread(g['READROOM_OPEN_TM_INFO']); g['u'] = False
    for eq in (lambda r, g: n1(r['LBRRY_NM']) == n1(g['LIBRRY_NM']), lambda r, g: n2(r['LBRRY_NM'], r['c']) == n2(g['LIBRRY_NM'], r['c']),
               lambda r, g: min(len(p := n2(r['LBRRY_NM'], r['c'])), len(q := n2(g['LIBRRY_NM'], r['c']))) >= 2 and (p in q or q in p)):
        P = [(i, j) for i, r in enumerate(S) if not r['g'] for j, g in enumerate(G) if not g['u'] and r['c'] == g['c'] and eq(r, g)]
        ci, cj = C(i for i, _ in P), C(j for _, j in P)
        for i, j in P:
            if ci[i] == cj[j] == 1: S[i]['g'] = G[j]; G[j]['u'] = True
    N = [r for r in S if r['n']]; J = [r for r in N if r['g'] and r['g']['r']]; O = [r for r in J if r['g']['r'][0]]
    pc = lambda a, b: f'{a}/{b} ({100*a/b:.1f}%)'
    print('줄', k, '→ 규칙 D', len(x), '→ 경기', len(S), '· 이음', sum(bool(r['g']) for r in S), '· 20시', len(N), '· 이어지고 읽힘', len(J))
    print('경기 자료에서 자료실 시각 못 읽음', sum(g['r'] is None for g in G))
    print('[C049-12] 자료실도 20시에 엶', pc(len(O), len(J)), '· 못 이은 관 모두 닫힘/모두 엶이면', pc(len(O), len(N)), pc(len(O) + len(N) - len(J), len(N)))
    for t, kw in (('넓은판', dict(side='일반열람실')), ('쉼표로만 나눔', dict(split=',')), ('안 나눔', dict(split='\0')), ('나란한 요일 말을 안 묶음', dict(join=False))):
        print('   ', t, sum(read(r['g']['RECSROOM_OPEN_TM_INFO'], **kw)[0] for r in J))
    L = [r for r in J if not r['g']['r'][0]]; print('   안 여는 관', len(L), '자료실 끝', C(r['g']['r'][1] for r in L))
    bu = [r for r in S if r['c'] == '부천시']; print('    부천', len(bu), '이음', sum(bool(r['g']) for r in bu), '20시', sum(r['n'] for r in bu), '자료실', sum(r['c'] == '부천시' for r in O))
    # 열람실 증거 열쇠
    JO = [r for r in rd(f'{HERE}/../lab/board/P041/P041_조례_맞대기_명단_D.csv') if r['시도'] == '경기도' and r['판정'] in ('열람실과 같음', '폐관만 열람실')]
    YE = [r for r in rd(f'{HERE}/../lab/board/P041/P041_맞대기_명단_D.csv') if r['시도'] == '경기도' and r['판'] == '느슨' and '-' in r['열람실자료_평일'] and r['열람실자료_평일'].split('-')[1][:4] == r['표준_평일'].split('-')[1].replace(':', '')]
    cty = lambda s: re.sub('^경기도 ', '', s).split()[0]
    K = {(cty(r['시군구']), r['표준_이름'], r['표준_평일']) for r in JO + YE}; K0 = {(b, c) for _, b, c in K}
    ev = lambda r: (r['c'], r['LBRRY_NM'], r['wk']) in K; ev0 = lambda r: (r['LBRRY_NM'], r['wk']) in K0
    E = [r for r in N if ev(r)]; EJ = [r for r in E if r in J]
    print('    열람실 증거(시군구 맞춤)', len(E), '· 이어지고 읽힘', len(EJ), '· 자료실 엶', pc(sum(r in O for r in EJ), len(EJ)), '· 모름', len(E) - len(EJ))
    F = [r for r in J if ev0(r)]; W = [r for r in F if not ev(r)]; print('    앞 열쇠(시군구 없음)', len(F), '· 엶', sum(r in O for r in F), '· 잘못 붙은 관', len(W), '그중 엶', sum(r in O for r in W), [(r['c'], r['LBRRY_NM']) for r in W] if SHOW else '')
    # 먼저 닫음
    R = lambda r: end(r['g']['r'][1]) if r['g']['r'][1] else None
    cmp_ = lambda r: '모름' if R(r) is None else '먼저' if R(r) < r['e'] else '같음' if R(r) == r['e'] else '늦음'
    e = [r for r in O if cmp_(r) == '먼저']
    print('[C049-13]', C(map(cmp_, O)), pc(len(e), len(O)), '· 시군', len({r['c'] for r in e}), '· 차이(분)', sorted(C(r['e'] - R(r) for r in e).items()), '· 자료실 끝→표준', C((R(r) // 60, r['e'] / 60) for r in e))
    print('    시군별', C(r['c'] for r in e).most_common(6), '· 닫힌 관까지 넣어', C(map(cmp_, J)), pc(sum(cmp_(r) == '먼저' for r in J), len(J)))
    e2 = [r for r in e if r['g']['y']]; print('    먼저 닫는 관 중 열람실 시각 있음', len(e2), '표준=열람실 끝', sum(end(r['g']['y']) == r['e'] for r in e2))
    for h in (20, 21, 22, 23): print('   ', h, '시에 여는 관: 표준', sum(r['e'] > h * 60 for r in J), '자료실', sum((R(r) or 0) > h * 60 for r in J))
    w = [read(r['g']['RECSROOM_OPEN_TM_INFO'], side='일반열람실')[1] for r in O]; print('    곁방도 자료실로 치면 먼저 닫음', sum(end(a) < r['e'] for a, r in zip(w, O)), '/', len(O))
    # 열람실 글과
    def cat(r):
        y = r['g']['y']; a = R(r) == r['e']
        if y is None: return '열람실 시각 없음·자료실과 ' + ('같음' if a else '다름')
        b = end(y) == r['e']; return '둘 다' if a and b else '자료실만' if a else '열람실만' if b else '둘 다 아님'
    print('[C049-14] 233관', C(map(cat, J)))
    c9 = '화성시 성남시 부천시 남양주시 안산시 평택시 안양시 파주시 시흥시'.split()
    n9 = [r for r in N if r['c'] in c9 and r['LBRRY_SE'] == '공공도서관']; y9 = [r for r in n9 if ev(r)]; j9 = [r for r in y9 if r in J]
    print('    9개 시 20시', len(n9), 'Y', len(y9), C(r['c'] for r in y9), '· 이어짐', len(j9), '· 자료실 엶', sum(r in O for r in j9), C(map(cat, j9)), '· 못 이음', [(r['c'], r['LBRRY_NM']) for r in y9 if r not in j9] if SHOW else len(y9) - len(j9))
    z9 = [r for r in n9 if not ev(r) and r in J]; print('    9개 시 Y 아닌 관 이어짐', len(z9), '엶', sum(r in O for r in z9), C(map(cat, z9)))
    t = [r for r in j9 if r in O]; print('    Y·엶', len(t), C(map(cmp_, t)))
    if SHOW:
        for r in J: print('  ', r['c'], r['LBRRY_NM'], r['wk'], r['g']['r'], r['g']['y'], cat(r), '|', r['g']['RECSROOM_OPEN_TM_INFO'][:110], '|', r['g']['READROOM_OPEN_TM_INFO'][:50])
if __name__ == '__main__': main()
