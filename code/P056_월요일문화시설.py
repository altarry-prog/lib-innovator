r"""P056 첫 바퀴 — 월요일에 공공도서관과 박물관·미술관이 모두 쉬는 시군구. 다시 돌리기: python3 code/P056_월요일문화시설.py
정의는 lab/board/P056/본추정_정의.md (계산 전에 적음). 풀기·겹친 줄 규칙은 P056_박물관휴관일.py, 도서관 쪽은 P044 넷째 바퀴(규칙 D) 그대로.
환경변수 CULTURE_STANDARD, GOV_LIB_DATA 로 자료 위치를 바꿀 수 있음. 시군구 명단은 화면에도 파일에도 줄 세우지 않는다.
"""
import collections as C, csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from P044_둘째바퀴 import load, pop_table, count, GL  # noqa: E402
from P044_넷째바퀴 import dedup_D  # noqa: E402
from P056_박물관휴관일 import load_museum, dedup_M, parse_m, mkey, mname  # noqa: E402


def st(p):
    """월요일 상태: 쉼(매주) / 일부 / 모름 / 엶"""
    return '모름' if p['모름'] else '쉼' if '월' in p['매주'] else '일부' if '월' in p['일부주'] else '엶'


def group(rows, f):
    G = C.defaultdict(C.Counter)
    for r in rows:
        G[r['_k']][f(r)] += 1
    return G


def shut(c, hi=False):
    return c['쉼'] + (c['모름'] if hi else 0) == sum(c.values()) > 0


def main():
    pop = pop_table()
    # 시군구 전체(세종 포함, 일반구는 시로, 인천 중구+동구 한 곳)
    uni = {k for k in pop if ' ' not in k[1]} - {('인천광역시', '중구'), ('인천광역시', '동구')}
    lib = dedup_D(load())[2]
    o = count(lib, pop, '규칙 D')[0]
    print('재현 C044-08:', len(lib), '관 ·', o['엄격_곳'], '곳', o['엄격_관'], '관', o['엄격_인구'], '명')
    assert (len(lib), o['엄격_곳'], o['엄격_관'], o['엄격_인구']) == (1318, 30, 136, 3912936)
    raw = load_museum()
    a, mus = dedup_M(raw)
    for r in raw:
        r['_s'] = st(parse_m(r['RSTDE_INFO']))
    print('박물관 줄', len(raw), '→ 1단계', len(a), '→ 규칙 M', len(mus), '· 종류', dict(C.Counter(r['FCLTY_TYPE'] for r in mus)))
    print('0 이어야: 무휴인데 월 휴관', sum('무휴' in r['RSTDE_INFO'].replace(' ', '') and r['_s'] != '엶' for r in mus), '· 인구 표에 없는 시군구', sum(r['_k'] not in uni for r in mus + lib), '· 규칙 M 다시 돌려 줄어드는 줄', len(mus) - len(dedup_M(mus)[1]))
    print('전체 시군구', len(uni), f"인구 {sum(pop[k] for k in uni):,}")
    new = lambda r: r['REFERENCE_DATE'] >= '2024-01-01'
    base = [r for r in mus if r['FCLTY_TYPE'] != '대학' and new(r)]
    for t in ('국립', '공립', '사립', '대학'):
        x = C.Counter(r['_s'] for r in mus if r['FCLTY_TYPE'] == t and new(r))
        print('  월요일', t, sum(x.values()), dict(x), f"쉼 {x['쉼'] / sum(x.values()):.1%}")
    L = group(lib, lambda r: st(r['_p']))
    print('도서관 월요일', dict(sum(L.values(), C.Counter())))

    def cell(label, M, nl=1, nm=1):
        both = [k for k in uni if sum(L[k].values()) >= nl and sum(M[k].values()) >= nm]
        lo = [k for k in both if shut(L[k]) and shut(M[k])]
        hi = [k for k in both if shut(L[k], True) and shut(M[k], True)]
        P = lambda ks: f'{sum(pop[k] for k in ks):,}명'
        ms, ls = [k for k in both if shut(M[k])], [k for k in both if shut(L[k])]
        print(f'[{label}] 시설 {sum(sum(M[k].values()) for k in uni)} · 둘 다 있는 시군구 {len(both)} {P(both)} | 모두 쉼 하한 {len(lo)} {P(lo)} (도서관 {sum(sum(L[k].values()) for k in lo)}·박물관 {sum(sum(M[k].values()) for k in lo)}) 상한 {len(hi)} {P(hi)}'
              f' | 박물관 다 쉼 {len(ms)} {P(ms)} 그중 도서관 엶 {sum(L[k]["엶"] > 0 for k in ms)} | 도서관 다 쉼 {len(ls)} {P(ls)} 그중 박물관 엶 {sum(M[k]["엶"] > 0 for k in ls)}'
              f' | 모름 낀 시군구 {sum(L[k]["모름"] + M[k]["모름"] > 0 for k in both)}')
        return both, lo, hi
    M = group(base, lambda r: r['_s'])
    both, lo, hi = cell('본판: 대학 뺌·2024년부터', M)
    noM = [k for k in uni if not sum(M[k].values())]
    noL = [k for k in uni if not sum(L[k].values())]
    print('  박물관 없는 시군구', len(noM), f'{sum(pop[k] for k in noM):,}명', '· 그중 도서관 다 쉼', sum(shut(L[k]) for k in noM), f'{sum(pop[k] for k in noM if shut(L[k])):,}명',
          '· 원본(대학·옛 줄 포함)에도 없는 곳', sum(not any(r['_k'] == k for r in mus) for k in noM), '· 도서관 없는 시군구', len(noL), '· 둘 다 없음', len(set(noM) & set(noL)))
    print('  둘 다 있는데 도서관·박물관 중 하나라도 월요일에 여는(엶) 곳', sum(L[k]['엶'] + M[k]['엶'] > 0 for k in both), '· 일부 주만 여는 곳', sum(L[k]['엶'] + M[k]['엶'] == 0 and L[k]['일부'] + M[k]['일부'] > 0 for k in both))
    print('  하한 곳의 시설 수 분포: 도서관', sorted(C.Counter(sum(L[k].values()) for k in lo).items()), '박물관', sorted(C.Counter(sum(M[k].values()) for k in lo).items()))
    cell('곁판: 각각 3곳 이상', M, 3, 3)
    cell('곁판: 도서관 3관 이상', M, 3, 1)
    cell('곁판: 국공립만', group([r for r in base if r['FCLTY_TYPE'] != '사립'], lambda r: r['_s']))
    cell('곁판: 공립만', group([r for r in base if r['FCLTY_TYPE'] == '공립'], lambda r: r['_s']))
    cell('곁판: 대학까지', group([r for r in mus if new(r)], lambda r: r['_s']))
    cell('곁판: 기준일 안 거름', group([r for r in mus if r['FCLTY_TYPE'] != '대학'], lambda r: r['_s']))
    b = ('경기도', '부천시')
    print('부천: 도서관', dict(L[b]), '박물관', dict(M[b]), '종류', dict(C.Counter(r['FCLTY_TYPE'] for r in base if r['_k'] == b)))
    print('  휴관일 글', C.Counter(r['RSTDE_INFO'] for r in base if r['_k'] == b), '기준일', {r['REFERENCE_DATE'] for r in base + lib if r['_k'] == b})
    print('  부천 도서관 매주 휴관 요일', C.Counter(''.join(sorted(r['_p']['매주'])) for r in lib if r['_k'] == b))
    # 총람과 견주기
    ch = []
    for d, n in (('museum', 'msmNm'), ('gallery', 'arglNm')):
        for r in csv.DictReader(open(os.path.join(GL, f'data/chongram-{d}/list.csv'), encoding='utf-8-sig')):
            q = {'RDNMADR': r['instAddr'], 'LNMADR': '', 'FCLTY_NM': r[n]}
            ch.append((mkey(q) if len(r['instAddr'].split()) > 1 else None, re.sub(r'[^가-힣A-Za-z0-9]', '', mname(q)), r['fndnMnbdNm']))
    S = {(r['_k'], re.sub(r'[^가-힣A-Za-z0-9]', '', mname(r))) for r in mus}
    hit = sum((k, n) in S for k, n, _ in ch)
    print('총람 박물관+미술관', len(ch), '· 표준데이터(규칙 M)', len(mus), '· 시군구+이름이 같은 총람 시설', hit, f'{hit / len(ch):.1%}', '· 시군구 못 붙임', sum(k not in uni for k, _, _ in ch))
    H = C.Counter(k for k, _, t in ch if t != '대학')
    print('총람 종류', C.Counter(t for *_, t in ch))
    miss = C.Counter(k for k, n, t in ch if t != '대학' and (k, n) not in S)
    print('하한 곳 중 총람(대학 뺌)에 이름이 같은 짝이 없는 시설이 있는 곳', sum(miss[k] > 0 for k in lo), '· 총람 수가 더 많은 곳', sum(H[k] > sum(M[k].values()) for k in lo), '/', len(lo), '· 박물관 없음 곳 중 총람에는 있는 곳', sum(H[k] > 0 for k in noM), '/', len(noM))


if __name__ == '__main__':
    main()
