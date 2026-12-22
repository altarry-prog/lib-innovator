r"""P044 — 전국도서관표준데이터 CLOSE_DAY(휴관일, 자유 글자) 풀기 + 시군구 '전관 휴관 평일' 세기.

다른 문제(P043·P041·P014)도 쓰도록 parse() 를 따로 둔다:
    from P044_휴관일풀기 import parse
    p = parse('첫째 주 월+셋째 주 월+법정공휴일')
    # -> {'매주': set(), '일부주': {'월'}, '모름': False, '공휴일': True, '방별': False, '까닭': ''}

풀기 규칙 v1 (차례대로; 글자는 CLOSE_DAY 원문):
 0. 손 규칙(OVERRIDE): 아래 사전에 있는 원문 그대로의 꼴은 사전 값을 쓴다(예외 2종).
 1. 장기 임시휴관: '공사' 또는 '운영중단' 또는 '휴관중' 이 들어 있으면 모름(까닭 '장기 임시휴관').
 2. 방별 표기: '자료실(…)' 또는 '(자료실 …)' 이 있으면 그 괄호 안 글자만 풀이 대상으로 삼는다(자료실 기준).
    '열람실'·'공부방'·'학습실'·'자료실' 이 들어 있으면 방별=참으로 표시만 한다.
 3. 괄호 속 주 표시를 앞으로: 정규식 ([월화수목금토일])(?:요일)?\(([^)]*(?:주|격주)[^)]*)\) → '격주\\1' (일부 주로 침)
 4. 나머지 괄호 (…)·「…」 는 지운다.
 5. 요일 아닌 글자 지우기(순서대로): 날짜 \\d+\\s*월\\s*\\d+\\s*일? · \\d+\\.\\s*\\d+\\.? ;
    일요일?(을|은|이|과|를)?\\s*제외(한|하고)? ; 법정\\s*공휴일과\\s*겹치는\\s*일요일 ;
    명절\\s*연휴와\\s*이어지는\\s*토·일 ; '문화재단' ; '수리' ; '보수'.
 6. 쉼표·'+'·'및'·'、'·'/'·'과 '·'N)' 로 마디를 나눈다. '주말' 은 '토+일' 로 바꾼다(나누기 전).
 7. 마디마다 요일 찾기: [월화수목금토일]요일  또는 앞이 한글이 아니거나(주·째 는 허용) 뒤가 한글이 아닌 한 글자 요일.
    마디에 서수(첫|둘|셋|넷|다섯|세|두|네|마지막|격주|[1-5]\\s*주|주째|번째)가 있으면 그 요일은 '일부주', 아니면 '매주'.
    같은 요일이 매주와 일부주에 둘 다 있으면 매주로 친다.
 8. 요일이 하나도 없으면: 원문이 빈칸이면 모름, 아니면 '요일 휴관 없음'(매주·일부주 빈 집합).
 7b. 일부주 요일의 몇째 주: 그 마디와 바로 앞의 요일 없는 마디(예 '둘째,넷째 월요일')에서 첫|둘|셋|넷|다섯|1~5|마지막 을 읽는다.
     '격주' 만 있거나 번호가 없으면 주 모름(None).
 9. 공휴일 표시: 원문에 공휴일|국경일|설|추석|신정|명절 이 있으면 공휴일=참(요일로 치지 않음).
"""
import csv, gzip, re, sys, collections, json

LBRRY = '/home/claude/culture-standard/data/lbrry/latest.csv.gz'
POP = '/home/claude/gov-lib-data/data/population/by_sigungu_202512.csv'
OUT = '/home/claude/lib-innovator/lab/board/P044'
WEEKDAYS = '월화수목금'

OVERRIDE = {
    # '둘째·넷째 월요일 제외' 는 1·3·5째 주 월요일 휴관 → 일부 주
    '매주 월요일(단, 둘째, 넷째 월요일 제외)+1월1일+설날(당일)+추석(당일)': ({}, {'월'}, '손 규칙: 둘째·넷째 제외', {'월': {1, 3, 5}}),
    # '연중무휴' 는 건물, 괄호는 자료실 휴실(매월 둘째 월요일) → 자료실 기준 일부 주 월
    '연중무휴(자료실 휴실 : 신정 명절연휴 매월 둘째 월요일)': ({}, {'월'}, '손 규칙: 자료실 휴실', {'월': {2}}),
}
ORD = re.compile(r'첫|둘|셋|넷|다섯|세\s*번|세째|두\s*번|두번|네\s*번|네번|마지막|격주|[1-5]\s*주|주째|번째')
DAYRE = re.compile(r'([월화수목금토일])요일|(?:(?<![가-힣])|(?<=[주째]))([월화수목금토일])(?![가-힣])')


def parse(s):
    raw = s or ''
    res = {'매주': set(), '일부주': set(), '모름': False, '까닭': '', '주': {},
           '공휴일': bool(re.search(r'공휴일|국경일|설|추석|신정|명절', raw)),
           '방별': bool(re.search(r'열람실|공부방|학습실|자료실', raw))}
    if raw in OVERRIDE:
        w, p, why, wk = OVERRIDE[raw]
        res['매주'], res['일부주'], res['까닭'], res['주'] = set(w), set(p), why, wk
        return res
    if not raw.strip():
        res['모름'], res['까닭'] = True, '빈칸'
        return res
    if re.search(r'공사|운영중단|휴관중', raw):
        res['모름'], res['까닭'] = True, '장기 임시휴관'
        return res
    t = raw
    m = re.search(r'자료실\s*\(([^)]*)\)|\(\s*자료실([^)]*)\)', t)
    if m:
        t = m.group(1) if m.group(1) is not None else m.group(2)
    t = re.sub(r'([월화수목금토일])(?:요일)?\(([^)]*(?:주|격주)[^)]*)\)',
               lambda m: re.sub(r'[+·]', ' ', m.group(2)) + ' ' + m.group(1), t)
    t = re.sub(r'\([^)]*\)|「[^」]*」', ' ', t)
    for pat in [r'\d+\s*월\s*\d+\s*일?', r'\d+\.\s*\d+\.?', r'일요일?\s*(?:을|은|이|과|를)?\s*제외(?:한|하고)?',
                r'법정\s*공휴일과\s*겹치는\s*일요일', r'명절\s*연휴와\s*이어지는\s*토·일', '문화재단', '수리', '보수']:
        t = re.sub(pat, ' ', t)
    t = t.replace('주말', '토+일')
    segs = re.split(r'[+,，、/]|및|과\s|\d\)', t)
    res['주'] = {}
    pending = set()
    for seg in segs:
        days = [a or b for a, b in DAYRE.findall(seg)]
        wk = weeks_of(seg)
        if not days:
            pending |= wk
            continue
        if ORD.search(seg):
            res['일부주'].update(days)
            for d in days:
                res['주'].setdefault(d, set()).update(pending | wk)
        else:
            res['매주'].update(days)
        pending = set()
    res['일부주'] -= res['매주']
    res['주'] = {d: (w if w and '?' not in w else None) for d, w in res['주'].items() if d in res['일부주']}
    return res


WK = [(r'첫|(?<![\d.])1(?![\d.])', 1), (r'둘|두\s*번|(?<![\d.])2(?![\d.])', 2), (r'셋|세\s*번|세째|(?<![\d.])3(?![\d.])', 3),
      (r'넷|네\s*번|(?<![\d.])4(?![\d.])', 4), (r'다섯|(?<![\d.])5(?![\d.])', 5), (r'마지막', 'L'), (r'격주', '?')]


def weeks_of(seg):
    """마디 속 주 번호(1~5, 'L'=마지막 주, '?'=격주처럼 몇째 주인지 모름)."""
    return {v for pat, v in WK if re.search(pat, seg)}


def closed_on(p, d, w):
    """관 p 가 w째 주 d요일에 쉬나: True/False/None(주 모름). 'L' 은 4·5째 주 둘 다 쉼으로 친다(넓게)."""
    if d in p['매주']:
        return True
    if d not in p['일부주']:
        return False
    W = p['주'].get(d)
    if W is None:
        return None
    return w in W or ('L' in W and w in (4, 5))


def sig_key(r):
    """시군구 묶기 열쇠: (시도, 시군구) — 2025-12 주민등록 인구 표의 이름에 맞춘다."""
    sd, sg = r['CTPRVN_NM'].strip(), r['SIGNGU_NM'].strip().replace('\u3000', '')
    sg = re.sub(r'^서울특별시\s+', '', sg)
    fix = {'깅화군': '강화군', '하양읍': '경산시', '없음': ''}
    sg = fix.get(sg, sg)
    if sd == '전남광주통합특별시':
        sd = '광주광역시' if sg in ('동구', '서구', '남구', '북구', '광산구') else '전라남도'
    if sd == '인천광역시':  # 2026 개편 이름을 2025 경계로 되돌림(묶음)
        if sg in ('서해구', '검단구'):
            sg = '서구'
        if sg in ('제물포구', '영종구', '중구', '동구'):
            sg = '중구+동구'
    if ' ' in sg and sg.split()[0].endswith('시'):  # 일반구는 시로 묶음
        sg = sg.split()[0]
    return sd, sg


def main():
    rows = [r for r in csv.DictReader(gzip.open(LBRRY, 'rt', encoding='utf-8-sig')) if r['LBRRY_SE'] == '공공도서관']
    print('공공도서관 줄 수:', len(rows))
    # 1. 풀기 표
    forms = collections.Counter(r['CLOSE_DAY'] for r in rows)
    with open(f'{OUT}/휴관일_풀기표_v1.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['꼴', '줄 수', '매주 요일', '일부 주 요일', '모름', '공휴일 표시', '방별 표기', '까닭', '일부 주 몇째 주'])
        for k, n in forms.most_common():
            p = parse(k)
            srt = lambda s: ''.join(d for d in '월화수목금토일' if d in s)
            w.writerow([k, n, srt(p['매주']), srt(p['일부주']), '모름' if p['모름'] else '', '공휴일' if p['공휴일'] else '',
                        '방별' if p['방별'] else '', p['까닭'],
                        ' '.join(f"{d}:{'모름' if W is None else '·'.join(str(x) for x in sorted(W, key=str))}" for d, W in p.get('주', {}).items())])
    P = [parse(r['CLOSE_DAY']) for r in rows]
    unk = sum(p['모름'] for p in P)
    nowk = sum((not p['모름']) and not p['매주'] and not p['일부주'] for p in P)
    print(f'꼴 {len(forms)}가지 · 모름 {unk}줄 · 요일 휴관 없음 {nowk}줄 · 방별 {sum(p["방별"] for p in P)}줄')
    c = collections.Counter()
    for p in P:
        for d in p['매주']:
            c['매주' + d] += 1
        for d in p['일부주']:
            c['일부주' + d] += 1
    print('요일별 줄 수:', dict(sorted(c.items())))
    # 2. 시군구
    pop = {}
    for r in csv.DictReader(open(POP, encoding='utf-8-sig')):
        pop[(r['시도'], r['시군구'])] = int(r['총인구'])
    pop[('인천광역시', '중구+동구')] = pop[('인천광역시', '중구')] + pop[('인천광역시', '동구')]
    G = collections.defaultdict(list)
    for r, p in zip(rows, P):
        G[sig_key(r)].append((r, p))
    print('시군구(묶은 뒤):', len(G), '· 인구 못 붙인 곳:', [k for k in G if k not in pop])
    big = {k: v for k, v in G.items() if len(v) >= 3}
    print('공공 3관 이상 시군구:', len(big), '· 그 관 수 합:', sum(len(v) for v in big.values()))
    out = []
    for k, v in sorted(big.items()):
        n = len(v)
        has_unk = any(p['모름'] for _, p in v)
        strict = {d: sum(d in p['매주'] for _, p in v) for d in WEEKDAYS}
        wide = {d: sum((d in p['매주']) or (d in p['일부주']) for _, p in v) for d in WEEKDAYS}
        all_s = [d for d in WEEKDAYS if strict[d] == n]
        all_w = [d for d in WEEKDAYS if wide[d] == n]
        same = []  # 넓은판(같은 주): 어느 주 w 에 모든 관이 d요일에 쉼. 주 모름 관은 쉼으로 침(그 경우 표시)
        weeknote = False
        for d in WEEKDAYS:
            for w in range(1, 6):
                cs = [closed_on(p, d, w) for _, p in v if not p['모름']]
                if all(c is not False for c in cs) and len(cs) == n:
                    same.append(f'{d}{w}')
                    weeknote |= any(c is None for c in cs)
        # 모름 관을 '그날 연다'로 쳐도(=하한) / '쉰다'로 쳐도(=상한) 전관 휴관인지
        known = [p for _, p in v if not p['모름']]
        all_s_hi = [d for d in WEEKDAYS if has_unk and all(d in p['매주'] for p in known)]
        refd = sorted(set(r['REFERENCE_DATE'] for r, _ in v))
        out.append(dict(시도=k[0], 시군구=k[1], 관수=n, 인구_202512=pop.get(k, ''), 모름관수=sum(p['모름'] for _, p in v),
                        **{f'매주휴관_{d}': strict[d] for d in WEEKDAYS}, **{f'넓은판휴관_{d}': wide[d] for d in WEEKDAYS},
                        전관휴관평일_엄격=''.join(all_s), 전관휴관평일_넓은=''.join(all_w), 넓은판_같은주=' '.join(same), 같은주_주모름낌='예' if weeknote else '',
                        모름을쉼으로칠때_엄격=''.join(all_s_hi), 기준일=f'{refd[0]}~{refd[-1]}'))
    flds = list(out[0].keys())
    with open(f'{OUT}/P044_시군구_요일별휴관.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=flds); w.writeheader(); w.writerows(out)
    for lab, col in [('엄격판(매주 쉬는 요일만)', '전관휴관평일_엄격'), ('넓은판(일부 주 쉬는 것도 쉼, 주 무시=상한)', '전관휴관평일_넓은'), ('넓은판(같은 주에 모두 쉼)', '넓은판_같은주')]:
        hit = [o for o in out if o[col]]
        print(f'\n[{lab}] 전관 휴관 평일 있는 시군구 {len(hit)}곳 · 인구 {sum(o["인구_202512"] or 0 for o in hit):,} · 그중 모름 낀 곳 {sum(o["모름관수"]>0 for o in hit)}')
        print('  요일별:', {d: sum(d in o[col] for o in hit) for d in WEEKDAYS}, '· 주 모름 낀 곳', sum(o['같은주_주모름낌'] == '예' for o in hit) if col == '넓은판_같은주' else '')
        print('  명단:', ', '.join(f'{o["시도"][:2]} {o["시군구"]}({o["관수"]}관,{o[col]})' for o in hit))
    hi = [o for o in out if o['모름을쉼으로칠때_엄격'] and not o['전관휴관평일_엄격']]
    print('\n모름 관이 있는 3관+ 시군구:', [(o['시군구'], o['관수'], o['모름관수']) for o in out if o['모름관수']])
    print('모름 관을 쉼으로 치면 엄격판에 더해지는 곳:', [(o['시군구'], o['모름을쉼으로칠때_엄격']) for o in hi])
    # 4. '1관만 바꾸면' 확인: 엄격판 전관 휴관일이 둘 이상인 곳
    print('엄격판에서 전관 휴관 평일이 2일 이상인 곳:', [(o['시군구'], o['전관휴관평일_엄격']) for o in out if len(o['전관휴관평일_엄격']) >= 2])
    # 5. 부천
    b = [o for o in out if o['시군구'] == '부천시'][0]
    print('\n부천:', {k: b[k] for k in flds})
    for r, p in G[('경기도', '부천시')]:
        pass
    print('부천 CLOSE_DAY 꼴:', collections.Counter(r['CLOSE_DAY'] for r, _ in G[('경기도', '부천시')]))


if __name__ == '__main__':
    main()
