#!/usr/bin/env python3
"""C071-07~09 독립 재계산(검증원 4). 연구원 코드를 보지 않고 정의_1621·정의_1521_가·나 로만 짬. 원천 모두 공개.
쓰는 법: python3 code/검증_P071_1621_검증원4.py [저장소들이 놓인 폴더]"""
import csv, gzip, io, re, sys
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parents[1]
B = Path(sys.argv[1]) if len(sys.argv) > 1 else R.parent
# ── 취소 쪽
rows = list(csv.DictReader(io.StringIO(gzip.open(B/'culture-files/data/15092201/latest.csv.gz').read().decode('utf-8-sig'))))
can = [r['취소사유'] or '' for r in rows if r['비치상태'] == '취소함']
KEY = [('가', '이용자|본인요청'), ('나', '구입예정'), ('다', '소장 도서'), ('라', '이미 신청'), ('마', '5년 경과'), ('바', '세트|전집'),
       ('사', '절판|품절'), ('아', '수서부적합|수험서|전공서|문제집|워크북|필사|컬러링|악보|스프링|낱장|연속간행물'), ('자', '5만원'), ('차', '이벤트')]
SUB = [('아1', '수서부적합'), ('아2', '수험서|문제집'), ('아3', '전공서'), ('아4', '연속간행물'), ('아5', '스프링|낱장|컬러링'), ('아6', '필사|워크북|악보')]
def kind(s):
    if not s.strip(): return '빈칸'
    h = [(m.start(), k) for k, p in KEY if (m := re.search(p, s))]
    if not h: return '카'
    k = min(h)[1]
    return next((a for a, p in SUB if re.search(p, s)), '아?') if k == '아' else k
K = Counter(map(kind, can))
print(len(rows), len(can), dict(sorted(K.items())))
print('아 갈래 글:', Counter((kind(s), s) for s in can if kind(s)[0] == '아'))
NAR = {'다': '이미 소장', '마': '발행 연수', '바': '전집·여러 권', '사': '품절·절판', '아1': '그 밖에 맞지 않음', '아2': '수험서', '아3': '교재·전공',
       '아4': '잡지', '아5': '꼴이 다른 책', '자': '비싼 책'}
WID = dict(NAR, 나='구입·정리 중', 라='구입·정리 중', 아6='꼴이 다른 책')
# ── 조문 쪽
W = re.compile(r'희망\s*(?:도서(?!관)|자료)|(?:비치|구입)\s*희망|(?:도서|자료)\s*구입을\s*희망|비치를\s*요청|비치해\s*줄\s*것')
G = {'이미 소장': '이미 소장|소장ㆍ구입|소장되어 있지 않은|소장하고 있지 않은', '비슷한 자료': r'유사\s*자료', '구입·정리 중': r'구입\s*중|정리\s*중', '품절·절판': '품절|절판',
     '발행 연수': r'(?:출판된 지|기준으로)\s*\d+년', '옛 판': '구판', '비싼 책': '고가', '전집·여러 권': '전집|다권본', '수험서': '수험서|문제집|참고서|참고자료',
     '교재·전공': '대학교재|교과서|전공도서|전문도서|전문서적', '장르소설': '판타지|로맨스|무협', '만화': '만화', '잡지': '연속간행물|잡지',
     '꼴이 다른 책': '비도서|팝업북|스프링|소책자|문고판|단행본에 한', '영리·정치·종교': '영리|정치', '풍속·유해': '미풍양속|유해', '그 밖에 맞지 않음': '부적합|부적당|적합하지'}
sido = {'전라남도': '전남광주통합특별시', '광주광역시': '전남광주통합특별시'}
base = B/'gov-lib-data/data/ordinance'
seen = set(); arts = []
for r in csv.DictReader(open(base/'index.csv', encoding='utf-8-sig')):
    if r['종류'] not in ('조례', '규칙') or '도서관' not in r['자치법규명'].replace(' ', ''): continue
    if r['기초'].startswith('_') or not r['기초'] or (r['광역'], r['기초']) in (('인천광역시', '중구'), ('인천광역시', '동구')): continue
    f = base/'text'/(r['경로']+'.md')
    if not f.exists(): print('없는 글', r['경로']); continue
    c = (sido.get(r['광역'], r['광역']), r['기초']); seen.add(c)
    t = re.split(r'(?m)^## 부칙', f.read_text(encoding='utf-8'))[0]
    for a in re.split(r'(?m)^(?=\W*제\d+조(?:의\d+)?\s*\()', t)[1:]:
        if W.search(a): arts.append((c, r['자치법규명'], a))
print('읽은 곳', len(seen), '희망도서 조가 있는 곳', len({a[0] for a in arts}))
sent = lambda a: re.split(r'(?<=다\.)', a)
L, M = defaultdict(list), defaultdict(list); app = set()
for c, nme, a in arts:
    z = re.sub(r'\s', '', a)
    if re.search('신청할수있|신청을받을수있|요청할수있|요구할수있', z):
        app.add(c)
        if re.search('제외할수있|제외한다|제외된다|제한할수있|신청할수없', z): L[c].append(a)
    elif '우선' in a:
        if any(W.search(s) and re.search('어긋나|어긋날', s) and '제외' in s for s in sent(a)): M[c].append(a)
print('신청 조', len(app), '목록형', len(L), '목적형', len(M), '겹침', set(L) & set(M))
hit = lambda t: {g for g, p in G.items() if re.search(p, t)}
def table(T): return Counter(g for x in T.values() for g in hit(x))
def shares(T, nm):
    n = table(T); o = {}
    for jn, J in (('좁은', NAR), ('넓은', WID)):
        o[jn] = {k: sum(v for a, v in K.items() if a in J and n[J[a]] >= k) for k in range(1, len(T)+1)}
        per = [sum(v for a, v in K.items() if a in J and J[a] in hit(x)) for x in T.values()]
        print(nm, jn, '문턱:건수(%)', {k: (v, round(v/len(can)*100, 1)) for k, v in o[jn].items()}, '절반 넘는 문턱', len(T)//2+1, '곳마다', min(per), max(per))
        print('   이어지지 않는 조문 갈래', [(g, n[g]) for g in G if n[g] and g not in {J[a] for a in K if a in J}])
def nums(T):
    y = [re.findall(r'(?:출판된 지|기준으로)\s*(\d+)년', x) for x in T.values()]
    # 비싼 책 금액: '고가' 가까이나 글 안의 N만원
    return '연수', Counter(v[0] for v in y if v), '금액', Counter(m[0] for x in T.values() if (m := re.findall(r'(\d+)\s*만\s*원', x)))
T6 = {c: '\n'.join(v) for c, v in L.items()}
print('6곳', table(T6), nums(T6)); shares(T6, '6곳')
# 8곳 판
def excl(a):
    """제외 글: 제외한다 가 든 문장(W 문장·기증 항은 빼고) + 다음 각 호면 그 뒤 호"""
    out = []
    for para in re.split(r'(?=[①-⑳])|(?=^##)', a, flags=re.M):
        if '기증' in para: continue
        ss = sent(para)
        for i, s in enumerate(ss):
            if '제외한다' in s and not W.search(s):
                out.append(s)
                if '다음 각 호' in s: out += ss[i+1:]; break
    return '\n'.join(out)
mv = {}
for c, v in M.items():
    for a in v:
        if any('어긋나' in s and '다음 각 호' in s and '제외' in s for s in sent(a)): mv[c] = excl(a)
print('8곳으로 옮긴 곳', list(mv))
for c, t in mv.items(): print('-----', c, '\n', t)
T8 = {**T6, **mv}; a, b = table(T6), table(T8)
print('목록', len(T8), '목적', len(set(M)-set(mv)), '늘어난 갈래', {g: b[g]-a[g] for g in G if b[g] != a[g]}, '그대로', sum(a[g] == b[g] for g in G), nums(T8))
shares(T8, '8곳')
# 204곳 안: 이름에 작은 따위가 든 법규로만 들어온 곳인지 살피려고 법규 이름을 찍음
for c in list(L)+list(mv): print(c, sorted({x[1] for x in arts if x[0] == c}))
