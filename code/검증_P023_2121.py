# -*- coding: utf-8 -*-
"""P023 Opus 재검증(2026-12-21 21시) — 원천에서 처음부터 다시 계산.

쓰는 법: python3 code/검증_P023_2121.py <gov-lib-data 경로> [출력 csv]
원천: gov-lib-data data/ordinance/index.csv · text/ (국가법령정보센터 자치법규, 2026-12-21 수집, 원문 공공저작물)

정의
- 분모 (가): 시군구(기초가 _본청·_교육청 아님)의 '조례' 중 이름에 '도서관'이 들고,
  작은·장난감·사립·기증·위탁·이동·학교·점자·장애·사용료·수수료·대출·명예 가 없고,
  본문에 도서관을 직접 운영하는 조(조 제목에 명칭·위치·휴관·개관·대출·이용·열람·기능·업무·설치·직무·사무·관장)가
  하나 이상 있는 조례를 가진 지자체. 한 지자체에 여럿이면 합친다.
  이름만 맞고 운영 조가 없는 것(지원·진흥만) = (나).
  도서관 일이 아닌 조례(제적 도서 재활용, 사람책, 일부개정조례 묶음)는 본문 계산에서 뺀다.
- 조항 유형: 엄격판(조 제목 또는 정확 낱말) / 넓은판(본문 언급·유의어). TYPES 참고.
"""
import csv, re, sys, random, os
from collections import defaultdict

B = sys.argv[1].rstrip('/') + '/data/ordinance/'
OUT = sys.argv[2] if len(sys.argv) > 2 else None

EXCL = re.compile('작은|장난감|사립|기증|위탁|이동|학교|점자|장애|사용료|수수료|대출|명예')
NOTLIB = re.compile('재활용|사람책|일부개정조례')  # 이름에 도서관이 있으나 도서관 운영 조례가 아님
OPTITLE = re.compile('명칭|위치|휴관|개관|대출|이용|열람|기능|업무|설치|직무|사무|관장')
# 조 제목: '##### 제N조 (제목)' 또는 원문 구조 오류 파일의 '제N조(제목)' 줄머리
ART = re.compile(r'^(?:#{2,6}\s*)?(제\d+조(?:의\d+)?)\s*\(([^)\n]{1,40})\)', re.M)

def articles(t):
    """[(조번호, 제목, 본문)]"""
    ms = list(ART.finditer(t))
    out = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
        out.append((m.group(1), m.group(2).strip(), t[m.end():end]))
    return out

def body(t):
    # 머리 메타(--- ... ---) 제거
    if t.startswith('---'):
        j = t.find('\n---', 3)
        if j > 0:
            t = t[j + 4:]
    return t

# 유형: (엄격 제목 정규식 or None, 엄격 본문 정규식 or None, 넓은 본문 정규식)
TYPES = {
    '자원봉사': dict(st=re.compile('자원봉사|봉사'), sb=None,
                    br=re.compile('자원봉사')),
    '자원봉사(+자원활동)': dict(st=re.compile('자원봉사|봉사|자원\\s?활동'), sb=None,
                    br=re.compile(r'자원봉사|자원\s?활동')),
    '독서동아리': dict(st=None, sb=re.compile(r'독서\s?동아리(?!\s?(실|방))'),
                      br=re.compile(r'독서\s?동아리|독서회|독서\s?모임|책\s?모임')),
    '상호대차': dict(st=None, sb=re.compile(r'상호\s?대차'),
                    br=re.compile(r'상호\s?대차|책이음|타관\s?반납|상호\s?이용|상호\s?협력|통합\s?회원')),
    '어린이청소년공간': dict(st=re.compile('어린이|청소년|유아|아동'), sb=None,
                         br=re.compile(r'(어린이|유아|아동|청소년|영유아)\s?(자료실|열람실|실(?=[ ,·ㆍ)등및])|공간|코너)')),
    '이용자참여': dict(st=re.compile(r'참여|이용자\s?위원|주민\s?도서|도서\s?선정|희망\s?도서|의견|모니터|만족도|서포터즈'), sb=None,
                    br=re.compile(r'이용자.{0,10}참여|주민.{0,10}참여|희망\s?도서|구입\s?신청|이용자\s?의견|만족도|도서\s?선정\s?위원|주민\s?도서\s?위원')),
    # 표본 눈 확인 뒤 고침: '자료 복사와 전자정보 인쇄'(복사 수수료 조)는 디지털 서비스가 아니라 뺀다
    '디지털(서비스 낱말)': dict(st=None, sb=re.compile(r'전자\s?책|전자\s?도서|디지털\s?(자료|도서관|콘텐츠)|온라인\s?(회원|서비스|대출|열람)|e-?book'),
                  br=re.compile(r'전자\s?자료|전자\s?책|전자\s?정보|디지털|온라인|멀티미디어|데이터베이스')),
    '디지털': dict(st=re.compile(r'전자|디지털|정보화|온라인|멀티미디어'), stn=re.compile('복사|인쇄'), sb=None,
                  br=re.compile(r'전자\s?자료|전자\s?책|전자\s?정보|디지털|온라인|멀티미디어|데이터베이스')),
}

def judge(texts):
    """texts: [(이름, 본문)] → {유형: (엄격 0/1, 넓은 0/1, 근거)}"""
    res = {}
    for k, d in TYPES.items():
        s, b, ev = 0, 0, ''
        for name, t in texts:
            arts = articles(t)
            if d['st'] is not None:
                for no, ti, _ in arts:
                    if d['st'].search(ti) and not (d.get('stn') and d['stn'].search(ti)):
                        s = 1; ev = ev or f'{name} {no}({ti})'
            if d['sb'] is not None:
                for no, ti, bd in arts:
                    if d['sb'].search(ti + ' ' + bd):
                        s = 1; ev = ev or f'{name} {no}({ti})'
            if d['br'].search(t):
                b = 1
        res[k] = (s, max(s, b), ev)
    return res

def main():
    idx = list(csv.DictReader(open(B + 'index.csv', encoding='utf-8-sig')))
    grp = defaultdict(list); grp_rule = defaultdict(list)
    for x in idx:
        if x['기초'].startswith('_'):
            continue
        n = x['자치법규명'].replace(' ', '')
        if '도서관' not in n or EXCL.search(n) or NOTLIB.search(n):
            continue
        t = body(open(B + 'text/' + x['경로'] + '.md', encoding='utf-8').read())
        key = (x['광역'], x['기초'])
        if x['종류'] == '조례':
            grp[key].append((x['자치법규명'], t))
        else:
            grp_rule[key].append((x['자치법규명'], t))
    ga, na = {}, {}
    for k, v in grp.items():
        if any(OPTITLE.search(ti) for _, t in v for _, ti, _ in articles(t)):
            ga[k] = v
        else:
            na[k] = v
    keys = sorted(ga)
    print(f'(가) 설치·운영 직접: {len(keys)}  경기 {sum(k[0]=="경기도" for k in keys)}  시 단위 {sum(k[1].endswith("시") for k in keys)}')
    print('(나) 지원·진흥만:', [(k, [n for n, _ in v]) for k, v in na.items()])
    rows = []
    tot = {t: [0, 0, 0, 0] for t in TYPES}  # 엄격 전국, 넓은 전국, 엄격 경기, 넓은 경기
    totR = {t: [0, 0] for t in TYPES}       # 조례+규칙 엄격·넓은 전국
    for k in keys:
        j = judge(ga[k]); jr = judge(ga[k] + grp_rule.get(k, []))
        row = {'광역': k[0], '기초': k[1], '조례': ' / '.join(n for n, _ in ga[k])}
        for t, (s, b, ev) in j.items():
            row[t + '_엄격'] = s; row[t + '_넓은'] = b
            tot[t][0] += s; tot[t][1] += b
            if k[0] == '경기도':
                tot[t][2] += s; tot[t][3] += b
            totR[t][0] += jr[t][0]; totR[t][1] += jr[t][1]
        rows.append(row)
    N = len(keys)
    print(f'\n유형 | 엄격 전국/{N} | 넓은 전국 | 엄격 경기/31 | 넓은 경기 | (+규칙) 엄격·넓은')
    for t, v in tot.items():
        print(f'{t} | {v[0]} ({v[0]/N:.0%}) | {v[1]} ({v[1]/N:.0%}) | {v[2]} | {v[3]} | {totR[t][0]}·{totR[t][1]}')
    # 부천
    bk = ('경기도', '부천시')
    print('\n부천 조례별:')
    for name, t in ga[bk] + grp_rule.get(bk, []):
        j = judge([(name, t)])
        print(' ', name, {k: (v[0], v[1], v[2].split(' ')[-1] if v[2] else '') for k, v in j.items()})
    # 분모 변화 대비: 해남 포함·성주 제외(앞선 명단)
    if OUT:
        with open(OUT, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    # 표본
    rnd = random.Random(2121); smp = rnd.sample(keys, 15)
    print('\n표본(seed 2121):', [k[1] for k in smp])
    return ga, smp

if __name__ == '__main__':
    main()
