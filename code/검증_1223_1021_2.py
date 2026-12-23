#!/usr/bin/env python3
"""검증원-2 (2026-12-23 10:21) 다시 셈 — C120-01~03, C117-01·02, C121-01, CM-11·12.
주장 문장과 원천만 보고 새로 쓴 것. 저장소의 파일은 읽기만 한다.
쓰는 법: python3 code/검증_1223_1021_2.py <총람 2023판 list.csv(커밋 56124fd)>
"""
import csv, gzip, re, sys, unicodedata, subprocess, io
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
B = Path('/home/claude'); GL = B/'gov-lib-data/data'; CF = B/'culture-files/data'; LI = B/'lib-innovator'

def rd(p):
    raw = gzip.open(p).read() if str(p).endswith('.gz') else open(p, 'rb').read()
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))

# ---------- P120
DAY = re.compile(r'\d{4}-\d{2}-\d{2}')
def key(s):
    while True:
        t = re.sub(r'\([^()\[\]]*\)|\[[^()\[\]]*\]', '', s)
        if t == s: break
        s = t
    return re.sub(r'\s+', '', s)

def mean(v): return sum(v, F(0))/len(v)

def rank(rows, test, k, bad, label):
    """rows: dict(i, name, grp, s(교육 시작), a(접수 첫), b(접수 끝), v(값))"""
    sc = {}
    new = []
    cnt = Counter()
    for r in test:
        past = [p for p in rows if p['b'] and r['a'] and p['b'] < r['a']]
        same = [p for p in past if p['name'] == r['name']]
        grp = [p for p in past if p['grp'] == r['grp']]
        if not past: cnt['지난 강좌 없음'] += 1
        base = mean([p['v'] for p in past]) if past else F(0)
        da = mean([p['v'] for p in grp]) if grp else base
        if same:
            ga = mean([p['v'] for p in same]); m = max(p['s'] for p in same)
            na = mean([p['v'] for p in same if p['s'] == m])
        else: ga = na = da
        sc[r['i']] = dict(가=ga, 나=na, 다=da, 라=0 if not same else 1)
        if not same: new.append(r)
    out = {}
    for m in '가나다라':
        o = sorted(test, key=lambda r: (sc[r['i']][m], r['s'], r['i']))[:k]
        out[m] = sum(bad(r) for r in o)
    old = [r for r in test if r not in new]
    print(label, '시험', len(test), '빈', sum(map(bad, test)), '| 앞', k, out, '| 처음', len(new), sum(map(bad, new)),
          '이어', len(old), sum(map(bad, old)), dict(cnt))

def p120():
    raw = rd(CF/'15061655/latest.csv.gz'); print('포천 줄', len(raw), Counter(r['상태'] for r in raw))
    rows = []; odd = Counter()
    for i, r in enumerate(raw):
        if r['상태'].strip() != '마감': continue
        if not r['총인원'].strip().isdigit() or int(r['총인원']) < 1: odd['총인원'] += 1; continue
        e, j = DAY.findall(r['교육기간']), DAY.findall(r['접수기간'])
        if len(e) != 2 or len(j) != 2: odd['날짜'] += 1; continue
        if not r['접수인원'].strip().isdigit(): odd['접수'] += 1; continue
        n, t = int(r['접수인원']), int(r['총인원'])
        rows.append(dict(i=i, name=key(r['교육명']), grp=r['프로그램'], s=e[0], a=j[0], b=j[1], v=min(F(n, t), F(1)), bad=2*n < t))
    tr = [r for r in rows if r['s'] <= '2017-12-31']; te = [r for r in rows if r['s'] >= '2018-01-01']
    print('익힘', len(tr), sum(r['bad'] for r in tr), '이상한 줄', dict(odd))
    rank(rows, te, len(te)//5, lambda r: r['bad'], '포천')
    raw = rd(CF/'15037126/latest.csv.gz'); rows = []; odd = Counter()
    for i, r in enumerate(raw):
        w, m = r['수강인원(여성)'].strip(), r['수강인원(남성)'].strip()
        if not w and not m: odd['둘 다 빈칸'] += 1; continue
        n = int(float(w or 0)) + int(float(m or 0))
        s, a, b = r['강좌시작일'].strip(), r['강좌접수시작일'].strip(), r['강좌접수종료'].strip()
        if not all(DAY.fullmatch(x) for x in (s, a, b)): odd['날짜 꼴'] += 1
        rows.append(dict(i=i, name=key(r['강좌명']), grp=r['기관명'], s=s, a=a, b=b, v=F(n), bad=n <= 5))
    te = [r for r in rows if r['s'] >= '2025-09-01']
    print('성남 줄', len(raw), '쓴 줄', len(rows), dict(odd))
    rank(rows, te, len(te)//5, lambda r: r['bad'], '성남')

# ---------- P117
LONG = {'서울특별시':'서울','부산광역시':'부산','대구광역시':'대구','인천광역시':'인천','광주광역시':'광주','대전광역시':'대전','울산광역시':'울산',
 '세종특별자치시':'세종','경기도':'경기','강원특별자치도':'강원','강원도':'강원','충청북도':'충북','충청남도':'충남','전북특별자치도':'전북','전라북도':'전북',
 '전라남도':'전남','경상북도':'경북','경상남도':'경남','제주특별자치도':'제주'}
def nm(s, sd, sg, mode=0):
    s = unicodedata.normalize('NFKC', s)
    while re.search(r'\([^()]*\)', s): s = re.sub(r'\([^()]*\)', '', s)
    s = ''.join(c for c in s if c.isalnum())
    pre = [k for k, v in LONG.items() if v == sd] + [sd] + ([sd+'시', sd+'도'] if mode >= 1 else [])
    if sg: pre += [sg] + ([sg[:-1]] if mode >= 1 and len(sg) > 2 else [])
    pre.sort(key=len, reverse=True)
    if mode < 2:   # 지역 이름을 앞에서 되풀이해 떼고, 그다음 설립 말
        go = True
        while go:
            go = False
            for p in pre:
                if s.startswith(p) and len(s) > len(p)+1: s = s[len(p):]; go = True; break
        for p in ('시립','구립','군립','도립','립'):
            if s.startswith(p): s = s[len(p):]; break
    else:          # 시도 한 번, 시군구 한 번, 설립 말 한 번
        for grp in ([p for p in pre if not sg or p not in (sg, sg[:-1])], [sg, sg[:-1]] if sg else []):
            for p in grp:
                if p and s.startswith(p): s = s[len(p):]; break
        for p in ('시립','구립','군립','도립','립'):
            if s.startswith(p): s = s[len(p):]; break
    return s
def num(x):
    try: v = float(str(x).replace(',', ''))
    except ValueError: return None
    return v if v >= 10 else None
def kd(a, b):
    d = abs(a-b)/max(a, b)
    return '같' if d <= .01 else ('다' if d > .05 else '모')
def p117(p23):
    ga, na, da = rd(GL/'chongram-lib/list.csv'), rd(p23), rd(GL/'building/library_building.csv')
    print('총람', len(ga), len(na), '대장', len(da))
    for mode in (0, 1, 2):
        def ck(r):
            w = r['instAddr'].split(); sd = LONG.get(w[0], w[0]) if w else ''
            sg = '' if sd == '세종' or len(w) < 2 else w[1]
            return (sd, sg, nm(r['lbrryNm'], sd, sg, mode))
        def dk(r):
            sd = LONG.get(r['시도'], r['시도']); sg = '' if sd == '세종' else r['시군구'].split()[0]
            return (sd, sg, nm(r['이름'], sd, sg, mode))
        def uniq(rows, f):
            c = defaultdict(list)
            for r in rows: c[f(r)].append(r)
            return c, {k: v[0] for k, v in c.items() if len(v) == 1}
        gc, gu = uniq(ga, ck); nc, nu = uniq(na, ck); dc, du = uniq(da, dk)
        ic, iu = uniq([r for r in na if r['instId'].strip()], lambda r: r['instId'].strip())
        for scope in ('겹친 열쇠 뺌', '겹친 줄도 번호로 이음'):
            T = Counter(); n2 = d2 = 0
            for r in ga:
                k = ck(r); one = k in gu
                if scope == '겹친 열쇠 뺌' and not one: continue
                b = iu.get(r['instId'].strip()) or (nu.get(k) if one else None)
                x = num(r['fcar']); y = num(b['fcar']) if b else None
                z = num(du[k]['연면적㎡']) if one and k in du else None
                if x and y: n2 += 1; d2 += kd(x, y) == '다'
                if x and y and z:
                    s = kd(x, y) + kd(x, z) + kd(y, z)
                    T['모호' if '모' in s else {'같같같':'셋 같음','같다다':'다 홀로','다같다':'나 홀로','다다같':'가 홀로','다다다':'셋 다름'}.get(s, s)] += 1
            print(f'이름법 {mode} / {scope}: 열쇠 {len(gc)}(하나뿐 {len(gu)}) 셋 이음 {sum(T.values())} {dict(T)} | 가-나 {n2} 다름 {d2} | 가-다 {len(set(gu)&set(du))}')

# ---------- P121
def p121():
    BAD = '작은도서관·학교도서관·위원회·기금·장애·점자·등록·장난감·이동도서관·기증'.split('·')
    ix = rd(GL/'ordinance/index.csv')
    v = [r for r in ix if r['기초'].strip() and not r['기초'].startswith('_') and '도서관' in r['자치법규명'] and not any(b in r['자치법규명'] for b in BAD)]
    J = re.compile(r'#+\s*제\s*\d+\s*조(의\s*\d+)?')
    for name, sel in (('경기', [r for r in v if r['광역'] == '경기도']), ('전국', v)):
        ch = arts = ach = 0; miss = 0
        for r in sel:
            p = GL/'ordinance/text'/(r['경로']+'.md')
            if not p.exists(): miss += 1; continue
            L = p.read_text(encoding='utf-8').split('\n')
            if L[0].strip() == '---':
                e = next(i for i in range(1, len(L)) if L[i].strip() == '---'); L = L[e+1:]
            t = '\n'.join(L).strip(); ch += len(t)
            # 다음 '#' 줄 바로 앞까지 = 그 사이 줄바꿈도 든다
            pos = [m.start() for m in re.finditer(r'(?m)^#', t)] + [len(t)]
            for x, y in zip(pos, pos[1:]):
                s = t[x:y]
                if J.match(s) and '대출' in s: arts += 1; ach += len(s); ACH[name] += len(s.strip())
        sg = {('전남광주통합특별시' if r['광역'] in ('전라남도', '광주광역시') else r['광역'], r['기초']) for r in sel}
        print(name, '곳', len(sg), '건', len(sel), '경로', len({r['경로'] for r in sel}), '못 연', miss, '글자', ch, '| 조', arts, ach, '(끝 빈칸 뺌', ACH[name], ')')
ACH = Counter()

# ---------- CM-11·12
def art(s):
    m = re.search(r'제\s*\d+\s*조(\s*의\s*\d+)?', s or ''); return re.sub(r'\s', '', m.group()) if m else ''
def doc(s):
    s = (s or '').strip().split('/')[-1]; s = re.sub(r'\.md$', '', s); return re.sub(r'[\sㆍ·]', '', s)
NOEXT = {'0','0일','없음','불가','연장없음','연장불가','연장안됨','연장할수없음','늘릴수없음'}
def val(v, q):
    v = re.sub(r'\s', '', v or '')
    if q == 'Q4' and v in NOEXT: return 'NOEXT'
    v = re.sub(r'(이내|이하|까지)$', '', v)
    m = re.fullmatch(r'(\d+)주(일|간)?', v)
    if m: return str(int(m.group(1))*7)
    return re.sub(r'^(\d+)(권|책|점|일간|일)$', r'\1', v)
def cm11():
    D = LI/'출품/시연/도서관-규칙-답하기/채점/둘째'
    for k in ('정답.csv', '둘째채점/정답2.csv'):
        T = defaultdict(list)
        for r in rd(D/k): T[(r['차례'], r['물음'])].append(r)
        for a in ('답_바닥선ㄷ.csv', '답_해법.csv'):
            A = {}
            for r in rd(D/'답'/a): A.setdefault((r['차례'], r['물음']), r)
            res = {}
            for how in ('글자', '조문'):
                ok = 0; bad = []
                for q, ts in T.items():
                    r = A.get(q); hit = False
                    for t in ts:
                        if r is None: break
                        if not t['조'].strip():
                            h = not r['문서'].strip() and not r['조'].strip() and r['값'].strip() == '조문에 없음'
                        else:
                            h = doc(r['문서']) == doc(t['문서']) and art(r['조']) == art(t['조']) != ''
                            if h and q[1] in ('Q2', 'Q3', 'Q4'):
                                h = r['값'] == t['값'] if how == '글자' else val(r['값'], q[1]) == val(t['값'], q[1])
                        hit |= h
                    ok += hit
                    if not hit: bad.append(q)
                res[how] = ok; res[how+' 틀림'] = [''.join(('-', *b)) for b in bad]
            print(k, a, '문항', len(T), '답', len(A), res)
def cm12():
    g = lambda *a: subprocess.run(['git', '-C', str(LI), '-c', 'core.quotepath=off', *a], capture_output=True, text=True, check=True).stdout
    pan, jin = g('show', '4802c52:model/판.md'), g('show', '4802c52:출품/진행.md')
    for n, t in (('판', pan), ('진행', jin)):
        for s in ('120·119·120', '120·120·120', '119·118·119', '119·119·119', '헛근거 0·1·0', '헛근거 0', '0.33문항', 'W = 1문항', '실행 기록 대조는 안 함'):
            print(n, s, t.count(s))
    i, o = [120]*3, [120, 119, 120]
    print('D', round(sum(i)/3-sum(o)/3, 3), 'W', max(max(x)-min(x) for x in (i, o)))
    # 이력에 있던 모든 파일 가운데 답 파일 꼴(첫 줄에 차례·물음·문서·조·값)
    seen = {}
    for ln in g('rev-list', '--objects', '4802c52').splitlines():
        h, _, p = ln.partition(' ')
        if p: seen[h] = p
    typ = subprocess.run(['git', '-C', str(LI), 'cat-file', '--batch-check=%(objectname) %(objecttype)'], input='\n'.join(seen), capture_output=True, text=True).stdout
    n = 0
    for ln in typ.splitlines():
        h, t = ln.split()
        if t != 'blob': continue
        n += 1
        b = subprocess.run(['git', '-C', str(LI), 'cat-file', 'blob', h], capture_output=True).stdout
        hd = b[:300].decode('utf-8', 'ignore').split('\n')[0]
        if all(x in hd for x in ('차례', '물음', '문서', '조', '값')) : print('  답 꼴:', seen[h], len(b))
    print('살핀 파일판', n)

if __name__ == '__main__':
    p120(); p117(sys.argv[1]); p121(); cm11(); cm12()
