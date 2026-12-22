#!/usr/bin/env python3
"""P062: 도서관 조례·규칙에서 방(자료실 쪽/열람실 쪽)별 평일·하절기 시각을 뽑아 지자체로 세고 표준데이터 평일 닫는 시각과 맞댄다.
정의: lab/board/P062/정의_1121.md. 쓰는 법: python3 code/P062_방별시각_1121.py [자료 저장소 폴더=/home/claude] [표본 씨앗]
씨앗을 주면 표본 30개의 글과 뽑은 값을 화면에만 보인다. 지자체 이름 × 판정 파일은 만들지 않는다."""
import collections, csv, gzip, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
B = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'
ORD = os.path.join(B, 'gov-lib-data/data/ordinance'); GJ = '전남광주통합특별시'
EXCL = re.compile('작은|장난감|기증|이동도서관|사립|위탁|제적|사람책|학교마을|청사도서관|상생|영어도서관|공용어')
SIDE = re.compile('어린이|아동|유아|모자|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|장애|노약자|점자|초등')
T = r'(?:(오전|오후)?\s*(\d{1,2})\s*[:：]\s*(\d{2})|(오전|오후)?\s*(\d{1,2})\s*시(?!간)(?:\s*(\d{1,2})\s*분)?)'
RNG = re.compile(T + r'\s*(?:(?:~|∼|～|〜|–|-|―|부터|에서)\s*)+' + T)
ROOM = re.compile(r'(?:(?:초등이하|자료|도서|일반|자유|종합|어린이|유아|아동|청소년|디지털|전자|기타)\s+)?[가-힣A-Za-z0-9]*(?:자\s*료\s*실|열\s*람\s*실|실(?![가-힣])|실(?=(?:은|는|의|과|와|및|이|을|에|로)(?![가-힣])))|공부방|스터디\w*')
D1 = '월화수목금토일'
DAY = re.compile(r'평\s*일|주말|공휴일|휴일|휴관일|(?<![가-힣\d])[월화수목금토일](?:요일)?(?:\s*(?:~|∼|～|-|부터|ㆍ|·|・|,|，|/|및|와|과|\s)\s*[월화수목금토일](?:요일)?(?![가-힣]))+|[월화수목금토일]요일')
SEA = re.compile(r'하\s*절\s*기|동\s*절\s*기|여름|겨울|방학|시험\s*기간|\d{1,2}\s*월')
PAREN = re.compile(r'\s*\(([^()]*)\)')
LIB = re.compile(r'도서관|분관|본관')
MARK = [(1, r'[①-⑳]'), (2, r'\d{1,2}\.(?!\d)'), (3, r'[가-하]\.'), (4, r'(?:\d{1,2}|[가-하])\)')]


def tm(g):
    ap, h, m = (g[0], g[1], g[2]) if g[1] is not None else (g[3], g[4], g[5])
    h = int(h) + (12 if ap == '오후' and int(h) < 12 else 0)
    return h * 60 + int(m or 0)


def fmt(v): return f'{v // 60:02d}:{v % 60:02d}'


def kind(n):
    n = re.sub(r'\s', '', n)
    if SIDE.search(n): return 'S'
    if re.search('자료실|자료열람실|도서열람실|대출실', n): return 'R'
    if re.search('열람실|학습실|독서실|공부방|스터디', n): return 'Y'
    return 'X'


def weekday(ts):
    """요일 말 목록 → 평일(화·수·목 가운데 하나라도)인가"""
    for t in ts:
        if re.match(r'평', t): return True
        if '휴' in t or t == '주말': continue
        s = t.replace('요일', ''); d = [c for c in s if c in D1]
        S = set(d)
        for a, b in re.findall(r'([월화수목금토일])\s*(?:~|∼|～|-|부터)\s*([월화수목금토일])', s):
            i, j = D1.index(a), D1.index(b); S |= set(D1[i:j + 1] if i <= j else D1[i:] + D1[:j + 1])
        if S & set('화수목'): return True
    return False


def summer(seg, ts):
    j = ' '.join(ts)
    if re.search(r'방학|시험', j): return False
    ms = [int(x) for x in re.findall(r'(\d{1,2})\s*월', j)]
    if len(ms) == 2:
        a, b = ms
        return a <= 7 <= b if a <= b else (7 >= a or 7 <= b)
    if ms: return 7 in ms
    if re.search(r'하\s*절|여름', j): return True
    return not re.search(r'동\s*절|겨울', j)


def toks(seg):
    rooms = ['X' if re.match(r'\s*(?:이?외(?![가-힣])|[을를]?\s*제외)', seg[m.end():]) else kind(m.group()) for m in ROOM.finditer(seg)]
    days = [m.group() for m in DAY.finditer(seg)]; sea = [m.group() for m in SEA.finditer(seg)]
    return (set(rooms) or None, weekday(days) if days else None, summer(seg, sea) if sea else None, bool(LIB.search(seg)), bool(re.search(r'작은\s*도서관', seg)))


def after(s, pos):
    """범위 바로 뒤 괄호가 요일·철 말뿐이면 (요일, 철, 괄호 끝)"""
    m = PAREN.match(s, pos)
    if not m: return None
    q = m.group(1); d = [x.group() for x in DAY.finditer(q)]; e = [x.group() for x in SEA.finditer(q)]
    if not (d or e): return None
    rest = re.sub(r'다음\s*(?:해|연도)|부터|까지|말일|매주|\d{1,2}\s*일|[\s~∼～,ㆍ·・/-]', '', SEA.sub('', DAY.sub('', q)))
    return None if rest else (weekday(d) if d else None, summer(q, e) if e else None, m.end())


def body(path):
    t = open(os.path.join(ORD, 'text', path + '.md'), encoding='utf-8').read()
    t = re.sub(r'\A---\n.*?\n---\n', '', t, flags=re.S)
    return re.sub(r'<[^<>\n]*>+|〈[^〈〉\n]*〉', ' ', re.split(r'\n#+\s*부칙', t)[0])


def extract(t):
    out = []                       # (갈래 모음, 시작, 끝, 평일, 하절기)
    ctx, marked = {}, False
    for line in t.split('\n'):
        s = line.strip()
        if not s: continue
        if s.startswith('#'): ctx, marked = {}, False; continue
        lv = next((l for l, p in MARK if re.match(p, s)), 5 if marked else 0)
        marked = marked or lv in (1, 2, 3, 4)
        hits = list(RNG.finditer(s))
        for l in [l for l in ctx if l > lv or (l == lv and lv not in (0, 5))]: del ctx[l]
        par = [None, None, None]
        for l in sorted(ctx):
            for i in range(3):
                if ctx[l][i] is not None: par[i] = ctx[l][i]
        if not hits:
            a = toks(re.split(r'다만|단,', s)[0].replace('휴관일', '')); old = ctx.get(lv) if lv in (0, 5) else None
            ctx[lv] = [a[i] if a[i] is not None else (old[i] if old else None) for i in range(3)]
            continue
        cur, pos, first = list(par), 0, None
        for n, m in enumerate(hits):
            a = toks(s[pos:m.start()]); pos = m.end()
            if n and a[0] is None and a[1] is None and a[2] is None and not a[3]: continue
            if a[0] is not None: cur = [a[0], par[1], par[2]]
            elif a[3]: cur = [par[0], par[1], par[2]]
            if a[4] and a[0] is None: cur[0] = None
            for i in (1, 2):
                if a[i] is not None: cur[i] = a[i]
            use = list(cur); b = after(s, m.end())
            if b: use[1], use[2], pos = b[0] if b[0] is not None else cur[1], b[1] if b[1] is not None else cur[2], b[2]
            g = m.groups(); x, y = tm(g[:6]), tm(g[6:])
            if first is None: first = list(cur)
            if 300 <= x <= 780 and 720 <= y <= 1440 and y > x:
                out.append((frozenset(cur[0] or ()), x, y, use[1] is not False, use[2] is not False))
        if lv < 5:                 # 같은 줄의 첫 방은 아랫줄로 이어짐
            cut = re.search(r'다만|단,', s)
            if cut and cut.start() < hits[0].start(): first = toks(s[:cut.start()])   # 시각이 '다만' 뒤에만 있으면 앞 글의 방만 이어짐
            ctx[lv] = [first[0], None, None]
    return out


def sets(t):
    e = [x for x in extract(t) if x[3] and x[4]]
    return tuple({(x[1], x[2]) for x in e if k in x[0]} for k in 'RYS')


def laws():
    for r in csv.DictReader(open(os.path.join(ORD, 'index.csv'), encoding='utf-8-sig')):
        k = (r['광역'], r['기초'])
        if k[1].startswith('_') or '도서관' not in r['자치법규명'] or EXCL.search(r['자치법규명']): continue
        if k in (('인천광역시', '중구'), ('인천광역시', '동구')): continue
        yield (GJ if k[0] in ('전라남도', '광주광역시') else k[0], k[1]), r['종류'], r['경로'], body(r['경로'])


F = lambda S: ' / '.join(f'{fmt(a)}-{fmt(b)}' for a, b in sorted(S)) or '-'


def show(L):
    for k, kd, p, t in L:
        print('\n##', p, '\n   => R', *[F(x) + ' |' + n for x, n in zip(sets(t), (' Y', ' S', ''))])
        s = t.split('\n'); keep = set()
        for i, l in enumerate(s):
            if RNG.search(l) or (re.search(r'\d\s*(?:시(?!간)|:\s*\d\d)', l) and re.search('자료실|열람실', l)): keep |= set(range(max(0, i - 3), i + 1))
        for i in sorted(keep):
            if s[i].strip(): print('   ', s[i].strip()[:260])


def judge(A):
    R, Y, S = (set().union(*(sets(t)[i] for *_, t in A)) for i in range(3))
    if R and Y: c = '같은 시각이 있음' if R & Y else ('서로 다름' if {b for _, b in R} & {b for _, b in Y} else '서로 다름(닫는 시각도)')
    elif R: c = '자료실 쪽만'
    elif Y: c = '열람실 쪽만'
    elif S: c = '모름: 곁방만'
    elif any(RNG.search(t) for *_, t in A): c = '모름: 방 없는 시각만'
    elif any('별표' in t and re.search(r'(이용|운영|개관|열람)\s*시간', t) for *_, t in A): c = '모름: 시각 없음(별표 가능)'
    else: c = '모름: 시각 없음'
    return c, R, Y


def main():
    L = list(laws()); P = collections.defaultdict(list)
    for x in L: P[x[0]].append(x)
    print('법규', len(L), '지자체', len(P))
    hit = sorted((x for x in L if any(sets(x[3])[:2])), key=lambda x: x[2])
    miss = [x for x in L if not any(sets(x[3])[:2]) and re.search('자료실|열람실|학습실', x[3]) and RNG.search(x[3])]
    print('R·Y 를 뽑은 법규', len(hit), '| 방 낱말과 시각이 있는데 못 뽑은 법규', len(miss))
    if len(sys.argv) > 2:
        if sys.argv[2] == 'miss': show(miss)
        elif sys.argv[2] == 'all': show(hit)
        else: show(random.Random(int(sys.argv[2])).sample(hit, 30))
        return
    show([x for x in L if x[0][1] == '부천시' and any(sets(x[3])[:2])])
    J = {k: judge(v) for k, v in P.items()}
    print('\n지자체 판정', collections.Counter(j[0] for j in J.values()).most_common())
    D = {k: j for k, j in J.items() if j[0].startswith('서로 다름')}
    print('서로 다름', len(D), '법규 종류', collections.Counter('+'.join(sorted({x[1] for x in P[k] if any(sets(x[3])[:2])})) for k in D))
    C = {k: j for k, j in D.items() if '닫는' in j[0]}
    print('  닫는 시각: 자료실이 모두 먼저', sum(max(b for _, b in j[1]) < min(b for _, b in j[2]) for j in C.values()), '/', len(C),
          '| 자료실 끝이 모두 18:00 이하', sum(max(b for _, b in j[1]) <= 1080 for j in C.values()), '| 열람실 끝이 모두 20:00 넘음', sum(min(b for _, b in j[2]) > 1200 for j in C.values()))
    from P041_중복정리_D import dedup_D
    std = dedup_D(list(csv.DictReader(gzip.open(os.path.join(B, 'culture-standard/data/lbrry/latest.csv.gz'), 'rt', encoding='utf-8-sig'))))
    print('표준 규칙 D 공공도서관', sum(r['LBRRY_SE'] == '공공도서관' for r in std))
    gap = sorted(min(b for _, b in j[2]) - max(b for _, b in j[1]) for j in C.values())
    print('  열람실 가장 이른 끝 − 자료실 가장 늦은 끝(분)', dict(sorted(collections.Counter(gap).items())))
    V = {}
    cnt, dom, late, has = collections.Counter(), collections.Counter(), collections.Counter(), 0
    for k, j in C.items():
        c = collections.Counter()
        for r in std:
            sd = GJ if r['CTPRVN_NM'] in ('전라남도', '광주광역시') else r['CTPRVN_NM']
            if (sd, r['SIGNGU_NM']) != k or r['LBRRY_SE'] != '공공도서관' or '교육' in r['OPER_INSTITUTION_NM']: continue
            m = re.fullmatch(r'(\d{1,2}):(\d{2})(?::\d{2})?', r['WEEKDAY_OPER_COLSE_HHMM'].strip()); v = int(m[1]) * 60 + int(m[2]) if m else 0
            g = '모름' if not v else '열람실 쪽' if v in {b for _, b in j[2]} else '자료실 쪽' if v in {b for _, b in j[1]} else '어느 쪽도 아님'
            c[g] += 1
            if v: V.setdefault(k, []).append(v)
            if v > 1200: late[g] += 1
        cnt += c; has += bool(c); c.pop('모름', None)
        if c: q = c.most_common(2); dom[q[0][0] if len(q) == 1 or q[0][1] > q[1][1] else '섞임'] += 1
        else: dom['표준에 관·시각 없음'] += 1
    print('맞대기: 표준에 관 있는 곳', has, '관', sum(cnt.values()), dict(cnt), '\n  지자체 다수', dict(dom), '\n  폐관 20:00 넘는 관', dict(late))
    print('  표준에 관·시각이 없는 곳의 시도', collections.Counter(k[0] for k in C if k not in V))
    # 우연히 같을 몫: 지자체끼리 법규 시각을 서로 바꿔 붙임(1,000번, 씨앗 62)
    K = sorted(V); E = {k: ({b for _, b in C[k][1]}, {b for _, b in C[k][2]}) for k in K}; rg = random.Random(62); A = []
    for _ in range(1000):
        q = K[:]; rg.shuffle(q)
        A.append((sum(v in E[b][1] for a, b in zip(K, q) for v in V[a]), sum(v in E[b][0] for a, b in zip(K, q) for v in V[a])))
    n = sum(map(len, V.values())); f = lambda x: f'{x/n:.1%}'
    for i, t in ((0, '열람실'), (1, '자료실')):
        z = sorted(a[i] for a in A); print('  바꿔 붙였을 때', t, '쪽과 같은 몫: 가운데', f(z[500]), '95%', f(z[25]), f(z[974]))
    t = [sum(v in E[k][1] for v in V[k]) / len(V[k]) for k in K]; u = [sum(v in E[k][0] for v in V[k]) / len(V[k]) for k in K]
    print('  지자체마다 같은 무게: 열람실 쪽', f'{sum(t)/len(t):.1%}', '자료실 쪽', f'{sum(u)/len(u):.1%}', '| 관 수 많은 5곳이 차지한 관', sum(sorted(map(len, V.values()))[-5:]), '/', n)


if __name__ == '__main__':
    main()
