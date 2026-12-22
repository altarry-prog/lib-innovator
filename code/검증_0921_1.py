"""검증원 1 (2026-12-22 09:21) — C058-01·02·03 을 주장 문장과 원천만 보고 따로 계산.
정의 파일로 이름이 적힌 것(P044 의 규칙 D 열쇠 sig_key, 휴관일 parse)만 가져오고, 규칙 D 묶기는 여기서 새로 쓴다.
쓰는 법: python3 code/검증_0921_1.py <HangJeongDong_ver20261001.geojson>
"""
import itertools, json, os, re, sys
import numpy as np, pandas as pd
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P044_휴관일풀기 import parse, sig_key

STD = '/home/claude/culture-standard/data/%s/latest.csv.gz'
rd = lambda f: pd.read_csv(STD % f, dtype=str, keep_default_na=False, encoding='utf-8-sig')
T = Transformer.from_crs(4326, 5179, always_xy=True)
D5 = '월화수목금'
OPN, CLS = 'WEEKDAY_OPER_OPEN_HHMM', 'WEEKDAY_OPER_COLSE_HHMM'


def xy(d):
    return np.column_stack(T.transform(d.LONGITUDE.astype(float).values, d.LATITUDE.astype(float).values))


def near(S, L, r=800):
    """학교×관 직선거리 ≤ r (행렬)"""
    return np.hypot(S[:, None, 0] - L[None, :, 0], S[:, None, 1] - L[None, :, 1]) <= r


def after(d):
    return ((d[OPN] != '') & (d[CLS] != '') & (d[OPN] <= '15:00') & (d[CLS] >= '17:00')).values


s, l = rd('school-location'), rd('lbrry')
s['addr'] = s.RDNMADR.where(s.RDNMADR.str.strip() != '', s.LNMADR)
s = s[(s.SCHOOL_SE == '초등학교') & (s.OPER_STTUS == '운영')]

# ---------- 01
bs = s[s.addr.str.startswith('경기도 부천시')]
bl = l[(l.LBRRY_SE == '공공도서관') & (l.SIGNGU_NM == '부천시')].reset_index(drop=True)
print('01 학교', len(bs), '좌표 빈칸', (bs.LATITUDE == '').sum(), '같은 좌표', bs.duplicated(['LATITUDE', 'LONGITUDE']).sum(), '같은 이름', bs.SCHOOL_NM.duplicated().sum(),
      '| 관', len(bl), '겹친 이름', bl.LBRRY_NM.duplicated().sum(), '어린이', ((l.SIGNGU_NM == '부천시') & (l.LBRRY_SE == '어린이도서관')).sum())
rest = [{t for t in c.split('국가지정공휴일')[0].split('+') if t in list('월화수목금토일')} for c in bl.CLOSE_DAY]
BS, BL = xy(bs), xy(bl)
N = near(BS, BL)
ok = after(bl)
cnt = {d: int(N[:, ok & np.array([d not in r for r in rest])].any(1).sum()) for d in D5}
n = len(bs)
print('   15~17시 안 여는 관', (~ok).sum(), cnt, {d: round(v / n * 100, 1) for d, v in cnt.items()},
      '월-화수목 평균 %p', round((cnt['월'] - (cnt['화'] + cnt['수'] + cnt['목']) / 3) / n * 100, 2))
dd = np.hypot(BS[:, None, 0] - BL[None, :, 0], BS[:, None, 1] - BL[None, :, 1])
print('   800m 에 가장 가까운 짝(m)', np.sort(np.abs(dd - 800).ravel())[:3].round(1))

# ---------- 02
ns = s[(s.LATITUDE != '') & (s.LONGITUDE != '')]
ns = ns[ns.addr.str.split().str[0] != '인천광역시']
HEAD = r'^(?:전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)'


def D(d, key):
    """늦은 REFERENCE_DATE, 같으면 파일 앞줄. key None 은 그대로 둔다."""
    k = d.apply(key, axis=1)
    k = k.where(k.notna(), pd.Series([('혼자', i) for i in d.index], index=d.index))
    o = d.assign(_key=k, _i=d.index).sort_values(['REFERENCE_DATE', '_i'], ascending=[False, True])
    return o.drop_duplicates('_key').sort_index().drop(columns=['_key', '_i'])


l['nm'] = l.LBRRY_NM.str.replace(' ', '')
l['sg'] = l.apply(sig_key, axis=1)
l['sg_raw'] = list(zip(l.CTPRVN_NM, l.SIGNGU_NM))


def national(sg, show=True):
    a0 = l[l.LBRRY_SE == '공공도서관']
    a = D(a0, lambda r: (r[sg], r.nm))
    b = D(a, lambda r: (r[sg], re.sub(HEAD, '', r.nm)) if re.match(HEAD + '.', r.nm) else None)
    c = D(b, lambda r: (r[sg], r.nm.split('교육청', 1)[-1], ' '.join(r.RDNMADR.split('(')[0].split()[-2:])))
    k = l[l.LBRRY_SE == '어린이도서관']
    have = set(zip(c[sg], c.nm))
    k = D(k[[(x, y) not in have for x, y in zip(k[sg], k.nm)]], lambda r: (r[sg], r.nm))
    A = pd.concat([c, k])
    G = A[(A.LATITUDE != '') & (A.LONGITUDE != '')]
    P = [parse(x) for x in G.CLOSE_DAY]
    NN, ok = near(xy(ns), xy(G)), after(G)
    m = len(ns)
    st = {d: int(NN[:, ok & np.array([d not in p['매주'] for p in P])].any(1).sum()) for d in D5}
    wd = {d: int(NN[:, ok & np.array([d not in p['매주'] and d not in p['일부주'] for p in P])].any(1).sum()) for d in D5}
    print(f'02 [{sg}] 학교', m, '공공', len(a0), len(a), len(b), len(c), '어린이', len(k), '합', len(A), '좌표 있음', len(G))
    print('   ', st, {d: round(v / m * 100, 1) for d, v in st.items()}, '월-화수목 %p', round((st['월'] - (st['화'] + st['수'] + st['목']) / 3) / m * 100, 2))
    print('    일부 주도 쉼', wd, round(wd['월'] / m * 100, 1))


national('sg')
national('sg_raw')

# ---------- 03
import shapely.geometry as sg_
from shapely.ops import transform
nm = list(bl.LBRRY_NM.str.replace('도서관', ''))
night = [i for i in range(len(bl)) if bl[OPN][i] <= '20:00' < bl[CLS][i]]
mon0 = tuple('월' in rest[i] for i in night)
print('03 20시 여는 관', len(night), '월 휴관', [nm[i] for i, m in zip(night, mon0) if m], '금 휴관', [nm[i] for i in night if '금' in rest[i]])
e = pd.read_csv('/home/claude/gov-lib-data/data/sgis/emd_2025.csv', dtype=str, encoding='utf-8-sig')
e = e[e['시군구'].str.startswith('부천시')]
pop = dict(zip(e['행정구역코드'], e['인구'].astype(float).astype(int)))
geo = {}
for f in json.load(open(sys.argv[1]))['features']:
    if f['properties']['adm_cd'] in pop:
        geo[f['properties']['adm_cd']] = transform(T.transform, sg_.shape(f['geometry']))
code = sorted(geo)
pv = np.array([pop[c] for c in code])
far = np.array([[geo[c].distance(sg_.Point(*BL[i])) for i in range(len(bl))] for c in code]) > 1500
print('   동', len(pop), '다각형', len(geo), '인구', pv.sum())
fixed = [i for i in range(len(bl)) if i not in night]


def schools(day, mon):
    o = [i for i in fixed if ok[i] and day not in rest[i]] + [i for i, m in zip(night, mon) if ok[i] and m != (day == '월')]
    return int(N[:, o].any(1).sum())


def gap(day, mon):
    o = [i for i, m in zip(night, mon) if m != (day == '월')]
    return int(pv[far[:, o].all(1)].sum())


R = pd.DataFrame([(m, schools('월', m), schools('금', m), gap('월', m), gap('금', m)) for m in itertools.product([True, False], repeat=len(night))],
                 columns=['mon', 'sm', 'sf', 'gm', 'gf'])
R['s'], R['g'] = R[['sm', 'sf']].min(axis=1), R[['gm', 'gf']].max(axis=1)


def show(label, sw):
    m = tuple(x != (nm[i] in sw) for i, x in zip(night, mon0))
    print('  ', label, R[R.mon == m].drop(columns='mon').to_dict('records'))


show('지금', [])
show('역곡·상동', ['역곡', '상동'])
show('오정·상동', ['오정', '상동'])
b = R[R.g == R.g.min()]
print('   배정', len(R), '밤 최소', R.g.min(), len(b), '가지, 하굣길', b.s.min(), '~', b.s.max())
t = R[R.s == R.s.max()]
print('   하굣길 최대', R.s.max(), len(t), '가지, 밤 최소', t.g.min(), '| 합', (R.sm + R.sf).min(), '~', (R.sm + R.sf).max())
