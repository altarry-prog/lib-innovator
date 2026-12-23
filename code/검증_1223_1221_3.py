"""검증원 3 (2026-12-23 12:21) — C125 를 주장 문장과 원천만 보고 다시 계산."""
import csv, random, re, sys, collections
from pathlib import Path
G = Path('/home/claude/gov-lib-data')
def 표본():
    r = list(csv.DictReader(open(G/'data/reading-rooms/list.csv', encoding='utf-8-sig')))
    r = [x for x in r if x['loanPsbltyBkmtrCnt'].strip() and x['loanPsbltyDayCnt'].strip()]
    r.sort(key=lambda x: (x['lclgvNm'], x['pblibNm'], x['pblibRoadNmAddr']))
    return len(r), random.Random(125).sample(r, 80)
def 폴더(x):
    시도 = x['lclgvNm'].split()[0]
    T = G/'data/ordinance/text'
    if '교육청' in x['operInstNm']: return T/시도/'_교육청'
    나머지 = x['lclgvNm'].split()[1:]
    return T/시도/(나머지[0] if 나머지 else '_본청')

# 조문을 사람이 읽은 값: 폴더 → (권수 한도, 날수 한도, 연장 날수, 조정 조항(권수, 날수), 읽은 조). None = 조문에 없음
# 같은 시군구의 표본은 모두 같은 규칙을 쓴다. 장난감·이동·기적의·작은도서관 조례의 값은 쓰지 않았다.
읽음 = {
 '강원특별자치도/고성군': (2, 7, 0, (1, 0), '시행규칙 10조 4·5항(권수만 예외 조항, 이어 빌리려면 반환 뒤 다시 신청)'),
 '강원특별자치도/삼척시': (5, 14, 0, (1, 1), '시행규칙 8조 3항·10조 1항'),
 '강원특별자치도/원주시': (6, 14, 7, (1, 0), "시행규칙 12~14조. 파일 이름에 '작은도서관' 이 들어 있음"),
 '강원특별자치도/춘천시': (6, 14, 0, (0, 0), '시행규칙 7조'),
 '경기도/고양시': (7, 14, 7, (0, 0), '시행규칙 6조'),
 '경기도/광명시': (None, None, 0, (0, 0), '없음'),
 '경기도/광주시': (None, 14, 7, (0, 1), '시행규칙 7조(권수 없음)'),
 '경기도/구리시': (5, 15, 7, (0, 0), '시행규칙 8조'),
 '경기도/김포시': (20, 14, 7, (1, 1), '시행규칙 7조(시 전체 총 20권)'),
 '경기도/남양주시': (20, 15, 0, (0, 0), '시행규칙 10조'),
 '경기도/성남시': (6, 14, 0, (1, 1), '시행규칙 5조'),
 '경기도/수원시': (7, 14, 0, (1, 1), '시행규칙 11조'),
 '경기도/안양시': (5, 14, 7, (1, 1), '시행규칙 8조'),
 '경기도/오산시': (7, 14, 7, (1, 1), '시행규칙 12조'),
 '경기도/용인시': (7, 14, 7, (0, 0), '시행규칙 4조 4항'),
 '경기도/포천시': (7, 14, 7, (1, 1), '시행규칙 9조'),
 '경기도/화성시': (7, 14, 7, (1, 0), '시행규칙 6조'),
 '경상북도/_교육청': (None, None, 0, (0, 0), '없음'),
 '경상북도/고령군': (7, 14, 0, (1, 1), '조례 11조'),
 '경상북도/영주시': (5, 14, 0, (0, 0), '시행규칙 7·8조'),
 '대구광역시/수성구': (10, 15, 0, (1, 1), '시행규칙 11조'),
 '서울특별시/강남구': (5, 14, 7, (1, 1), '시행규칙 11조'),
 '서울특별시/강북구': (5, 14, 7, (1, 1), '시행규칙 16조'),
 '서울특별시/강서구': (7, 14, 7, (1, 1), '시행규칙 6조'),
 '서울특별시/광진구': (10, 21, 0, (1, 1), '시행규칙 6조'),
 '서울특별시/구로구': (5, 14, 7, (1, 1), '시행규칙 11조'),
 '서울특별시/마포구': (None, 14, 0, (0, 1), '시행규칙 5조(권수는 관장이 정함)'),
 '서울특별시/양천구': (None, None, 0, (0, 0), '없음'),
 '서울특별시/중랑구': (20, 14, 0, (1, 1), '시행규칙 8조'),
 '인천광역시/연수구': (5, 15, 7, (1, 0), '시행규칙 8조'),
 '전라남도/순천시': (20, 14, 0, (1, 1), '시립도서관 시행규칙 7조'),
 '전라남도/여수시': (5, 14, 7, (0, 1), '시행규칙 11조'),
 '전북특별자치도/군산시': (5, 14, 7, (0, 0), '시행규칙 7조'),
 '전북특별자치도/김제시': (5, 15, 7, (0, 0), '시행규칙 5·6조'),
 '전북특별자치도/완주군': (5, 10, 10, (0, 0), '시행규칙 5조'),
 '전북특별자치도/익산시': (5, 14, 7, (0, 0), '조례 12조 3항'),
 '전북특별자치도/전주시': (None, None, 0, (0, 0), '없음'),
 '충청남도/공주시': (10, 14, 7, (0, 0), '시행규칙 6조'),
 '충청남도/당진시': (10, 14, 7, (0, 0), '새 시행규칙(2026-12-10) 7조. 옛 시행규칙(2023-11-15)도 폴더에 있고 5권'),
 '충청북도/진천군': (5, 10, 10, (1, 1), '시행규칙 14조'),
 '충청북도/청주시': (10, 15, 7, (1, 1), '시립도서관 시행규칙 13·17조'),
}
def 칸(v, 한도, 연장, 조정):
    if 한도 is None: return '없음'
    if v == 한도: return '같음'
    if v < 한도: return '적음'
    if 연장 and v == 한도 + 연장: return '연장'
    return '조정' if 조정 else '넘음'
순서 = ['넘음', '조정', '연장', '적음', '같음']
def 합침(a, b):
    if a == b == '없음': return '없음'
    return min((x for x in (a, b) if x != '없음'), key=순서.index)
def 큰(x): return '맞음' if x in ('조정', '연장', '적음', '같음') else ('다름' if x == '넘음' else '없음')
def 쉬운(x, 장난감빼기=False):
    """C125-02 문장 그대로."""
    작은 = '작은' in x['pblibTypeNm'] or '작은도서관' in x['pblibNm']
    수 = {'권': set(), '일': set()}
    for p in sorted(폴더(x).rglob('*.md')):
        n = p.name
        if '도서관' not in n or '학교' in n or ('작은도서관' in n and not 작은): continue
        if 장난감빼기 and '장난감' in n: continue
        t = p.read_text(encoding='utf-8')
        for d in re.split(r'(?m)^(?=[#\s]*제\s*\d+조)', t):
            if '대출' not in d: continue
            수['권'] |= {int(a) for a in re.findall(r'(\d+)\s?(?:권|책|점)', d)}
            수['일'] |= {int(a) for a in re.findall(r'(\d+)\s?일', d)}
    def f(v, s): return '없음' if not s else ('맞음' if v in s else '다름')
    a, b = f(int(x['loanPsbltyBkmtrCnt']), 수['권']), f(int(x['loanPsbltyDayCnt']), 수['일'])
    c = '다름' if '다름' in (a, b) else ('없음' if a == b == '없음' else '맞음')
    return c, a, b
def main():
    n, s = 표본(); C = collections.Counter
    세, 답, 쉬, 줄 = C(), [], [], []
    for x in s:
        k = str(폴더(x).relative_to(G/'data/ordinance/text')); q, d, e, j, 조 = 읽음[k]
        r = 합침(칸(int(x['loanPsbltyBkmtrCnt']), q, 0, j[0]), 칸(int(x['loanPsbltyDayCnt']), d, e, j[1]))
        z = 쉬운(x); 답.append(큰(r)); 쉬.append(z[0]); 줄.append((k, x['pblibNm'], r, z))
    세 = C(l[2] for l in 줄)
    print('다 찬 줄', n, '표본', len(s)); print('갈래', C(답), dict(세))
    a = 0
    for g in ('넘음', '조정', '연장', '적음'):
        a += 세[g]; print(' 넓힘', g, a, dict(C(l[0] for l in 줄 if l[2] == g)))
    print('쉬운 방법', C(쉬), '장난감 빼면', C(쉬운(x, True)[0] for x in s))
    print('내 정답과 같은 곳', sum(p == q for p, q in zip(답, 쉬)))
    for 이름, 빼 in (("원주 2곳", lambda l: '원주' in l[0]), ('작은도서관 유형 2곳', lambda l: l[1] in ('수정중앙', '역삼2동작은도서관'))):
        답2 = ['없음' if 빼(l) else p for l, p in zip(줄, 답)]
        print(f' {이름}을 조문에 없음으로 보면', C(답2), '쉬운 방법 맞힘', sum(p == q for p, q in zip(답2, 쉬)))
    for l, p in zip(줄, 답):
        if p != l[3][0]: print('   갈림', l[0], l[1], '정답', p, l[2], '쉬운', l[3])
# ---- C128 (보령 자원봉사 신청, culture-files HEAD 92da718 에서 읽음) ----
def P128(경로='/tmp/p128/latest.csv.gz'):
    import gzip, datetime as D
    r = list(csv.DictReader(gzip.open(경로, 'rt', encoding='utf-8-sig')))
    관들 = ['중앙도서관', '죽정도서관']
    있 = {(x['도서관구분'].strip(), D.date.fromisoformat(x['신청일'].strip())) for x in r}
    print('줄', len(r), collections.Counter(x['도서관구분'] for x in r))
    f = lambda s: {D.date(2019, *map(int, a.split('/'))) for a in s.split()}
    쉬는 = f('1/1 2/4 2/5 2/6 3/1 5/5 5/6 6/6 8/15 9/12 9/13 9/14 10/3 10/9 12/25')
    날 = [D.date(2019, 1, 1) + D.timedelta(i) for i in range(365)]
    여 = {}
    for g in 관들:
        c = collections.Counter(d.weekday() for d in 날 if d.month < 7 and (g, d) in 있)
        print(g, '상반기 요일(월~일) 줄 있는 날', [c[i] for i in range(7)])
        여[g] = [d for d in 날 if d not in 쉬는 and c[d.weekday()] >= 3]
    하 = [(g, d) for g in 관들 for d in 여[g] if d.month >= 7]
    빈 = {t for t in 하 if t not in 있}
    print('여는 날', len(하), '빈 날', len(빈), f'{len(빈)/len(하):.1%}', [(g, sum(t[0] == g for t in 하), sum(t[0] == g for t in 빈)) for g in 관들])
    def 과거(g, d): return [(g, e) not in 있 for e in 여[g] if e.weekday() == d.weekday() and e < d.replace(day=1)]
    법 = {'요일 몫': lambda g, d: sum(과거(g, d)) / len(과거(g, d)), '최근 여덟 번': lambda g, d: sum(과거(g, d)[-8:]), '주중 먼저': lambda g, d: int(d.weekday() < 5)}
    k = round(len(하) * .2)
    def 짚기(m, 씨):
        R = random.Random(씨); z = sorted(((-m(*t), R.random(), t) for t in 하))
        return sum(t in 빈 for *_, t in z[:k])
    for n, m in 법.items():
        v = {t: m(*t) for t in 하}; q = lambda g, d: v[(g, d)]
        a = sorted(짚기(q, s) for s in range(1000))
        print(n, k, '중', 짚기(q, 20261223), '씨앗 0~999 가운데 95%', a[25], a[974])

if __name__ == '__main__':
    main()
    if len(sys.argv) > 1: P128(sys.argv[1])
