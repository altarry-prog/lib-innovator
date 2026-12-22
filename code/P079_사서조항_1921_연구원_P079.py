#!/usr/bin/env python3
"""P079 첫 바퀴: 도서관 자치법규에서 '사서를 두는 글귀'를 뽑아 가른다.
정의: lab/board/P079/정의_1921_연구원_P079.md
쓰는 법: python3 -I code/P079_사서조항_1921_연구원_P079.py <gov-lib-data 폴더> [--글]
원천: data/ordinance/index.csv + text/ (자치법규, 공공저작물)"""
import csv, re, sys, os, random
from collections import Counter, defaultdict
D = os.path.join(sys.argv[1], 'data/ordinance')
보기 = '--글' in sys.argv
rows = list(csv.DictReader(open(D + '/index.csv', encoding='utf-8-sig')))

가림 = re.compile(r'사서\s?교사|사서\s?자격|사서교육훈련|사서업무|사서직(?![원렬])|사서로\d|명예사서|순회사서|사서ㆍ?사서 미배치|사서 미배치|사서채용 및 배치')
둠 = re.compile(r'사서[^.\n]{0,60}?(둔다|둔\s*$|두어야|두며|둘 수|둘 것|두지 (?:않을|아니할) 수|배치(?!되지|기준)|확보)')
기준 = re.compile(r'사서직렬 정원으로|사서(?:의)?\s?(?:인력)?(?:의)?\s?(?:인력 ?)?(?:요건|기준|배치기준|인력은|인력 기준)[^.\n]*?(별표|정할 수|정원으로|둘 수|말한다|적용한다)')
수 = re.compile(r'사서[^.\n]{0,20}?\d+\s*[명인]|\d+\s*[명인]\s?(?:이상의?)?\s?사서')
법 = re.compile(r'도서관법|도서관진흥법|(?:법|영|시행령)\s?(?:제\d+조|별표)|별표 ?\d의? ?비고')
임의 = re.compile(r'수 있다|수 있도록|노력|아니할 수|않을 수|시책')
달리 = re.compile(r'(?:불구하고|달리 정)')
시행령 = re.compile(r'(?:시행령|영)」?\s?(?:제(?:23|28|33)조|별표 ?[125])')

def 몸(p):
    t = open(f'{D}/text/{p}.md', encoding='utf-8').read()
    return t.split('\n---', 1)[1] if t.startswith('---') else t

def 대상(이름, 줄):
    if '학교' in 줄 or '학교' in 이름: return '학교'
    if '작은' in 줄 or '작은' in 이름: return '작은'
    return '공공'

자격조 = defaultdict(list)
문서, 자격, 교사만, 사서있음 = {}, set(), set(), set()
for r in rows:
    p = r['경로']; 조 = ''
    if '사서' in open(f'{D}/text/{p}.md', encoding='utf-8').read(): 사서있음.add(p)
    for l in 몸(p).split('\n'):
        if l.startswith('## 부칙') : break
        if l.startswith('#'): 조 = l; continue
        if '사서' not in l: continue
        정의조 = bool(re.search(r'\((정의|용어)', 조))
        if re.search(r'사서[^.\n]{0,15}자격', l) and '작은' in r['자치법규명'] and not 정의조: 자격.add(p); 자격조[p].append((조.strip('# ')[:40], l.strip()[:110]))
        if 정의조 or re.match(r'\s*법 제\d+조.*관장', l): continue
        w = 가림.sub('□', l)
        if '사서교사' in l and re.search(r'사서교사[^.\n]{0,60}(배치|둔다)', l): 교사만.add(p)
        if not (둠.search(w) or 기준.search(w)): continue
        칸 = '가_수' if 수.search(w) else '나_법' if 법.search(w) else '라_임의노력' if 임의.search(w) else '다_그밖'
        문서.setdefault(p, []).append((칸, 대상(r['자치법규명'], l), bool(달리.search(w) and 시행령.search(w)), 조.strip('# ')[:24], l.strip()))
교사만 -= set(문서); 자격만 = 자격 - set(문서)
지 = {r['경로']: (r['광역'], r['기초']) for r in rows}
def 센(ps): ps = list(ps); return len(ps), len({지[p] for p in ps})
대표 = {p: min(x[0] for x in v) for p, v in 문서.items()}
대상표 = {p: Counter(x[1] for x in v if x[0] == 대표[p]).most_common(1)[0][0] for p, v in 문서.items()}
print('목록', len(rows), '지자체', len(set(지.values())), "'사서' 든 문서", 센(사서있음))
print('두는 글귀 있음', 센(문서)); 
for k in ('가_수', '나_법', '다_그밖', '라_임의노력'):
    ps = [p for p in 문서 if 대표[p] == k]
    print(k, 센(ps), Counter(대상표[p] for p in ps))
print('대상', {k: 센([p for p in 문서 if 대상표[p] == k]) for k in ('공공', '작은', '학교')})
다 = [p for p, v in 문서.items() if any(x[2] for x in v)]
print('시행령 기준과 달리', 센(다), Counter(대상표[p] for p in 다), Counter(대표[p] for p in 다))
print('사서교사 글귀만', 센(교사만), '/ 작은도서관 이름 문서', 센([p for p in 지 if '작은' in p.split('/')[-1]]), '자격증 글귀', 센(자격), '그중 두는 글귀 없음', 센(자격만))
print('부천', [(p.split('/')[-1], p in 사서있음, p in 문서) for p in 지 if 지[p][1] == '부천시'])
print('작은도서관 이름 문서 중 두는 글귀', 센([p for p in 문서 if '작은' in p.split('/')[-1]]))
이동 = [p for p in 문서 if '이동도서관' in p.split('/')[-1]]; print('이동도서관 이름', 센(이동), Counter(대표[p] for p in 이동))
남 = sorted(사서있음 - set(문서)); random.seed(79); 표 = sorted(random.sample(남, min(50, len(남))))
print('남은 문서', len(남), '표본 50')
if 보기:
    for p, v in sorted(문서.items(), key=lambda x: 대표[x[0]]):
        print('\n@@', p, 대표[p], 대상표[p], '달리' if p in 다 else '')
        for x in v: print('   ', x[0], x[1], x[2], x[3], '|', x[4][:170])
    print('\n==== 자격')
    for p in sorted(자격조): print(p[-24:], 자격조[p])
    print('\n==== 표본')
    for p in 표:
        for l in 몸(p).split('\n'):
            for m in re.finditer('사서', l): print(p[-26:], '|', l[max(0, m.start()-30):m.end()+45]); break
