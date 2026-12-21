r"""P044 넷째 바퀴 — 중복 줄 정리를 '규칙 D' 로 바꿔 전부 다시 계산. 다시 돌리기: python3 code/P044_넷째바퀴.py
(환경변수 CULTURE_STANDARD, GOV_LIB_DATA 로 자료 저장소 위치를 바꿀 수 있음)

규칙 D (검증원 2026-12-22 05:21 글의 정의를 따로 짠 것). 이름 N = LBRRY_NM 에서 빈칸을 모두 지운 것. 시군구 = P044 sig_key.
 1단계(v1d): (시군구, N) 이 같은 줄은 한 관.
 2단계(A): 남은 줄 중 N 이 '전라남도교육청'·'광주광역시교육청'·'전남광주통합특별시교육청' 으로 시작하는 줄끼리만, 그 앞머리를 뗀 나머지와 시군구가 같으면 한 관.
 3단계(C): 남은 줄에서 (시군구, 줄인 이름, 주소 끝) 이 같으면 한 관.
     줄인 이름 = N 의 맨 앞부터 처음 나오는 '교육청' 까지 뗀 것('교육청' 이 없으면 N 그대로. '교육지원청' 은 떼지 않는다).
     주소 끝 = RDNMADR 에서 첫 '(' 부터 뒤를 버리고 빈칸으로 나눈 마지막 두 토막.
 단계마다 REFERENCE_DATE(YYYY-MM-DD 글자)가 가장 늦은 줄 하나를 남기고, 같으면 파일에서 먼저 나온 줄을 남긴다.

휴관일 풀기 parse() v1, 시군구 열쇠, 세기 count(), 거리는 앞 바퀴 코드 그대로.
본 추정(계산 전): 곳·관·인구는 검증원 값(30·136·3,912,936)을 이미 알고 시작 — 추정이 아니라 재현이다.
  새로 재는 것 하나만 적는다: C044-07 의 관 단위 거리 중앙값은 20 km 안팎 그대로, 시군구 중앙값 10 km 넘는 곳은 29 → 27곳.
"""
import collections, csv, os, re, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from P044_둘째바퀴 import load, dedup, pop_table, count, hav, coord  # noqa: E402
from P044_휴관일풀기 import closed_on, WEEKDAYS  # noqa: E402

OUT = os.path.join(HERE, '..', 'lab', 'board', 'P044')
HEAD3 = re.compile(r'^(?:전라남도|광주광역시|전남광주통합특별시)교육청(?=.)')


def nm(r):
    return r['LBRRY_NM'].replace(' ', '')


def core(r):
    n = nm(r)
    return n.split('교육청', 1)[1] if '교육청' in n else n


def tail(r):
    return ' '.join(r['RDNMADR'].split('(')[0].split()[-2:])


def keep(rows, key):
    """key(r) 가 None 이면 묶지 않는다. 파일 차례(_i)를 지킨다."""
    best, solo = {}, []
    for r in rows:
        k = key(r)
        if k is None:
            solo.append(r)
        elif k not in best or r['REFERENCE_DATE'] > best[k]['REFERENCE_DATE']:
            best[k] = r
    return sorted(solo + list(best.values()), key=lambda r: r['_i'])


def dedup_D(rows):
    for i, r in enumerate(rows):
        r.setdefault('_i', i)
    a = keep(rows, lambda r: (r['_k'], nm(r)))
    b = keep(a, lambda r: (r['_k'], HEAD3.sub('', nm(r))) if HEAD3.match(nm(r)) else None)
    c = keep(b, lambda r: (r['_k'], core(r), tail(r)))
    return a, b, c


def is_edu(r):
    return '교육' in r['OPER_INSTITUTION_NM'] + r['INSTT_NM']


def table(rows, pop):
    G = collections.defaultdict(list)
    for r in rows:
        G[r['_k']].append(r)
    out = []
    for k, v in sorted(G.items()):
        if len(v) < 3:
            continue
        ps, n = [r['_p'] for r in v], len(v)
        S = {d: sum(d in p['매주'] for p in ps) for d in WEEKDAYS}
        W = {d: sum(d in p['매주'] or d in p['일부주'] for p in ps) for d in WEEKDAYS}
        same = [f'{d}{w}' for d in WEEKDAYS for w in range(1, 6) if all(not p['모름'] and closed_on(p, d, w) is not False for p in ps)]
        out.append({'시도': k[0], '시군구': k[1], '관수': n, '교육청관수': sum(map(is_edu, v)), '인구_202512': pop[k], '모름관수': sum(p['모름'] for p in ps),
                    **{f'매주휴관_{d}': S[d] for d in WEEKDAYS}, **{f'일부주포함휴관_{d}': W[d] for d in WEEKDAYS},
                    '전관휴관_매주만': ''.join(d for d in WEEKDAYS if S[d] == n), '전관휴관_같은주': ' '.join(same),
                    '전관휴관_주무시(상한)': ''.join(d for d in WEEKDAYS if W[d] == n)})
    return out, G


def one_move(v):
    """전관 휴관 월요일인 시군구에서 1관의 '월' 을 화~금 중 하루로 옮겨 다섯 평일 모두 전관 휴관이 없어지는 (관, 요일) 짝 수: (전체 관, 교육청 아닌 관)."""
    ok = [0, 0]
    for r in v:
        for d in '화수목금':
            ps = [{**x['_p'], '매주': (x['_p']['매주'] - {'월'}) | {d}} if x is r else x['_p'] for x in v]
            if not any(all(e in p['매주'] for p in ps) for e in WEEKDAYS):
                ok[0] += 1
                ok[1] += not is_edu(r)
    return ok


def main():
    rows, pop = load(), pop_table()
    a, b, D = dedup_D(rows)
    assert [r['_i'] for r in a] == [r['_i'] for r in dedup(rows)]
    print('줄:', len(rows), '→ 1단계', len(a), '→ 2단계', len(b), '→ 3단계(규칙 D)', len(D))
    print('=== 알려진 값 재현 ===')
    o, strict, same, big = count(D, pop, '규칙 D')
    print(o)
    assert (len(D), o['엄격_곳'], o['엄격_관'], o['엄격_인구'], o['같은주_곳'], o['같은주_인구']) == (1318, 30, 136, 3912936, 39, 5601790), '검증원 값과 다름'
    print('검증원 값(1,318줄·30곳·136관·3,912,936명·같은 주 39곳·5,601,790명)과 같음')
    wol = [r for r in D if r['_k'] == ('경기도', '부천시')]
    print('부천', len(wol), '관 매주', dict(collections.Counter(d for r in wol for d in r['_p']['매주'])), '일부 주', sum(bool(r['_p']['일부주']) for r in wol))
    for d in '월금':
        print('  ', d, '휴관:', ' '.join(r['LBRRY_NM'] for r in wol if d in r['_p']['매주']))
    print('  C032-04 의 11관:', {x: ''.join(sorted(r['_p']['매주'])) for x in '역곡 북부 원미 꿈빛 별빛마루 수주 오정 꿈여울 한울빛 송내 상동'.split() for r in wol if nm(r).startswith(x) or nm(r).replace('부천시립', '').startswith(x)})

    print('\n=== ① ③ 요일별 × 세 판 ===')
    T, G = table(D, pop)
    print('3관 이상', len(T), '곳', sum(t['관수'] for t in T), '관', f"{sum(t['인구_202512'] for t in T):,}명", '· 모름 관 낀 곳', [(t['시군구'], t['모름관수']) for t in T if t['모름관수']])
    for col in ('전관휴관_매주만', '전관휴관_같은주', '전관휴관_주무시(상한)'):
        for d in WEEKDAYS:
            h = [t for t in T if d in t[col]]
            print(col, d, len(h), '곳', sum(t['관수'] for t in h), '관', f"{sum(t['인구_202512'] for t in h):,}명")
    S = {(t['시도'], t['시군구']) for t in T if t['전관휴관_매주만']}
    print('매주만 명단:', ', '.join(f'{x} {y}' for x, y in sorted(S)))
    for col, base in (('전관휴관_같은주', '전관휴관_매주만'), ('전관휴관_주무시(상한)', '전관휴관_같은주')):
        print(col, '에서 더해지는 곳:', ', '.join(f"{t['시도']} {t['시군구']}({t[col]})" for t in T if t[col] and not t[base]))
    print('같은 주판에서 주 모름(격주)이 낀 곳:', [t['시군구'] for t in T if t['전관휴관_같은주'] and any('월' in r['_p']['일부주'] and r['_p']['주'].get('월') is None for r in G[(t['시도'], t['시군구'])])])
    print("같은 주판, '마지막 주'를 4째만/5째만으로 볼 때:", [len({k for k in big for w in range(1, 6) if all(not r['_p']['모름'] and ('월' in r['_p']['매주'] or ('월' in r['_p']['일부주'] and (r['_p']['주'].get('월') is None or w in r['_p']['주']['월'] or ('L' in r['_p']['주']['월'] and w == L)))) for r in big[k])}) for L in (4, 5)])

    print('\n=== ② 몇 관만 엇갈리면 (C044-06 다시) ===')
    mv = {k: one_move(big[k]) for k in strict}
    print('1관만 옮겨 사라지는 곳', sum(x[0] > 0 for x in mv.values()), '/', len(mv), '· 아무 관·아무 요일이나 되는 곳', sum(x[0] == 4 * len(big[k]) for k, x in mv.items()),
          '· 교육청 아닌 관 1관으로도 되는 곳', sum(x[1] > 0 for x in mv.values()), '· 교육청 관뿐인 곳', [k for k in strict if all(map(is_edu, big[k]))])
    print('안 되는 짝이 있는 곳:', [(k, big_n, x[0]) for k, x in mv.items() for big_n in [4 * len(big[k])] if x[0] != big_n])
    print('교육청 관 낀 곳', sum(any(map(is_edu, big[k])) for k in strict))
    print('거꾸로, 1관만 월요일에 여는(매주만 기준) 3관+ 시군구:', sum(t['매주휴관_월'] == t['관수'] - 1 for t in T))
    for lab, rs, ro in [('방별 표기 관은 연다', D, True), ('기준일 2025-01-01 앞 관 뺌', [r for r in D if r['REFERENCE_DATE'] >= '2025-01-01'], False)]:
        x, s, _, _ = count(rs, pop, lab, ro)
        print(x, '| 빠짐', sorted(k[1] for k in set(strict) - set(s)), '더해짐', sorted(k[1] for k in set(s) - set(strict)))

    print('\n=== C044-07 다시: 월요일에 여는 가장 가까운 공공도서관 ===')
    op = [coord(r) for r in D if coord(r) and not r['_p']['모름'] and '월' not in r['_p']['매주'] | r['_p']['일부주']]
    al, per, no = [], [], 0
    for k in sorted(strict):
        cs = [coord(r) for r in big[k]]
        ds = [min(hav(c, x) for x in op) for c in cs if c]
        no += cs.count(None)
        al += ds
        per.append((k, len(cs), pop[k], statistics.median(ds) if ds else None, max(ds) if ds else None))
    q = statistics.quantiles(al, n=4)
    print('여는 관', len(op), '· 잰 관', len(al), '· 좌표 없음', no, f'· 중앙값 {statistics.median(al):.1f} 사분위 {q[0]:.1f}~{q[2]:.1f} 최대 {max(al):.1f}', '· 10/20 km 넘는 관', sum(x > 10 for x in al), sum(x > 20 for x in al))
    for t in (10, 20):
        h = [p for p in per if p[3] is not None and p[3] > t]
        print(f'시군구 중앙값 {t} km 넘는 곳', len(h), f'{sum(p[2] for p in h):,}명')
    print('10 km 이하:', [(p[0][1], round(p[3], 1)) for p in per if p[3] is not None and p[3] <= 10], '· 거리를 못 잰 곳:', [p[0] for p in per if p[3] is None])

    print('\n=== 0 이어야 하는 값 ===')
    print('여는 관 자신까지 거리 최댓값', max(min(hav(c, x) for x in op) for c in op), '· 규칙 D 를 한 번 더 돌렸을 때 줄어드는 줄', len(D) - len(dedup_D(D)[2]))

    def w(name, head, rs):
        with open(os.path.join(OUT, name), 'w', encoding='utf-8-sig', newline='') as f:
            c = csv.writer(f); c.writerow(head); c.writerows(rs)
    w('P044_규칙D_시군구_요일별휴관.csv', list(T[0]), [list(t.values()) for t in T])
    w('P044_규칙D_월요일_가장가까운여는관.csv', ['시도', '시군구', '관수', '인구_202512', '관별거리_중앙값_km', '관별거리_최대_km'],
      [[*k, n, p, '' if m is None else f'{m:.1f}', '' if x is None else f'{x:.1f}'] for k, n, p, m, x in per])


if __name__ == '__main__':
    main()
