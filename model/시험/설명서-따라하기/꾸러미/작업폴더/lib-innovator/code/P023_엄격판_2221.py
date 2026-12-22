# -*- coding: utf-8 -*-
"""P023 연구원(2026-12-21 22시) — 엄격판·고친 분모(206곳)로 다시 세기.

쓰는 법: python3 code/P023_엄격판_2221.py <gov-lib-data 경로> <출력 폴더>
원천: gov-lib-data data/ordinance/index.csv · text/
      (국가법령정보센터 자치법규, 2026-12-21 수집, 원문 공공저작물·변환본 MIT)

이 스크립트는 검증원 코드(code/검증_P023_2121.py)를 가져다 쓰지 않고 조 나누기·규칙을 따로 적었다.
두 번째 독립 계산이 목적이다.

분모(C023-06 정의를 글 그대로 옮겨 다시 짬)
  시군구(기초 이름이 '_'로 시작하는 본청·교육청 빼고)의 '조례'(규칙 빼고) 중
  이름(빈칸 지움)에 '도서관'이 들고,
  작은·장난감·사립·기증·위탁·이동·학교·점자·장애·사용료·수수료·대출·명예 가 없고,
  도서관 일이 아닌 것(재활용·사람책·일부개정조례)도 빼고,
  조 제목에 명칭·위치·휴관·개관·대출·이용·열람·기능·업무·설치·직무·사무·관장 중 하나가 든 조가
  하나 이상 있는 조례를 가진 시군구. 한 시군구에 여럿이면 합쳐 읽는다.

부칙: 기본은 '## 부칙' 아래를 뺀다(--부칙포함 을 주면 넣는다).

새로 세는 유형(엄격판 — 조 제목 기준, 디지털 낱말만 본문)
  어린이·청소년 공간: 조 제목에 어린이·청소년·유아·아동 이 든 조
  이용자 참여: 조 제목에 참여·이용자위원·주민도서·도서선정·희망도서·의견·모니터·만족도·서포터즈 가 든 조
  디지털 조 제목: 조 제목에 전자·디지털·정보화·온라인·멀티미디어 가 들고 복사·인쇄 가 없는 조
  디지털 서비스 낱말: 조 제목+본문에 전자책·전자도서·디지털 자료/도서관/콘텐츠·온라인 회원/서비스/대출/열람·e-book
나중에 쓰려고 함께 세는 것(P028 맞대기)
  장애인 서비스 조: 조 제목에 장애인·장애·취약계층·소외 (감면·사용료 조는 빼고 따로 표시)
  기증 조: 조 제목에 기증·기부
"""
import csv, re, sys, os
from collections import defaultdict

ROOT = sys.argv[1].rstrip('/') + '/data/ordinance/'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'

NAME_OUT = re.compile('작은|장난감|사립|기증|위탁|이동|학교|점자|장애|사용료|수수료|대출|명예|재활용|사람책|일부개정조례')
RUN = re.compile('명칭|위치|휴관|개관|대출|이용|열람|기능|업무|설치|직무|사무|관장')

# 조 머리: 줄 맨 앞(머리표 # 있어도 됨) '제N조' 또는 '제N조의M' 다음 괄호 제목
HEAD = re.compile(r'(?m)^[#\s]*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*[\(（]([^)）\n]{1,50})[\)）]')


BUCHIK = re.compile(r'(?m)^#{1,6}\s*부\s*칙')
CUT_BUCHIK = True  # 부칙(시행일·경과조치)의 '제N조(...)'는 본문 조가 아니므로 뺀다 (2121 검증원 코드는 넣었음)


def strip_front(t):
    if t.startswith('---'):
        k = t.find('\n---', 3)
        if k > 0:
            t = t[k + 4:]
    if CUT_BUCHIK:
        m = BUCHIK.search(t)
        if m:
            t = t[:m.start()]
    return t


def split_articles(t):
    hs = list(HEAD.finditer(t))
    res = []
    for i, h in enumerate(hs):
        no = f"제{h.group(1)}조" + (f"의{h.group(2)}" if h.group(2) else '')
        end = hs[i + 1].start() if i + 1 < len(hs) else len(t)
        res.append((no, h.group(3).strip(), t[h.end():end]))
    return res


RULES = {
    '자원봉사(대조)': ('title', re.compile('봉사'), None),
    '어린이청소년공간': ('title', re.compile('어린이|청소년|유아|아동'), None),
    '이용자참여': ('title', re.compile(r'참여|이용자\s*위원|주민\s*도서|도서\s*선정|희망\s*도서|의견|모니터|만족도|서포터즈'), None),
    '디지털조제목': ('title', re.compile('전자|디지털|정보화|온라인|멀티미디어'), re.compile('복사|인쇄')),
    '디지털서비스낱말': ('text', re.compile(r'전자\s*책|전자\s*도서|디지털\s*(?:자료|도서관|콘텐츠)|온라인\s*(?:회원|서비스|대출|열람)|e-?book', re.I), None),
    '장애인서비스조': ('title', re.compile('장애|취약계층|소외'), re.compile('감면|사용료|수수료|면제')),
    '기증조': ('title', re.compile('기증|기부'), None),
}


def find(rule, arts):
    kind, pat, neg = rule
    hits = []
    for no, ti, bd in arts:
        if kind == 'title':
            if pat.search(ti) and not (neg and neg.search(ti)):
                hits.append(f'{no}({ti})')
        else:
            if pat.search(ti + ' ' + bd):
                hits.append(f'{no}({ti})')
    return hits


def main():
    rows = list(csv.DictReader(open(ROOT + 'index.csv', encoding='utf-8-sig')))
    g = defaultdict(list)
    for r in rows:
        if r['기초'].startswith('_') or r['종류'] != '조례':
            continue
        nm = r['자치법규명'].replace(' ', '')
        if '도서관' not in nm or NAME_OUT.search(nm):
            continue
        t = strip_front(open(ROOT + 'text/' + r['경로'] + '.md', encoding='utf-8').read())
        g[(r['광역'], r['기초'])].append((r['자치법규명'], split_articles(t)))
    den = {k: v for k, v in g.items() if any(RUN.search(ti) for _, a in v for _, ti, _ in a)}
    out_only = sorted(set(g) - set(den))
    print('분모', len(den), '경기', sum(k[0] == '경기도' for k in den),
          '시 단위', sum(k[1].endswith('시') for k in den), '| 이름만 맞고 운영 조 없음:', out_only)

    os.makedirs(OUT, exist_ok=True)
    detail = []
    cnt = {k: [0, 0] for k in RULES}
    for k in sorted(den):
        for t, rule in RULES.items():
            hits = []
            for name, arts in den[k]:
                hits += [f'{name} {h}' for h in find(rule, arts)]
            if hits:
                cnt[t][0] += 1
                cnt[t][1] += k[0] == '경기도'
                detail.append({'유형': t, '광역': k[0], '기초': k[1], '근거(조례 조번호(조 제목))': ' / '.join(hits)})
    N = len(den)
    for t, (a, b) in cnt.items():
        print(f'{t}: {a}/{N} ({a/N:.1%})  경기 {b}/31')
    bk = ('경기도', '부천시')
    print('부천:', {t: [h for _, arts in den[bk] for h in find(r, arts)] for t, r in RULES.items()})
    with open(os.path.join(OUT, 'P023_명단_새유형_2221.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['유형', '광역', '기초', '근거(조례 조번호(조 제목))'])
        w.writeheader(); w.writerows(detail)
    with open(os.path.join(OUT, 'P023_분모_206_2221.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['광역', '기초', '조례'])
        for k in sorted(den):
            w.writerow([k[0], k[1], ' / '.join(n for n, _ in den[k])])
    return den, cnt


if __name__ == '__main__':
    if '--부칙포함' in sys.argv:
        CUT_BUCHIK = False
        sys.argv.remove('--부칙포함')
        OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
    main()
