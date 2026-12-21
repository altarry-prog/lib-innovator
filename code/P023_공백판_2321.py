# -*- coding: utf-8 -*-
"""P023 연구원(2026-12-21 23시) — 띄어쓰기 규칙을 하나로 정해 C023-14·15·17 다시 세기, C023-18 기증 조를 받는/주는 조항으로 나누기.

쓰는 법: python3 code/P023_공백판_2321.py <gov-lib-data 경로> <출력 폴더>
원천: gov-lib-data data/ordinance/index.csv · text/ (국가법령정보센터 자치법규, 2026-12-21 수집)
분모·조 나누기·부칙 빼기: code/P023_엄격판_2221.py 를 그대로 가져다 씀(206곳, 조례만, '## 부칙' 아래 뺌, 머리 '---' 덩이 뺌).

띄어쓰기 규칙(두 판)
  공백무시판(기본): 조 제목 + ' ' + 조 본문에서 모든 공백·줄바꿈(\\s)을 지운 뒤 붙여 쓴 낱말을 찾는다.
  붙여쓴판: 원문 그대로(공백을 지우지 않고) 붙여 쓴 낱말만 찾는다.
낱말
  디지털 서비스(C023-14 본문): 전자책·전자도서·디지털자료·디지털도서관·디지털콘텐츠·온라인회원·온라인서비스·온라인대출·온라인열람·ebook·e-book(대소문자 무시, 앞에 영문자가 붙으면 뺌 — "onebook" 막기)
  독서동아리(C023-15·17): '독서동아리' 바로 뒤가 '실'·'방'이면 뺌
  상호대차(C023-15): '상호대차'
읽는 범위
  A(C023-14·15) = 분모 206곳의 도서관 직접 운영 조례(엄격판 분모 조례) 조 전체(조 제목+본문)
  B(C023-17) = 206곳 각 시군구의 '조례'(규칙 뺌) 중 이름(빈칸 지움)에 '도서관' 또는 '독서'가 든 모든 조례, 머리 덩이·부칙 뺀 전체 글
기증(C023-18): 조 제목에 기증·기부가 든 조(A 범위) 중
  주는 조항 = 조 본문 첫 항(②·첫 '다.' 앞)에 '(개인|기관|단체|주민|신청자) … 기증할 수 있다'(40자 안) 또는 '무상으로 기증할 수 있다'가 있고,
              같은 첫 항에 '누구나·하고자·하려는·도서관에 기증'이 없는 것(도서관·시장 쪽이 책을 내줌)
  받는 조항 = 그 밖의 기증·기부 조 전부(도서관이 기증·기부를 받거나 받은 자료를 관리)
  받는 조항 안의 재기증 딸림 = 받는 조항 본문에 '재기증·재 기증·무상으로 제공·재배포'가 있는 것(받은 것 중 맞지 않는 자료를 내보냄)
  한 시군구에 둘 다 있으면 둘 다로 센다.
"""
import csv, re, sys, os, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = sys.argv[1].rstrip('/')
OUT = sys.argv[2]
sys.argv = [sys.argv[0], ROOT, '/tmp']
import P023_엄격판_2221 as M

W = {
    '디지털서비스본문': re.compile(r'전자책|전자도서|디지털(?:자료|도서관|콘텐츠)|온라인(?:회원|서비스|대출|열람)|(?<![a-z])e-?book', re.I),
    '독서동아리': re.compile(r'독서동아리(?!실|방)'),
    '상호대차': re.compile(r'상호대차'),
}


def hit(pat, text, squash):
    return bool(pat.search(re.sub(r'\s+', '', text) if squash else text))


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        den, _ = M.main()
    O = ROOT + '/data/ordinance/'
    keys = sorted(den)
    res, rows = {}, []
    for w, pat in W.items():
        for sq in (True, False):
            s = {k for k in keys if any(hit(pat, ti + ' ' + bd, sq) for _, a in den[k] for _, ti, bd in a)}
            res[(w, 'A', sq)] = s
    # B 범위
    idx = list(csv.DictReader(open(O + 'index.csv', encoding='utf-8-sig')))
    B = {k: [] for k in keys}
    for r in idx:
        k = (r['광역'], r['기초'])
        if k in B and r['종류'] == '조례':
            nm = r['자치법규명'].replace(' ', '')
            if '도서관' in nm or '독서' in nm:
                B[k].append(M.strip_front(open(O + 'text/' + r['경로'] + '.md', encoding='utf-8').read()))
    for sq in (True, False):
        res[('독서동아리', 'B', sq)] = {k for k in keys if any(hit(W['독서동아리'], t, sq) for t in B[k])}
    os.makedirs(OUT, exist_ok=True)
    print('분모', len(keys))
    for (w, sc, sq) in sorted({(a, b, True) for a, b, _ in res}):
        on, off = res[(w, sc, True)], res[(w, sc, False)]
        add = sorted(on - off)
        print(f'{w} {sc}: 공백무시 {len(on)} (경기 {sum(k[0]=="경기도" for k in on)}) / 붙여쓴 {len(off)} (경기 {sum(k[0]=="경기도" for k in off)}) / 붙여쓴에만 {sorted(off-on)} / 공백무시에만 {add} / 부천 {("경기도","부천시") in on}')
        for k in sorted(on | off):
            rows.append({'유형': f'{w}({sc})', '광역': k[0], '기초': k[1], '공백무시판': int(k in on), '붙여쓴판': int(k in off)})
    with open(os.path.join(OUT, 'P023_공백판_명단_2321.csv'), 'w', encoding='utf-8', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    # 기증
    GIVE = re.compile(r'(?:개인|기관|단체|주민|신청자).{0,40}기증할\s*수\s*있다|무상으로\s*기증할\s*수\s*있다')
    NOTG = re.compile(r'누구나|하고자|하려는|도서관에\s*(?:자료를\s*)?기증')
    RE_G = re.compile(r'재\s*기증|무상으로\s*제공|재배포')
    drows, give, recv, regive = [], set(), set(), set()
    for k in keys:
        for name, a in den[k]:
            for no, ti, bd in a:
                if not re.search('기증|기부', ti):
                    continue
                b = re.sub(r'\s+', ' ', bd)
                first = re.split(r'다\.|②', b)[0] + '다.'
                g = bool(GIVE.search(first)) and not NOTG.search(first)
                kind = '주는' if g else '받는'
                (give if g else recv).add(k)
                rg = (not g) and bool(RE_G.search(b))
                if rg:
                    regive.add(k)
                drows.append({'광역': k[0], '기초': k[1], '조례': name, '조': f'{no}({ti})', '나눔': kind, '받는 조 안 재기증 딸림': int(rg)})
    any_ = give | recv
    print(f'기증 조 있는 곳 {len(any_)} (경기 {sum(k[0]=="경기도" for k in any_)}) / 받는 {len(recv)} / 주는 {len(give)} / 둘 다 {len(give & recv)} / 주는 것만 {sorted(give-recv)} / 받는 조 안 재기증 딸림 {len(regive)} / 부천 받는 {("경기도","부천시") in recv} 주는 {("경기도","부천시") in give}')
    print('주는 조항 곳:', sorted(give))
    with open(os.path.join(OUT, 'P023_기증_받는주는_2321.csv'), 'w', encoding='utf-8', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(drows[0])); wr.writeheader(); wr.writerows(drows)


if __name__ == '__main__':
    main()
