"""P042 둘째 바퀴 — 관정보로는 닫혔을 2026-12-01 20:24 에 이용 좌석이 있던 방을 표준데이터 평일 시간과 맞댄다.

사용: python3 code/P042_8방_맞대기.py [자료 저장소들이 있는 폴더=/home/claude]
방 고르기 = C042-03 의 '닫혀야 함' 12방(9관). 표준 = 규칙 D 로 겹친 줄을 지운 전국도서관표준데이터(code/P041_중복정리_D.py).
붙이기: 시도 같음(광주광역시=전남광주통합특별시), 시군구(앞뒤 빈칸·전각 공백 지움) 같음, 관 이름(공백 지움) 글자 그대로 같음. 종류는 안 가림.
표준 판정: 평일 개관 <= 20:24 < 평일 폐관 이면 '열림'.
"""
import collections as C, csv, gzip, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P041_중복정리_D import dedup_D  # noqa: E402

G = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'
rd = lambda p: list(csv.DictReader(open(os.path.join(G, p), encoding='utf-8-sig')))
SEAT = rd('gov-lib-data/data/dg/15142580-4-rlt-rdrm-info-v2/list.csv')
INFO = {(r['lclgvNm'], r['pblibId']): r for r in rd('gov-lib-data/data/dg/15142580-2-info-v2/list.csv')}
STD = dedup_D(list(csv.DictReader(gzip.open(os.path.join(G, 'culture-standard/data/lbrry/latest.csv.gz'), 'rt', encoding='utf-8-sig'))), True)
z = lambda s: re.sub(r'\s', '', s)
sd = lambda s: '광주' if s in ('광주광역시', '전남광주통합특별시') else s
IX = C.defaultdict(list)
for r in STD:
    IX[(sd(r['CTPRVN_NM']), z(r['SIGNGU_NM']), z(r['LBRRY_NM']))].append(r)

rooms = [r for r in SEAT if r['totDt'][:12] == '202612012024' and r['tseatCnt'].strip() and int(r['tseatCnt']) > 0]
libs = C.OrderedDict()
for r in rooms:
    libs.setdefault((r['lclgvNm'], r['pblibId']), []).append(r)
print('분석 방', len(rooms), '관', len(libs), '| 좌석 장면 시각', sorted(C.Counter(r['totDt'][:12] for r in SEAT).items()))


def std(k):
    i = INFO[k]
    h = [x for g in {z(i['sggNm']), z(k[0].split()[1])} for x in IX.get((sd(i['ctpvNm']), g, z(i['pblibNm'])), [])]
    return h[0] if len(h) == 1 else None


tab, cross = C.Counter(), C.Counter()
print('\n닫혀야 함 방의 관: 관 | 관정보 종류·평일·기준일 | 표준 종류·평일·기준일 | 방(이용/좌석)')
for k, rs in libs.items():
    i, s = INFO[k], std(k)
    use = sum(int(r['useSeatCnt']) for r in rs)
    a = '열림' if i['wkdyOperBgngTm'] <= rs[0]['totDt'][8:14] < i['wkdyOperEndTm'] else '닫힘'
    b = '표준에 없음' if s is None else '열림' if s['WEEKDAY_OPER_OPEN_HHMM'] <= '20:24' < s['WEEKDAY_OPER_COLSE_HHMM'] else '닫힘'
    nu = sum(int(r['useSeatCnt']) > 0 for r in rs)
    cross[(a, b, '이용 있는 관' if use else '0석 관')] += 1
    if a == '닫힘':
        tab[(b, '이용 있음')] += nu; tab[(b, '0석')] += len(rs) - nu
        print(' ', k[0], i['pblibNm'], '|', i['pblibTypeNm'], i['wkdyOperBgngTm'][:4], i['wkdyOperEndTm'][:4], i['totCrtrYmd'], '|',
              (s['LBRRY_SE'], s['WEEKDAY_OPER_OPEN_HHMM'], s['WEEKDAY_OPER_COLSE_HHMM'], s['REFERENCE_DATE'], s['CLOSE_DAY']) if s else '없음', '|',
              [f"{r['useSeatCnt']}/{r['tseatCnt']}" for r in rs])
print('\n닫혀야 함 12방 × 표준 판정', dict(tab))
print('121관: (관정보, 표준, 이용)')
for k, v in sorted(cross.items()):
    print(' ', k, v)
print('\n표준으로는 20:24 에 닫힌 관(0석이어야 하는 관)')
for k, rs in libs.items():
    s = std(k)
    if s and not (s['WEEKDAY_OPER_OPEN_HHMM'] <= '20:24' < s['WEEKDAY_OPER_COLSE_HHMM']):
        print(' ', k[0], s['LBRRY_NM'], s['LBRRY_SE'], s['WEEKDAY_OPER_OPEN_HHMM'], s['WEEKDAY_OPER_COLSE_HHMM'], '관정보', INFO[k]['wkdyOperEndTm'],
              '이용/좌석', sum(int(r['useSeatCnt']) for r in rs), sum(int(r['tseatCnt']) for r in rs))
