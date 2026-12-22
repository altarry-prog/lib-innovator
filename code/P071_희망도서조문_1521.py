#!/usr/bin/env python3
"""P071(나) 자치법규의 희망도서 조문 — lab/board/P071/정의_1521_나.md 를 옮긴 것.
쓰는 법: python3 code/P071_희망도서조문_1521.py [저장소들이 있는 폴더] [--read]"""
import csv, os, random, re, sys
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A = [a for a in sys.argv[1:] if not a.startswith('--')]; READ = '--read' in sys.argv
G = os.path.join(A[0] if A else os.path.join(HERE, '..', '..'), 'gov-lib-data')
sys.argv = [sys.argv[0], G, '.']
import P023_204판_0821 as Q  # noqa: E402
M = Q.M
W = re.compile(r'희망\s*(?:도서(?!관)|자료)|(?:비치|구입)\s*희망|(?:도서|자료)\s*구입을\s*희망|비치를\s*요청|비치해\s*줄\s*것')
ASK = re.compile(r'(?:신청할|신청을\s*받을|요청할|요구할)\s*수\s*있')
CUT = re.compile(r'제외할\s*수\s*있|제외한다|제외된다|제한할\s*수\s*있|신청할\s*수\s*없')
YEAR = re.compile(r'(?:출판된\s*지|기준으로)\s*(\d+)년')
CAT = {'이미 소장': r'이미\s*소장|소장ㆍ구입|소장되어\s*있지\s*않은|소장하고\s*있지\s*않은', '비슷한 자료': r'유사\s*자료', '구입·정리 중': r'구입\s*중|정리\s*중',
       '품절·절판': '품절|절판', '발행 연수': YEAR.pattern, '옛 판': '구판', '비싼 책': '고가', '전집·여러 권': '전집|다권본',
       '수험서·문제집·참고서': '수험서|문제집|참고서|참고자료', '교재·전공': '대학교재|교과서|전공도서|전문도서|전문서적', '장르소설': '판타지|로맨스|무협',
       '만화': '만화', '잡지·연속간행물': '연속간행물|잡지', '꼴이 다른 책': r'비도서|팝업북|스프링|소책자|문고판|단행본에\s*한', '영리·정치·종교': '영리|정치',
       '풍속·유해': '미풍양속|유해', '그 밖에 맞지 않음': '부적합|부적당|적합하지'}
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>|\[[^\]]*\]', '', s)).strip()
key = lambda g, s: (Q.GJ if g in ('전라남도', '광주광역시') else g, s)
lib = lambda n: '도서관' in n.replace(' ', '')


def text():
    for r in csv.DictReader(open(G + '/data/ordinance/index.csv', encoding='utf-8-sig')):
        if r['종류'] not in ('조례', '규칙') or not lib(r['자치법규명']): continue
        t = M.strip_front(open(G + '/data/ordinance/text/' + r['경로'] + '.md', encoding='utf-8').read())
        for no, ti, bd in M.split_articles(t): yield key(r['광역'], r['기초']), r['종류'], r['자치법규명'], no, ti, clean(bd)


def table():
    R = list(csv.DictReader(open(G + '/data/collection_policy/ordinance_articles.csv', encoding='utf-8-sig')))
    h = [r for r in R if '희망' in r['본문']]
    print('표 줄', len(R), "| '희망' 든 줄", len(h), '| 그중 도서관 법규', sum(lib(r['자치법규명']) for r in h), '| W 에 걸림', sum(bool(W.search(r['조제목'] + ' ' + r['본문'])) for r in h))
    for r in R:
        p = r['지자체'].split()
        if r['종류'] in ('조례', '규칙') and lib(r['자치법규명']): yield key(p[0], p[1] if len(p) > 1 else '_본청'), r['종류'], r['자치법규명'], r['조'], r['조제목'], clean(r['본문'])


def use(ti, bd):
    if ASK.search(bd): return '신청'
    return '선정' if '우선' in ti + bd else '그 밖'


def judge(src, den, name):
    S = defaultdict(lambda: defaultdict(set)); miss = []; arts = 0
    for k, kind, nm, no, ti, bd in src:
        if k in Q.GONE: continue
        if not k[1].startswith('_'): S['읽은 곳'][k].add((k, nm))
        full = ti + ' ' + bd
        if not W.search(full):
            if re.search('신청|요청|요구|추천', full) and re.search('구입|구매|비치', full): miss.append((k, nm, no, ti, bd))
            continue
        u = use(ti, bd); arts += 1; it = (k, nm); S['조문'][k].add(it); S[u + ' 조'][k].add(it); tag = ''
        S['법규 종류 ' + kind][k].add(it)
        if not M.NAME_OUT.search(nm.replace(' ', '')): S['이름 거른 판'][k].add(it)
        if u == '신청':
            if CUT.search(bd):
                tag = '목록형'
                for c, p in CAT.items():
                    if re.search(p, bd): S['갈래 ' + c][k].add(it)
                for m in list(YEAR.finditer(bd))[:1]: S['연수 ' + m[1]][k].add(it)
                e = re.search(r'\((?:컴퓨터)[^)]*?(\d+)년\)', bd)
                if e: S['분야 예외 ' + e[1] + '년'][k].add(it)
                m = re.search(r'(\d+)만\s*원', bd)
                if m: S['금액 ' + m[1] + '만원'][k].add(it)
            elif re.search(r'소장하고\s*있지\s*않은|단행본', bd): tag = '대상만 좁힘'
            m = re.search(r'월[^.]{0,8}?(\d+)권', bd)
            if m: S['권수 월 ' + m[1]][k].add(it)
            elif '일정 수량' in bd: S['권수 맡김'][k].add(it)
        elif u == '선정' and any(W.search(s) and re.search('어긋나|어긋날', s) and '제외' in s for s in re.split(r'(?<=다\.)', bd)): tag = '목적형'
        if tag: S[tag][k].add(it)
        elif '제외' in bd: S["'제외' 글자만 있음(기준 아님)"][k].add(it)
        if READ: print('  ', name, k, kind, nm, no, ti, '|', u, '|', tag)
    print(f'== {name}: 걸린 조(본청 포함) {arts} | 값은 시군구 전체 / [204곳 안]')
    print('  목적형 광역', dict(Counter(k[0] for k in S['목적형'])), '| 부천 읽음', len(S['읽은 곳'].get(('경기도', '부천시'), ())), '부천 희망도서 조문', ('경기도', '부천시') in S['조문'])
    S['제외 기준(목록+목적)'] = {**S['목록형'], **S['목적형']}
    for x in sorted(S):
        c = {k: v for k, v in S[x].items() if not k[1].startswith('_')}
        print(f'  {x}: {len(c)}곳 / {len(set().union(*c.values())) if c else 0}건 | [{sum(k in den for k in c)}] | 경기 {sum(k[0]=="경기도" for k in c)} | 본청 {len(S[x]) - len(c)}')
    return S, miss


def main():
    den, _ = Q.load(True)
    T, miss = judge(text(), den, '본계산'); C, _ = judge(table(), den, '맞대기 표')
    for x in ('조문', '목록형', '목적형'): print('차이', x, '본계산만', sorted(k[1] for k in set(T[x]) - set(C[x])), '표에만', sorted(k[1] for k in set(C[x]) - set(T[x])))
    print('목록형·목적형 겹침', len(set(T['목록형']) & set(T['목적형'])))
    print('안 걸린 조 중 신청+구입 낱말', len(miss))
    if READ:
        for m in random.Random(71).sample(sorted(miss), min(20, len(miss))):
            i = re.search('구입|구매|비치', m[4]); i = i.start() if i else 0
            print('  놓침?', m[0][1], m[1], m[2], m[3], '|', m[4][max(0, i - 70):i + 90])


if __name__ == '__main__':
    main()
