#!/usr/bin/env python3
"""P073 C073-01~06 검증(검증원 6). 정의_1621_가.md / _나.md 만 보고 따로 짬. 원천은 모두 공개.
돌리면 관별 값을 찍으니 Actions 에서 돌리지 말 것.
쓰는 법: python3 검증_P073_1621_검증원6.py <culture-files> <gov-lib-data> [나|가]"""
import csv, gzip, re, sys, unicodedata
from collections import Counter, defaultdict
CF, GL = sys.argv[1], sys.argv[2]
무엇 = sys.argv[3] if len(sys.argv) > 3 else '나가'

def 읽기(n):
    with gzip.open(f'{CF}/data/{n}/latest.csv.gz', 'rt', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))
총람 = list(csv.DictReader(open(f'{GL}/data/chongram-lib/list.csv', encoding='utf-8-sig')))
def 하나(이름, 주소, 칸):
    r = [x for x in 총람 if x['lbrryNm'].strip() == 이름 and 주소 in x['instAddr']]
    assert len(r) == 1, (이름, 주소, len(r))
    return int(r[0][칸])
def 아래중앙(v):
    v = sorted(v); return v[(len(v) - 1) // 2]
def 가운데(v):
    v = sorted(v); n = len(v); return (v[(n - 1) // 2] + v[n // 2]) / 2

def 나():
    rows = 읽기('15078121')
    이름 = {'석수도서관': '안양시석수도서관', '만안도서관': '안양시만안도서관', '삼덕도서관': '안양시립삼덕도서관',
          '박달도서관': '안양시박달도서관', '벌말도서관': '안양시벌말도서관', '평촌도서관': '안양시평촌도서관',
          '호계도서관': '안양시호계도서관', '관양도서관': '안양시립관양도서관', '비산도서관': '안양시립비산도서관',
          '안양어린이도서관': '안양어린이도서관', '큰샘어린이도서관': '안양시립큰샘어린이도서관'}
    칸 = ('도서명', '저자', '출판사', '출판연도')
    관줄 = defaultdict(list)
    for r in rows: 관줄[r['도서관명'].strip()].append(r)
    합 = 0; 붙임 = lambda s: re.sub(r'\s+', '', unicodedata.normalize('NFKC', s))
    for g, rr in 관줄.items():
        c = Counter(tuple(r[k] for k in 칸) for r in rr); c2 = Counter(tuple(붙임(r[k]) for k in 칸) for r in rr)
        u = 하나(이름[g], '안양', 'utlzBkCnt'); 합 += u
        print(g, '줄', len(rr), '서로 다른', len(c), '최다', max(c.values()), '빈칸 없애면 서로 다른', len(c2), '최다', max(c2.values()), '몫', round(100 * len(rr) / u, 2))
    print('합', len(rows), round(100 * len(rows) / 합, 2))
    cd = re.compile(r'[(\[](CD|CD-ROM|DVD)[)\]]', re.I)
    nz = lambda s: re.sub(r'\s+', '', unicodedata.normalize('NFKC', s))
    def 나이(s):
        m = re.search(r'(19|20)\d\d', s)
        return None if not m or int(m[0]) > 2025 else 2025 - int(m[0])
    def 몫(v, 표):
        못 = sum(a is None for a in v); w = [a for a in v if a is not None]; n = len(w)
        p = lambda f: round(100 * sum(map(f, w)) / n, 2)
        print(표, '온', len(v), '못읽음', 못, '읽음', n, '가운데', 아래중앙(w), '0~5', p(lambda a: a <= 5), '6~10', p(lambda a: 6 <= a <= 10),
              '11~20', p(lambda a: 11 <= a <= 20), '21+', p(lambda a: a > 20), '11+', p(lambda a: a > 10))
        return 100 * sum(a > 10 for a in w) / n
    print('CD·DVD 줄', sum(bool(cd.search(r['도서명'])) for r in rows))
    책 = {}; 줄 = []
    for r in rows:
        if cd.search(r['도서명']): continue
        g = r['도서관명'].strip()
        책.setdefault((g,) + tuple(nz(r[k]) for k in 칸), 나이(r['출판연도'])); 줄.append((g, 나이(r['출판연도'])))
    몫(list(책.values()), '책'); 몫([a for _, a in 줄], '줄')
    v = [몫([a for k, a in 책.items() if k[0] == g], '  ' + g) for g in 관줄]
    print('관별 11+', min(v), 가운데(v), max(v))
    두 = ('비산도서관', '호계도서관')
    몫([a for k, a in 책.items() if k[0] in 두], '비산·호계 책'); 몫([a for g, a in 줄 if g in 두], '비산·호계 줄')
    for 뜻 in ('글자 그대로', '열쇠(NFKC)'):
        f = (lambda s: s) if 뜻 == '글자 그대로' else nz
        c = Counter((g,) + tuple(f(r[k]) for k in 칸) for g in 두 for r in 관줄[g] if not cd.search(r['도서명']))
        for 말, lo, hi in (('1', 1, 1), ('2', 2, 2), ('3~4', 3, 4), ('5+', 5, 10**9)):
            몫([나이(k[4]) for k, n in c.items() if lo <= n <= hi], f'되풀이[{뜻}] {말}')


# 번호: (관 칸 또는 고정 이름, 주소 말, {파일 속 이름: 총람 이름}, 시군구)
이음 = {
 '15091295': ('관리도서관', '평창', {'진부도서관': '평창군립진부도서관', '대화도서관': '평창군립대화도서관', '봉평도서관': '평창군립봉평도서관', '대관령도서관': '평창군립대관령도서관'}),
 '15004487': ('소장처', '대전광역시 동구', {'가오도서관': '대전광역시 동구 가오도서관'}),
 '15048957': (None, '통영', '통영시립충무도서관'), '15048958': (None, '통영', '꿈이랑도서관'),
 '15048959': (None, '통영', '통영시립도서관'), '15048960': (None, '통영', '통영시립욕지도서관'),
 '15050454': ('도서관명', '안동', {k: k for k in ('안동시립웅부도서관', '안동시립중앙도서관', '안동시립어린이도서관')}),
 '15053055': (None, '서산', '서산시립도서관'),
 '15061579': ('소장도서관', '대구광역시 남구', {'이천어울림도서관': '이천 어울림 도서관', '대명어울림도서관': '대명어울림도서관'}),
 '15077187': (None, '대전광역시 서구', '월평도서관'),
 '15086772': ('분관', '예산', {'삽교공공도서관': '삽교공공도서관', '예산군립도서관': '예산군립도서관'}),
 '15088655': ('도서관명', '수영구', {k: k for k in ('수영구도서관', '망미도서관', '수영구어린이도서관')}),
 '15104073': (None, '밀양', '밀양시립도서관'), '15104074': (None, '밀양', '밀양시립영어도서관'),
 '15108839': (None, '광산구', '운남어린이도서관'), '15108841': (None, '광산구', '이야기꽃도서관'),
 '15108868': (None, '광산구', '장덕도서관'), '15108875': (None, '광산구', '첨단도서관'),
 '15112366': (None, '동대문구', '용두어린이영어도서관'), '15112422': (None, '양천구', '영어특성화도서관'),
 '15116828': ('소장처', '김해', {'장유도서관': '장유도서관'}), '3059716': (None, '대전광역시 서구', '둔산도서관'),
 '3059726': (None, '대전광역시 서구', '서구어린이도서관'), '3062732': (None, '청양', '정산도서관')}
거를칸 = {'자료실', '자료실명', '서가', '배가상태', '자료상태'}
거를말 = re.compile('폐기|제적|분실|전자책|DVD|비도서')

def 발행년(s, 기준):
    s = s or ''
    m = re.search(r'실은\s*(\d{4})', s)
    if m: y = int(m[1])
    else:
        w = [int(x) for x in re.findall(r'(?<!\d)\d{4}(?!\d)', s) if 1500 <= int(x) <= 2099]
        if w: y = w[0]
        elif (m := re.search(r'단기\s*(4\d{3})', s)): y = int(m[1]) - 2333
        elif re.fullmatch(r'\s*\d{8}\s*', s) and 1500 <= int(s.strip()[:4]) <= 2099: y = int(s.strip()[:4])
        else: return None
    return None if 기준 and y > 기준 + 1 else y

def 가():
    관 = []
    for n, (칸, 주소, 이름) in 이음.items():
        rows = 읽기(n); k0 = list(rows[0])
        등 = next((k for k in k0 if k == '등록번호'), None)
        년 = next(k for k in k0 if re.match('발행년|발행연|출판년|출판연', k))
        일 = next((k for k in k0 if k.replace(' ', '') == '데이터기준일자'), None)
        방 = next((k for k in k0 if k in ('자료실', '자료실명')), None)
        거 = [k for k in k0 if k in 거를칸]
        c = Counter(발행년(r[년], None) for r in rows)
        새 = max(y for y, m in c.items() if y and y <= 2026 and m >= 10)
        if 일:
            d = Counter(r[일] for r in rows).most_common(1)[0][0]
            기준 = 2026 if d == '46356' else int(d[:4])
        else: 기준 = 새
        묶 = defaultdict(list); 본 = set()
        for r in rows:
            g = 이름 if 칸 is None else 이름.get(r[칸].strip())
            if not g: continue
            if 등 and r[등].strip():
                if (g, r[등].strip()) in 본: continue
                본.add((g, r[등].strip()))
            묶[g].append(r)
        for g, rr in 묶.items():
            남 = [r for r in rr if not any(거를말.search(r[k] or '') for k in 거)]
            q = 하나(g, 주소, 'clctnBkDataCnt')
            관.append(dict(n=n, g=g, 구=주소, 그대로=len(rr) / q, 비=len(남) / q, 줄=남, 년=년, 방=방, 기준=기준))
    def 가름(v): return [sum(.8 <= x <= 1.2 for x in v), sum(x < .8 for x in v), sum(x > 1.2 for x in v)]
    print('관', len(관), '거른 판(전체/일부/큼)', 가름([x['비'] for x in 관]), '그대로 판', 가름([x['그대로'] for x in 관]))
    for x in sorted(관, key=lambda x: x['비']): print('  ', x['n'], x['g'], round(x['비'], 3), '그대로', round(x['그대로'], 3), '기준 해', x['기준'])
    온 = [x for x in 관 if .8 <= x['비'] <= 1.2]
    b = [x['비'] for x in 온]
    print('전체', len(온), '목록', len({x['n'] for x in 온}), '시군구', len({x['구'] for x in 온}), '비', min(b), 가운데(b), max(b), '0.9~1.1', sum(.9 <= t <= 1.1 for t in b))
    def 셈(rr, x):
        a = [발행년(r[x['년']], x['기준']) for r in rr]
        w = [max(0, x['기준'] - y) for y in a if y is not None]
        return 아래중앙(w), 100 * sum(t > 10 for t in w) / len(w), 100 * sum(t > 20 for t in w) / len(w), 100 * (len(a) - len(w)) / len(a)
    for x in 온: x['셈'] = 셈(x['줄'], x)
    for 말, vv in (('27관', 온), ('0.9~1.1', [x for x in 온 if .9 <= x['비'] <= 1.1])):
        for i, m in enumerate(('가운데 나이', '10년 넘음', '20년 넘음', '못 읽음')):
            v = [x['셈'][i] for x in vv]; print(말, len(vv), m, round(min(v), 3), round(가운데(v), 3), round(max(v), 3))
    짝 = []
    for x in 온:
        if not x['방']: continue
        아 = [r for r in x['줄'] if re.search('어린이|아동|유아', r[x['방']])]
        # 관 이름이 자료실 이름 앞에 붙은 것([수영구어린이])을 떼고 보는 판
        아2 = [r for r in x['줄'] if re.search('어린이|아동|유아', re.sub(r'^\[[^\]]*\]', '', r[x['방']]))]
        남 = len(x['줄']) - len(아)
        print('  방', x['n'], x['g'], '어린이', len(아), '(머리말 떼면', len(아2), ') 그 밖', 남)
        if min(len(아), 남) < 1000: continue
        i = {id(r) for r in 아}
        a, b = 셈(아, x), 셈([r for r in x['줄'] if id(r) not in i], x); 짝.append((a, b)); print('     10+', round(a[1], 1), round(b[1], 1), '20+', round(a[2], 1), round(b[2], 1))
    print('짝', len(짝), '10년 넘음 어린이 큼', sum(a[1] > b[1] for a, b in 짝), '20년', sum(a[2] > b[2] for a, b in 짝),
          '가운데', 가운데([a[1] for a, _ in 짝]), 가운데([b[1] for _, b in 짝]))

if '나' in 무엇: 나()
if '가' in 무엇: 가()
