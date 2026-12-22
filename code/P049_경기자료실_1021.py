#!/usr/bin/env python3
"""P049 — 경기도 공공도서관 현황(자료실 운영시간 칸)으로 '자료실이 평일 20시에 여는가'를 읽어 표준데이터와 맞댄다.
정의: lab/board/P049/방실마리_정의.md 덧붙임. 쓰는 법: python3 code/P049_경기자료실_1021.py <admdongkor geojson> [공개 자료 폴더=/home/claude/pub] [관별 확인=1]"""
import warnings; warnings.filterwarnings('ignore')
import collections, csv, gzip, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from P044_휴관일풀기 import sig_key, parse
import P041_중복정리_D as D
ADM = sys.argv[1]; PUB = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/pub'; SHOW = len(sys.argv) > 3
sq = lambda s: re.sub(r'\s', '', s or '')
RNG = re.compile(r'(\d{1,2})\s*(?::\s*(\d{2})|시)\s*[~\-∼～]\s*(\d{1,2})\s*(?::\s*(\d{2})|시)')
DAY = re.compile(r'(?:평일|월요일|월|화|수)?\s*[~\-]\s*(?:금요일|금|토|일)|평일|주말|토요일|일요일|토[ㆍ·,/]?일|토(?=[\)\s/])|일(?=\))|휴일|공휴일|[월화수목금](?=[/,\)])')
WK = re.compile(r'평일|[월화수목]요?일?\s*[~\-]|[월화수목금](?=[/,\)])')
SIDE = re.compile('어린이|아동|유아|가족|디지털|전자|멀티|미디어|간행물|커뮤니티|카페|노트북|청소년|메이커|사랑방|일반열람실')
def open20(text):
    """(본판, 넓은판) 또는 None(시각을 못 읽음)"""
    t = re.sub(r'\s+', ' ', text or ''); ms = list(RNG.finditer(t))
    if not ms: return None
    prev, day, main, wide = 0, True, False, False
    for m in ms:
        gap = t[prev:m.start()]; aft = re.match(r'\s*\(([^)]*)\)?', t[m.end():])
        toks = list(DAY.finditer(gap)); end = m.end()
        lab = ''
        if aft:
            lab = aft.group(1); end = m.end() + aft.end()
            if not re.sub(r'평일|주말|토|일|휴|공|[\d~\-월:., ]|동절기|하절기|연중|주말동일', '', lab):   # 괄호가 요일·개월뿐
                if toks == [] and DAY.search(lab + ')'): toks = [re.search('.+', lab)]
                lab = ''
        if toks:
            day = bool(WK.search(gap) or (aft and toks[0].string == aft.group(1) and WK.search(aft.group(1) + ')')))
        if not lab.strip(): lab = re.sub(r'평일|주말|토요일|일요일|휴일|공휴일|자료실(?=\s*평일)|운영시간|[()\[\]:~\-]', ' ', gap)
        a, b = int(m[1]) * 60 + int(m[2] or 0), int(m[3]) * 60 + int(m[4] or 0)
        parts = [p for p in re.split(r'[,/·ㆍ]', lab) if re.search('[가-힣]', p) and not re.fullmatch(r'[\s월화수목금토일및]*', p)]
        if day and a <= 1200 < b:
            wide |= not (parts and all('일반열람실' in p for p in parts))
            main |= not parts or any(not SIDE.search(p) for p in parts)
        prev = end
    return main, wide
GG = list(csv.DictReader(open(f'{PUB}/gov-lib-data/data/gg/TBGGIBLLBR/list.csv', encoding='utf-8-sig')))
for g in GG: g['_o'] = open20(g['RECSROOM_OPEN_TM_INFO'])
print('경기 자료', len(GG), '관 · 시각 못 읽음', sum(g['_o'] is None for g in GG), '· 자료실 20시에 엶 본판', sum(bool(g['_o'] and g['_o'][0]) for g in GG), '넓은판', sum(bool(g['_o'] and g['_o'][1]) for g in GG))
print('못 읽은 글:', [g['RECSROOM_OPEN_TM_INFO'] for g in GG if g['_o'] is None])
if SHOW:
    for g in GG:
        s = sq(g['RECSROOM_OPEN_TM_INFO']); late = bool(re.search(r'[~\-](2[0-4]):', s.replace('20:00', '')))
        if g['_o'] and (g['_o'][0] != late or g['_o'][0] != g['_o'][1]): print('  ?', g['_o'], g['시군구'], g['LIBRRY_NM'], '|', g['RECSROOM_OPEN_TM_INFO'][:200])
ROWS = list(csv.DictReader(gzip.open(f'{PUB}/culture-standard/data/lbrry/latest.csv.gz', 'rt', encoding='utf-8-sig')))
def steps(kinds):
    x = [(i, r) for i, r in enumerate(ROWS) if r['LBRRY_SE'] in kinds]
    for f in (D.nm, lambda r: ('교', D.HD.sub('', D.nm(r))) if D.HD.match(D.nm(r)) else ('', D.nm(r)), lambda r: (D.core(r), D.tail(r))): x = D.keep_latest(x, f)
    return [r for _, r in x]
S = [r for r in steps({'공공도서관', '어린이도서관'}) if sig_key(r)[0] == '경기도']
def hm(s):
    m = re.fullmatch(r'(\d{1,2}):(\d{2})', s or ''); return int(m[1]) * 60 + int(m[2]) if m else None
for r in S:
    r['_c'] = sig_key(r)[1]; a, b = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM'])
    r['_n'] = a is not None and bool(b) and a <= 1200 < b; r['_g'] = None
n1 = lambda s: sq(re.sub(r'\([^)]*\)', '', s))
def n2(s, c):
    s = n1(s); s = re.sub('^(' + c + '|' + c[:-1] + ')(?=.{2})', '', s); s = re.sub('^(시립|군립)', '', s); return re.sub('도서관$', '', s) or s
cg = collections.defaultdict(list); cs = collections.defaultdict(list)
for g in GG: cg[g['시군구'].split()[0]].append(g)
for r in S: cs[r['_c']].append(r)
way = collections.Counter()
for c in cs:
    for lab, eq in (('가', lambda r, g: n1(r['LBRRY_NM']) == n1(g['LIBRRY_NM'])), ('나', lambda r, g: n2(r['LBRRY_NM'], c) == n2(g['LIBRRY_NM'], c)),
                    ('다', lambda r, g: min(len(x := n2(r['LBRRY_NM'], c)), len(y := n2(g['LIBRRY_NM'], c))) >= 2 and (x in y or y in x))):
        R0 = [r for r in cs[c] if r['_g'] is None]; G0 = [g for g in cg[c] if not g.get('_u')]
        P = [(r, g) for r in R0 for g in G0 if eq(r, g)]
        for r, g in P:
            if sum(x is r for x, _ in P) == 1 and sum(y is g for _, y in P) == 1: r['_g'] = g; g['_u'] = 1; way[lab] += 1
print('\n표준 경기', len(S), '관 · 이어짐', sum(way.values()), dict(way), '· 경기 자료에서 남은 관', sum(not g.get('_u') for g in GG))
if SHOW: print('못 이은 표준:', [(r['_c'], r['LBRRY_NM'], r['_n']) for r in S if not r['_g']]); print('남은 경기:', [(g['시군구'], g['LIBRRY_NM']) for g in GG if not g.get('_u')]); print('다:', [(r['LBRRY_NM'], r['_g']['LIBRRY_NM']) for r in S if r['_g'] and n2(r['LBRRY_NM'], r['_c']) != n2(r['_g']['LIBRRY_NM'], r['_c'])])
N = [r for r in S if r['_n']]; J = [r for r in N if r['_g'] and r['_g']['_o']]
m = lambda L, k: sum(r['_g']['_o'][k] for r in L)
print('표준 20시에 엶', len(N), '· 이어지고 읽힌 관', len(J), f'· 자료실도 20시에 엶: 본판 {m(J,0)} ({100*m(J,0)/len(J):.1f}%) 넓은판 {m(J,1)} ({100*m(J,1)/len(J):.1f}%)')
X = [r for r in S if not r['_n'] and r['_g'] and r['_g']['_o']]; print('표준은 20시에 닫힘인데 이어진 관', len(X), '· 자료실은 20시에 엶(본판)', m(X, 0))
allk = [c for c in cs if all(r['_g'] and r['_g']['_o'] for r in cs[c])]; nk = [c for c in cs if any(r['_n'] for r in cs[c]) and all(r['_g'] and r['_g']['_o'] for r in cs[c] if r['_n'])]
print('경기 시군', len(cs), '· 모든 관의 자료실 시간을 아는 시군', len(allk), '· 20시 관이 있고 그 관을 모두 아는 시군', len(nk), '· 부천', '부천시' in allk, '부천시' in nk)
# P041 의 열람실 증거와 견줌
B = os.path.join(HERE, '..', 'lab', 'board', 'P041'); k = lambda r: (r['LBRRY_NM'], r['WEEKDAY_OPER_OPEN_HHMM'] + '-' + r['WEEKDAY_OPER_COLSE_HHMM'])
o = {(r['표준_이름'], r['표준_평일']) for r in csv.DictReader(open(f'{B}/P041_조례_맞대기_명단_D.csv', encoding='utf-8-sig')) if r['시도'] == '경기도' and r['판정'] in ('열람실과 같음', '폐관만 열람실')}
y = {(r['표준_이름'], r['표준_평일']) for r in csv.DictReader(open(f'{B}/P041_맞대기_명단_D.csv', encoding='utf-8-sig')) if r['시도'] == '경기도' and r['판'] == '느슨' and r['열람실자료_평일'].split('-')[1][:4] == r['표준_평일'].split('-')[1].replace(':', '')}
Y = [r for r in J if k(r) in o | y]; print("P041 의 '열람실 시간' 증거가 붙은 20시 관", len(Y), '· 그중 자료실도 20시에 엶(본판)', m(Y, 0), f'({100*m(Y,0)/len(Y):.1f}%)', '· 증거 없는 관', len(J) - len(Y), '중', m(J, 0) - m(Y, 0))

Y72 = [r for r in Y if r['_c'] in '화성시 성남시 부천시 남양주시 안산시 안양시 시흥시 파주시 평택시'.split()]
print("그중 9곳(C049-05 의 Y 와 견줌)", len(Y72), '· 자료실도 20시에 엶(본판)', m(Y72, 0))
print('다른 자료와 견줌 — 용인시 도서관 홈페이지 정보(culture-files 15137140, 이용시간 칸):')
yf = {n2(r['도서관명'], '용인시'): open20(r['이용시간']) for r in csv.DictReader(gzip.open(f'{PUB}/culture-files/data/15137140/latest.csv.gz', 'rt', encoding='utf-8-sig')) if '작은' not in r['도서관명']}
yg = {n2(g['LIBRRY_NM'], '용인시'): g['_o'] for g in cg['용인시']}; both = [x for x in yf if x in yg and yf[x] and yg[x]]
print('  둘 다 있는 관', len(both), '· 본판 판정 같음', sum(yf[x][0] == yg[x][0] for x in both), '· 다른 관', [(x, yf[x], yg[x]) for x in both if yf[x][0] != yg[x][0]], '· 못 이은', set(yf) ^ set(yg))
print('\n9곳 비교')
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
F = {str(f['properties']['adm_cd']): f for f in json.load(open(ADM, encoding='utf-8'))['features']}
SG = [r for r in csv.DictReader(open(f'{PUB}/gov-lib-data/data/sgis/emd_2025.csv', encoding='utf-8-sig')) if r['시도'] == '경기도']
last = lambda f: f['properties']['adm_nm'].split()[-1]
C9 = '화성시 성남시 부천시 남양주시 안산시 평택시 안양시 파주시 시흥시'.split(); res = {}
old = {r['시']: r['비율%'] for r in csv.DictReader(open(os.path.join(HERE, '..', 'lab/board/P049/P049_도시별_밤빈틈.csv'), encoding='utf-8-sig'))}
for c in C9:
    E = [r for r in SG if r['시군구'].split()[0] == c]; geo = []; miss = 0
    for r in E:
        f = F.get(r['행정구역코드'])
        if not f or last(f) != r['행정구역명']:
            q = [x for x in F.values() if c in x['properties']['adm_nm'].replace(' ', '') and last(x) == r['행정구역명']]; f = q[0] if len(q) == 1 else None
        if f: geo.append((transform(tr, shape(f['geometry'])), int(r['인구'])))
        else: miss += 1
    tot = sum(int(r['인구']) for r in E); L = [r for r in cs[c] if r['LBRRY_SE'] == '공공도서관']; out = []
    un = sum(r['_n'] and not (r['_g'] and r['_g']['_o']) for r in L)
    for f in (lambda r: r['_n'], lambda r: bool(r['_g'] and r['_g']['_o'] and r['_g']['_o'][0]), lambda r: bool(r['_g'] and r['_g']['_o'] and r['_g']['_o'][1])):
        best = max((sum(p for g, p in geo if all(g.distance(x) > 1500 for x in pts)), -i, d) for i, d in enumerate('월화수목금')
                   for pts in [[Point(tr(float(r['LONGITUDE']), float(r['LATITUDE']))) for r in L if f(r) and r['LONGITUDE'] and d not in parse(r['CLOSE_DAY'])['매주']]])
        out.append((best[0], 100 * best[0] / tot, best[2], sum(f(r) for r in L)))
    res[c] = out; print(c, '못 이은 동', miss, '· 공공관', len(L), '· 표준판', out[0], '(앞 표', old.get(c), ') · 자료실 본판', out[1], '· 넓은판', out[2], '· 이어지지 않은 20시 관', un)
for i, lab in enumerate(('표준판', '자료실 본판', '자료실 넓은판')):
    q = sorted(C9, key=lambda c: res[c][i][1]); print(lab, '낮은 순', [(c, round(res[c][i][1], 2)) for c in q], '· 부천', 1 + sum(res[c][i][1] < res['부천시'][i][1] for c in C9), '번째')
L = [r for r in cs['부천시'] if r['_g'] and r['_g']['_o'] and r['_g']['_o'][0] and r['LBRRY_NM'] != '역곡도서관']; E = [r for r in SG if r['시군구'].split()[0] == '부천시']
v = [sum(int(r['인구']) for r in E if all(transform(tr, shape(F[r['행정구역코드']]['geometry'])).distance(Point(tr(float(x['LONGITUDE']), float(x['LATITUDE'])))) > 1500 for x in L if d not in parse(x['CLOSE_DAY'])['매주'])) for d in '월화수목금']
print('부천 본판에서 역곡(누리집 표는 18시, 경기 자료는 21시)만 닫으면', len(L), '관', v, '(C014-20 자료실판 372,567 금)')
print('부천 관별:', [(r['LBRRY_NM'], r['_n'], r['_g'] and r['_g']['_o']) for r in cs['부천시']])
