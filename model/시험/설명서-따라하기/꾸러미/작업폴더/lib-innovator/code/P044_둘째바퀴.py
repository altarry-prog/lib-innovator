r"""P044 둘째 바퀴 — ① 공식 값 대조 ② 민감도(중복 줄 정리·방별·기준일) ③ 전관 휴관 월요일에 '가장 가까운 여는 공공도서관' 거리.

다시 돌리기: python3 code/P044_둘째바퀴.py   (환경변수 CULTURE_STANDARD, GOV_LIB_DATA 로 자료 저장소 위치를 바꿀 수 있음)
풀기 규칙은 code/P044_휴관일풀기.py 의 parse()·sig_key()·closed_on() 그대로(v1).

중복 줄 정리(v1d) 규칙: 열쇠 = (sig_key 의 시도·시군구, LBRRY_NM 에서 빈칸 지운 것). 열쇠가 같은 줄이 여럿이면
REFERENCE_DATE 가 가장 늦은 줄 하나만 남긴다(같으면 파일에서 먼저 나온 줄).
거리: 위경도(LATITUDE·LONGITUDE)로 대권거리(지구 반지름 6,371 km). '월요일에 연다' = parse 결과 모름 아님 ∧ '월' 이 매주·일부주 어디에도 없음.
좌표가 없거나 한국 밖(위도 33~39, 경도 124~132 밖)인 줄은 거리 계산에서 뺀다. 좌표는 어디에도 쓰지 않고 거리만 낸다.
"""
import csv, gzip, os, sys, math, statistics, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from P044_휴관일풀기 import parse, sig_key, closed_on, WEEKDAYS  # noqa: E402

CS = os.environ.get('CULTURE_STANDARD', os.path.join(HERE, '..', '..', 'culture-standard'))
GL = os.environ.get('GOV_LIB_DATA', os.path.join(HERE, '..', '..', 'gov-lib-data'))
LBRRY = os.path.join(CS, 'data/lbrry/latest.csv.gz')
POP = os.path.join(GL, 'data/population/by_sigungu_202512.csv')
CHONG = os.path.join(GL, 'data/chongram-lib/list.csv')


def load():
    rows = [r for r in csv.DictReader(gzip.open(LBRRY, 'rt', encoding='utf-8-sig')) if r['LBRRY_SE'] == '공공도서관']
    for r in rows:
        r['_p'] = parse(r['CLOSE_DAY'])
        r['_k'] = sig_key(r)
    return rows


def dedup(rows):
    best = {}
    for i, r in enumerate(rows):
        key = (r['_k'], r['LBRRY_NM'].replace(' ', ''))
        if key not in best or r['REFERENCE_DATE'] > best[key][1]['REFERENCE_DATE']:
            best[key] = (i, r)
    return [r for i, r in sorted(best.values(), key=lambda x: x[0])]


def pop_table():
    pop = {(r['시도'], r['시군구']): int(r['총인구']) for r in csv.DictReader(open(POP, encoding='utf-8-sig'))}
    pop[('인천광역시', '중구+동구')] = pop[('인천광역시', '중구')] + pop[('인천광역시', '동구')]
    return pop


def count(rows, pop, label, room_open=False):
    """엄격판·같은주판 전관 휴관 평일 시군구. room_open=True 면 방별 표기 관은 그날 연다고 친다(열람실 기준 가정)."""
    G = collections.defaultdict(list)
    for r in rows:
        G[r['_k']].append(r)
    big = {k: v for k, v in G.items() if len(v) >= 3}
    strict, same = {}, {}
    for k, v in big.items():
        ps = [r['_p'] for r in v]
        if room_open:
            ps = [p if not p['방별'] else {**p, '매주': set(), '일부주': set()} for p in ps]
        ds = [d for d in WEEKDAYS if all(d in p['매주'] for p in ps)]
        if ds:
            strict[k] = ds
        for d in WEEKDAYS:
            for w in range(1, 6):
                cs = [closed_on(p, d, w) for p in ps if not p['모름']]
                if len(cs) == len(ps) and all(c is not False for c in cs):
                    same.setdefault(k, set()).add(d)
    out = dict(판=label, 줄=len(rows), 시군구3관=len(big), 관3관=sum(len(v) for v in big.values()),
               엄격_곳=len(strict), 엄격_관=sum(len(big[k]) for k in strict), 엄격_인구=sum(pop[k] for k in strict),
               엄격_요일=dict(collections.Counter(d for ds in strict.values() for d in ds)),
               같은주_곳=len(same), 같은주_인구=sum(pop[k] for k in same))
    return out, strict, same, big


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def coord(r):
    try:
        la, lo = float(r['LATITUDE']), float(r['LONGITUDE'])
    except ValueError:
        return None
    return (la, lo) if 33 <= la <= 39 and 124 <= lo <= 132 else None


def main():
    rows = load()
    pop = pop_table()
    print('=== ① 공식 값 대조 ===')
    D = dedup(rows)
    ch = list(csv.DictReader(open(CHONG, encoding='utf-8-sig')))
    print('표준데이터 공공도서관 줄:', len(rows), '· 중복 줄 정리 뒤:', len(D), '· 지운 줄:', len(rows) - len(D))
    print('총람(공공도서관, 기준연도', collections.Counter(r['crtrYr'] for r in ch), ') 관 수:', len(ch))
    for lab, rs in [('원본', rows), ('정리 뒤', D)]:
        b = [r for r in rs if r['_k'] == ('경기도', '부천시')]
        wk = collections.Counter(d for r in b for d in r['_p']['매주'])
        print(f'부천({lab}):', len(b), '관 · 매주 휴관', dict(wk))
    print('부천 총람:', sum(r['sggCd'] == '41190' for r in ch), '관')
    print('\n=== ② 풀지 못한·애매한 글자 ===')
    n = len(rows)
    P = [r['_p'] for r in rows]
    amb = dict(모름=sum(p['모름'] for p in P), 방별=sum(p['방별'] for p in P),
               주모름_일부주=sum(any(W is None for W in p['주'].values()) for p in P if not p['모름']),
               손규칙=sum(p['까닭'].startswith('손 규칙') for p in P))
    anyamb = sum(p['모름'] or p['방별'] or p['까닭'].startswith('손') or any(W is None for W in p['주'].values()) for p in P)
    print({k: f'{v} ({v / n:.1%})' for k, v in amb.items()}, '· 하나라도 걸린 줄', anyamb, f'({anyamb / n:.1%})')
    print('\n=== ② 민감도 ===')
    res = {}
    for lab, rs, ro in [('v1 원본', rows, False), ('v1d 중복 정리', D, False), ('v1d + 방별은 연다', D, True),
                        ('v1d + 기준일 2025 이전 관 뺌', [r for r in D if r['REFERENCE_DATE'] >= '2025-01-01'], False)]:
        o, strict, same, big = count(rs, pop, lab, ro)
        res[lab] = (strict, same, big)
        print(o)
    s0, s1 = set(res['v1 원본'][0]), set(res['v1d 중복 정리'][0])
    print('정리로 빠진 곳:', sorted(s0 - s1), '· 더해진 곳:', sorted(s1 - s0))
    print('\n=== ③ 월요일 전관 휴관 시군구(v1d 엄격판): 가장 가까운 "월요일에 여는" 공공도서관 ===')
    strict, same, big = res['v1d 중복 정리']
    openmon = [(coord(r), r['_k']) for r in D if coord(r) and not r['_p']['모름'] and '월' not in r['_p']['매주'] and '월' not in r['_p']['일부주']]
    print('월요일에 여는 공공도서관(좌표 있음):', len(openmon))
    dist_all, per_sig = [], []
    nocoord = 0
    for k in sorted(strict):
        ds = []
        for r in big[k]:
            c = coord(r)
            if not c:
                nocoord += 1
                continue
            d = min(hav(c, o) for o, _ in openmon)
            ds.append(d)
        dist_all += ds
        per_sig.append((k, len(big[k]), pop[k], statistics.median(ds) if ds else None, max(ds) if ds else None))
    print('관 수(좌표 있음):', len(dist_all), '· 좌표 없어 뺀 관:', nocoord)
    q = statistics.quantiles(dist_all, n=4)
    print(f'관 단위 거리 중앙값 {statistics.median(dist_all):.1f} km · 사분위 {q[0]:.1f}~{q[2]:.1f} · 최대 {max(dist_all):.1f}')
    for t in (5, 10, 20):
        print(f'  {t} km 넘는 관 {sum(d > t for d in dist_all)}')
    sig_med = [m for _, _, _, m, _ in per_sig if m is not None]
    print(f'시군구 중앙값들의 중앙값 {statistics.median(sig_med):.1f} km')
    for t in (10, 20):
        hit = [(k, n, p, m) for k, n, p, m, _ in per_sig if m is not None and m > t]
        print(f'  시군구 중앙값 {t} km 넘는 곳 {len(hit)} · 인구 {sum(p for _, _, p, _ in hit):,}')
    with open(os.path.join(HERE, '..', 'lab/board/P044/P044_월요일_가장가까운여는관.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['시도', '시군구', '관수', '인구_202512', '관별거리_중앙값_km', '관별거리_최대_km'])
        for k, n_, p, m, mx in per_sig:
            w.writerow([k[0], k[1], n_, p, f'{m:.1f}' if m is not None else '', f'{mx:.1f}' if mx is not None else ''])
    print('\n(③ 0 이어야 하는 값 점검) 월요일에 여는 관 자신을 기준점으로 쓸 때 최소 거리 0 인지:',
          min(hav(openmon[0][0], o) for o, _ in openmon) == 0.0)
    print('최소 바꿀 관 수(엄격판, 정리 뒤): 시군구마다 1관 → 합', len(strict), '관 · 인구', sum(pop[k] for k in strict))


if __name__ == '__main__':
    main()
