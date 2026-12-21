"""P033 C033-09 가리기: 인허가 박물관및미술관에서 '두 코드 공존'과 '같은 이름·주소에 두 코드'를 나눠 센다.
쓰는 법: python3 -I code/P033_함께등록.py <gov-lib-data/data> [<출력 폴더>]
줄 = SALS_STTS_NM '영업/정상'. 코드 갈래 = OPN_ATMY_GRP_CD 첫 자리 6(시도청으로 보임) / 그 밖(시군구청으로 보임).
주소 = ROAD_NM_ADDR, 비면 LOTNO_ADDR. 시군구 = 주소 첫 두 낱말(P033_장소수.py R4, 일반구는 시로).
묶음 = (BPLC_NM, 고른 주소) 원문이 같은 줄(NFC, 앞뒤 빈칸만 뗌).
 기준 가 = 시군구 안에 두 갈래 코드가 다 있음(시설이 같은지는 안 봄). 기준 나 = 두 갈래가 섞인 묶음이 하나 이상 있음.
맞춰 보기: 인허가 4종 줄 수 = meta.json 원천전체건수, 경기데이터드림 목록(data/gg)의 부천 영업중 수.
"""
import csv, sys, os, json, unicodedata, collections
D = sys.argv[1]
rd = lambda p: list(csv.DictReader(open(os.path.join(D, p), encoding='utf-8-sig')))
nfc = lambda x: unicodedata.normalize('NFC', x or '').strip()
A = {'강원도': '강원특별자치도', '전라북도': '전북특별자치도', '제주도': '제주특별자치도', '세종시': '세종특별자치시'}
U = {(r['시도'], r['시군구']) for r in rd('population/by_sigungu_202512.csv') if r['시군구'] and ' ' not in r['시군구']}
def unit(a):
    t = a.split()
    if len(t) < 2: return None
    x = A.get(t[0], t[0])
    if x.startswith('세종'): return ('세종특별자치시', '세종특별자치시')
    if x in ('전남광주통합특별시', '광주광역시', '전라남도'): x = '광주광역시' if t[1] in {'동구', '서구', '남구', '북구', '광산구'} else '전라남도'
    return (x, t[1]) if (x, t[1]) in U else None
for d in ('movie_theaters', 'performance_halls', 'museums_and_art_galleries', 'local_culture_centers'):
    m = json.load(open(os.path.join(D, f'localdata-{d}/meta.json'), encoding='utf-8'))
    print('맞춤', d, len(rd(f'localdata-{d}/list.csv')), '=', m['원천전체건수'])
for d, g in (('movie_theaters', 'MovieTheater'), ('performance_halls', 'PerformPlace')):
    ad = lambda r, a, b: nfc(r[a]) or nfc(r[b])
    x = sum(unit(ad(r, 'ROAD_NM_ADDR', 'LOTNO_ADDR')) == ('경기도', '부천시') and r['SALS_STTS_NM'] == '영업/정상' for r in rd(f'localdata-{d}/list.csv'))
    y = sum(unit(ad(r, 'REFINE_ROADNM_ADDR', 'REFINE_LOTNO_ADDR')) == ('경기도', '부천시') and r['BSN_STATE_NM'] == '영업중' for r in rd(f'gg/{g}/list.csv'))
    print('부천', d, '인허가', x, '경기데이터드림', y)
R = [r for r in rd('localdata-museums_and_art_galleries/list.csv') if r['SALS_STTS_NM'] == '영업/정상']
kind = lambda r: r['OPN_ATMY_GRP_CD'].startswith('6')
ga, G, no = collections.defaultdict(lambda: [0, 0]), collections.defaultdict(list), 0
for r in R:
    a = nfc(r['ROAD_NM_ADDR']) or nfc(r['LOTNO_ADDR']); u = unit(a)
    G[(nfc(r['BPLC_NM']), a)].append(r)
    if u: ga[u][0 if kind(r) else 1] += 1
    else: no += 1
dup = {k: v for k, v in G.items() if len(v) > 1}; mix = {k: v for k, v in dup.items() if len({kind(r) for r in v}) == 2}
na = collections.Counter(unit(k[1]) for k in mix); gA = {u for u, v in ga.items() if all(v)}
print('영업', len(R), '코드6', sum(map(kind, R)), '못붙음', no, '단위', len(ga), '| 묶음', len(dup), '여분', sum(len(v) - 1 for v in dup.values()), '섞임', len(mix), '여분', sum(len(v) - 1 for v in mix.values()))
gg = lambda s: sum(u[0] == '경기도' for u in s if u)
print('기준 가', len(gA), '경기', gg(gA), '| 기준 나', len(na), '경기', gg(na), '| 나-가', set(na) - gA)
print('나:', dict(na)); print('가-나:', sorted(gA - set(na)))
print('부천 줄', ga[('경기도', '부천시')], '이름만 같은 짝', sum(len({kind(r) for r in v}) == 2 for v in [[r for r in R if '부천시' in r['ROAD_NM_ADDR'] + r['LOTNO_ADDR'] and nfc(r['BPLC_NM']) == n] for n in {nfc(r['BPLC_NM']) for r in R if '부천시' in r['ROAD_NM_ADDR'] + r['LOTNO_ADDR']}]))
if len(sys.argv) > 2:
    with open(os.path.join(sys.argv[2], 'P033_함께등록_시군구.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['시도', '시군구', '코드6_줄', '그밖_줄', '같은이름주소_두코드_묶음', '기준가', '기준나'])
        for u in sorted(gA | set(na)): w.writerow([*u, *ga[u], na.get(u, 0), 1, int(u in na)])
