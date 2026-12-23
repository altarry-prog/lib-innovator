#!/usr/bin/env python3
"""P114 조례 속 법 조항 — 자치법규가 부르는 도서관법·시행령 조 번호를 세고 표본을 뽑는다.
정의: 출품/시연/조례-속-법-조항/시험.md 3·5·6절.
옛 판 P114_인용.py 와 다른 것 하나: 줄임말 정하기의 따옴표를 여닫는 방향과 상관없이 받는다(”법“ 도 받음).
쓰는 법: python3 code/P114_1223_1221_인용.py <gov-lib-data 경로> [--정답 정답.csv] [--표본 표본.csv]
"""
import collections, csv, hashlib, os, re, sys
G = sys.argv[1]
opt = {a: sys.argv[i + 1] for i, a in enumerate(sys.argv) if a.startswith('--')}
JO = re.compile(r'^[#\s]*(제\s*\d+\s*조(?:의\s*\d+)?)\s*[(（]([^)）]*)[)）](.*)$')
NO = r'제\s*(\d+)\s*조(?:\s*의\s*(\d+))?((?:\s*제\s*\d+\s*항)?(?:\s*제\s*\d+\s*호)?(?:\s*[가-하]목)?)'
FULL = re.compile(r'(?<![가-힣])[「『｢]?\s*도서관법\s*[」』｣]?\s*(시행령)?\s*[」』｣]?\s*(?:[(（][^)）]{0,40}[)）])?\s*' + NO)
ABBR = re.compile(r'(?<![가-힣「])(법|영|시행령)\s*' + NO)
LAWS = {'법': '도서관법/20261203_286441.md', '영': '도서관법 시행령/20261203_292191.md'}
CUT = '2022-12-08'
Q = r'[“”"\'‘’「」]?'  # 줄임말을 두르는 따옴표: 여덟 가지, 앞뒤 어느 쪽이든, 없어도 됨
STOP = {'설치', '운영', '지원', '업무', '관리', '구성', '도서관', '기준', '사항', '등의', '따른'}


def body(p):
    t = open(p, encoding='utf-8-sig').read()
    if t.startswith('---'):
        t = t.split('\n---', 1)[1]
    return re.split(r'(?m)^#+\s*부칙', t, maxsplit=1)[0]


def articles(t):
    out = []
    for line in t.split('\n'):
        m = JO.match(line)
        if m:
            out.append([re.sub(r'\s', '', m[1]), m[2].strip(), m[3]])
        elif out and not re.match(r'^#+\s', line):
            out[-1][2] += '\n' + line
    for a in out:
        a[2] = re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', re.sub(r'<[^>]*>', '', a[2]))).strip()
    return out


def titles():
    out = {}
    for k, p in LAWS.items():
        t = open(f'{G}/data/law/{p}', encoding='utf-8').read().split('\n## 부칙')[0]
        for m in re.finditer(r'(?m)^제(\d+)조(?:의(\d+))?\(([^)]*)\)', t):
            out[k, m[1] + (f'의{m[2]}' if m[2] else '')] = m[3]
    return out


def words(t):
    ws = {re.sub(r'(의|을|를|에|및|등|과|와)$', '', w) for w in re.split(r'[\s·ㆍ,]+', t)}
    return {w for w in ws if len(w) >= 2 and w not in STOP}


def collect():
    rows, same = [], 0
    n = 0
    for r in csv.DictReader(open(f'{G}/data/ordinance/index.csv', encoding='utf-8-sig')):
        p = f"{G}/data/ordinance/text/{r['경로']}.md"
        if not os.path.exists(p):
            print('본문 없음', r['경로']); continue
        n += 1
        arts = articles(body(p))
        whole = ' '.join(a[1] + ' ' + a[2] for a in arts)
        ab = set()
        if re.search(r'도서관법\s*[」』｣]?\s*[(（]\s*이하\s*' + Q + r'\s*법\s*' + Q + r'\s*(?:이)?라', whole):
            ab.add('법')
        if re.search(r'도서관법\s*[」』｣]?\s*시행령\s*[」』｣]?\s*[(（]\s*이하\s*' + Q + r'\s*(?:영|시행령)\s*' + Q + r'\s*(?:이)?라', whole):
            ab.add('영')
        seen = {}
        for no, ti, b in arts:
            same += len(re.findall(r'같은\s*(?:법|영|시행령)\s*제\s*\d+\s*조', b))
            hits = [('영' if m[1] else '법', m[2], m[3], m[4], m) for m in FULL.finditer(b)]
            for m in ABBR.finditer(b):
                k = '법' if m[1] == '법' else '영'
                if k in ab and not re.search(r'같은\s*$', b[:m.start()]):
                    hits.append((k, m[2], m[3], m[4], m))
            for k, a, s, tail, m in sorted(hits, key=lambda h: h[4].start()):
                num = a + (f'의{s}' if s else '')
                key = (no, k, num)
                tail = re.sub(r'\s', '', tail or '')
                if key in seen:
                    if tail and tail not in seen[key]['항호'].split('|'):
                        seen[key]['항호'] += '|' + tail
                    continue
                st = max(b.rfind('다. ', 0, m.start()) + 2, m.start() - 160, 0)
                en = b.find('다.', m.end())
                en = min(len(b), m.end() + 200, en + 2 if en >= 0 else len(b))
                seen[key] = {'광역': r['광역'], '기초': r['기초'], '법규': r['자치법규명'], '시행일': r['시행일자'], '원천주소': r['원천주소'],
                             '조': no, '조제목': ti, '법영': k, '번호': num, '항호': tail, '문장': b[st:en].strip()}
        rows += seen.values()
    for r in rows:
        r['열쇠'] = hashlib.sha256('|'.join(['P114L-20261223', r['원천주소'], r['조'], r['법영'], r['번호']]).encode()).hexdigest()
    rows.sort(key=lambda r: (r['열쇠'], r['원천주소'], r['조']))
    return rows, same, n


def simple(r, T):
    t = T.get((r['법영'], r['번호']))
    a = t is None
    hay = r['문장'] + ' ' + r['조제목']
    # 부른 말 자체("도서관법")는 낱말로 치지 않는다
    hay = re.sub(r'도서관법', '', hay)
    b = a or not any(w in hay for w in words(t))
    c = r['시행일'] < CUT
    return {'없는번호': a, '제목낱말': b, '날짜': c, '날짜와제목': b and c, '다맞음': False, '다어긋남': True}


# 번호표: 표본 1의 정답을 적고 전국 문장을 훑은 뒤 만든 규칙(시험.md 9절). 표본 1의 점수로 내세우지 않는다.
# (법/영, 부른 번호, 문장·조 제목에 있어야 할 말, 있으면 안 될 말, 지금 번호, 이름)
TABLE = [
    ('법', '2', r'제\s*4\s*호|제\s*6\s*호', '', '법 4', '법 제2조(옛 정의)로 도서관 갈래를 부름'),
    ('법', '2', '', '', '법 3', '법 제2조(옛 정의)로 자료·도서관의 뜻을 부름'),
    ('법', '31', '등록|폐관', '', '법 36', '법 제31조로 등록을 부름'),
    ('법', '31의2', '', '', '법 38', '법 제31조의2로 등록 취소를 부름'),
    ('법', '30', '위원회', '', '법 34', '법 제30조로 도서관운영위원회를 부름'),
    ('법', '33', '사용료', '', '법 48', '법 제33조로 사용료를 부름'),
    ('법', '29', r'위탁.*(비용|경비).{0,20}지원|수탁.*(비용|경비).{0,20}지원', '', '법 33', '법 제29조로 운영비 지원을 부름'),
    ('법', '27', '설립|설치|목적', '대표도서관', '법 29', '법 제27조로 공공도서관 설치를 부름'),
    ('법', '28', '업무를 수행할 수 없', '', '법 32', '법 제28조로 공공도서관 업무를 부름'),
    ('법', '19', '조사', '', '법 20', '법 제19조로 국립중앙도서관 업무를 부름'),
    ('법', '8', '개인정보', '', '법 46', '법 제8조로 개인정보 보호를 부름'),
    ('법', '9', '기증|기부', '', '법 47', '법 제9조로 기부·기증을 부름'),
    ('법', '5', '폐기|자료기준', '', '법 45', '법 제5조로 시설·자료 기준을 부름'),
    ('영', '3', '', '인정받은', '영 33', '시행령 제3조로 시설·자료 기준(폐기 포함)을 부름'),
    ('영', '5', '폐기', '', '영 33', '시행령 제5조로 폐기 기준을 부름'),
    ('영', '18', '등록|폐관', '', '영 28', '시행령 제18조로 등록 절차를 부름'),
    ('영', '19', '복사|사용료', '', '영 34', '시행령 제19조로 이용료·복사를 부름'),
    ('영', '12', '독서진흥', '', '영 14', '시행령 제12조로 독서 진흥 활동 지원을 부름'),
    ('영', '21', '취약계층', '', '영 2', '시행령 제21조로 취약계층을 부름'),
]


def table(r):
    hay = r['조제목'] + ' ' + r['항호'] + ' ' + r['문장']
    for k, n, need, no, new, name in TABLE:
        if (r['법영'], r['번호']) == (k, n) and re.search(need, r['항호'] if n == '2' and need else hay) and not (no and re.search(no, hay)):
            return new, name
    return None


if __name__ == '__main__':
    T = titles()
    rows, same, n = collect()
    print('법규', n, '| 인용', len(rows), '| 인용 있는 법규', len({r['원천주소'] for r in rows}), '| 같은 법(안 셈)', same,
          '|', dict(collections.Counter(r['법영'] for r in rows)))
    if '--표본' in opt:
        with open(opt['--표본'], 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f); cs = ['광역', '기초', '법규', '조', '조제목', '법영', '번호', '항호', '문장', '원천주소']
            w.writerow(['표본'] + cs)
            for i, r in enumerate(rows[:120], 1):
                w.writerow([f'R{i:03d}'] + [r[c] for c in cs])
    if '--정답' in opt:
        by = {(r['원천주소'], r['조'], r['법영'], r['번호']): r for r in rows}
        gold = [(by[g['원천주소'], g['조'], g['법영'], g['번호']], g) for g in csv.DictReader(open(opt['--정답'], encoding='utf-8-sig')) if g['정답'] != '못 가름']
        bad = sum(g['정답'] == '어긋남' for _, g in gold)
        n1, p1, z = len(gold), bad / len(gold), 1.96
        mid, hw, d = p1 + z * z / 2 / n1, z * (p1 * (1 - p1) / n1 + z * z / 4 / n1 / n1) ** .5, 1 + z * z / n1
        print(f'채점 {n1} 어긋남 {bad} ({p1:.1%}, 95% {(mid - hw) / d:.1%}~{(mid + hw) / d:.1%}) → 전국 {p1 * len(rows):.0f}건 ({(mid - hw) / d * len(rows):.0f}~{(mid + hw) / d * len(rows):.0f})')
        for k in simple(rows[0], T):
            miss = [g['표본'] for r, g in gold if g['정답'] == '어긋남' and not simple(r, T)[k]]
            false = [g['표본'] for r, g in gold if g['정답'] == '맞음' and simple(r, T)[k]]
            allbad = sum(simple(r, T)[k] for r in rows)
            print(k, f'맞힘 {(n1 - len(miss) - len(false)) / n1:.1%}', '놓침', len(miss), '헛짚음', len(false), '전국에서 짚음', allbad, miss, false[:12])
        hit = [(r, g, table(r)) for r, g in gold]
        print('번호표(표본을 본 뒤 만든 것, 참고만)', sum((g['정답'] == '어긋남') == bool(t) for _, g, t in hit), '/', n1,
              '지금 번호 틀림', [g['표본'] for _, g, t in hit if t and t[0] != g['지금번호']])
    hits = [(r, table(r)) for r in rows if table(r)]
    print('번호표가 짚음', len(hits), '법규', len({r['원천주소'] for r, _ in hits}), '| 시행일이 2022-12-08 이후인 것', sum(r['시행일'] >= CUT for r, _ in hits),
          '법규', len({r['원천주소'] for r, _ in hits if r['시행일'] >= CUT}))
    for nm, c in collections.Counter(t[1] for _, t in hits).most_common():
        print(' ', c, nm)
    print('시도별 인용/법규', collections.Counter(r['광역'] for r, _ in hits).most_common(), collections.Counter(a for a, _ in {(r['광역'], r['원천주소']) for r, _ in hits}).most_common())
    if '--목록' in opt:
        with open(opt['--목록'], 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['광역', '기초', '자치법규', '시행일', '조', '조제목', '적힌 번호', '지금 번호(후보)', '꼴', '원천주소'])
            full = {'법': '도서관법', '영': '도서관법 시행령'}
            jo = lambda n: re.sub(r'^(\d+)(의\d+)?$', r'제\1조\2', n)
            for r, t in sorted(hits, key=lambda x: (x[0]['광역'], x[0]['기초'], x[0]['법규'], int(re.search(r'\d+', x[0]['조'])[0]))):
                k, n = t[0].split()
                tails = r['항호'].split('|')
                new = [n] if not (r['법영'] == '법' and r['번호'] == '2') else list(dict.fromkeys('4' if re.search('제[46]호', x) else '3' for x in tails))
                w.writerow([r['광역'], r['기초'], r['법규'], r['시행일'], r['조'], r['조제목'], f"{full[r['법영']]} {jo(r['번호'])}{'·'.join(tails)}", full[k] + ' ' + '·'.join(jo(x) for x in new), t[1], r['원천주소']])
