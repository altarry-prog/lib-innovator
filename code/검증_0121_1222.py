"""검증원 12-22 01:21 — 독립 재계산 (자료 경로는 인자로)
사용: python3 code/검증_0121_1222.py c023 <gov-lib-data 경로>
      python3 code/검증_0121_1222.py c040 <gov-lib-data 경로> <culture-standard 경로>
"""
import csv, os, re, sys, json, gzip
from collections import defaultdict

EXCL = ['작은', '장난감', '사립', '기증', '위탁', '이동', '학교', '점자', '장애', '사용료', '수수료', '대출', '명예']
KO = ['전자책', '전자도서', '디지털자료', '디지털도서관', '디지털콘텐츠', '온라인회원', '온라인서비스', '온라인대출', '온라인열람']
EN = re.compile(r'(?<![A-Za-z])e-?books?(?![A-Za-z])', re.I)
TITLE_INC = re.compile(r'전자|디지털|정보화|온라인|멀티미디어')
TITLE_EXC = re.compile(r'복사|인쇄')


def body(txt):
    # 머리 --- 덩이 뺌
    if txt.startswith('---'):
        end = txt.find('\n---', 3)
        txt = txt[end + 4:]
    # 부칙 아래 뺌
    i = txt.find('\n## 부칙')
    if i >= 0:
        txt = txt[:i]
    return txt


def c023(root):
    od = os.path.join(root, 'data', 'ordinance')
    rows = list(csv.DictReader(open(os.path.join(od, 'index.csv'), encoding='utf-8-sig')))
    nows, joined, eng, titlehit = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
    cand = set()
    for r in rows:
        if r['종류'] != '조례' or r['기초'].startswith('_'):
            continue
        nm = r['자치법규명'].replace(' ', '')
        if '도서관' not in nm or any(w in nm for w in EXCL):
            continue
        key = r['광역'] + ' ' + r['기초']
        cand.add(key)
        p = os.path.join(od, 'text', r['경로'] + '.md')
        if not os.path.exists(p):
            continue
        t = body(open(p, encoding='utf-8').read())
        # 조 제목
        for m in re.finditer(r'^#+\s*제\S+조\S*\s*\((.*?)\)', t, re.M):
            ti = m.group(1)
            if TITLE_INC.search(ti) and not TITLE_EXC.search(ti):
                titlehit[key].append((r['자치법규명'], ti))
        squeezed = re.sub(r'\s+', '', t)
        for w in KO:
            if w in squeezed:
                nows[key].append((r['자치법규명'], w))
            if w in t:
                joined[key].append((r['자치법규명'], w))
        for m in EN.finditer(t):
            eng[key].append((r['자치법규명'], m.group(0)))
    print('이름 걸러낸 후보 시군구', len(cand))
    for lab, d in [('조제목', titlehit), ('공백무시', nows), ('붙여쓴', joined), ('영문', eng)]:
        print(lab, len(d))
        for k in sorted(d):
            print('  ', k, sorted(set(d[k]))[:4])
    allhit = set(nows) | set(eng)
    print('공백무시판(한글+영문)', len(allhit), sorted(allhit))
    print('붙여쓴판(한글+영문)', len(set(joined) | set(eng)))
    print('공백무시-붙여쓴', sorted(allhit - (set(joined) | set(eng))))


def c040(root, cs):
    d = json.load(open(os.path.join(root, 'data', 'subway_timetable', 'bucheon.json'), encoding='utf-8'))
    print(type(d), list(d)[:10] if isinstance(d, dict) else len(d))


def c010(cs):
    import io
    rows = list(csv.DictReader(io.TextIOWrapper(gzip.open(os.path.join(cs, 'data', 'lbrry', 'latest.csv.gz')), encoding='utf-8-sig')))
    def norm(s):
        s = s.replace('전남광주통합특별시', '전남').replace('전라남도', '전남').replace('광주광역시', '광주')
        return re.sub(r'\s+', '', s)
    def norm3(s):  # 세 이름(전남광주통합·전라남도·광주광역시)을 하나로
        s = norm(s).replace('광주', '전남')
        return s
    for lab, f in [('주장 키', norm), ('세 이름 하나로', norm3)]:
        best = {}
        for r in rows:
            k = (r['LBRRY_SE'], f(r['LBRRY_NM']), f(r['RDNMADR']))
            if k not in best or r['REFERENCE_DATE'] > best[k]['REFERENCE_DATE']:
                best[k] = r
        pub = [r for r in best.values() if '공공' in r['LBRRY_SE']]
        print(lab, len(rows), '->', len(best), '| 공공', sum('공공' in r['LBRRY_SE'] for r in rows), '->', len(pub))


if __name__ == '__main__':
    if sys.argv[1] == "c010":
        c010(sys.argv[2])
    elif sys.argv[1] == "c023":
        c023(sys.argv[2])
    else:
        c040(sys.argv[2], sys.argv[3])

