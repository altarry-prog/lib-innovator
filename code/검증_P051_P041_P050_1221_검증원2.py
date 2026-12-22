# 검증원 2 (2026-12-22 12:21): C051-07·08, C041-18, C050-12 를 주장·정의 글만 보고 다시 셈. 연구원 코드는 안 봄.
# 쓰는 법: python3 -I 이파일 <자료 저장소들이 있는 폴더>
import csv, gzip, re, sys, math
from collections import Counter, defaultdict
from datetime import date, timedelta
import numpy as np
B = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'
rd = lambda p: list(csv.DictReader((gzip.open if p.endswith('.gz') else open)(f'{B}/{p}', 'rt', encoding='utf-8-sig', newline='')))

# ---------- C051-07·08 (합계만) ----------
H = [date(2019, *x) for x in [(1,1),(2,4),(2,5),(2,6),(3,1),(5,6),(6,6),(8,15),(9,12),(9,13),(10,3),(10,9),(12,25)]]
allc, eve, dawn = Counter(), Counter(), Counter()
R = rd('culture-files/data/15111938/latest.csv.gz'); n0 = 0
for r in R:
    d, t = r['대출일시'].split(' ')
    if t < '00:10:00': n0 += 1; continue
    if d[:4] != '2019': continue
    k = date.fromisoformat(d); allc[k] += 1
    eve[k] += '18:00:00' <= t < '22:00:00'
    dawn[k] += '06:00:00' <= t < '09:00:00'
days = [date(2019,1,1)+timedelta(i) for i in range(365)]
cells = [[d for d in days if d.month==h.month and d.weekday()==h.weekday() and d not in H] for h in H]
print('C051 줄', len(R), '0시대 첫 10분 뺌', n0, '칸', [len(c) for c in cells], '경우', math.prod(map(len, cells)))
def outer(vs):
    a = np.zeros(1)
    for v in vs: a = (a[:,None]+np.asarray(v,float)[None,:]).ravel()
    return a
N, Nx = outer([[allc[d] for d in c] for c in cells]), outer([[(sum(allc[e] for e in c)-allc[d])/(len(c)-1) for d in c] for c in cells])
def show(nm, x, k):
    s = np.sort(x); return f'{nm}: 앞뒤 {k}번째 {s[k-1]:.5f} {s[-k]:.5f}'
hn = sum(allc[h] for h in H); en = sum(sum(allc[d] for d in c)/len(c) for c in cells)
k = math.ceil(len(N)*0.025); ratio = N/Nx
print('건수', hn, '기대', round(en,2), '비', round(hn/en,5), '|', show('비', ratio, k), '| 이하 %', round(100*np.mean(ratio <= hn/en+1e-12),4))
for nm, c_ in (('18~22시', eve), ('6~9시', dawn)):
    hs = sum(c_[h] for h in H)/hn; es = sum(sum(c_[d] for d in c)/len(c) for c in cells)/en
    X, Xx = outer([[c_[d] for d in c] for c in cells]), outer([[(sum(c_[e] for e in c)-c_[d])/(len(c)-1) for d in c] for c in cells])
    df = 100*(X/N-Xx/Nx); v = 100*(hs-es); m = int((df <= v+1e-9).sum())
    print(nm, f'비중 {100*hs:.4f} 기대 {100*es:.4f} 차 {v:.4f}', '|', show('차', df, k), '| 이하', m, f'{100*m/len(df):.4f}%', '| 부호 무시', f'{100*np.mean(np.abs(df)>=abs(v)-1e-9):.4f}%')

print('(달,요일) 가짓수', len({(h.month, h.weekday()) for h in H}))
hr = defaultdict(Counter)
for r in R:
    d, t = r['대출일시'].split(' ')
    if t >= '00:10:00' and d[:4] == '2019': hr[date.fromisoformat(d)][int(t[:2])] += 1
for a, b in ((0,6),(6,9),(9,18),(18,22),(22,24)):
    f = lambda d: sum(hr[d][x] for x in range(a, b))
    print(f'  {a}~{b}시 차', round(100*(sum(map(f,H))/hn - sum(sum(map(f,c))/len(c) for c in cells)/en), 3))

# ---------- 규칙 D ----------
STD = rd('culture-standard/data/lbrry/latest.csv.gz')
for i, r in enumerate(STD): r['_i'] = i
def sigkey(r):
    sd, sg = r['CTPRVN_NM'].strip(), r['SIGNGU_NM'].replace('\u3000',' ').strip()
    sg = re.sub('^서울특별시 ', '', sg); sg = {'깅화군':'강화군','하양읍':'경산시','없음':''}.get(sg, sg)
    if sd == '전남광주통합특별시': sd = '광주광역시' if sg in ('동구','서구','남구','북구','광산구') else '전라남도'
    if sd == '인천광역시':
        if sg in ('서해구','검단구'): sg = '서구'
        elif sg in ('제물포구','영종구','중구','동구'): sg = '중동'
    m = re.match(r'(\S+시)\s+\S+구$', sg)
    return sd, (m.group(1) if m else sg)
ns = lambda s: re.sub(r'\s', '', s or '')
def dedup(rows, key):
    g = {}
    for r in rows:
        kk = key(r); kk = ('_', r['_i']) if kk is None else kk
        if kk not in g or r['REFERENCE_DATE'] > g[kk]['REFERENCE_DATE']: g[kk] = r
    return sorted(g.values(), key=lambda r: r['_i'])
def k2(r):
    m = re.match('(전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)(.*)', ns(r['LBRRY_NM']))
    return (sigkey(r), m.group(2)) if m else None
def k3(r):
    n = ns(r['LBRRY_NM']); m = re.match('.*?교육청(?!소속)', n)
    if m and n[m.end():] not in ('', '도서관'): n = n[m.end():]
    a = r['RDNMADR'].split('(')[0].split()
    return (n, tuple(a[-2:])) if len(a) >= 2 else None
pub = [r for r in STD if r['LBRRY_SE'] == '공공도서관']; steps = [len(pub)]
for f in (lambda r: (sigkey(r), ns(r['LBRRY_NM'])), k2, k3): pub = dedup(pub, f); steps.append(len(pub))
keep = {r['_i'] for r in pub}; S = [r for r in STD if r['LBRRY_SE'] != '공공도서관' or r['_i'] in keep]
print('\n규칙 D', steps, len(S))
uni = lambda s: '전남광주통합특별시' if s in ('전라남도','광주광역시') else s

# ---------- 자치법규 ----------
IDX = [r for r in rd('gov-lib-data/data/ordinance/index.csv') if not r['기초'].startswith('_')]
def body(r):
    t = open(f"{B}/gov-lib-data/data/ordinance/text/{r['경로']}.md", encoding='utf-8').read()
    t = re.sub(r'\A---\n.*?\n---\n', '', t, flags=re.S)
    m = re.search(r'(?m)^#{1,6}\s*부\s*칙', t); return t[:m.start()] if m else t
gone = lambda r: r['광역']=='인천광역시' and r['기초'] in ('중구','동구')
key = lambda r: (uni(r['광역']), r['기초'])

# ---------- C041-18 ----------
def hm(s):
    s = (s or '').strip(); m = re.fullmatch(r'(\d\d?):(\d\d)', s)
    v = int(m[1])*60+int(m[2]) if m else None; return v or None
def hm2(s):
    m = re.match(r'(\d\d)(\d\d)', (s or '').strip()); v = int(m[1])*60+int(m[2]) if m else None; return v or None
RR = rd('gov-lib-data/data/reading-rooms/list.csv')
def nn(s):
    s = ns(re.sub(r'\([^)]*\)', '', s)); return s[:-3] if len(s) >= 4 and s.endswith('도서관') else s
ad = lambda s: ns(re.sub(r'\([^)]*\)', '', s or ''))
hit = defaultdict(list)
for q in RR:
    sg2 = (q['lclgvNm'].split()+['',''])[1]
    c = [r for r in S if (r['CTPRVN_NM']==q['ctpvNm'] or (q['ctpvNm'] in ('전라남도','광주광역시') and r['CTPRVN_NM']=='전남광주통합특별시')) and r['SIGNGU_NM'] in (q['sggNm'], sg2)]
    n = nn(q['pblibNm'])
    for f in (lambda r: nn(r['LBRRY_NM'])==n, lambda r: ad(q['pblibRoadNmAddr']) and ad(r['RDNMADR'])==ad(q['pblibRoadNmAddr']),
              lambda r: min(len(n),len(nn(r['LBRRY_NM'])))>=3 and (n in nn(r['LBRRY_NM']) or nn(r['LBRRY_NM']) in n)):
        z = [r for r in c if f(r)]
        if len(z) == 1: hit[z[0]['_i']].append(q); break
Y = {i: v[0] for i, v in hit.items() if len(v) == 1}
print('열람실 붙음', len(Y), '공공', sum(i in keep for i in Y))
BAD = '작은|장난감|기증|이동도서관|사립|위탁|제적|사람책|학교마을|청사도서관|상생|영어도서관|공용어'
T = r'(?:(\d{1,2})\s*:\s*(\d\d)|(오전|오후)\s*(\d{1,2})\s*시(?:\s*(\d{1,2})\s*분)?)'
RNG = re.compile(T + r'.{0,12}?(?:~|∼|～|-|부터)\s*' + T)
def mi(g): return int(g[0])*60+int(g[1]) if g[0] else (int(g[3])+(12 if g[2]=='오후' and int(g[3])<12 else 0))*60+int(g[4] or 0)
rooms = defaultdict(lambda: (set(), set())); nl = 0
for r in IDX:
    if '도서관' not in r['자치법규명'] or re.search(BAD, ns(r['자치법규명'])) or gone(r): continue
    nl += 1; pr = rooms[key(r)]
    for l in body(r).split('\n'):
        s = l.strip()
        if s.startswith('|') or re.match('토요일|일요일|주말|공휴일', s) or ('자료실' in s) == ('열람실' in s): continue
        m = RNG.search(s)
        if m:
            a, b = mi(m.groups()[:5]), mi(m.groups()[5:])
            if b > a: pr[0 if '자료실' in s else 1].add((a, b))
sep = {k_: v for k_, v in rooms.items() if v[0] and v[1] and not v[0] & v[1]}
print('법규', nl, '지자체', len(rooms), '따로 적음', len(sep))
O = {}; vd = Counter()
for r in pub:
    k_ = (uni(r['CTPRVN_NM']), r['SIGNGU_NM'])
    if k_ in sep and '교육' not in r['OPER_INSTITUTION_NM']:
        a, b = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM']); Rr, Yy = sep[k_]
        yr, rr = b in {e for _, e in Yy}, b in {e for _, e in Rr}
        O[r['_i']] = '없음' if k_[1]=='순천시' else '둘다' if yr and rr else '열람실' if yr else '자료실' if rr else '없음'
        vd['모름' if a is None or b is None else 'Y' if (a,b) in Yy else 'R' if (a,b) in Rr else 'Y끝' if yr else 'R끝' if rr else '아님'] += 1
print('O 관', len(O), dict(vd))
cl = {r['_i']: hm(r['WEEKDAY_OPER_COLSE_HHMM']) for r in pub}; cl = {a: b for a, b in cl.items() if b}
late = [r for r in pub if cl.get(r['_i'], 0) > 1200]; g, both = Counter(), Counter(); ev = []; g2 = []
for r in late:
    i = r['_i']; y = None if i not in Y else '같음' if hm2(Y[i]['wkdyOperEndTm']) == cl[i] else '다름'; o = O.get(i)
    if y is None and o is None: g['모름'] += 1; continue
    ev.append(r)
    if y and o: both[(o, y)] += 1
    c = '②' if o=='자료실' and y!='같음' else '①' if o=='열람실' or (o!='자료실' and y=='같음') else '③'
    g[c] += 1
    if c == '②': g2.append((r['CTPRVN_NM'], r['SIGNGU_NM']))
print('C041-18 읽음', len(cl), '20시 넘음', len(late), '증거', len(ev), 'Y', sum(r['_i'] in Y for r in late), 'O', sum(r['_i'] in O for r in late), dict(g), dict(both), Counter(g2))
ct = lambda rows, s: sum(r['CTPRVN_NM'].startswith(s) for r in rows); t22 = lambda rows: sum(cl[r['_i']] >= 1320 for r in rows)
print('경기', ct(late,'경기'), ct(ev,'경기'), '제주', ct(late,'제주'), ct(ev,'제주'), '세종', ct(late,'세종'), ct(ev,'세종'), '22시~', t22(late), t22(ev), 'O 둘다', sum(O.get(r['_i'])=='둘다' for r in late))

# ---------- C050-12 ----------
BAD5 = '작은|장난감|사립|기증|위탁|이동|학교|점자|장애|사용료|수수료|대출|명예|재활용|사람책|일부개정조례'
HEAD = re.compile(r'(?m)^[#\s]*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*[\(（]([^)）\n]{1,50})[\)）]')
I1 = r'[월화수목금토일](?:요일)?\s*(?:부터|에서|~|∼|～|-|–|∽)\s*[월화수목금토일]요일(?:\s*까지)?'
I2 = r'(?:토요일|일요일|토\s*[ㆍ·,]\s*일요일)(?:\s*[ㆍ·,및과와]\s*일요일)?\s*(?:을|를|은|는)?\s*제외'
I3 = r'(?:토요일|일요일)[^.\n]{0,20}(?:겹|중복)'
TM = r'\d+\s*시(?!립)|\d\s*:\s*\d\d'
den, lines = set(), defaultdict(list)
for r in IDX:
    n = ns(r['자치법규명'])
    if '도서관' not in n or re.search(BAD5, n) or gone(r) or r['종류'] not in ('조례','규칙'): continue
    t = body(r); hs = list(HEAD.finditer(t))
    for j, h in enumerate(hs):
        ti = h.group(3); b = t[h.end(): hs[j+1].start() if j+1 < len(hs) else len(t)]
        if r['종류']=='조례' and re.search('명칭|위치|휴관|개관|대출|이용|열람|기능|업무|설치|직무|사무|관장', ti): den.add(key(r))
        b = re.sub(r'<[^>]*>|〈[^〉]*〉|\[[^\]]*\]|〔[^〕]*〕', '', b)
        if '휴관' not in ti and '휴관' not in b: continue
        for l in b.split('\n'):
            for p in (I1, I2, I3): l = re.sub(p, ' ', l)
            tm = re.search(TM, l)
            if (re.search('[월화수목금]요일', l) and (not tm or '휴관' in l)) or ('휴관' in ti and not tm and re.search(r'(?:매주|매월|매달|격주|째|번|정기\s?휴관).{0,30}?[월화수목금토일]요일', l)):
                lines[key(r)].append((r['종류'], l))
jo = {k_ for k_ in den if any(a=='조례' for a, _ in lines.get(k_, []))}
print('\n지자체', len(den), '조례에 요일', len(jo), '규칙에', sum(any(a=='규칙' for a,_ in lines.get(k_,[])) for k_ in den-jo))
def close(s):
    s = (s or '').strip()
    if s in ('매주 월요일(단, 둘째, 넷째 월요일 제외)+1월1일+설날(당일)+추석(당일)', '연중무휴(자료실 휴실 : 신정 명절연휴 매월 둘째 월요일)'): return {'월'}
    if not s or re.search('공사|운영중단|휴관중', s): return None
    m = re.search(r'자료실\s*\(([^)]*)\)|\(\s*자료실([^)]*)\)', s)
    if m: s = m.group(1) or m.group(2) or ''
    s = re.sub(r'([월화수목금토일])(?:요일)?\(([^)]*(?:주|격주)[^)]*)\)', lambda m: re.sub(r'[+·]', ' ', m[2])+' '+m[1], s)
    for p in (r'\([^)]*\)|「[^」]*」', r'\d+\s*월\s*\d+\s*일?', r'\d+\.\s*\d+\.?', r'일요일?\s*(?:을|은|이|과|를)?\s*제외(?:한|하고)?', r'법정\s*공휴일과\s*겹치는\s*일요일', r'명절\s*연휴와\s*이어지는\s*토·일', '문화재단', '수리', '보수'): s = re.sub(p, ' ', s)
    s = s.replace('주말', '토+일'); out = set()
    for p in re.split(r'[+,，、/]|및|과\s|\d\)', s):
        for m in re.finditer(r'([월화수목금토일])요일|(?:(?<![가-힣])|(?<=[주째]))([월화수목금토일])(?![가-힣])', p): out.add(m[1] or m[2])
    return out
WD = set('월화수목금'); res, bc = Counter(), Counter(); places = set(); odd = []; exc = []
for r in pub:
    if '교육' in r['OPER_INSTITUTION_NM'] or '교육' in r['INSTT_NM']: continue
    k_ = (uni(r['CTPRVN_NM']), r['SIGNGU_NM'].strip())
    if k_ not in den: continue
    n = ns(r['LBRRY_NM'])
    if n.startswith(k_[1]): n = n[len(k_[1]):]
    n = re.sub('^(시립|군립|구립)', '', n)
    if n in ('', '도서관'): continue
    got = set()
    for _, l in lines.get(k_, []):
        w = set(''.join(re.findall(r'(?<![매\d])([월화수목금토일](?:\s*[ㆍ·,]\s*[월화수목금토일])*)\s*요일', l))) & WD
        if len(w) == 1 and n in ns(l):
            got |= w
            if re.search('다만|단[,，]|제외', l): exc.append((k_[1], n, *w, l.strip()[:200]))
    if len(got) != 1: continue
    c = close(r['CLOSE_DAY']); c = c if c is None else c & WD
    v = '모름' if c is None else '평일없음' if not c else '같음' if c==got else '더있음' if got <= c else '안듦'
    res[v] += 1; places.add(k_)
    if k_[1]=='부천시': bc[v] += 1
    if v != '같음': odd.append((v, k_[1], n, *got, r['CLOSE_DAY'][:40]))
print('C050-12', sum(res.values()), '관', len(places), '곳', dict(res), '부천', dict(bc)); [print('  ', o) for o in odd]
for k_ in den:
    if k_[1] in ('유성구','동구') and k_[0]=='대전광역시' or k_[1]=='동구' and k_[0] in ('전남광주통합특별시','울산광역시','대구광역시'):
        for a, l in lines.get(k_, []):
            if re.search('구암|아가랑|무지개', l): print('  예외 줄', k_, a, l.strip()[:260])
for r in pub:
    if re.search('아가랑|구암도서관|무지개', r['LBRRY_NM']): print('  표준', r['SIGNGU_NM'], r['LBRRY_NM'], r['CLOSE_DAY'][:60])
print('다만·단·제외가 든 줄에 걸린 관:'); [print('  ', e) for e in exc]
