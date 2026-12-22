# Actions 금지 — 비공개로 옮긴 자료(국가도서관통계)의 수를 화면에 찍는다. 실행 기록에 남기지 않는다.
# 검증원-1 (2026-12-22 18:21 바퀴): C069-30·31·32(비공개), C069-33(공개)을 주장·정의 글·원천만 보고 새로 셈.
import csv, glob, io, re, statistics, subprocess, sys
from collections import Counter, defaultdict

ROOT = '/home/claude/_cache/libsta_P069라/data/libsta/'
GLD = '/home/claude/gov-lib-data'
P = '소장자료_연간 증가 및 제적 자료 수_'
SIDO = dict(서울='11', 부산='26', 대구='27', 인천='28', 광주='29', 대전='30', 울산='31', 세종='36', 경기='41',
            충북='43', 충남='44', 전남='46', 경북='47', 경남='48', 제주='50', 강원='51', 전북='52')


def num(s):
    s = (s or '').strip().replace(',', '')
    return None if s == '' else float(s)


def load(y):
    d, a = ('연간제적자료_', '연간증가자료_') if y == 2025 else ('연간제적자료수_', '연간증가자료수_')
    note = {2024: P + '비고', 2025: P + '연간증가및제적자료수_비고'}.get(y)
    rows, files = defaultdict(list), set()
    for f in glob.glob(f'{ROOT}{y}/*.csv'):
        name = f.split('/')[-1][:-4]
        files.add(name)
        with open(f, encoding='utf-8-sig', newline='') as h:
            for r in csv.DictReader(h):
                z = lambda k: num(r[k]) or 0
                rows[r['libCode'].strip()].append(dict(
                    S=z('소장자료_도서자료수_국내서_합계') + z('소장자료_도서자료수_국외서_합계'),
                    D=num(r[P + d + '도서자료']),
                    A=z(P + a + '도서자료_구입') + z(P + a + '도서자료_기증'),
                    O=any(z(P + d + k) > 0 for k in ('비도서', '연속간행물', '전자자료')),
                    N=(r[note] or '').strip() if note else '', F=name))
    out, dropped = {}, 0
    for c, rs in rows.items():
        if len({(x['S'], x['D'], x['A']) for x in rs}) > 1:
            dropped += 1
            continue
        g = dict(rs[0])
        g['F'] = {x['F'] for x in rs}
        g['O'] = any(x['O'] for x in rs)
        g['N'] = ' '.join(sorted({x['N'] for x in rs if filled(x['N'])}))
        out[c] = g
    return dict(lib=out, codes={c: {x['F'] for x in rs} for c, rs in rows.items()}, files=files, dropped=dropped)


def filled(s):
    s = s.strip()
    return not (re.match(r'^[\s\-.·0]*$', s) or re.match(r'^(없음|해당\s*없음|무)$', s))


def p(label, n, m):
    print(f'  {label}: {n}/{m} = {100 * n / m:.2f}%' if m else f'  {label}: {n}/0')


def chong(commit):
    t = subprocess.run(['git', '-C', GLD, 'show', f'{commit}:data/chongram-lib/list.csv'],
                       capture_output=True, check=True).stdout.decode('utf-8-sig')
    return list(csv.DictReader(io.StringIO(t)))


OLD, NEW = (chong(c) for c in ('56124fd99595f7bb2491706bf463c19e0549af55', '5daeb51fb58412cd68fb0178560600bc48d33626'))


def private():
    Y = {y: load(y) for y in range(2022, 2026)}
    L = {y: Y[y]['lib'] for y in Y}
    for y in Y:
        print(y, '관', len(L[y]), '뺀 번호', Y[y]['dropped'], 'D 빈칸', sum(g['D'] is None for g in L[y].values()))
    print('== C069-30')
    for y in (2024, 2025):
        f = [g for g in L[y].values() if g['N']]
        print(y); p('채움', len(f), len(L[y]))
        for lab, rx in (('이관 좁게', '이관'), ('이관 넓게', r'이관|관리\s*전환|이첩|이송|재배치|양여|전출|인계|이전|이동'),
                        ('제적 낱말', '제적|폐기|불용')):
            p(lab, sum(bool(re.search(rx, g['N'])) for g in f), len(f))
        big = [g for c, g in L[y].items() if c in L[y-1] and g['D'] is not None and L[y-1][c]['S'] > 0
               and g['S'] > 0 and g['D'] * 100 > 7 * L[y-1][c]['S']]
        p('7% 넘은 관 채움', sum(bool(g['N']) for g in big), len(big))
    print('== C069-31')
    for y in Y:
        v = [g for g in L[y].values() if g['D'] is not None]
        p(f'{y} 0', sum(g['D'] == 0 for g in v), len(v))
    same = [c for c in L[2022] if all(c in L[y] and L[y][c]['D'] is not None for y in Y)]
    p('네 해 내리 0', sum(all(L[y][c]['D'] == 0 for y in Y) for c in same), len(same))
    e = 1
    for y in Y:
        e *= sum(L[y][c]['D'] == 0 for c in same) / len(same)
    print(f'  우연의 몫 {100 * e:.2f}%')
    owner = defaultdict(set)
    for y, ch in ((2023, OLD), (2024, NEW)):
        cc = Counter(num(r['clctnBkDataCnt']) for r in ch)
        cs = Counter(g['S'] for g in L[y].values())
        by = {num(r['clctnBkDataCnt']): r for r in ch}
        for c, g in L[y].items():
            s = g['S']
            if s >= 1000 and cc[s] == 1 and cs[s] == 1:
                sd = {'42': '51', '45': '52'}.get(by[s]['sggCd'][:2], by[s]['sggCd'][:2])
                if sd in {SIDO[f.split('-')[0]] for f in g['F']}:
                    owner[c].add(by[s]['lbrryFndnMnbdNm'])
    print('  주체 붙음', sum(len(v) == 1 for v in owner.values()), '다름', sum(len(v) > 1 for v in owner.values()))
    for y in (2023, 2024, 2025):
        base = {c: g for c, g in L[y].items() if c in L[y-1] and L[y-1][c]['S'] > 0 and g['S'] > 0 and g['D'] is not None}
        q = statistics.quantiles([L[y-1][c]['S'] for c in base], n=4, method='inclusive')
        grp = defaultdict(list)
        for c, g in base.items():
            grp[sum(L[y-1][c]['S'] > x for x in q)].append((c, g))
        print(y, '크기 묶음')
        for k in range(4):
            p(f'묶음{k + 1} 0', sum(g['D'] == 0 for _, g in grp[k]), len(grp[k]))
        for o in ('지자체', '교육청'):
            v = [g for c, g in L[y].items() if g['D'] is not None and owner.get(c) == {o}]
            p(f'{o} 0', sum(g['D'] == 0 for g in v), len(v))
        Y[y]['grp'] = grp
    for y in (2024, 2025):
        def first(c, t):  # t 년에 처음 나온 관인가(그 시군구 파일이 앞 해에도 있을 때만)
            return c in Y[t]['codes'] and c not in Y[t-1]['codes'] and bool(Y[t]['codes'][c] & Y[t-1]['files'])
        v = {c: g for c, g in L[y].items() if g['D'] is not None}
        n0 = [g for c, g in v.items() if first(c, y)]
        n1 = [g for c, g in v.items() if c in Y[y-1]['codes'] and first(c, y - 1)]
        print(y); p('0 해째 0', sum(g['D'] == 0 for g in n0), len(n0)); p('1 해째 0', sum(g['D'] == 0 for g in n1), len(n1))
        p('0 인 관 가운데 0·1 해째', sum(g['D'] == 0 for g in n0 + n1), sum(g['D'] == 0 for g in v.values()))
    print('== C069-32')
    for y in (2023, 2024, 2025):
        print(y)
        allg = [(k, c, g) for k in range(4) for c, g in Y[y]['grp'][k]]
        for lab, t in (('0 인 관', lambda g: g['D'] == 0), ('적은 관', lambda g: g['D'] > 0)):
            v = [(k, g, L[y-1][c]['S']) for k, c, g in allg if t(g)]
            gap = [(s + g['A'] - g['D'] - g['S'], s) for _, g, s in v]
            p(lab + ' 딱 맞음', sum(a == 0 for a, _ in gap), len(v))
            p(lab + ' 1% 넘게 더 사라짐', sum(a * 100 > s for a, s in gap), len(v))
            p(lab + ' 다른 제적', sum(g['O'] for _, g, _ in v), len(v))
            print('   묶음별 다른 제적', [round(100 * sum(g['O'] for k, g, _ in v if k == j) / max(1, sum(k == j for k, *_ in v)), 1) for j in range(4)])


ADDR = re.compile(r'(\S*[가-힣0-9](?:로|길))\s*((?:\d+번?[가-힣]?길)?)\s*(?:지하\s*)?(\d+(?:-\d+)?)(?![\d-]|번?[가-힣]?길)')


def akey(r):
    a = re.sub(r'\s+', ' ', re.sub(r'\([^()]*\)', ' ', r['instAddr']))
    m = ADDR.search(a)
    return (r['sggCd'], m[1] + m[2], m[3]) if m else None


def link():
    co, cn = (Counter(r['instId'].strip() for r in t) for t in (OLD, NEW))
    ok = {i for i in co if i and co[i] == 1 and cn[i] == 1}
    nb = {r['instId'].strip(): r for r in NEW}
    pairs = [(r, nb[r['instId'].strip()], '번호') for r in OLD if r['instId'].strip() in ok]
    ko, kn = defaultdict(list), defaultdict(list)
    for t, k in ((OLD, ko), (NEW, kn)):
        for r in t:
            if r['instId'].strip() not in ok and akey(r):
                k[akey(r)].append(r)
    nm = lambda r: (re.sub(r'\s', '', re.sub(r'\([^()]*\)', '', r['lbrryNm'])), r['lbrryFndnMnbdNm'])
    for k in ko:
        a, b = ko[k], kn.get(k, [])
        if len(a) == len(b) == 1:
            if a[0]['lbrryFndnMnbdNm'] == b[0]['lbrryFndnMnbdNm']:
                pairs.append((a[0], b[0], '주소'))
        elif a and b:
            ca, cb = Counter(map(nm, a)), Counter(map(nm, b))
            pairs += [(x, z, '주소') for x in a for z in b if nm(x) == nm(z) and ca[nm(x)] == cb[nm(z)] == 1]
    return pairs


def public():
    print('== C069-33')
    v = lambda r: int(float(r['clctnBkDataCnt'] or 0))
    al = [(v(a), v(b)) for a, b, _ in link() if v(a) and v(b)]
    print('  먼저 맞춤: 이은 관', len(al), '준 관', sum(a > b for a, b in al), '7%', sum((a-b)*100 > 7*a for a, b in al), '20%', sum((a-b)*100 > 20*a for a, b in al))
    bc = [(v(a), v(b), h) for a, b, h in link() if a['sggCd'] == '41190']
    print('  부천 줄', sum(r['sggCd'] == '41190' for r in OLD), sum(r['sggCd'] == '41190' for r in NEW), Counter(h for *_, h in bc), sum(x[0] for x in bc), sum(x[1] for x in bc))
    c = Counter()
    for a, b, _ in bc:
        d = (a - b) * 100
        c['늚' if d < 0 else '같음' if d == 0 else '3% 이하' if d <= 3*a else '3~7%' if d <= 7*a else '7~20%' if d <= 20*a else '20% 넘음'] += 1
    print('  갈래', dict(c))


if __name__ == '__main__':
    public()
    if '공개만' not in sys.argv:
        private()
