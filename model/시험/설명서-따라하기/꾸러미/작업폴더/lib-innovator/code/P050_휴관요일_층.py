#!/usr/bin/env python3
r"""P050 첫 바퀴 — 휴관 요일이 적힌 층(조례 본문 / 시행규칙 / 위임 / 없음) × 표준데이터 휴관 요일.

쓰는 법: LAB_DATA=<자료 저장소들이 있는 폴더> python3 code/P050_휴관요일_층.py [출력폴더]
원천: gov-lib-data data/ordinance/index.csv·text/ (국가법령정보센터 자치법규, 수집 2026-12-21, 보호받지 않는 저작물)
      culture-standard data/lbrry/latest.csv.gz (전국도서관표준데이터, 공공누리 1유형, 수집 2026-12-20)
법적 판정이 아니라 낱말이 있고 없음이다.

규칙 v2 — v1(층 6가지)을 계산 전에 적고 돌린 뒤, 요일이 없는 지자체를 모두 눈으로 읽어 고친 것(결과를 본 뒤의 고침):
 (가) 휴관일이 '별표'에 있다고 쓴 곳을 따로 층으로 뺌(별표 본문은 자료에 없어 요일을 모름) (나) 장에 '소장·수탁기관' 추가,
 (다) '중복' 도 겹침 꼴로 침(정읍시 잘못 잡힘) (라) 관 이름 맞대기를 가운뎃점 목록('행신ㆍ원당ㆍ…도서관')·예외 절('다만, X도서관은')까지 읽게 고침.
 A. 표본: P023 공공묶음과 같음 — index.csv 에서 기초가 '_' 로 시작하지 않고, 자치법규명에 '도서관' 이 있고 EXCL_PUBLIC·EXCL_ALL 이 없는
    조례·규칙. 그중 조례가 하나라도 있는 (광역,기초) = 지자체 206곳.
 B. 조 나누기: P023 articles() (부칙 앞, 삭제 조 제외). 조 안에서 <…>·〈…〉·[…]·〔…〕 를 지우고 줄로 나눈다. '삭제' 로 시작하는 호는 자연히 빠진다.
 C. 요일 줄을 보기 전에 지우는 글자: '월요일부터/~ 금요일(까지)' 같은 범위(RANGE), '토·일요일을 제외' 꼴(EXCEPT), '일요일이 … 겹치' 꼴(OVERLAP).
 D. 엄격판 요일 줄: 조 제목에 '휴관' 이 있고, 줄에 시각(N시, N:NN)이 없고,
    (매주|매월|매달|격주|째|번|정기휴관|정기 휴관) 뒤 30글자 안에 X요일(X=월~일)이 있는 줄.
    넓은판 요일 줄: 조 어디에든 '휴관' 이 있고, 줄에 월~금요일이 하나라도 있으며 (시각이 없거나 줄에 '휴관' 이 있음). 엄격판 줄도 다 든다.
 E0. 별표(요일 줄이 없는 지자체만): 한 줄에 '휴관' 과 '별표' 가 함께 있음 → 조례면 '별표(조례)', 아니면 규칙이면 '별표(규칙)'. 용인·하남처럼
    '별표 N(에 따른) 정기휴관일' 도 듦.
 E. 위임(요일 줄이 없는 지자체만): '휴관' 이 든 조의 문장(줄) 중
    ③가 규칙 위임: '휴관' 과 '규칙으로 정' 이 한 줄에 있음 (그런데 규칙 묶음에 요일 줄이 없음)
    ③나 장 위임 엄격: '휴관' 이 있고 '임시' 가 없는 줄에 (시장|군수|구청장|관장|소장) 뒤 25글자 안에 '정하|정한|지정|조정|변경|고시'
    ③나 넓은: 위 또는 (시장|군수|구청장|관장) 뒤 30글자 안 '인정' 이 '휴관' 이 든 조에 있음(임시휴관 재량도 듦)
 F. 층(차례대로 하나만): ①조례에 요일 줄 → ②규칙에 요일 줄 → 별표(조례) → 별표(규칙) → ③가 → ③나 → ④가 '휴관' 은 있으나 요일·위임 낱말 없음 → ④나 '휴관' 이 어디에도 없음.
 G. 표준 맞대기: LBRRY_SE=공공도서관, P044 dedup(v1d), OPER_INSTITUTION_NM·INSTT_NM 에 '교육' 이 없는 관, sig_key 로 지자체에 붙임.
    조례·규칙의 넓은판 요일 줄(엄격판을 다 담음)에서 요일 모음 O. 요일이 둘 이상인 줄은 '다만'·'단,'·'그 외'·'요일' 뒤 쉼표나 닫는 괄호에서 절로 나눈다.
    절을 [ㆍ·,、:：/()│] 와 '및' 으로 나눈 토막에서 '도서관' 뒤를 자르고 지자체 이름·시립·군립·구립을 뗀 것이 이름표.
    관 이름(같은 식으로 줄인 것)이 이름표와 똑같거나 'OO도서관' 꼴로 절 안에 들어 있으면 그 절의 요일(이름).
    없으면 도서관 이름이 하나도 없는 절의 요일(일반). 그것도 없으면 '글에 관 이름 없음'. 작은도서관만 말하는 절은 버린다.
    표준 요일 S = parse 의 매주∪일부주. 판정: S 없음/모름 → 따로, S=O 같음, 하나라도 겹침, 안 겹침.
"""
import collections, csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'lab', 'board', 'P050')
sys.argv = sys.argv[:1]
LAB = os.environ.get('LAB_DATA') or os.path.abspath(os.path.join(HERE, '..', '..'))
os.environ.setdefault('CULTURE_STANDARD', os.path.join(LAB, 'culture-standard'))
os.environ.setdefault('GOV_LIB_DATA', os.path.join(LAB, 'gov-lib-data'))
sys.path.insert(0, HERE)
import P023_조례조항 as A  # noqa: E402
from P044_둘째바퀴 import load, dedup, pop_table, count  # noqa: E402
from P044_휴관일풀기 import sig_key  # noqa: E402

DAY = '월화수목금토일'
RANGE = re.compile(r'[월화수목금토일](?:요일)?\s*(?:부터|~|∼|～|-|–|∽)\s*[월화수목금토일]요일(?:\s*까지)?')
EXCEPT = re.compile(r'(?:토요일|일요일|토\s*[ㆍ·,]\s*일요일)(?:\s*[ㆍ·,및과와]\s*일요일)?\s*(?:을|를|은|는)?\s*제외(?:한|하고|하되|한다)?')
OVERLAP = re.compile(r'(?:토요일|일요일)(?:\s*[ㆍ·,]\s*일요일)?(?:이|과|와|은|의)?[^.]{0,20}(?:겹|중복)')
TRIG = re.compile(r'(?:매주|매월|매달|격주|째|번|정기\s?휴관).{0,30}?[' + DAY + r']요일')
DAYS = re.compile(r'((?:[' + DAY + r'](?:요일)?\s*[ㆍ·,、및/]\s*)*[' + DAY + r'])요일')
CLOCK = re.compile(r'\d+\s*시(?!립)|\d\s*:\s*\d\d')
HEAD = r'(?:시장|군수|구청장|관장|소장)'
GENERIC = re.compile(r'^(?:시립|군립|구립|공공|작은|공립|통합|각|해당|모든|당해|이하|전체|스마트|분관|본관)*도서관$')


def clean(b):
    b = re.sub(r'<[^>]*>|〈[^〉]*〉|\[[^\]]*\]|〔[^〕]*〕', '', b)
    return b


def daylines(arts, wide):
    out = []
    for head, body in arts:
        body = clean(body)
        title = body.split('\n')[0]
        if '휴관' not in body or (not wide and '휴관' not in title and head != '(조 구분 없음) 전문'):
            continue
        for ln in body.split('\n')[1:]:
            s = OVERLAP.sub(' ', EXCEPT.sub(' ', RANGE.sub(' ', ln)))
            strict = '휴관' in title and not CLOCK.search(s) and TRIG.search(s)
            w = re.search(r'[월화수목금]요일', s) and (not CLOCK.search(s) or '휴관' in s)
            if strict or (wide and w):
                d = {c for m in DAYS.finditer(s) for c in re.sub('요일', '', m.group(1)) if c in DAY}
                out.append((head.strip(), ln.strip(), d))
    return out


def deleg(arts):
    ga = na = nb = has = by = False
    for head, body in arts:
        body = clean(body)
        if '휴관' not in body:
            continue
        has = True
        if re.search(HEAD + r'.{0,30}인정', body):
            nb = True
        for ln in body.split('\n')[1:]:
            if '휴관' not in ln:
                continue
            if '별표' in ln:
                by = True
            if re.search(r'규칙으로\s*(?:따로\s*|별도로\s*)?정', ln):
                ga = True
            if '임시' not in ln and re.search(HEAD + r'.{0,25}?(?:정하|정한|지정|조정|변경|고시)', ln):
                na = True
    return has, ga, na, nb or na, by


def stem(x, sgg):
    x = re.sub(r'\s', '', x)
    for g in sgg.split('+'):
        base = re.sub('[시군구]$', '', g) if len(g) > 2 else g
        x = re.sub(rf'^{base}(?=[시군구]립)|^{g}|^{base}(?!도서관)(?=[가-힣]{{2,}})', '', x)
    x = re.sub('^(시립|군립|구립|공공)', '', x)
    return re.sub('도서관.*$', '', x)


def lookup(name, sgg, lines):
    """관 이름 → (요일 모음, 찾은 길). 규칙 G."""
    me = stem(name, sgg)
    named, gen = set(), set()
    for ln in lines:
        s = OVERLAP.sub(' ', EXCEPT.sub(' ', RANGE.sub(' ', ln)))
        days = lambda t: {c for m in DAYS.finditer(t) for c in re.sub('요일', '', m.group(1)) if c in DAY}
        cl = re.split(r'다만|단,|그 외|(?<=요일)\s*[,]|\)\s*,', s) if len(days(s)) > 1 else [s]
        for c in cl:
            d = days(c)
            if not d:
                continue
            isname = '도서관' in re.sub(r'(?:^|(?<=[\s:.]))(?:작은|구립|시립|군립|공공|각|해당)?\s*도서관', '', c)
            toks = {stem(t, sgg) for t in re.split(r'[ㆍ·,、:：/()│]|및|(?<=도서관)[은과와]|\d\.|[가-하]\. ', c)} - {''}
            if me and (me in toks or me + '도서관' in re.sub(r'\s', '', c)):
                named |= d
            elif not isname and not re.search(r'작은\s?도서관', c):
                gen |= d
    return (named, '이름') if named else (gen, '일반') if gen else (set(), '이름없음')


def main():
    pools = collections.defaultdict(list)
    for r in A.load_index():
        n = r['자치법규명']
        if r['기초'].startswith('_') or A.EXCL_ALL.search(n) or '도서관' not in n or A.EXCL_PUBLIC.search(n):
            continue
        pools[(r['광역'], r['기초'])].append(r)
    units = {k: v for k, v in pools.items() if any(x['종류'] == '조례' for x in v)}
    print('공공도서관 조례 보유 지자체(P023 = 206):', len(units), '· 규칙도 있는 곳', sum(any(x['종류'] == '규칙' for x in v) for v in units.values()))
    U = {}
    for k, v in units.items():
        T = {'조례': [], '규칙': []}
        for r in v:
            a = A.articles(os.path.join(A.ORD, 'text', r['경로'] + '.md'))
            if a is None:
                print('본문 없음', r['경로']); continue
            T[r['종류']] += a
        o = dict(규칙있음=any(x['종류'] == '규칙' for x in v))
        has, ga, na, nb, _ = deleg(T['조례'] + T['규칙'])
        bc, bg = deleg(T['조례'])[4], deleg(T['규칙'])[4]
        for w in (False, True):
            c, g = daylines(T['조례'], w), daylines(T['규칙'], w)
            lab = '①조례' if c else '②규칙' if g else '별표(조례)' if bc else '별표(규칙)' if bg else '③가 규칙으로 미룸' if ga else '③나 장이 정함' if (nb if w else na) else '④가 휴관만' if has else '④나 휴관 없음'
            o['넓은' if w else '엄격'] = (lab, c, g)
        U[k] = o
    order = ['①조례', '②규칙', '별표(조례)', '별표(규칙)', '③가 규칙으로 미룸', '③나 장이 정함', '④가 휴관만', '④나 휴관 없음']
    for w in ('엄격', '넓은'):
        C = collections.Counter(o[w][0] for o in U.values())
        print(f'\n[{w}판]', {x: f'{C[x]} ({C[x] / len(U):.1%})' for x in order}, '· 조례·규칙 둘 다', sum(bool(o[w][1] and o[w][2]) for o in U.values()))
        G = collections.Counter(o[w][0] for k, o in U.items() if k[0] == '경기도')
        print('   경기:', {x: G[x] for x in order}, sum(G.values()))
    print('\n엄격→넓은 바뀐 곳:')
    for k, o in sorted(U.items()):
        if o['엄격'][0] != o['넓은'][0]:
            ex = (o['넓은'][1] or o['넓은'][2] or [('', '', '')])[0]
            print('  ', *k, o['엄격'][0], '→', o['넓은'][0], '|', ex[0], ex[1][:90])

    rows = dedup(load())
    pop = pop_table()
    _, strictM, _, big = count(rows, pop, 'v1d')
    def ukey(k):
        return sig_key({'CTPRVN_NM': k[0], 'SIGNGU_NM': k[1]})
    K = collections.defaultdict(list)
    for k in U:
        K[ukey(k)].append(k)
    print('\n같은 시군구로 묶이는 지자체 여럿:', {k: v for k, v in K.items() if len(v) > 1})
    print('\n월요일 전관 휴관(v1d 엄격)', len(strictM))
    for w in ('엄격', '넓은'):
        print(' ', w, collections.Counter('·'.join(sorted({U[u][w][0] for u in K[k]})) or '도서관 조례 없음' for k in strictM))
    print('  넓은판 요일 줄에 월이 든 곳:', sum(any('월' in x[2] for u in K[k] for x in U[u]['넓은'][1] + U[u]['넓은'][2]) for k in strictM))
    os.makedirs(OUT, exist_ok=True)
    V = collections.Counter(); perlayer = collections.defaultdict(collections.Counter); out = []
    for r in rows:
        if '교육' in r['OPER_INSTITUTION_NM'] or '교육' in r['INSTT_NM']:
            V['(교육청 관 뺌)'] += 1; continue
        us = K.get(r['_k'], [])
        us = [u for u in us if U[u]['넓은'][0][0] in '①②']
        if not us:
            V['(글에 요일 없는 지자체 뺌)'] += 1; continue
        lines = [(x[1], x[2]) for u in us for x in U[u]['넓은'][1] + U[u]['넓은'][2]]
        O, how = lookup(r['LBRRY_NM'], r['_k'][1], [x[0] for x in lines])
        S = r['_p']['매주'] | r['_p']['일부주']
        v = '글에 관 이름 없음' if not O else '표준 모름' if r['_p']['모름'] else '표준에 요일 없음' if not S else '같음' if S == O else '일부 겹침' if S & O else '안 겹침'
        V[v] += 1
        perlayer['·'.join(sorted({U[u]['넓은'][0] for u in us}))][v] += 1
        f = lambda x: ''.join(c for c in DAY if c in x)
        out.append([*r['_k'], r['LBRRY_NM'], '·'.join(sorted({U[u]['넓은'][0] for u in us})), how, f(O), f(S), v, r['REFERENCE_DATE'], ' '.join(sorted({x['시행일자'] for u in us for x in units[u]}))])
    print('\n표준 맞대기(넓은판 요일):', dict(V))
    for a, b in perlayer.items():
        print('  ', a, dict(b))
    print('안 겹침:', [(x[1], x[2], x[4], x[5], x[6]) for x in out if x[7] == '안 겹침'])
    print('찾은 길별:', collections.Counter((x[4], x[7]) for x in out))
    print('이름으로 찾은 시군구:', len({(x[0], x[1]) for x in out if x[4] == '이름'}))
    print('이름 없음:', collections.Counter(x[1] for x in out if x[4] == '이름없음'), [(x[1], x[2]) for x in out if x[4] == '이름없음'][:60])
    print('일부 겹침:', [(x[1], x[2], x[4], x[5], x[6]) for x in out if x[7] == '일부 겹침'])
    with open(os.path.join(OUT, 'P050_관별_맞대기.csv'), 'w', encoding='utf-8-sig', newline='') as fo:
        w = csv.writer(fo); w.writerow(['시도', '시군구', '관', '층_넓은', '글에서_찾은길', '글_요일', '표준_요일', '판정', '표준_기준일', '법규_시행일자']); w.writerows(out)
    with open(os.path.join(OUT, 'P050_지자체별_층.csv'), 'w', encoding='utf-8-sig', newline='') as fo:
        w = csv.writer(fo); w.writerow(['광역', '기초', '규칙있음', '층_엄격', '층_넓은', '요일_조례_넓은', '요일_규칙_넓은', '근거_조(엄격, 없으면 넓은)', '월요일전관휴관_v1d'])
        for k, o in sorted(U.items()):
            f = lambda L: ''.join(c for c in DAY if any(c in x[2] for x in L))
            e = o['엄격'] if o['엄격'][1] or o['엄격'][2] else o['넓은']
            w.writerow([*k, int(o['규칙있음']), o['엄격'][0], o['넓은'][0], f(o['넓은'][1]), f(o['넓은'][2]), ' / '.join(sorted({x[0] for x in e[1] + e[2]})), int(ukey(k) in strictM)])
    b = U[('경기도', '부천시')]
    print('\n[부천]', b['엄격'][0], b['넓은'][0]); [print('   ', x) for x in b['엄격'][2]]
    print([x[2:8] for x in out if x[1] == '부천시'])


if __name__ == '__main__':
    main()
