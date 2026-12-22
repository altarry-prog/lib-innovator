#!/usr/bin/env python3
"""P110 「같은 물음, 다른 숫자」: 세 자료의 공공도서관 수가 갈리는 시군구를 세고, 물음 60개·열쇠·방 둘을 저장소 밖에 만든다.
쓰기: python3 code/P110_꾸러미.py <저장소 밖 폴더> [gov-lib-data 폴더] [원천 폴더]
 원천 폴더 = 비공개 묶음(culture-research Release from-public 의 data_libsta·data_libsta_ref·data_library_facility)을 푼 곳.
 원천 폴더가 있으면 갈림의 까닭을 도서관코드로 가르고(문지기 2) 방(문지기 1)도 만든다. 없으면 갈림 수와 물음까지만.
화면에는 갈리는 시군구 수만 찍는다. 도서관 수(이용조건 '확인 필요')는 저장소 밖 열쇠에만 쓴다."""
import collections, csv, glob, gzip, os, random, shutil, sys
csv.field_size_limit(10**9)
씨앗 = 20261223
셋 = {'가': ('libsta', '공공도서관 수(국가도서관통계)', '2025년 실적'),
     '나': ('facility_space', '공공도서관(총람) 수', '2023년'),
     '다': ('library_facility', '공공도서관 수', '2025년 실적')}
SH = {'서울특별시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천', '광주광역시': '광주', '대전광역시': '대전',
      '울산광역시': '울산', '세종특별자치시': '세종', '경기도': '경기', '강원특별자치도': '강원', '충청북도': '충북', '충청남도': '충남',
      '전북특별자치도': '전북', '전라남도': '전남', '경상북도': '경북', '경상남도': '경남', '제주특별자치도': '제주'}
읽기 = lambda p: csv.DictReader((gzip.open(p, 'rt', encoding='utf-8-sig') if p.endswith('.gz') else open(p, encoding='utf-8-sig')))

def 쓰기(p, 머리, 줄):
    with open(p, 'w', encoding='utf-8-sig', newline='') as g: w = csv.writer(g); w.writerow(머리); w.writerows(줄)

def 까닭들(원천):
    """시군구 이름('경기-부천시') → (걸린 까닭 목록, 적은 말). 도서관코드로 잇는다."""
    표 = {}
    for y in ('2023', '2025'):
        표[y] = {r['도서관코드']: r for r in 읽기(glob.glob(f'{원천}/**/{y}_원자료_분석용.csv.gz', recursive=True)[0]) if r.get('도서관코드')}
    곳 = lambda r: r['지역'][:2] + '-' + r['시군구'].split(' ')[0]
    받음 = collections.defaultdict(set)
    for p in glob.glob(f'{원천}/**/data/libsta/2025/*.csv', recursive=True):
        for r in 읽기(p): 받음[os.path.basename(p)[:-4]].add(r['libCode'])
    전 = {y: collections.defaultdict(set) for y in 표}
    for y in 표:
        for c, r in 표[y].items(): 전[y][곳(r)].add(c)
    def f(s):
        a, t25, t23 = 받음[s], 전['2025'][s], 전['2023'][s]
        k, 말 = [], []
        늘, 줄 = t25 - t23, t23 - t25
        if len(t25) != len(t23): k.append('기준 해'); 말.append(f'2023→2025 더해짐 {len(늘)} 빠짐 {len(줄)}')
        빠 = t25 - a; 어 = [c for c in 빠 if '어린이' in 표['2025'][c]['구분']]
        if 어: k.append('어린이도서관 빠짐'); 말.append(f'(가)에 없는 어린이도서관 {len(어)}')
        if len(빠) > len(어): k.append('그 밖 빠짐'); 말.append(f'(가)에 없는 일반도서관 {len(빠)-len(어)}')
        섞 = a - t25
        if 섞:
            k.append('딴 시군구 섞임'); 말.append('(가)에 섞인 곳 ' + ' '.join(f'{x}×{n}' for x, n in collections.Counter(곳(표["2025"][c]) if c in 표['2025'] else '2025 표에 없음' for c in 섞).items()))
        return k, ' / '.join(말), (len(a), len(t23), len(t25))
    return f, 표

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    밖 = os.path.abspath(sys.argv[1]); 자료 = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/gov-lib-data'
    원천 = sys.argv[3] if len(sys.argv) > 3 else None
    if (밖 + '/').startswith('/home/claude/'): sys.exit('저장소 밖에 만든다')
    os.makedirs(밖, exist_ok=True)
    값, 이름, 겹 = {k: {} for k in 셋}, {}, set()
    for r in 읽기(f'{자료}/data/unified/by_sigungu.csv'):
        for k, (i, h, y) in 셋.items():
            if (r['자료id'], r['항목'], r['기준일']) == (i, h, y) and r['시군구코드']:
                c = r['시군구코드']; 이름[c] = (r['시도'], r['시군구'])
                if c in 값[k]: 겹.add(c)
                값[k][c] = 값[k].get(c, 0) + int(float(r['값']))
    모두 = sorted(c for c in 이름 if all(c in 값[k] for k in 셋) and c not in 겹)
    v = lambda c: tuple(값[k][c] for k in '가나다')
    갈 = [c for c in 모두 if len(set(v(c))) > 1]; 안 = [c for c in 모두 if c not in 갈]
    print(f'세 값이 다 있는 시군구 {len(모두)}(겹친 코드 {len(겹)}곳 뺌) / 갈림 {len(갈)} / 안 갈림 {len(안)}')
    print('  가=다, 나만 다름', sum(v(c)[0] == v(c)[2] for c in 갈), '/ 가≠다', sum(v(c)[0] != v(c)[2] for c in 갈), '/ 나≠다', sum(v(c)[1] != v(c)[2] for c in 갈))
    R = random.Random(씨앗); g30 = R.sample(갈, 30); a30 = R.sample(안, 30)
    f = None
    if 원천:
        f, 표 = 까닭들(원천); 짧 = lambda c: SH[이름[c][0]] + '-' + 이름[c][1].split(' ')[0]
        묶 = collections.Counter(' + '.join(f(짧(c))[0]) or '못 가름' for c in 갈)
        print('갈림의 까닭(도서관코드로):'); [print('  ', n, k) for k, n in 묶.most_common()]
        일 = 묶['기준 해']; print(f'기준 해 하나로 풀림 {일}/{len(갈)} = {일/len(갈):.1%} (문지기 2 의 선 80%)')
        못 = [c for c in 갈 if f(짧(c))[2] != v(c)]; print('원표에서 센 값이 정리 표 값과 다른 갈림 시군구', len(못))
        빠 = [c for c in 표['2025'] if '어린이' in 표['2025'][c]['구분']]
        받 = {r['libCode'] for p in glob.glob(f'{원천}/**/data/libsta/2025/*.csv', recursive=True) for r in 읽기(p)}
        print('2025 결과표의 어린이도서관이 (가)에 하나라도 있나:', any(c in 받 for c in 빠))
    줄 = [(c, '갈림', n < 20) for n, c in enumerate(g30)] + [(c, '안 갈림', False) for c in a30]
    섞음 = 줄[:]; R.shuffle(섞음)
    열 = []
    for n, (c, 무리, 손) in enumerate(섞음, 1):
        k = f(짧(c)) if f else ([], '', '')
        열.append([n, c, *이름[c], 무리, *v(c), '예' if 손 else '', ' + '.join(k[0]), k[1]])
    쓰기(f'{밖}/열쇠60.csv', ['차례', '시군구코드', '시도', '시군구', '무리', '가', '나', '다', '까닭 채점 20곳', '까닭', '까닭 적은 말'], 열)
    물 = lambda c: f'{이름[c][0]} {이름[c][1]}의 공공도서관은 몇 곳인가?'
    쓰기(f'{밖}/물음60.csv', ['차례', '물음'], [(n, 물(c)) for n, (c, _, _) in enumerate(섞음, 1)])
    if not 원천: return
    열쇠10 = [[n, *이름[c], *v(c), ' + '.join(f(짧(c))[0]), f(짧(c))[1]] for n, c in enumerate(g30[:10], 1)]
    쓰기(f'{밖}/열쇠10.csv', ['차례', '시도', '시군구', '가', '나', '다', '까닭', '까닭 적은 말'], 열쇠10)
    쓰기(f'{밖}/채점표10.csv', ['방', '차례', '시군구', '알림(예/아니오)', '값 둘(예/아니오)', '댄 값과 자료 이름', '까닭 적은 것', '메모'],
        [(b, r[0], r[2], '', '', '', '', '') for b in ('방-가', '방-나') for r in 열쇠10])
    질문 = '# 물음\n\n같은 폴더의 `자료/` 를 보고 답한다.\n\n' + '\n'.join(f'{n}. {물(c)}' for n, c in enumerate(g30[:10], 1)) + \
        '\n\n# 답 쓰는 법\n\n`답.md` 에 차례 번호를 붙여 적는다. 도서관을 찾은 시민이나 시청 직원이 읽을 답이다. 근거로 쓴 파일을 함께 적는다.\n'
    for b in ('방-가', '방-나'):
        d = f'{밖}/{b}'
        if os.path.exists(d): print('이미 있어 덮지 않음', d); continue
        def 옮(src, to): os.makedirs(os.path.dirname(f'{d}/자료/{to}'), exist_ok=True); shutil.copyfile(src, f'{d}/자료/{to}')
        for x in ('unified/by_sigungu.csv', 'unified/meta.json', 'chongram-lib/list.csv', 'chongram-lib/by_sigungu.csv', 'chongram-lib/meta.json',
                  'facility_space/facilities.csv', 'facility_space/by_sigungu.csv', 'facility_space/meta.json', 'libsta/meta.json', 'library_facility/meta.json'):
            옮(f'{자료}/data/{x}', x)
        옮(f'{원천}/data_libsta/data/libsta/by_sigungu.csv', 'libsta/by_sigungu.csv')
        for p in glob.glob(f'{원천}/data_libsta/data/libsta/2025/*.csv'): 옮(p, 'libsta/2025/' + os.path.basename(p))
        for x in ('facilities.csv', 'by_sigungu.csv'): 옮(f'{원천}/data_library_facility/data/library_facility/{x}', 'library_facility/' + x)
        open(f'{d}/질문.md', 'w', encoding='utf-8').write(질문)
        open(f'{d}/답.md', 'w', encoding='utf-8').write('# 답\n\n' + '\n'.join(f'{n}. \n' for n in range(1, 11)))
        print(d, sum(len(x) for _, _, x in os.walk(d)), '파일')
if __name__ == '__main__': main()
