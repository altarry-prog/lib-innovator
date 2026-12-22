"""P073 새 책 목록 권수 못박기 · 어린이책과 일반책의 나이 · 한 관의 나간 책과 꽂힌 책.
정의: lab/board/P073/정의_1821_연구원_P073나.md
쓰는 법: python3 code/P073_어린이일반_1821_연구원_P073나.py [자료 저장소들이 있는 폴더, 기본 /home/claude]
원천은 모두 공개(culture-files '제한 없음', 총람 공공누리 1유형)."""
import csv, gzip, json, re, sys, unicodedata as U
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
B = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'


def 읽기(i):
    p = f'{B}/culture-files/data/{i}'
    R = list(csv.DictReader(gzip.open(f'{p}/latest.csv.gz', 'rt', encoding='utf-8-sig')))
    m = json.load(open(f'{p}/meta.json', encoding='utf-8-sig'))
    assert len(R) == m['건수'] and m['이용조건'] == '제한 없음', i
    return R


def 몫(a, b):
    return float((Decimal(a) * 100 / Decimal(b)).quantize(Decimal('0.1'), ROUND_HALF_UP)) if b else None


# ---- 1. 안양: 권수 못박기
비도서 = re.compile(r'[(\[](CD|CD-ROM|DVD)[)\]]', re.I)
다듬 = lambda s: re.sub(r'[\W_]', '', U.normalize('NFKC', s).lower())


def 해(s):
    m = re.search(r'(19|20)\d\d', s or '')
    return int(m[0]) if m and int(m[0]) <= 2025 else None


def 열쇠(R):
    return {(r['도서관명'].strip(), 다듬(r['도서명']), 다듬(r['출판사']), 해(r['출판연도'])) for r in R}


새 = [r for r in 읽기('3080743') if r['자료유형코드'] == 'BK' and not 비도서.search(r['도서명'])]
쓸 = lambda R: [r for r in R if 해(r['출판연도']) and 다듬(r['도서명'])]
print('[1] 못 읽는 줄', Counter(r['출판연도'] or '빈칸' for r in 새 if not 해(r['출판연도'])), '서명 빈 줄', sum(not 다듬(r['도서명']) for r in 새))
새2 = 쓸(새)
대 = 열쇠(쓸([r for r in 읽기('15078121') if not 비도서.search(r['도서명'])]))
새k = 열쇠(새2)
줄 = {}
for r in csv.DictReader(open(f'{B}/gov-lib-data/data/chongram-lib/list.csv', encoding='utf-8-sig')):
    m = re.search(r'(석수|만안|삼덕|박달|큰샘어린이|평촌|관양|비산|호계|안양어린이|벌말)도서관', r['lbrryNm'])
    if m and '안양시' in r['instAddr']:
        assert m[0] not in 줄; 줄[m[0]] = int(r['clctnBkDataCnt'])
총 = sum(줄.values()); assert len(줄) == 11
좁, 새넓 = len(대 & 새k), {k[:2] for k in 새k}
넓 = sum(k[:2] in 새넓 for k in 대)
print('권수 앞', len(새), '못박은 뒤', len(새2), '/', 총, 몫(len(새), 총), 몫(len(새2), 총), '| 대출 책', len(대), '좁은', 좁, 몫(좁, len(대)), '넓은', 넓, 몫(넓, len(대)))
# C073-11(10관) 이 이 고침으로 바뀌는지
g10 = [g for g in 줄 if g != '큰샘어린이도서관']
d, w, h = sum(k[0] in g10 for k in 대), sum(k[0] in g10 for k in 대 & 새k), sum(줄[g] for g in g10)
for t, R in (('앞', 새), ('뒤', 새2)):
    print('  C073-11 나머지 장서가 나간 몫', t, 몫(d - w, h - sum(r['도서관명'].strip() in g10 for r in R)))


# ---- 2~4. 어린이/일반
def 년(s):
    s = (s or '').strip()
    m = re.search(r'실은\s*(\d{4})(?!\d)', s)
    if m: return int(m[1])
    for x in re.findall(r'(?<!\d)\d{4}(?!\d)', s):
        if 1500 <= int(x) <= 2099: return int(x)
    m = re.search(r'단기\s*(4\d{3})(?!\d)', s)
    if m: return int(m[1]) - 2333
    if re.fullmatch(r'\d{8}', s) and 1500 <= int(s[:4]) <= 2099: return int(s[:4])


def 월평(r): return '어' if r['별치기호'] in ('아', '유', '초등', 'FJ', '오') else '일'


def 가오(r):
    if r['별치기호'] in ('아', '유', '빅', '스(아)', '아(참)') or re.search('아동|유아', r['서가']) or '어린이' in r['자료실']: return '어'
    return None if not r['자료실'] and not r['별치기호'] else '일'


def 광산(r):
    c, b = (r['청구기호'] or '').strip(), r['자료실명']
    if c.startswith('종') or '(종)' in c: return '일'
    if c.startswith(('아', '유', '그림', '특화그림', '특화큰책')) or '(아)' in c: return '어'
    return '어' if re.search('어린이|아동', b) else '일' if '종합자료실' in b else None


목록 = [('15077187', '출판년', '자료실', 월평), ('15004487', '출판년', '자료실', 가오)] + [(i, y, '자료실명', 광산) for i, y in (('15108841', '발행년도'), ('15108868', '출판연도'), ('15108875', '출판연도'))]
뺄 = re.compile('폐기|제적|분실|전자책|DVD|비도서')


def 나이(R, y, 기준):
    a = sorted(max(0, 기준 - v) for v in (년(r[y]) for r in R) if v is not None and v <= 기준 + 1)
    n = len(a); c = lambda f: 몫(sum(map(f, a)), n)
    return dict(권=len(R), 읽음=n, 가운데=a[(n - 1) // 2] if n else None, 오년안=c(lambda x: x <= 5), 십년넘=c(lambda x: x > 10), 이십넘=c(lambda x: x > 20), 원=sum(x > 10 for x in a) / n if n else None, 오원=sum(x <= 5 for x in a) / n if n else None)


def 겹침뺌(R):
    s, u = set(), []
    for r in R:
        k = r.get('등록번호')
        if k and k in s: continue
        s.add(k); u.append(r)
    return u


결 = {}
for i, y, 방, f in 목록:
    R = 읽기(i)
    if '데이터기준일자' in R[0]:
        d = Counter(r['데이터기준일자'] for r in R).most_common(1)[0][0]; 기준 = 2026 if d == '46356' else int(d[:4])
    else: 기준 = max(v for v, n in Counter(년(r[y]) for r in R).items() if v and v <= 2026 and n >= 10)
    if '소장처' in R[0]: R = [r for r in R if r['소장처'] == '가오도서관']
    R = 겹침뺌(R)
    if i == '15077187': 월 = (R, y, 기준)
    앞C03 = [r for r in R if not any(뺄.search(r.get(c) or '') for c in ('자료실', '자료실명', '서가', '자료상태'))]
    Q = [r for r in 앞C03 if not (i == '15004487' and (r['서가'] == '딸림자료' or r['별치기호'] in 'DCV' and r['별치기호']))]
    외 = lambda r: r['별치기호'] in ('FJ', 'FL') if i == '15077187' else i != '15004487' and (r['청구기호'] or '').strip().startswith(('W', '영'))
    방가름 = lambda r: '어' if re.search('어린이|아동|유아', r[방]) else '일' if re.search('종합자료실|도서정보실', r[방]) else None
    판 = {'본': (Q, f), '방 판': (Q, 방가름), '서고 뺌': ([r for r in Q if not re.search('서고|보존', r[방])], f), '외국어 뺌': ([r for r in Q if not 외(r)], f),
         'C073-03 재현': (앞C03, lambda r: '어' if re.search('어린이|아동|유아', r[방]) else '일')}
    결[i] = {t: (나이([r for r in S if g(r) == '어'], y, 기준), 나이([r for r in S if g(r) == '일'], y, 기준), sum(g(r) is None for r in S)) for t, (S, g) in 판.items()}
    결[i]['기준'] = 기준
차례 = sorted(결, key=lambda i: -(결[i]['본'][0]['원'] - 결[i]['본'][1]['원']))
for 글자, i in zip('가나다라마', 차례):
    print(f'\n[2] 관 {글자} 기준 해', 결[i]['기준'])  # 어느 관인지는 정의 4절 차례로만
    for t, v in 결[i].items():
        if t != '기준': print('  ', t, '| 어린이', {k: x for k, x in v[0].items() if k not in ('원', '오원')}, '| 일반', {k: x for k, x in v[1].items() if k not in ('원', '오원')}, '| 못 가름', v[2])
print()
for t in ('본', '방 판', '서고 뺌', '외국어 뺌', 'C073-03 재현'):
    print(t, '10년 넘음 어린이-일반(%p)', [round(100 * (결[i][t][0]['원'] - 결[i][t][1]['원']), 2) for i in 차례], '더 큰 관', [g for g, i in zip('가나다라마', 차례) if 결[i][t][0]['원'] > 결[i][t][1]['원']],
          '| 5년 안 어린이-일반(%p)', [(g, round(100 * (결[i][t][0]['오원'] - 결[i][t][1]['오원']), 2)) for g, i in zip('가나다라마', 차례)],
          '| 가운데 나이: 어린이 많음/같음/적음', Counter((결[i][t][0]['가운데'] > 결[i][t][1]['가운데']) - (결[i][t][0]['가운데'] < 결[i][t][1]['가운데']) for i in 차례))

# ---- 5. 한 관의 나간 책 / 꽂힌 책
R, y, 기준 = 월
나 = [r for r in R if r['대출상태'] == '대출중']
꽂 = [r for r in R if r['대출상태'] == '대출가능' and r['자료상태'] == '이용가능']
새서가 = ('신착도서', '새로 들어온 책')
띠 = (('0~2', 0, 2), ('3~5', 3, 5), ('6~10', 6, 10), ('11~20', 11, 20), ('21~', 21, 9999))
print('\n[5] 나감', len(나), '꽂힘', len(꽂))
for t, f in (('모두', lambda r: True), ('어린이', lambda r: 월평(r) == '어'), ('일반', lambda r: 월평(r) == '일')):
    for u, g in (('본', lambda r: True), ('새 책 서가 뺌', lambda r: r['서가'] not in 새서가)):
        o, s = [r for r in 나 if f(r) and g(r)], [r for r in 꽂 if f(r) and g(r)]
        z = lambda S, a, b: sum((v := 년(r[y])) is not None and v <= 기준 + 1 and a <= max(0, 기준 - v) <= b for r in S)
        p = lambda d: {k: d[k] for k in ('권', '가운데', '오년안', '십년넘')}
        print(t, u, '나감', p(나이(o, y, 기준)), '꽂힘', p(나이(s, y, 기준)), '| 나가 있는 몫 모두', 몫(len(o), len(o) + len(s)), {n: (몫(z(o, a, b), z(o, a, b) + z(s, a, b)), z(o, a, b), z(s, a, b)) for n, a, b in 띠})
