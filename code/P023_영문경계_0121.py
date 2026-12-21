# -*- coding: utf-8 -*-
"""P023 연구원(2026-12-22 01시) — gpt(아스트라 0102) 판정에 따라 다시 세기.

쓰는 법: python3 code/P023_영문경계_0121.py <gov-lib-data 경로> <출력 폴더>
원천: gov-lib-data data/ordinance/index.csv · text/ (국가법령정보센터 자치법규, 2026-12-21 수집, 공공저작물·변환본 MIT)
분모·조 나누기·부칙 빼기: code/P023_엄격판_2221.py 그대로(206곳, 조례만, '## 부칙' 아래 뺌, 머리 '---' 덩이 뺌).

1) 디지털 서비스 낱말(C023-14 를 대신함)
   한글 낱말: 전자책·전자도서·디지털자료·디지털도서관·디지털콘텐츠·온라인회원·온라인서비스·온라인대출·온라인열람
     - 공백무시판: 조 제목+' '+조 본문에서 모든 공백을 지운 뒤 찾음
     - 붙여쓴판: 원문 그대로 찾음
   영문 낱말: e-book·ebook (끝에 s 붙어도 됨) — 두 판 모두 **공백을 지우기 전 원문**에서
     대소문자 무시, 앞뒤가 영문자가 아닌 낱말 경계로 찾음: (?<![A-Za-z])e-?books?(?![A-Za-z])
     ('one city one book' 은 원문에서 'one book' 이라 걸리지 않음)
   조 제목은 따로 셈: 제목에 전자·디지털·정보화·온라인·멀티미디어가 들고 복사·인쇄가 없는 조
2) 기증 조(C023-18 를 나눔) — 기증·기부 제목 조, 주는/받는 나눔은 code/P023_공백판_2321.py 와 같음.
   받는 조 본문(공백 하나로 줄임)에서 '받은 자료를 다시 내보냄' 표현을 판별로 나눠 셈:
     재기증   = '재기증' 또는 '재 기증'
     다시기증 = '다시 기증' 또는 '다시기증'
     무상배부 = '무상' 다음 10자 안에 '배부·제공·양여·분양' (예: 무상으로 배부, 무상 제공)
     이관     = '이관'
     재배포   = '재배포'
"""
import csv, re, sys, os, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = sys.argv[1].rstrip('/')
OUT = sys.argv[2]
sys.argv = [sys.argv[0], ROOT, OUT]
import P023_엄격판_2221 as M

KO = re.compile(r'전자책|전자도서|디지털(?:자료|도서관|콘텐츠)|온라인(?:회원|서비스|대출|열람)')
EN = re.compile(r'(?<![A-Za-z])e-?books?(?![A-Za-z])', re.I)
TITLE = re.compile(r'전자|디지털|정보화|온라인|멀티미디어')
GIVE = re.compile(r'(?:개인|기관|단체|주민|신청자).{0,40}기증할\s*수\s*있다|무상으로\s*기증할\s*수\s*있다')
NOTG = re.compile(r'누구나|하고자|하려는|도서관에\s*(?:자료를\s*)?기증')
RG = {
    '재기증': re.compile(r'재\s?기증'),
    '다시기증': re.compile(r'다시\s?기증'),
    '무상배부': re.compile(r'무상.{0,10}?(?:배부|제공|양여|분양)'),
    '이관': re.compile(r'이관'),
    '재배포': re.compile(r'재배포'),
}


def gg(s):
    return sum(k[0] == '경기도' for k in s)


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        den, _ = M.main()
    keys = sorted(den)
    os.makedirs(OUT, exist_ok=True)
    print('분모', len(keys))
    # 1) 디지털
    tset, sq, raw, en, enarts = set(), set(), set(), set(), []
    for k in keys:
        for name, a in den[k]:
            for no, ti, bd in a:
                if TITLE.search(ti) and not re.search('복사|인쇄', ti):
                    tset.add(k)
                t = ti + ' ' + bd
                e = bool(EN.search(t))
                if e:
                    en.add(k); enarts.append((k, name, no, ti))
                if e or KO.search(re.sub(r'\s+', '', t)):
                    sq.add(k)
                if e or KO.search(t):
                    raw.add(k)
    print('디지털 조 제목', len(tset))
    print(f'디지털 본문 공백무시 {len(sq)}(경기 {gg(sq)}) / 붙여쓴 {len(raw)}(경기 {gg(raw)}) / 공백무시에만 {sorted(sq-raw)} / 부천 {("경기도","부천시") in sq}')
    print('영문 낱말만으로 걸린 곳', sorted(en), enarts)
    print('공백무시 명단', sorted(sq))
    rows = [{'광역': k[0], '기초': k[1], '공백무시판': int(k in sq), '붙여쓴판': int(k in raw), '영문낱말': int(k in en)} for k in sorted(sq | raw)]
    with open(os.path.join(OUT, 'P023_디지털_영문경계_0121.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    # 2) 기증
    give, recv, hits = set(), set(), {n: set() for n in RG}
    bc = []
    for k in keys:
        for name, a in den[k]:
            for no, ti, bd in a:
                if not re.search('기증|기부', ti):
                    continue
                b = re.sub(r'\s+', ' ', bd)
                first = re.split(r'다\.|②', b)[0] + '다.'
                g = bool(GIVE.search(first)) and not NOTG.search(first)
                (give if g else recv).add(k)
                if g:
                    continue
                for n, p in RG.items():
                    if p.search(b):
                        hits[n].add(k)
                if k == ('경기도', '부천시'):
                    bc.append((name, no, ti, {n: bool(p.search(b)) for n, p in RG.items()}))
    anyg = give | recv
    print(f'기증 제목 {len(anyg)}(경기 {gg(anyg)}) 받음 {len(recv)} 줌 {len(give)} 둘 다 {len(give&recv)} 줌만 {sorted(give-recv)}')
    for n, s in hits.items():
        print(f'  {n}: {len(s)}(경기 {gg(s)}) 부천 {("경기도","부천시") in s}')
    u = lambda *ns: set().union(*[hits[n] for n in ns])
    for lab, ns in [('재기증∪다시기증', ('재기증', '다시기증')), ('+무상배부', ('재기증', '다시기증', '무상배부')),
                    ('+이관', ('재기증', '다시기증', '무상배부', '이관')), ('+재배포(옛 67 정의 비교)', ('재기증', '무상배부', '재배포'))]:
        s = u(*ns)
        print(f'  {lab}: {len(s)}(경기 {gg(s)}) 부천 {("경기도","부천시") in s}')
    print('부천 받는 조', bc)
    rows = [{'광역': k[0], '기초': k[1], **{n: int(k in hits[n]) for n in RG}} for k in sorted(set().union(*hits.values()))]
    with open(os.path.join(OUT, 'P023_재기증_표현_0121.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == '__main__':
    main()
