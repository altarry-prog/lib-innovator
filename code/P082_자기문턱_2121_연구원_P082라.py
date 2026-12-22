#!/usr/bin/env python3
"""P082 자기 시도 문턱에 순증 대기 · 등록일 목록으로 새 책 직접 세기 — lab/board/P082/정의_2121_연구원_P082라.md
쓰는 법: python3 code/P082_자기문턱_2121_연구원_P082라.py [자료 저장소들이 있는 폴더]
원천(공개): gov-lib-data data/chongram-lib/list.csv 커밋 56124fd·5daeb51, data/population 커밋 0d26e237,
culture-files data/15039110·15032550·15114522. 관 이름과 값을 나란히 찍지 않는다."""
import collections, csv, gzip, io, os, re, statistics, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import P069_장서순감_1421 as P
POP = '0d26e237dd13af24471f3f50897425ee2608f0ea'
LINK = {  # 자료: (시군구 코드, 관 칸, 날짜 칸, {목록 이름: 총람 이름})
    '15039110': ('31140', '도서관명', '등록일', {'도산도서관': '울산남구도산도서관', '신복도서관': '울산남구신복도서관', '옥현어린이도서관': '옥현어린이도서관'}),
    '15032550': ('52180', '배가 도서관', '입수일자', {'중앙도서관': '정읍시립중앙도서관', '기적의도서관': '정읍기적의도서관', '신태인도서관': '정읍시립도서관신태인분관'}),
    '15114522': ('48310', '관리구분', '입수일자', {k: '거제시립' + k for k in ('아주도서관', '수양도서관', '하청도서관', '장평도서관', '옥포도서관', '장승포도서관')}),
}


def pop(ym):
    t = subprocess.check_output(['git', '-C', P.G, 'show', f'{POP}:data/population/by_sigungu_{ym}.csv']).decode('utf-8-sig')
    d = collections.Counter()
    for x in csv.DictReader(io.StringIO(t)):
        if ' ' not in x['시군구'].strip(): d[x['행정기관코드'][:2]] += int(x['총인구'])
    return d


def cut(p, n): return 1000 if p < 20000 * n else 1500 if p < 50000 * n else 3000


def bands(pp, rows):
    n = collections.Counter(x['sggCd'][:2] for x in rows); assert set(n) == set(pp) and len(n) == 17
    return {k: cut(pp[k], n[k]) for k in n}


def part1(o, n):
    co, cn = (collections.Counter(x['instId'] for x in r) for r in (o, n))
    ids = {i for i in co if i and co[i] == 1 and cn[i] == 1}
    O = {x['instId']: x for x in o if x['instId'] in ids}; N = {x['instId']: x for x in n if x['instId'] in ids}
    D = {}
    for i in ids:
        a, b = P.num(O[i][P.C]), P.num(N[i][P.C])
        if a and b and N[i]['lbrryFndnMnbdNm'] != '사립': D[i] = b - a
    print('재현: 이은 관', len(ids), '대상', len(D), '1000 미만', sum(d < 1000 for d in D.values()), '1500 미만', sum(d < 1500 for d in D.values()), '3000 미만', sum(d < 3000 for d in D.values()))
    kid = [x for x in n if '어린이' not in x['lbrryNm']]
    H0 = None
    for nm, ym, rs in (('바탕', '202512', n), ('가 2024-12', '202412', n), ('나 어린이 뺌', '202512', kid), ('다 둘 다', '202412', kid)):
        H = bands(pop(ym), rs); H0 = H0 or H; T = lambda i: H[N[i]['sggCd'][:2]]
        def f(s, name):
            s = list(s); k = len(s); up = sum(D[i] >= T(i) for i in s); neg = sum(D[i] < 0 for i in s)
            print(f'  {name}: {k}관 이상 {up}({P.pct(up, k)}) 모름 {k-up}({P.pct(k-up, k)}) = 준 관 {neg} + 안 준 관 {k-up-neg}')
        print(f'[{nm}] 시도 구간', dict(collections.Counter(H.values()))); f(D, '모두')
        for t in (1000, 1500, 3000): f((i for i in D if T(i) == t), f'문턱 {t}')
        if nm == '바탕':
            for k in ('지자체', '교육청'): f((i for i in D if N[i]['lbrryFndnMnbdNm'] == k), k)
            same = lambda i: re.sub(r'\s', '', O[i]['lbrryNm']) == re.sub(r'\s', '', N[i]['lbrryNm'])
            f((i for i in D if same(i)), '이름 같은 관만')
            f((i for i in D if not P.over((int(O[i][P.C]), int(N[i][P.C])), 20) and not P.up((int(O[i][P.C]), int(N[i][P.C])), 20)), '20% 넘게 변한 관 뺌')
            f((i for i in D if N[i]['sggCd'] == '41190'), '부천')
    return H0


def part2(o, n, H):
    F = os.path.join(P.LAB, 'culture-files', 'data'); res = {}
    for no, (sgg, lc, dc, names) in LINK.items():
        L = list(csv.DictReader(gzip.open(f'{F}/{no}/latest.csv.gz', 'rt', encoding='utf-8-sig', newline='')))
        print(f'[{no}] 줄 {len(L)}, 목록 관 {len({x[lc] for x in L})}, 이은 관 {len(names)}, 문턱 {H[sgg[:2]]}'); out = []
        for a, b in names.items():
            v = []
            for r in (o, n):
                m = [x for x in r if x['sggCd'] == sgg and re.sub(r'\s', '', x['lbrryNm']) == b]; assert len(m) == 1, b; v.append(int(m[0][P.C]))
            R = [x for x in L if x[lc] == a]; d = v[1] - v[0]
            if no == '15039110':
                pr = [x for x in R if x['매체구분'] == '인쇄자료(책자형)']
                own = sum(x[dc][:10] <= '2024-12-31' for x in pr)  # 빈칸도 든다
                own23 = sum(x[dc][:10] <= '2023-12-31' for x in pr)
                new = sum(x[dc][:4] == '2024' for x in pr); gap = (own - v[1]) / v[1]
                out.append((abs(gap) <= .1, new, d, gap, (own23 - v[0]) / v[0], (sum(x[dc][:10] <= '2024-12-31' for x in R) - v[1]) / v[1]))
            else:
                Y = R if no == '15114522' else [x for x in R if x[dc][:4] == '2024']
                ok = len({x[dc][5:7] for x in Y}) == 12 and (no == '15114522' or len(Y) >= d)
                uniq = len({tuple(x[k] for k in ('도서명', '저자', '출판사', '입수일자', lc)) for x in Y})
                out.append((ok, len(Y), d, uniq))
        out.sort(key=lambda t: t[1]); res[no] = out
        print('  통과', sum(x[0] for x in out), '/', len(out), '| 문턱 이상(직접)', sum(x[0] and x[1] >= H[sgg[:2]] for x in out), '| 통과한 관 중 순증으로 모름', sum(x[0] and x[2] < H[sgg[:2]] for x in out))
        if no == '15039110': print('  장서 견줌 차이(새 판 / 옛 판 / 모든 매체)', [tuple(round(q * 100, 1) for q in x[3:]) for x in sorted(out, key=lambda t: t[3])], '직접−순증(뺀 관, 참고)', sorted(x[1] - x[2] for x in out))
        if no == '15032550':
            for nm, k in (('겹친 줄도 셈', 1), ('같은 줄 하나로', 3)):
                q = sorted(x[k] - x[2] for x in out if x[0]); print(f'  {nm}: 직접 센 수', sorted(x[k] for x in out if x[0]), '차이', q, '가운데', statistics.median(q))
            print('  순증', sorted(x[2] for x in out))
        if no == '15114522': print('  직접 센 수', [x[1] for x in out], '같은 줄 하나로', sorted(x[3] for x in out))


def main():
    o, n = P.rows(P.OLD), P.rows(P.NEW); assert (len(o), len(n)) == (1271, 1296)
    part2(o, n, part1(o, n))


if __name__ == '__main__': main()
