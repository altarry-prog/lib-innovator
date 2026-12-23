"""C117-03·04 의 문장만 보고 새로 짠 셈(P117_문지기.py 를 불러 쓰지 않음). 관 이름은 찍지 않는다.
쓰는 법: python3 code/P117_1223_1221_문장대로.py <gov-lib-data> <총람 2023 판 csv(커밋 56124fd)>"""
import collections, csv, re, sys, unicodedata
G, 옛 = sys.argv[1:3]
긴 = dict(zip('서울특별시 부산광역시 대구광역시 인천광역시 광주광역시 대전광역시 울산광역시 세종특별자치시 경기도 강원특별자치도 강원도 충청북도 충청남도 전북특별자치도 전라북도 전라남도 경상북도 경상남도 제주특별자치도'.split(),
            '서울 부산 대구 인천 광주 대전 울산 세종 경기 강원 강원 충북 충남 전북 전북 전남 경북 경남 제주'.split()))
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))
def num(s):
    try: x = float((s or '').replace(',', ''))
    except ValueError: return None
    return x if x >= 10 else None
def key(do, gun, name):
    do = 긴.get(do.strip(), do.strip()[:2])
    gun = (gun.split() or [''])[0]
    gun = '세종시' if do == '세종' else re.sub(r'^(.+?시).+구$', r'\1', gun)
    s = re.sub(r'\([^)]*\)|\[[^\]]*\]', '', unicodedata.normalize('NFKC', name))
    s = re.sub(r'[\W_]', '', s)
    ㄱ = [k for k, v in 긴.items() if v == do] + [gun, '시립', '구립', '군립', '도립'] + ([gun[:-1]] if len(gun) > 2 else []) + [do + '시', do + '도']
    ㄴ = ['시립', '구립', '군립', '도립', '립']
    while True:
        t = s
        for 말들, 남 in ((ㄱ, 4), (ㄴ, 3)):
            for w in 말들:
                if w and s.startswith(w) and len(s) >= len(w) + 남: s = s[len(w):]
        if t == s: return do, gun, s
def uniq(pairs):
    d = collections.defaultdict(list)
    for k, v in pairs: d[k].append(v)
    return {k: v[0] for k, v in d.items() if len(v) == 1}
ck = lambda r: key(*(r['instAddr'].split() + ['', ''])[:2], r['lbrryNm'])
A, B, D = rd(G + '/data/chongram-lib/list.csv'), rd(옛), rd(G + '/data/building/library_building.csv')
a = uniq((ck(r), (num(r['fcar']), r['instId'])) for r in A)
bn, bi = uniq((ck(r), num(r['fcar'])) for r in B), uniq((r['instId'], num(r['fcar'])) for r in B if r['instId'])
d = uniq((key(r['시도'], r['시군구'], r['이름']), num(r['연면적㎡'])) for r in D)
gap = lambda x, y: abs(x - y) / max(x, y)
n, 둘, 바뀜 = collections.Counter(), 0, 0
for k, (x, i) in a.items():
    y = bi[i] if i in bi else bn.get(k)
    if x and y: 둘 += 1; 바뀜 += gap(x, y) > .05
    z = d.get(k)
    if not (x and y and z): continue
    g = [gap(y, z), gap(x, z), gap(x, y)]
    if max(g) <= .01: n['셋 다 같음'] += 1
    elif any(.01 < t <= .05 for t in g): n['모호'] += 1
    elif min(g) > .05: n['셋 다 다름'] += 1
    elif sum(t <= .01 for t in g) == 1: n['가나다'[g.index(min(g))] + ' 홀로'] += 1
    else: n['모호'] += 1
print('총람 줄', len(A), len(B), '열쇠 하나뿐', len(a), '대장', len(D), len(d), '| 이어진 관', sum(n.values()), dict(n), '| 두 해', 둘, 바뀜)
