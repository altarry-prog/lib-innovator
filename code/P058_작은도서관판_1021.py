#!/usr/bin/env python3
"""P058 둘째 바퀴 — 부천 초등 하굣길(15~17시)에 공립 작은도서관 19곳을 넣은 판. 정의: lab/board/P058/작은도서관판_정의.md (계산 전에 적음)
다시 돌리기: python3 code/P058_작은도서관판_1021.py   (pyproj·numpy). 좌표·학교 이름은 찍지 않는다. 앞 스크립트를 불러 쓰지 않고 따로 썼다.
비공개 사본(bucheon-diorama)이 없으면 13곳은 '자리 모름'으로 빠지고 공공 16·+6 판만 맞는다."""
import collections, csv, gzip, json, os, re, sys
import numpy as np
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P044_휴관일풀기 import parse, sig_key  # noqa: E402  (첫 줄 1,318관 점검에만)
from P044_넷째바퀴 import dedup_D  # noqa: E402
CS = os.environ.get('CULTURE_STANDARD', '/home/claude/pub/culture-standard'); DIO = os.environ.get('DIORAMA', '/home/claude/bucheon-diorama')
W = '월화수목금'; tr = Transformer.from_crs('EPSG:4326', 'EPSG:5179', always_xy=True).transform
rd = lambda p: list(csv.DictReader(gzip.open(f'{CS}/data/{p}/latest.csv.gz', 'rt', encoding='utf-8-sig')))
lib = rd('lbrry')
for i, r in enumerate(lib): r['_i'], r['_k'], r['_p'], r['_n'] = i, sig_key(r), parse(r['CLOSE_DAY']), r['LBRRY_NM'].replace(' ', '')
print('규칙 D 뒤', len(dedup_D([r for r in lib if r['LBRRY_SE'] == '공공도서관'])[2]), '관')


def hm(s):
    m = re.fullmatch(r'(\d\d?):(\d\d)', s.strip()); return int(m[1]) * 60 + int(m[2]) if m else None


def state(r, d):  # 엶 / 닫힘 / 모름
    o, c, cd = hm(r['WEEKDAY_OPER_OPEN_HHMM']), hm(r['WEEKDAY_OPER_COLSE_HHMM']), r['CLOSE_DAY'].strip()
    if o is None or c is None or not cd: return '모름'
    off = {t for t in cd.split('국가지정공휴일')[0].split('+') if len(t) == 1}
    return '엶' if o <= 900 and c >= 1020 and d not in off else '닫힘'


pt = lambda lo, la: np.array(tr(float(lo), float(la)))
nm = lambda s: re.sub(r'\(.*?\)|\s|작은도서관|도서관|부천시', '', s)
pub = [r for r in lib if r['LBRRY_SE'] == '공공도서관' and r['SIGNGU_NM'] == '부천시']
sm = [r for r in lib if r['LBRRY_SE'] == '작은도서관' and r['RDNMADR'].startswith('경기도 부천시')]
print('공공', len(pub), '· 작은', len(sm), '· 겹친 줄', len(sm) - len({(r['_n'], r['RDNMADR']) for r in sm}), '· 기준일', {r['REFERENCE_DATE'] for r in pub + sm})
f = f'{DIO}/data/libraries.json'
dio = {nm(x['name']): x for x in json.load(open(f))['libraries'] if x['kind'] == 'small' and x.get('founder') == '공립'} if os.path.exists(f) else {}
for r in pub: r['xy'] = pt(r['LONGITUDE'], r['LATITUDE'])
for r in sm:
    x = dio.get(nm(r['LBRRY_NM'])); r['alt'] = pt(x['lng'], x['lat']) if x else None
    r['std'] = bool(r['LONGITUDE'].strip()); r['xy'] = pt(r['LONGITUDE'], r['LATITUDE']) if r['std'] else r['alt']
    r['gap'] = float(np.hypot(*(r['xy'] - r['alt']))) if r['std'] and x else None
print('작은 좌표: 정리본', sum(r['std'] for r in sm), '· 사본에서 채움', sum(not r['std'] and r['xy'] is not None for r in sm), '· 자리 모름', sum(r['xy'] is None for r in sm),
      '· 두 자료가 100m 넘게 다른 곳', sum((r['gap'] or 0) > 100 for r in sm))
for lab, g in (('공공', pub), ('작은', sm)): print(lab, '요일별 상태', {d: dict(collections.Counter(state(r, d) for r in g)) for d in W})
S = [r for r in rd('school-location') if r['SCHOOL_SE'] == '초등학교' and r['OPER_STTUS'] == '운영' and (r['RDNMADR'] or r['LNMADR']).startswith('경기도 부천시')]
X = np.array([pt(r['LONGITUDE'], r['LATITUDE']) for r in S]); n = len(S); assert n == 64


def hits(ls, rad, key='xy', ok=('엶',)):
    ls = [r for r in ls if r[key] is not None]
    D = np.array([np.hypot(*(X - r[key]).T) for r in ls]).T <= rad
    return {d: D[:, [state(r, d) in ok for r in ls]].any(1) for d in W}, D.any(1)


def line(lab, h):
    v = [int(h[d].sum()) for d in W]; print(f'{lab:<22}', ' '.join(f'{d} {x}({x / n:.1%})' for d, x in zip(W, v)), f'| 월−화수목 {(v[0] - sum(v[1:4]) / 3) / n * 100:+.1f}%p 금−화수목 {(v[4] - sum(v[1:4]) / 3) / n * 100:+.1f}%p'); return v


six = [r for r in sm if r['std']]; tab = {}
for rad in (600, 800, 1000):
    print(f'== {rad} m')
    for lab, ls in (('공공 16', pub), ('공공 16 + 작은 6(정리본)', pub + six), ('공공 16 + 작은 19', pub + sm)): tab[rad, lab] = line(lab, hits(ls, rad)[0])
    line('  (모름도 엶으로)', hits(pub + sm, rad, ok=('엶', '모름'))[0])
    p, pany = hits(pub, rad); a, aany = hits(pub + sm, rad)
    print('  작은만으로 채워진 학교', {d: int((a[d] & ~p[d]).sum()) for d in W}, '· 화엔 있고 월엔 없음', int((a['화'] & ~a['월']).sum()), '· 자리만 볼 때 아무 곳도 없음: 공공만', int((~pany).sum()), '→ 넣으면', int((~aany).sum()))
    assert all((a[d] >= p[d]).all() for d in W)
assert tab[800, '공공 16'] == [17, 42, 42, 42, 29] and tab[800, '공공 16 + 작은 6(정리본)'] == [29, 47, 47, 47, 34]
for r in sm: r['swap'] = r['alt'] if (r['gap'] or 0) > 100 else r['xy']
for r in pub: r['swap'] = r['xy']
line('곁판 자리 다른 곳 바꿈 800', hits(pub + sm, 800, 'swap')[0])
# 문턱에 걸친 짝이 있나(800 m ± 10 m)
A = [r for r in pub + sm if r['xy'] is not None]; D = np.array([np.hypot(*(X - r['xy']).T) for r in A]); print('800m 에 10m 안으로 걸친 짝', int((abs(D - 800) < 10).sum()), '· 가장 가까운 차이(m)', round(float(abs(D - 800).min()), 1))
# --- 아래는 첫 계산 뒤에 더한 것(곁판) ---
num = lambda s: float(s) if re.fullmatch(r'\d+(\.\d+)?', s.strip()) else np.nan
for c in ('SEAT_CO', 'BOOK_CO', 'BULD_AR'):
    if c in lib[0]: print('[뒤에 더함]', c, '중앙값 공공', np.nanmedian([num(r[c]) for r in pub]), '작은', np.nanmedian([num(r[c]) for r in sm]))
one = [hits(pub + [q for q in sm if q is not r], 800)[0] for r in sm]
print('[뒤에 더함] 작은 1곳씩 뺄 때 800m 월', min(int(h['월'].sum()) for h in one), '~', max(int(h['월'].sum()) for h in one), '화', min(int(h['화'].sum()) for h in one), '~', max(int(h['화'].sum()) for h in one))
line('[뒤에 더함] 역 안 3·벽면 1곳 뺌', hits(pub + [r for r in sm if not re.search('칙칙폭폭|담벼락', r['LBRRY_NM'])], 800)[0])
