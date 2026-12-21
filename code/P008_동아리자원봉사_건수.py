"""P008: 독서동아리·자원봉사·서포터즈 낱말이 든 공지 건수를 센다.
사용: python3 P008_동아리자원봉사_건수.py <gov-lib-data 경로> <culture-research 경로> <gov-ax-lab 경로>
비공개 저장소(culture-research·gov-ax-lab)는 건수만 찍는다(제목·본문 출력 안 함).
"""
import csv, re, sys, glob, collections
gld, cr, lab = sys.argv[1:4]
PAT = re.compile('동아리|자원봉사|봉사자|서포터|독서회|발대')
# 1) 공개: web_boards 목록 (알려진 값 재현: 행 수가 meta/index 의 건수와 같은지)
idx = {r['id']: int(r['건수']) for r in csv.DictReader(open(f'{gld}/data/web_boards/index.csv', encoding='utf-8-sig'))}
for d in ['slibrary-notice', 'slibrary-data', 'arko-notice', 'korean-report']:
    rows = list(csv.reader(open(f'{gld}/data/web_boards/{d}/list.csv', encoding='utf-8-sig')))[1:]
    hit = [r for r in rows if PAT.search(r[0])]
    yr = collections.Counter(r[1][:4] for r in hit)
    print(d, '행', len(rows), '색인건수', idx[d], '일치' if len(rows) == idx[d] else '불일치', '낱말글', len(hit), dict(sorted(yr.items())))
# 서포터즈 / 발대식 낱말만
for d in ['slibrary-notice', 'slibrary-data']:
    rows = list(csv.reader(open(f'{gld}/data/web_boards/{d}/list.csv', encoding='utf-8-sig')))[1:]
    print(d, '서포터즈', sum('서포터' in r[0] for r in rows), '발대', sum('발대' in r[0] for r in rows))
# 2) 비공개: 정책연구 목록 제목 (건수만)
rows = list(csv.DictReader(open(f'{cr}/index.csv', encoding='utf-8-sig')))
print('정책연구 전체', len(rows), '독서동아리 제목', sum('독서동아리' in r['과제명'] for r in rows), '서포터즈 제목', sum('서포터' in r['과제명'] for r in rows))
# 3) 비공개: gov-ax-lab web-watch 부천시립도서관·부천 작은도서관 공지 (건수만)
allb, hit = set(), collections.defaultdict(set)
for f in glob.glob(f'{lab}/evidence/web-watch/*.md'):
    for l in open(f, encoding='utf-8'):
        if 'bcl.go.kr' in l or '작은도서관 공지' in l:
            c = [x.strip() for x in re.sub(r'\]\(.*?\)', '', l).split('|')]
            if len(c) > 3:
                k = (c[1], c[2]); allb.add(k)
                if PAT.search(c[2]):
                    t = '동아리' if '동아리' in c[2] else '자원봉사'
                    hit[t].add(k)
print('부천 공지(중복 뺀 수)', len(allb), {t: len(v) for t, v in hit.items()}, '서포터즈', sum('서포터' in k[1] for k in allb))
