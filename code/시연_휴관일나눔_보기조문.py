#!/usr/bin/env python3
"""시연 휴관일 나눔 — 관마다 휴관일을 달리 두는 조문 후보를 찾는다(정의: lab/board/P088/2026-12-23-0321-S1.md).

쓰는 법 (LAB_DATA = gov-lib-data 가 든 폴더, 기본 /home/claude)
  python3 code/시연_휴관일나눔_보기조문.py 후보   → 꼴별 후보 줄을 모두 찍음(사람이 읽을 것)
  python3 code/시연_휴관일나눔_보기조문.py 보충   → 규칙을 돌린 뒤 더한 넓은 낱말 찾기(놓침을 보고 만든 것)
  python3 code/시연_휴관일나눔_보기조문.py 셈     → 사람이 읽고 가른 것(아래 헛잡음·보탬)으로 곳 수를 세고 판정표를 씀
  python3 code/시연_휴관일나눔_보기조문.py 놓침   → 후보에 안 든 곳에서 뽑은 20곳의 휴관 조
글자 대조이며 법적 판정이 아니다.
"""
import collections, csv, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import P050_글자그대로_1121 as B

RULE = {'가': re.compile('중복되지|겹치지|중복을 피|교대로|번갈아|순번'),
        '나': re.compile(r'도서관\s?별|관별|도서관마다|관마다|시설별|각\s?도서관|개별\s?도서관'),
        '라': re.compile('별표')}
WIDE = re.compile(r'도서관\s?별|관\s?별로|마다|각\s?(?:도서관|관)|개별|따로|다르게|달리|순차|교차|분산|안배')
# 사람이 후보를 모두 읽고 헛잡음으로 가른 곳 (정의의 "치지 않는 것")
NO = {'가': '경기도 남양주시',
      '나': '강원특별자치도 춘천시|경기도 구리시|경기도 김포시|경기도 포천시|서울특별시 강동구|서울특별시 광진구|전남광주통합특별시 여수시',
      '다': '강원특별자치도 강릉시|강원특별자치도 속초시|강원특별자치도 정선군|강원특별자치도 평창군|경기도 오산시|경상남도 남해군|경상남도 창녕군|경상북도 구미시|경상북도 김천시|경상북도 포항시|서울특별시 성동구|서울특별시 영등포구|인천광역시 검단구|인천광역시 서해구|전남광주통합특별시 고흥군|전북특별자치도 남원시|전북특별자치도 순창군|충청남도 계룡시|충청남도 공주시|충청남도 논산시|충청남도 서산시',
      '라': '전북특별자치도 남원시'}
# '보충'에서 읽고 더한 곳(꼴 나). 앞 규칙의 놓침이다
ADD = {'나': '강원특별자치도 홍천군|울산광역시 남구|인천광역시 계양구|인천광역시 부평구'}
# 꼴 나 가운데 "도서관별 특성 등을 고려하여 규칙으로 정한다"고 규칙으로 넘기기만 한 글
PASS = re.compile(r'도서관별 특성과? .*고려하여 규칙으로 정한다')
DAY = re.compile('([월화수목금토일])요일')


def load():
    """시군구 → [(법규명, 조 번호, 조 제목, 본문)] (휴관 조만). 204곳."""
    D, run = collections.defaultdict(list), set()
    for r in csv.DictReader(open(B.ORD + 'index.csv', encoding='utf-8-sig')):
        n = r['자치법규명'].replace(' ', '')
        if r['기초'].startswith('_') or '도서관' not in n or B.NAME_OUT.search(n) or (r['광역'], r['기초']) in (('인천광역시', '중구'), ('인천광역시', '동구')): continue
        k = B.key(r['광역'], r['기초']); t = B.body(r['경로']); h = list(B.JO.finditer(t)); D[k]
        for i, m in enumerate(h):
            ti = m[3].strip(); b = B.BR.sub('', t[m.end():h[i + 1].start() if i + 1 < len(h) else len(t)])
            if r['종류'] == '조례' and B.RUN.search(ti): run.add(k)
            if '휴관' in ti or '휴관' in b:
                D[k].append((r['자치법규명'], f"제{m[1]}조" + (f"의{m[2]}" if m[2] else ''), ti, b, r['시행일자'], r['경로']))
    return {k: D[k] for k in sorted(run)}


def cand(A):
    """꼴 → 후보 줄 목록."""
    o = collections.defaultdict(list); W = []
    for a in A:
        for l in (x.strip() for x in a[3].split('\n')):
            if not l: continue
            for f, rx in RULE.items():
                if rx.search(l) and ('휴관' in a[2] or '휴관' in l): o[f].append((a, l))
            s = B.R3.sub(' ', B.R2.sub(' ', B.R1.sub(' ', l)))
            if DAY.search(s) and (not B.CK.search(s) or '휴관' in s): W.append((a, l, set(DAY.findall(s))))
    if len(set().union(*[w[2] for w in W])) > 1: o['다'] = [w[:2] for w in W]
    return o


if __name__ == '__main__':
    T = load(); C = {k: cand(A) for k, A in T.items()}; mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if len(T) != 204: raise SystemExit(f'204곳이 아님: {len(T)}')
    if mode == '후보':
        for f in '가나다라':
            K = [k for k in T if C[k].get(f)]; print(f'\n##### {f}: {len(K)}곳 {sum(len(C[k][f]) for k in K)}줄')
            for k in K:
                print('■', *k)
                for a, l in C[k][f]: print('   ', a[0][-28:], a[1], f'({a[2]})', '|', l[:260])
    elif mode == '놓침':
        R = [k for k in T if not any(C[k].values())]; print('후보에 안 든 곳', len(R), '가운데 휴관 조 없음', sum(not T[k] for k in R))
        for k in random.Random(321).sample(R, 20):
            print('■', *k)
            for a in T[k]: print('   ', a[0][-28:], a[1], f'({a[2]})', '|', ' '.join(a[3].split())[:500])
    elif mode == '보충':
        for k in T:
            for a in T[k]:
                for l in a[3].split('\n'):
                    if not C[k].get('나') and not re.search('대출|반납', a[2]) and WIDE.search(l): print(*k, a[0][-28:], a[1], f'({a[2]})', '|', l.strip()[:220])
    elif mode == '셈':
        Y = {}; tot = bad = 0
        for f in '가나다라':
            K = {k for k in T if C[k].get(f)}; N = {tuple(x.split(' ')) for x in NO[f].split('|')}; A = {tuple(x.split(' ')) for x in ADD.get(f, '').split('|') if x}
            if not N <= K or A & K or not A <= set(T): raise SystemExit('판정 목록이 후보와 안 맞음: ' + f)
            Y[f] = (K - N) | A; tot += len(K); bad += len(N)
            print(f, '후보', len(K), '헛잡음', len(N), '보탬', len(A), '→', len(Y[f]))
        print(f'헛잡음 {bad}/{tot} = {bad/tot:.1%}')
        P = {k for k in Y['나'] if k not in {tuple(x.split(' ')) for x in ADD['나'].split('|')} and all(PASS.search(l) or '작은도서관' in l or '조정하거나 축소' in l for _, l in C[k]['나'])}
        print('나 가운데 규칙으로 넘기기만', len(P), sorted(k[1] for k in P))
        U = Y['가'] | Y['나'] | Y['다']; print('가·나·다 하나라도', len(U), f'{len(U)/204:.1%}', '· 규칙으로 넘기기만을 빼면', len(Y['가'] | (Y['나'] - P) | Y['다']), '· 별표만', len(Y['라'] - U), '· 경기', sum(k[0] == '경기도' for k in U), '/', sum(k[0] == '경기도' for k in T))
        print('가 또는 나(규칙으로 넘기기만 뺌)', len(Y['가'] | (Y['나'] - P)), '· 그 가운데 다가 아닌 곳', sorted(' '.join(k) for k in (Y['가'] | (Y['나'] - P)) - Y['다']))
        M = {B.key(r['시도'], r['시군구']) for r in csv.DictReader(open(B.BD + '/P050_규칙D_월요일전관휴관_층.csv', encoding='utf-8-sig'))}
        print('월요일 전관 휴관 30곳', len(M), '204곳에 든 것', len(M & set(T)), {f: sorted(k[1] for k in M & Y[f]) for f in Y})
        with open(B.HERE + '/../lab/board/P088/P088_보기조문_판정_0321.csv', 'w', encoding='utf-8-sig', newline='') as fo:
            w = csv.writer(fo); w.writerow(['시도', '시군구', '꼴', '판정', '문서와 조'])
            for f in '가나다라':
                for k in sorted(set(k for k in T if C[k].get(f)) | Y[f]):
                    src = C[k].get(f) or [(a, l) for a in T[k] for l in a[3].split('\n') if WIDE.search(l) and '대출' not in a[2] and '반납' not in a[2]]
                    v = '보탬' if not C[k].get(f) else '맞음' if k in Y[f] else '헛잡음'
                    w.writerow([*k, f + ('(규칙으로 넘김)' if f == '나' and k in P else ''), v, ' / '.join(sorted({a[0] + ' ' + a[1] for a, _ in src}))])
    else: raise SystemExit(__doc__)
