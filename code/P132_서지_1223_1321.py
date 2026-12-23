"""P132 베낄 곳 재기. 시험 글: 출품/시연/이-책은-몇-번-서가/시험-서지_1223_1321.md
python3 -I code/P132_서지_1223_1321.py <culture-files 사본> 가            공개 목록과 맞대기
python3 -I code/P132_서지_1223_1321.py <사본> 나 <tar 폴더> 21_1 11_1 …   정보나루(비공개, 개수만 찍음)"""
import contextlib, csv, gzip, io, json, os, random, re, subprocess, sys, tarfile
from collections import Counter, defaultdict
from multiprocessing import get_context
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, 'P132_1223_1221_문지기.py'), encoding='utf-8').read().split('# 쉬운 방법\n')[0]
g = {'__name__': 'x'}
with contextlib.redirect_stdout(io.StringIO()): exec(src, g)
T = sorted(g['T'], key=lambda b: (b['ser'], b['y'])); S = random.Random(12231321).sample(T, 100)
inS = {id(b) for b in S}
n = lambda t: re.sub(r'[\W_]+', '', t or '').lower()
def names(s):  # 부제 뗀 이름, 부제까지 이은 이름
    s = re.sub(r'\s*:\s*', ' : ', s or '')
    a = g['title'](s)[0]; full = n(re.sub(r'\[[^\]]*\]', '', s).split('=')[0])
    return {x for x in (a, full) if x}
KEY = defaultdict(list)
for j, b in enumerate(T):
    for x in names(b['t']) | {b['ser']}: KEY[x].append(j)
def same(b, au, pu):
    a = n(b['au'])
    if len(a) >= 2 and a in n(au): return True
    p = g['pub'](pu); return bool(p) and p == b['pub']
def hits(t, au, pu):
    out = set()
    for x in names(t):
        for j in KEY.get(x, ()):
            if same(T[j], au, pu): out.add(j)
    return out
CALL = re.compile(r'(?<![\d.])(\d{3})(?:\.\d+)*(?!\d)')
def line(name, got):
    s = sum(id(T[j]) in inS for j in got)
    y = Counter(T[j]['y'] for j in got)
    print(name, f'| 100권 중 {s} | 맡길 책 {len(T)} 중 {len(got)} = {100*len(got)/len(T):.1f}%', dict(y))
def 가():
    R = sys.argv[1]; SKIP = {'3075601', '15099803', '15048864', '15005090', '15061735', '3049536'}
    idx = json.loads(subprocess.run(['git', '-C', R, 'show', 'HEAD:data/index.json'], capture_output=True, check=True).stdout)
    got = set(); used = []
    agree = [0, 0]; first = {}
    for r in idx['자료']:
        i = r['폴더']
        if i in SKIP or not re.search('도서|장서|신간|신착|자료', r['자료']): continue
        b = subprocess.run(['git', '-C', R, 'show', f'HEAD:data/{i}/latest.csv.gz'], capture_output=True).stdout
        if not b: continue
        try: rd = csv.DictReader(io.StringIO(gzip.decompress(b).decode('utf-8-sig'))); c = rd.fieldnames or []
        except Exception: continue
        f = lambda p: next((x for x in c if re.search(p, x)), None)
        t = f(r'^(서명|도서명|자료명|책 제목|제목)$'); k = f('청구기호'); a = f('저자$|저작자|작가'); p = f('출판사|발행자|발행처')
        if not (t and k): continue
        h = set(); m = 0
        for x in rd:
            m += 1; q = CALL.search(x[k] or '')
            if not q: continue
            for j in hits(x[t], x[a] if a else '', x[p] if p else ''): h.add(j); first.setdefault(j, q.group(1))
        got |= h; used.append((i, m, len(h)))
    print('목록', len(used), '줄', sum(u[1] for u in used)); line('가', got)
    a = sum(T[j]['k'] == k for j, k in first.items()); print('찾은 책에서 처음 만난 목록의 번호가 해운대와 같음', a, '/', len(first))
    lic = {r['폴더']: r['이용조건'] for r in idx['자료']}
    print('이용조건', dict(Counter(lic[u[0]] for u in used)), '하나라도 맞은 목록', sum(u[2] > 0 for u in used)); print('본 목록', ' '.join(u[0] for u in used))
def one(a):
    tar, m, pat = a; lib = re.sub(r'\D.*', '', os.path.basename(m)); mine = lib in HU
    p1 = subprocess.Popen(['tar', 'xOf', tar, m], stdout=subprocess.PIPE)
    p2 = subprocess.Popen(['gzip', '-dc'], stdin=p1.stdout, stdout=subprocess.PIPE)
    p3 = subprocess.Popen(['grep', '-aF', '-f', pat], stdin=p2.stdout, stdout=subprocess.PIPE, env={**os.environ, 'LC_ALL': 'C'})
    out = {}
    for r in csv.reader(io.TextIOWrapper(p3.stdout, encoding='utf-8', errors='replace')):
        if len(r) < 13 or r[1] == '도서명': continue
        num = re.match(r'\s*(\d{3})', r[9])
        if not num and not mine: continue
        for j in hits(r[1], r[2], r[3]):
            d = r[12][:10] or '9999'
            if j not in out or d < out[j][0]: out[j] = (d, num.group(1) if num else '')
    return mine, lib, out
def 나():
    global HU
    L = list(csv.DictReader(open('/home/claude/lib-collection/data/libraries.csv', encoding='utf-8-sig')))
    HU = {r['내부번호'] for r in L if '해운대' in r['시군구'] or '해운대' in r['도서관']}
    pat = os.path.join(sys.argv[3], '무늬.txt')
    w = {'"2025"', '"2026"'} | {max(re.findall(r'\w+', re.split(r'\s:\s|=', b['t'])[0]) or [b['t'].strip()], key=len) for b in S}
    open(pat, 'w', encoding='utf-8').write('\n'.join(sorted(x for x in w if len(x) >= 2)))
    jobs = []
    for z in sys.argv[4:]:
        f = os.path.join(sys.argv[3], z + '.tar')
        jobs += [(f, m, pat) for m in subprocess.run(['tar', 'tf', f], capture_output=True, text=True).stdout.split('\n') if m.endswith('.csv.gz')]
    oth, own, cnt = {}, {}, Counter()
    with get_context('fork').Pool(2) as P:
        for mine, lib, o in P.imap_unordered(one, jobs):
            cnt['해운대' if mine else '다른 곳'] += 1
            for j, (d, k) in o.items():
                q = own if mine else oth
                q.setdefault(j, []).append((d, k))
    print('도서관', dict(cnt)); line('나', set(oth))
    for nm, idx in (('100권', [j for j in range(len(T)) if id(T[j]) in inS]), ('전체', range(len(T)))):
        w = [j for j in idx if j in own]; e = [j for j in w if j in oth and min(oth[j])[0] < min(own[j])[0]]
        print(nm, '해운대 등록일 찾음', len(w), '그중 다른 곳이 먼저', len(e))
        a = [Counter(k for _, k in oth[j]).most_common(1)[0][0] == T[j]['k'] for j in idx if j in oth]; print('   가장 흔한 번호가 해운대와 같음', sum(a), '/', len(a))
        print('   한 곳에만 있음', sum(len(oth[j]) == 1 for j in idx if j in oth))
    print('못 찾은 책(눈으로 볼 것):'); [print('  ', T[j]['t'][:50], '|', T[j]['au'], '|', T[j]['pub'], T[j]['y']) for j in range(len(T)) if id(T[j]) in inS and j not in oth]
{'가': 가, '나': 나}[sys.argv[2]]()
