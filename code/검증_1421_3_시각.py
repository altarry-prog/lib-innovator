# 검증원 3 — 경기 자료 시각 글 읽기 (lab/board/P049/자료실시간_정의_1121.md 1~5절을 글만 보고 새로 짬)
import re
T = r'(\d{1,2})\s*(?::\s*(\d{2})|시)'
RNG = re.compile(T + r'\s*[~\-∼～]\s*' + T)
DAY = re.compile(r'평일|주말|법정공휴일|공휴일|휴일|(?<![0-9가-힣])[월화수목금토일](?:요일)?(?:\s?[~\-/ㆍ·,]?\s?[월화수목금토일](?:요일)?)*(?![가-힣])')
JOIN = re.compile(r'\s*(?:[,/·ㆍ.(]|및)?\s*')
SIDE = re.compile('어린이|아동|유아|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|일반열람실')
HAN = re.compile('[가-힣]')
def groups(s):
    g = []
    for m in DAY.finditer(s):
        if g and JOIN.fullmatch(s[g[-1][1]:m.start()]): g[-1][1] = m.end(); g[-1][2] += m.group()
        else: g.append([m.start(), m.end(), m.group()])
    return g
def read(txt):
    """[(시작분, 끝분, 평일?, 본자료실?)]"""
    s = re.sub(r'\s+', ' ', txt or ''); out = []; prev = 0
    for m in RNG.finditer(s):
        a = int(m[1])*60 + int(m[2] or 0); b = int(m[3])*60 + int(m[4] or 0)
        p = re.match(r'\s*\(+([^()]*)\)?', s[m.end():]); inner = p[1] if p else ''
        empty = p is not None and not HAN.search(re.sub('연중|동절기|하절기|동일|월', '', DAY.sub('', inner)))
        gi = groups(inner) if empty else []
        g = gi or groups(s[:m.start()])
        wd = bool(re.search('[평월화수목금]', g[-1][2])) if g else True
        room = inner if p and not empty else s[prev:m.start()]
        parts = [x for x in (DAY.sub('', q).replace('및', '') for q in re.split('[,/·ㆍ]', room)) if HAN.search(x)]
        out.append((a, b, wd, not parts or any(not SIDE.search(x) for x in parts)))
        prev = m.end() + (p.end() if p else 0)
    return out
def recs(txt):
    """None=모름, ''=본 자료실 평일 없음, 분"""
    r = read(txt)
    if not r: return None
    e = [b for a, b, w, h in r if w and h]
    return max(e) if e else ''
def readroom(txt):
    e = [b for a, b, w, h in read(txt) if w]
    return max(e) if e else None
def n1(s): return re.sub(r'\s', '', re.sub(r'\([^)]*\)', '', s))
def n2(s, city):
    s = n1(s)
    for c in (city, city[:-1]):
        if s.startswith(c) and len(s) - len(c) >= 2: s = s[len(c):]; break
    s = re.sub('^(시립|군립)', '', s)
    return s[:-3] if s.endswith('도서관') and len(s) > 3 else s
def link(L, R, steps):
    """L,R: [(시군, dict)] ; steps: 두 줄 -> bool. 서로 하나씩일 때만."""
    pair, cnt = {}, []
    for f in steps:
        l = [i for i in range(len(L)) if i not in pair]; used = set(pair.values()); r = [j for j in range(len(R)) if j not in used]
        c = {i: [j for j in r if L[i][0] == R[j][0] and f(L[i], R[j])] for i in l}
        back = {}
        for i, js in c.items():
            for j in js: back.setdefault(j, []).append(i)
        new = {i: js[0] for i, js in c.items() if len(js) == 1 and len(back[js[0]]) == 1}
        pair.update(new); cnt.append(len(new))
    return pair, cnt
