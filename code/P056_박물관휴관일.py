r"""P056 — 박물관·미술관 표준데이터: 시군구 열쇠, 겹친 줄 규칙 M, 휴관일(RSTDE_INFO) 풀기 규칙.

쓰는 법: from P056_박물관휴관일 import load_museum, dedup_M, parse_m
시군구 열쇠: 주소 G = RDNMADR(빈칸이면 LNMADR)의 앞 두 마디. 붙어 쓴 '강원특별자치도양구군'·'충청남도서산시…'·'종로구송월길' 은 시도·시군구 뒤에서 뗀다.
  전라북도→전북특별자치도, 세종특별시·세종특별자치시→(세종특별자치시, ''). 나머지는 P044 sig_key 그대로.
겹친 줄 규칙 M (차례대로, 묶음마다 REFERENCE_DATE 가 가장 늦은 줄 하나, 같으면 파일에서 먼저 나온 줄):
 1) (시군구, 이름) 같음. 이름 = FCLTY_NM 에서 빈칸을 모두 지운 것.
 2) (시군구, 주소 끝 두 마디, 줄인 이름) 같음. 주소 끝 = G 의 첫 '(' 앞 글자의 끝 두 마디. 줄인 이름 = 이름에서 괄호 묶음과 한글·영문·숫자 아닌 글자를 지운 것.
휴관일 풀기: parse_m() 머리글.
"""
import csv, gzip, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from P044_휴관일풀기 import sig_key  # noqa: E402

CS = os.environ.get('CULTURE_STANDARD', os.path.join(HERE, '..', '..', 'culture-standard'))
MUSEUM = os.path.join(CS, 'data/museum/latest.csv.gz')


def addr(r):
    return r['RDNMADR'].strip() or r['LNMADR'].strip()


def mkey(r):
    a = re.sub(r'^(강원특별자치도|충청남도)(?=\S)', r'\1 ', addr(r))
    m = re.match(r'충청남도 (서산시)', a)
    t = a.split()
    sd, sg = t[0], (m.group(1) if m else t[1])
    if sd.startswith('세종'):
        return sig_key({'CTPRVN_NM': '세종특별자치시', 'SIGNGU_NM': '없음'})
    sg = '종로구' if sg == '종로구송월길' else sg
    sd = {'전라북도': '전북특별자치도', '강원도': '강원특별자치도'}.get(sd, sd)
    return sig_key({'CTPRVN_NM': sd, 'SIGNGU_NM': sg})


def mname(r):
    return re.sub(r'\s', '', r['FCLTY_NM'])


def load_museum():
    rows = list(csv.DictReader(gzip.open(MUSEUM, 'rt', encoding='utf-8-sig')))
    for i, r in enumerate(rows):
        r['_i'], r['_k'] = i, mkey(r)
    return rows


def dedup_M(rows):
    def keep(rs, f):
        best = {}
        for r in rs:
            k = (r['_k'],) + f(r)
            if k not in best or r['REFERENCE_DATE'] > best[k]['REFERENCE_DATE']:
                best[k] = r
        return sorted(best.values(), key=lambda r: r['_i'])
    a = keep(rows, lambda r: (mname(r),))
    b = keep(a, lambda r: (' '.join(addr(r).split('(')[0].split()[-2:]), re.sub(r'\([^)]*\)|[^가-힣A-Za-z0-9]', '', mname(r))))
    return a, b


ORDW = r'(?:첫|둘|셋|넷|다섯)(?:번)?째?|세째|네째|마지막|격주|[1-5]\s*(?=주|[·.,]\s*[1-5]\s*주)'
ORD = re.compile(ORDW)
DAY = re.compile(r'([월화수목금토일])요일|(?:(?<![가-힣0-9])|(?<=매주))([월화수목금토일])(?![가-힣])')
WEEK = '월화수목금토일'


def parse_m(s):
    """휴관일 글 → {'매주': 요일 집합, '일부주': 요일 집합, '모름': 참/거짓}.

    1. 다듬은 글이 다음이면 모름: 빈칸, '-', '변동', '평일', 또는 '휴관중'·'휴관 중'·'전시마다'·'전시별'·'부정기적'·'요일+제외 꼴(○ 제외)' 이 있음,
       또는 글 전체가 '임시휴관'·'장기휴관'·'휴관'.
    2. 괄호 묶음: 속에 든 것이 '첫째·셋째 주' 같은 몇째 주 표시뿐이면 앞 요일을 '일부주' 로 바꾸고, 그 밖의 괄호는 지운다. 짝 없는 괄호 글자는 빈칸.
    3. 지우는 글: '요일을 제외한'·날짜(N월 N일, N월N일, N.N, N/N)·'N월'(달)·'N일'·'다음날' 뒤 꼬리는 두고,
       '월요일이 (공)휴일…' 부터 그 마디 끝까지(대신 쉬는 날 풀이), '토요일은 예약자…'·'토요일 개관'·'토요일 13:00 이후'(일부만 쉼), '주말'→'토+일'.
    4. '화~일' 처럼 이은 요일은 펼친다. '수목' 처럼 요일 글자만 붙은 마디도 펼친다.
    5. + , · / 및 과 와 로 나눈 마디마다 요일(‘○요일’ 또는 홀로 선 한 글자, '매주' 바로 뒤)을 찾는다.
       마디에 몇째 주 표시(첫·둘·셋·넷·다섯·마지막·격주·N주)가 있으면 일부주, '동계…기간은 ○요일' 도 일부주, 아니면 매주.
    6. 같은 요일이 둘 다면 매주. 요일이 없으면 '요일 휴관 없음'(월요일에 연다).
    """
    raw = (s or '').strip()
    out = {'매주': set(), '일부주': set(), '모름': False}
    if raw in ('', '-', '변동', '평일', '임시휴관', '장기휴관', '휴관') or re.search(r'휴관\s*중|전시마다|전시별|부정기적|^[월화수목금토일](요일)?\s*제외', raw):
        out['모름'] = True
        return out
    t = raw.replace('주말', '토+일')

    def par(m):
        x = m.group(1)
        return '＃' if ORD.search(x) and not re.sub(ORDW + r'|매월|주|째|[\s+,·]', '', x) else ' '
    t = re.sub(r'\(([^)]*)\)', par, t)
    t = re.sub(r'「[^」]*」|[()*]', ' ', t)
    t = re.sub(r'[월화수목금토일]요일을?\s*제외한', ' ', t)
    t = re.sub(r'\d+\s*월\s*\d+\s*일', ' ', t)
    t = re.sub(r'\d+\s*[./]\s*\d+\.?', ' ', t)
    t = re.sub(r'\d+\s*월|\d+\s*일', ' ', t)
    t = re.sub(r'[월화수목금토일]요일이\s*(?:공휴일|휴일)[^+,]*', ' ', t)
    t = re.sub(r'국가공휴일과\s*월요일이[^+,]*', ' ', t)
    t = re.sub(r'토요일은\s*예약자[^+,]*|토요일\s*개관|토요일\s*13:00\s*이후', ' ', t)
    t = re.sub(r'([월화수목금토일])(?:요일)?\s*~\s*([월화수목금토일])(?:요일)?',
               lambda m: '+'.join(WEEK[WEEK.index(m.group(1)):WEEK.index(m.group(2)) + 1]) if WEEK.index(m.group(1)) < WEEK.index(m.group(2)) else m.group(0), t)
    for seg in re.split(r'[+,，、/·ㆍ]|및|과\s|와\s', t):
        x = seg.strip()
        days = list(x) if re.fullmatch(r'[월화수목금토일]{2,}', x) else [a or b for a, b in DAY.findall(re.sub('＃', ' ', x))]
        part = '＃' in x or ORD.search(x) or re.search(r'기간은', x)
        out['일부주' if part else '매주'].update(days)
    out['일부주'] -= out['매주']
    return out


def show(p):
    j = lambda q: ''.join(d for d in WEEK if d in q)
    return '모름' if p['모름'] else (j(p['매주']) or '-') + ('/일부' + j(p['일부주']) if p['일부주'] else '')
