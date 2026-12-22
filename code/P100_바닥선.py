"""P100 바닥선 — 시험.md 의 5절(시험 ②의 가·나·모두 짚기)과 묶기 꾸러미. 해법이 아니다.
쓰는 법: GOVLIB=<gov-lib-data> CSTD=<culture-standard> python3 code/P100_바닥선.py <facilities.csv(비공개, 저장소 밖)> [<꾸러미 낼 곳>]
업체 칸(corpList)은 읽지 않는다. 관별 정답은 찍지 않는다.
"""
import csv, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P035_시군구 as sg

SIDO = dict(sg.SIDO)
GG = {'중구': '중·동구권', '동구': '중·동구권', '제물포구': '중·동구권', '영종구': '중·동구권',
      '서구': '서구권', '서해구': '서구권', '검단구': '서구권'}


같은이름 = {'중구', '동구', '서구', '남구', '북구', '강서구', '고성군'}
틀린이름 = {'깅화군'}  # 표준데이터의 오타


def 맞춤(sd, g):
    if sd == '세종': return ('세종', '세종시')
    if sd == '인천': return (sd, GG.get(g, g))
    return (sd, g)


def 정답(path, 해):
    out, 관, 이상 = set(), 0, 0
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        if r['실적연도'] != '2025' or r['개관년도'] not in 해 or r['설립주체'] == '사립': continue
        관 += 1
        g = (r['시군구'].split() or [''])[0]
        sd = r['시도'].strip()
        sd = ('광주' if g in sg.GWANGJU_GU else '전남') if sd in sg.SIDO_X else SIDO.get(sd, sd)
        if not g and sd != '세종': 이상 += 1; continue
        out.add(맞춤(sd, g))
    return out, 관, 이상


def main():
    s = sg.std_public()
    표준 = {(a, g) for a, g in zip(s['시도'], s['시군구']) if re.fullmatch('[가-힣]+(시|군|구)', str(g)) and g not in 틀린이름}
    표준 = {(a, g) for a, g in 표준 if g not in sg.SIDO and g not in sg.SIDO_X}
    통합 = {(a, g) for a, g in sg.all_sigungu() if g not in sg.SIDO and g not in sg.SIDO_X}
    if os.environ.get('이름표') == '고치기전':
        pairs = 표준 | 통합 | {('경북', '하양읍'), ('인천', '깅화군')}
    else:  # 통합 표에는 틀린 짝(예 경북 화성시)이 섞여 있다: 표준에 없는 이름이거나 원래 여러 시도에 있는 이름일 때만 더한다
        있는 = {g for _, g in 표준}
        pairs = 표준 | {(a, g) for a, g in 통합 if g not in 있는 or g in 같은이름}
    find = sg.build_finder(pairs)
    모두 = {맞춤(a, g) for a, g in pairs if re.fullmatch('[가-힣]+(시|군|구)', g)}
    W = []
    for r in csv.DictReader(open(os.path.join(sg.G, 'data/g2b_culture/works.csv'), encoding='utf-8-sig')):
        수요 = ' '.join(x.split('^')[2] for x in re.findall(r'\[([^\]]*)\]', r['dminsttList']) if x.count('^') >= 2)
        곳 = None
        for t in (수요, r['cntrctInsttNm'], r['cnstwkNm']):
            곳 = find(t)
            if 곳: break
        W.append(dict(번호=r['untyCntrctNo'], 이름=r['cnstwkNm'], 수요=수요, 기관=r['cntrctInsttNm'], 날=r['cntrctDate'],
                      준공=r['ttalCcmpltDate'], 고침=r['chgDt'], 액=r['totCntrctAmt'], 곳=맞춤(*곳) if 곳 else None))
    짓 = [w for w in W if re.search('건립|신축', w['이름'])]
    print('줄', len(W), '건립|신축', len(짓), '그중 시군구 못 뽑음', sum(w['곳'] is None for w in 짓))
    print('시군구 단위 수(모두 짚기)', len(모두))
    for 이름, 끝, 해 in (('연습', '2019-12-31', ('2020', '2021', '2022')), ('시험', '2022-12-31', ('2023', '2024', '2025'))):
        A, 관, 이상 = 정답(sys.argv[1], 해)
        print(f'== {이름}: {끝} 까지 -> {해[0]}~{해[-1]} | 정답 관 {관}, 시군구 {len(A)}, 시군구 모름 {이상}, 목록 밖 {len(A - 모두)}')
        옛 = [w for w in 짓 if w['날'] and w['날'] <= 끝 and w['곳']]
        가 = {w['곳'] for w in 옛}
        나줄 = [w for w in 옛 if w['준공'] > 끝 and not re.search('작은도서관|학교|대학', re.sub(r'\s', '', w['이름'] + w['수요']))]
        나 = {w['곳'] for w in 나줄}
        아무 = {w['곳'] for w in W if w['날'] and w['날'] <= 끝 and w['곳']}
        for n, P in (('가', 가), ('나', 나), ('모두', 모두)):
            t = len(P & A)
            print(f'  {n}: 짚음 {len(P)}, 맞음 {t}, 맞게 짚음 {t/len(P)*100:.1f}%, 찾음 {t/len(A)*100:.1f}%')
        print(f'  못 닿는 정답 시군구: 가 {len(A - 가)}, 나 {len(A - 나)}, works 의 어떤 줄로도 {len(A - 아무)} | 자료 천장(가 조건) {len(A & 가)/len(A)*100:.1f}%')
        print(f'  나 줄 {len(나줄)}, 그중 마지막으로 고친 날이 자른 날 뒤 {sum(w["고침"][:10] > 끝 for w in 나줄)}')
        print(f'  나 조건 준공일 빈 줄 {sum(not w["준공"] for w in 옛)}')
    if len(sys.argv) > 2:
        묶 = {}
        for w in 짓:
            if w['곳']: 묶.setdefault(w['곳'], []).append(w)
        차례 = sorted(묶); random.Random(100).shuffle(차례)
        담 = []; 수 = 0
        for k in 차례:
            담 += sorted(묶[k], key=lambda w: w['번호']); 수 += 1
            if len(담) >= 400: break
        with open(os.path.join(sys.argv[2], '묶기꾸러미.csv'), 'w', encoding='utf-8-sig', newline='') as f:
            c = csv.writer(f); c.writerow(['계약번호', '시도', '시군구', '계약기관', '공사이름', '계약일', '총준공일', '총계약액'])
            for w in 담: c.writerow([w['번호'], *w['곳'], w['기관'], w['이름'], w['날'], w['준공'], w['액']])
        print('꾸러미', len(담), '줄, 시군구', 수)


if __name__ == '__main__':
    main()
