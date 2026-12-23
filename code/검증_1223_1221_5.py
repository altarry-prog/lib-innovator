#!/usr/bin/env python3
"""검증원 5 (2026-12-23 12:21) — C122-01~03, C129-01~02, C114-08~09 을 주장 문장과 원천만 보고 다시 셈.
연구원 코드(P122_*·P129_*·P114_*)는 보지 않았다.
쓰는 법: python3 -I 검증_1223_1221_5.py <gov-lib-data(a55f6ebd)> <culture-standard(8e4c6fb)> <gov-lib-data(4d180fd)> [122|129|114]
"""
import sys, csv, re, unicodedata, collections, glob, os, gzip, datetime, calendar
csv.field_size_limit(10**9)
A, CS, B = sys.argv[1:4]
which = sys.argv[4] if len(sys.argv) > 4 else 'all'
C = collections.Counter

def rd(p):
    op = gzip.open if p.endswith('.gz') else open
    with op(p, 'rt', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

# ---------------------------------------------------------------- P122
SH = {'충청북도':'충북','충청남도':'충남','전라북도':'전북','전라남도':'전남','경상북도':'경북','경상남도':'경남','전북특별자치도':'전북'}
def sido2(s): return SH.get(s, s[:2])
FULL = {}
for f in ['서울특별시','부산광역시','대구광역시','인천광역시','광주광역시','대전광역시','울산광역시','세종특별자치시','경기도','강원특별자치도','강원도',
          '충청북도','충청남도','전북특별자치도','전라북도','전라남도','경상북도','경상남도','제주특별자치도','제주도']:
    FULL.setdefault(sido2(f), []).append(f)
def stem(g): return g[:-1] if len(g) >= 3 else g
def clean(s):
    s = unicodedata.normalize('NFKC', s)
    s = re.sub(r'\([^()]*\)', '', s)
    return re.sub(r'[^0-9A-Za-z가-힣]', '', s)
def nm(s, sd, sg, mode='loop'):
    """앞의 시도·시군구 이름, 시립·구립·군립·도립·립을 뗀다. loop: 뗄 게 없을 때까지 / once: 시도→시군구→립 한 번씩"""
    n = clean(s)
    places = sorted({*FULL.get(sd, []), sd, sg, stem(sg)} - {''}, key=len, reverse=True)
    rip = ['시립','구립','군립','도립','립']
    def cut(n, L):
        for p in L:
            if n.startswith(p) and len(n) > len(p): return n[len(p):]
        return n
    if mode.startswith(('nostem', '시도온이름')):   # 시군구 이름은 끝 글자 붙은 그대로만(주장 글자 그대로)
        full = sorted(FULL.get(sd, []), key=len, reverse=True)
        if mode.startswith('시도온이름'):
            # 맞춰 보려고 만든 꼴: 시도는 온이름(+ 'OO시')만 떼고 줄임말(경북·대구)은 그대로 둠. 시군구는 온이름과 끝 글자 뗀 이름
            if mode == '시도온이름+시': full = full + [sd + '시']
            return cut(cut(cut(n, full), sorted({sg, stem(sg)} - {''}, key=len, reverse=True)), rip)
        if mode == 'nostem_short': full = full + [sd]
        if mode == 'nostem_loop':
            L = full + [sd, sg] + rip
            while (m := cut(n, [x for x in L if x])) != n: n = m
            return n
        return cut(cut(cut(n, full), [sg] if sg else []), rip)
    if mode == 'once':
        n = cut(n, sorted({*FULL.get(sd, []), sd}, key=len, reverse=True))
        n = cut(n, sorted({sg, stem(sg)} - {''}, key=len, reverse=True))
        return cut(n, rip)
    if mode == 'norip_loop':
        while (m := cut(n, places)) != n: n = m
        return cut(n, rip)
    while (m := cut(n, places + rip)) != n: n = m
    return n
FIVE = {'접근로':{'주출입구 접근로'}, '주차':{'장애인전용주차구역'}, '높이차이':{'주출입구 높이차이 제거','주출입구높이차이제거(경사로)'},
        '문':{'주출입구(문)','주출입문'}, '화장실':{'장애인사용가능화장실'}}
def fl(x):
    try: return float(str(x).replace(',', ''))
    except ValueError: return None

def load122(mode):
    acc = rd(f'{A}/data/access_facility/library.csv'); ch = rd(f'{A}/data/chongram-lib/list.csv'); bd = rd(f'{A}/data/building/library_building.csv')
    def key(sd, sg, name):
        sd = sido2(sd)
        sg = sg.split()[0] if sg.split() else ''
        if sg == '부산광역시진구': sg = '부산진구'
        if sd == '세종': sg = ''
        return sd, sg, nm(name, sd, sg if sg else '세종시' if sd == '세종' else '', mode)
    for r in acc: r['k'] = key(r['시도'], r['시군구'], r['시설명'])
    for r in ch:
        w = r['instAddr'].split() + ['', '']
        r['k'] = key(w[0], w[1], r['lbrryNm'])
    for r in bd: r['k'] = key(r['시도'], r['시군구'], r['이름'])
    return acc, ch, bd

def p122(mode, verbose=False):
    acc, ch, bd = load122(mode)
    rec = [r for r in acc if r['기구표확인'].strip()]
    ca, cc, cb = C(r['k'] for r in rec), C(r['k'] for r in ch), C(r['k'] for r in bd)
    call = C(r['k'] for r in acc)
    chk = {r['k']: r for r in ch if cc[r['k']] == 1}
    bdk = {r['k']: r for r in bd if cb[r['k']] == 1}
    out = {}
    for tag, cnt in (('기록300에서 하나', ca), ('645에서 하나', call)):
        link = [(r, chk[r['k']]) for r in rec if cnt[r['k']] == 1 and r['k'] in chk]
        miss = C(); miss_big = C(); big = 0
        for r, c in link:
            have = {t.strip() for t in r['기구표'].split(',')}
            m = [f for f, S in FIVE.items() if not have & S]
            b = bdk.get(r['k']); area = fl(b['연면적㎡']) if b else None
            if area is None or area < 10: area = fl(c['fcar'])
            miss.update(m)
            if area is not None and area >= 1000: big += 1; miss_big.update(m)
        print(f'[C122-01 {mode} · {tag}] 기록 {len(rec)} 이어진 관 {len(link)} 칸 {5*len(link)} 빈칸 {sum(miss.values())} | 1000㎡+ {big}곳 {5*big}칸 빈칸 {sum(miss_big.values())} {dict(miss_big)}')
        out[tag] = link
    # C122-03
    allk = set(call)
    un = [r for r in ch if cc[r['k']] == 1 and r['k'][0] not in ('광주', '전남')]
    no = [r for r in un if r['k'] not in allk]
    bg = [r for r in un if (fl(r['fcar']) or 0) >= 1000]
    print(f'[C122-03 {mode}] 열쇠 하나 {len(un)} 가운데 없음 {len(no)} | 1000㎡+ {len(bg)} 가운데 {sum(r["k"] not in allk for r in bg)}')
    return out['기록300에서 하나']

SG_ALL = None; CAND = None
def p122_2(link, tail_mode='own'):
    """ㄱ~ㅁ. 앞 글자 규칙의 '시도·시군구 이름'을 그 관의 것만(own) / 전국 모두(all)"""
    global SG_ALL, CAND
    if CAND is None:
        cons = []
        for p in sorted(glob.glob(f'{A}/data/g2b_culture/contract*.csv')):
            for r in rd(p): cons.append((r.get('cntrctNm') or '', r.get('cntrctInsttNm') or ''))
        for r in rd(f'{A}/data/g2b_culture/works.csv'):
            cons.append(((r.get('cntrctNm') or '') or (r.get('cnstwkNm') or ''), r.get('cntrctInsttNm') or ''))
        sq = lambda s: re.sub(r'[^0-9A-Za-z가-힣]', '', unicodedata.normalize('NFKC', s))
        cand = []
        for n, i in cons:
            q = sq(n)
            if '도서관' in q and re.search(r'(승강기|엘리베이터|엘레베이터).*(유지|보수|관리|점검|교체|수리)', q) and not re.search('덤웨이터|화물|도서용', q):
                cand.append((q, sq(i)))
        CAND = cand, len(cons)
    cand, ncons = CAND
    if SG_ALL is None:
        SG_ALL = {w[1] for r in rd(f'{A}/data/chongram-lib/list.csv') if len(w := r['instAddr'].split()) > 1 and w[1][-1] in '시군구'}
    hit = []; nol = []; skipped = 0
    for r, c in link:
        sd, sg, n = r['k']
        if n.startswith('도서관'): skipped += 1; continue
        if tail_mode == 'own': ends = {sd, *FULL[sd], sg, stem(sg)}
        elif tail_mode == '전국·두글자도뗌': ends = {x for k, v in FULL.items() for x in (k, *v)} | SG_ALL | {g[:-1] for g in SG_ALL}
        else: ends = {x for k, v in FULL.items() for x in (k, *v)} | SG_ALL | {stem(g) for g in SG_ALL}
        ends = tuple(e for e in ends | {'교육청', '립', '년', '년도'} if e)
        ok = None
        for q, i in cand:
            if stem(sg) not in q and stem(sg) not in i: continue
            for m in re.finditer(re.escape(n), q):
                pre = q[:m.start()]
                if not pre or not re.match('[가-힣]', pre[-1]) or pre.endswith(ends): ok = q; break
            if ok: break
        if ok:
            hit.append(r['k'])
            if '승강기' not in {t.strip() for t in r['기구표'].split(',')}: nol.append((r['k'], ok))
    print(f'[C122-02 앞글자={tail_mode}] 계약 {ncons} 걸린 계약 {len(cand)} 도서관으로 시작해 뺀 관 {skipped} | 승강기 있다고 본 관 {len(hit)} 그 가운데 기구표에 없음 {len(nol)}')
    return hit, nol

if which in ('all', '122'):
    for m in ('nostem', '시도온이름', '시도온이름+시', 'loop', 'once'):
        L = p122(m)
        for t in ('own', 'all', '전국·두글자도뗌'): p122_2(L, t)

# ---------------------------------------------------------------- P129
def day(s):
    s = re.sub(r'\D', '', s or '')
    try: return datetime.date(int(s[:4]), int(s[4:6]), int(s[6:8])) if len(s) == 8 else None
    except ValueError: return None
def fname(s):
    s = re.sub(r'\([^()]*\)|\[[^\[\]]*\]', '', s)
    s = re.sub(r'제?\s*\d+\s*회|20\d\d\s*년?|\d+', '', s)
    return re.sub(r'[^가-힣A-Za-z]', '', s).lower()
def pairs(rows, inst, name, st, en):
    d = collections.defaultdict(lambda: collections.defaultdict(set)); used = 0
    for r in rows:
        n = fname(r[name]); a, b = day(r[st]), day(r[en])
        if len(n) < 2 or not a or not b or not 0 <= (b - a).days <= 30: continue
        used += 1; d[(r[inst], n)][a.year].add(a)
    out = []
    for k, ys in d.items():
        y1 = {y: next(iter(v)) for y, v in ys.items() if len(v) == 1}
        p = [(y1[y], y1[y + 1]) for y in y1 if y + 1 in y1 and not {y, y + 1} & {2020, 2021}]
        if p: out.append((k, *max(p)))
    return used, len(d), out
def nth(a):
    y = a.year + 1; w = (a.day - 1) // 7
    f = datetime.date(y, a.month, 1); d0 = 1 + (a.weekday() - f.weekday()) % 7 + 7 * w
    if d0 > calendar.monthrange(y, a.month)[1]: d0 -= 7
    return datetime.date(y, a.month, d0)
def same(a):
    try: return a.replace(year=a.year + 1)
    except ValueError: return datetime.date(a.year + 1, 2, 28)
if which in ('all', '129'):
    u, k, P = pairs(rd(f'{CS}/data/festival/latest.csv.gz'), 'INSTT_CODE', 'FSTVL_NM', 'FSTVL_START_DATE', 'FSTVL_END_DATE')
    print(f'[C129-01] 쓴 줄 {u} 열쇠 {k} | 100 미만: {len(P) < 100}')   # 짝 수는 메모대로 찍지 않는다
    u, k, P = pairs(rd(f'{B}/data/gg/CultureFestival/list.csv'), 'PROMOTER_INST_NM', 'FASTVL_NM', 'FASTVL_BEGIN_DE', 'FASTVL_END_DE')
    ok = lambda f: sum(abs((f(a) - b).days) <= 3 for _, a, b in P)
    print(f'[C129-02] 쓴 줄 {u} 열쇠 {k} 짝 {len(P)} | 같은 달·일 {ok(same)} · +364 {ok(lambda a: a + datetime.timedelta(364))} · 같은 째 요일 {ok(nth)}')

# ---------------------------------------------------------------- P114
JO = re.compile(r'^[#\s]*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*\(([^)\n]*)\)', re.M)
def body(t):
    if t.startswith('---'): t = t[t.index('\n---', 3) + 4:]
    m = re.search(r'(?m)^#+\s*부칙', t)
    return t[:m.start()] if m else t
def jos(t):
    ms = list(JO.finditer(t))
    for i, m in enumerate(ms):
        b = t[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(t)]
        b = re.sub(r'\s+', ' ', re.sub(r'<[^>]*>|\[[^\]]*\]', '', b))
        yield f'제{m[1]}조' + (f'의{m[2]}' if m[2] else ''), m[3], b
NUM = r'\s*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?((?:\s*제\s*\d+\s*(?:항|호)(?:의\d+)?|\s*[가-하]목)*)'
FULLC = re.compile(r'(?<![가-힣])「?\s*도서관법\s*(시행령)?\s*」?\s*(시행령)?\s*(?:\([^)]{0,40}\))?' + NUM)
def cites(t):
    """(조, 조제목, 법/영, 번호, 항호, 문장, 앞뒤)"""
    ab_l = re.search(r'도서관법\s*」\s*\(\s*이하\s*["“”‘\'’]\s*법', t); ab_y = re.search(r'도서관법\s*시행령\s*」\s*\(\s*이하\s*["“”‘\'’]\s*(?:영|시행령)', t)
    for j, title, b in jos(t):
        got = []
        for m in FULLC.finditer(b): got.append((m, '영' if m[1] or m[2] else '법', m[3], m[4], m[5]))
        if ab_l: got += [(m, '법', m[1], m[2], m[3]) for m in re.finditer(r'(?<![가-힣「])(?<!같은 )법' + NUM, b)]
        if ab_y: got += [(m, '영', m[1], m[2], m[3]) for m in re.finditer(r'(?<![가-힣「])(?<!같은 )(?:영|시행령)' + NUM, b)]
        for m, lw, a, c, sub in got:
            cut = [0] + [x.end() for x in re.finditer(r'다\.(?=\s|$)|(?=[①-⑳])', b)] + [len(b)]
            s0 = max(x for x in cut if x <= m.start()); s1 = min(x for x in cut if x >= m.end())
            yield j, title, lw, a + (f'의{c}' if c else ''), re.sub(r'\s', '', sub), b[s0:s1]
RULE = {('법','2'):lambda s:True, ('법','31'):lambda s:re.search('등록|폐관',s), ('법','31의2'):lambda s:True,
        ('법','27'):lambda s:re.search('설립|설치|목적',s) and '대표도서관' not in s, ('법','30'):lambda s:'위원회' in s,
        ('법','29'):lambda s:re.search('위탁|수탁',s) and re.search('비용|경비',s), ('법','33'):lambda s:'사용료' in s,
        ('법','9'):lambda s:re.search('기증|기부',s), ('법','5'):lambda s:re.search(r'폐기|자료\s*기준',s), ('법','28'):lambda s:'업무를 수행할 수 없' in s,
        ('법','19'):lambda s:'조사' in s, ('법','8'):lambda s:'개인정보' in s,
        ('영','3'):lambda s:'인정받은' not in s, ('영','18'):lambda s:re.search('등록|폐관',s), ('영','5'):lambda s:'폐기' in s,
        ('영','12'):lambda s:re.search(r'독서\s*진흥',s), ('영','19'):lambda s:re.search('복사|사용료',s), ('영','21'):lambda s:'취약계층' in s}
def p114():
    idx = rd(f'{A}/data/ordinance/index.csv'); tot = C(); seen = {}; law = open(glob.glob(f'{A}/data/law/도서관법/20261203*')[0], encoding='utf-8').read()
    texts = {}
    for r in idx:
        t = body(open(f"{A}/data/ordinance/text/{r['경로']}.md", encoding='utf-8').read()); texts[r['원천주소']] = (r, t)
        for j, ti, lw, a, sub, s in cites(t):
            seen.setdefault((r['원천주소'], j, lw, a), (r['자치법규명'], ti, [], []))[2].append(sub)
            seen[(r['원천주소'], j, lw, a)][3].append(ti + ' ' + s)
    print('[C114-04 곁] 법규', len(idx), '인용', len(seen), C(k[2] for k in seen), '법규 수', len({k[0] for k in seen}))
    h = {k: v for k, v in seen.items() if (k[2], k[3]) in RULE and any(RULE[k[2], k[3]](s) for s in v[3])}
    n = C((k[2], k[3]) for k in h); print('[C114-05 바탕]', len(h), len({k[0] for k in h}), dict(n))
    one = {('법','2'):55 and n['법','2'], ('법','31'):n['법','31'], ('법','30'):n['법','30'], ('법','19'):n['법','19']}
    print('[C114-08] 한 조 대 한 조', sum(one.values()), one, '| 묶음', n['법','33'] + n['법','5'], '| 못 찾음 법', sum(n['법', x] for x in ('31의2','27','29','9','28','8')), '영', sum(v for k, v in n.items() if k[0] == '영'))
    print('   법 제30조 부른 항', C(x for k, v in h.items() if k[2:] == ('법','30') for x in v[2]), ' 법 제2조 부른 항호', C(re.sub('[가-하]목', '', x) for k, v in h.items() if k[2:] == ('법','2') for x in v[2]))
    # 부칙에서 짝 뽑기
    def buchik(p, no):
        t = open(p, encoding='utf-8').read(); i = t.index(no); e = t.find('## 부칙', i); return t[i:e if e > 0 else len(t)]
    L = buchik(glob.glob(f'{A}/data/law/도서관법/20261203*')[0], '제18547호,'); Y = buchik(glob.glob(f'{A}/data/law/도서관법 시행령/20261203*')[0], '제33023호,')
    for nme, t in (('법 부칙', L), ('영 부칙', Y)):
        print('  ', nme, C(re.sub(r'제(\d+조(?:의\d+)?).*', r'\1', a) + '→' + re.sub(r'제(\d+조(?:의\d+)?).*', r'\1', b) for a, b in
              re.findall(r'"(?:「도서관법(?: 시행령)?」 )?(제\d+조(?:의\d+)?(?:제\d+항)?(?:제\d+호)?[가-하]?목?)"[을를] (?:각각 )?"(?:「도서관법(?: 시행령)?」 )?(제\d+조[^"]{0,60})"', t)))
    # C114-09
    print('[C114-09 가] 목적 조에서 법 제4·27·44조를 함께 부름')
    for u, (r, t) in texts.items():
        for j, ti, b in jos(t):
            if j == '제1조' and '도서관법' in b and all(re.search(rf'제\s*{x}\s*조(?!의\s*\d)', b) for x in (4, 27, 44)): print('  ', r['광역'], r['자치법규명'], r['시행일자'], '|', b[:170])
    arts = {}
    for m in re.finditer(r'(?ms)^제(\d+)조(?:의(\d+))?\(([^)]*)\)(.*?)(?=^제\d+조(?:의\d+)?\(|^#|\Z)', body(law) if law.startswith('---') else law[:law.index('## 부칙')]):
        a = m[1] + (f'의{m[2]}' if m[2] else ''); arts.setdefault(a, (m[3], m[4]))
    print('   지금 법', {a: arts[a][0] for a in ('3', '4', '27', '44') if a in arts}, '조 수', len(arts))
    CIR = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮'
    def bad(a, sub):
        if a not in arts: return '없는 조'
        x = arts[a][1]; hang = re.search(r'제(\d+)항', sub); ho = re.search(r'제(\d+)호(?:의(\d+))?', sub)
        if hang:
            i = int(hang[1]); 
            if CIR[i-1] not in x: return '없는 항' if not (i == 1 and CIR[0] not in x) else '항 없는 조의 제1항'
            x = x[x.index(CIR[i-1]):]; x = x[:x.index(CIR[i])] if CIR[i] in x else x
        elif ho and CIR[0] in x: return '항 빠짐(항 있는 조의 호)'
        if ho and not re.search(rf'(?m)^\s*{ho[1]}' + (f'의{ho[2]}' if ho[2] else '') + r'\.', x): return '없는 호'
    print('   규칙이 짚은 법 제27조:', [(v[0], k[1]) for k, v in h.items() if k[2:] == ('법', '27')])
    print('[C114-09 나] 규칙이 안 짚은 법 인용 가운데 지금 법에 없는 조·항·호')
    for k, v in seen.items():
        if k[2] == '법' and k not in h:
            for sub in set(v[2]):
                b = bad(k[3], sub)
                if b: print('  ', b, '|', v[0], texts[k[0]][0]['시행일자'], k[1], f'제{k[3]}조{sub}', '|', v[3][0][:160])
if which in ('all', '114'): p114()
