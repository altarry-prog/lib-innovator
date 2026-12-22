#!/usr/bin/env python3
"""P099 '다른 곳은 이 조를 넣었다' — 신설 표시로 2023년 말 판을 되살린다.
규칙은 출품/시연/다음에-넣을-조/시험.md 2절. 쓰는 법: python3 -I code/시연_다음조_되살리기.py [gov-lib-data 경로]
(혼자 돌리면 수를 센다. 다른 스크립트는 읽기()를 불러 쓴다.)"""
import csv, re, os, sys, collections

기본 = '/home/claude/gov-lib-data'
해 = r'(20[0-3]\d|19\d\d)'
머리 = re.compile(r'^#{3,6} *(제\d+조(?:의\d+)?)[ \t]*(.*)$', re.M)
장머리 = re.compile(r'^## .*$', re.M)
# 조 전체의 신설 표시: '본조신설·조 신설·조문신설·본조 신설' 뒤 첫 해
본조 = re.compile(r'[\[〔<〈(][^\]〕>〉\n]{0,12}(?:본\s*조|조\s*문|(?<![가-힣])조)\s*신\s*설[^\d\n]{0,6}' + 해)
# 조 제목 바로 뒤 첫 글자가 '<신설 해…>' 또는 '[신설 해…]' 인 것(항이 아니라 조 전체)
맨앞 = re.compile(r'^\s*[\[〔<〈]\s*신\s*설[^\d\n]{0,3}' + 해)
본장 = re.compile(r'[\[〔<〈]\s*본\s*장\s*신\s*설[^\d\n]{0,3}' + 해)
옮김 = re.compile(r'제\d+조(?:의\d+)?에서\s*(?:이동|이전)')


def 종류(이름):
    n = 이름.replace(' ', '')
    if '서점' in n: return '서점'
    if '작은도서관' in n: return '작은도서관'
    if '도서관' in n: return '도서관'
    if '독서' in n or '책읽' in n or '북스타트' in n: return '독서'
    return '그밖'


def 조들(본문):
    """본칙의 (조번호, 제목, 본문, 신설해 또는 None)"""
    본칙 = re.split(r'^#+ *부\s*칙', 본문, flags=re.M)[0]
    머리들 = list(머리.finditer(본칙))
    끝점 = sorted([m.start() for m in 머리들] + [m.start() for m in 장머리.finditer(본칙)] + [len(본칙)])
    나옴 = []
    for m in 머리들:
        끝 = min(e for e in 끝점 if e > m.start())
        글 = 본칙[m.end():끝]
        뒤 = m.group(2).strip()
        t = re.match(r'\((.*?)\)\s*([\[<〔〈].*)?$', 뒤)
        제목 = t.group(1).strip() if t else ''
        if re.search(r'삭\s*제', 제목) or not re.search(r'[가-힣]', 제목): 제목 = ''  # '(삭제 2023. 10. 5.)' 꼴
        해들 = [int(x) for x in 본조.findall(글 + ' ' + 뒤)]
        a = 맨앞.match(글)
        if not 해들 and a: 해들 = [int(a.group(1))]
        if not 해들 and 본장.search(글) and not 옮김.search(글): 해들 = [int(본장.search(글).group(1))]
        나옴.append((m.group(1), 제목, 글, max(해들) if 해들 else None))
    return 나옴


def 부칙줄(본문):
    p = re.split(r'^#+ *부\s*칙.*$', 본문, flags=re.M)
    return [l.strip() for l in '\n'.join(p[1:]).split('\n') if re.match(r'\s*부\s*칙', l)]


def 읽기(밑=기본):
    표 = []
    for r in csv.DictReader(open(밑 + '/data/ordinance/index.csv', encoding='utf-8-sig')):
        if r['종류'] != '조례': continue
        글 = open(밑 + '/data/ordinance/text/' + r['경로'] + '.md', encoding='utf-8').read()
        본문 = 글.split('\n---', 1)[1]
        부 = 부칙줄(본문)
        머 = [re.split(r'이 (?:조례|규칙)|제1조|①', l)[0][:120] for l in 부]
        까닭 = ''
        첫해 = re.search(해, 머[0]) if 머 else None
        옛해 = [int(x) for x in re.findall(해 + r'\s*[.ㆍ년]', 본문) if int(x) <= 2023]
        if r['제개정구분'] == '제정' and r['공포일자'] >= '2024': 까닭 = '2024뒤 제정'
        elif r['제개정구분'] == '전부개정' and r['공포일자'] >= '2024': 까닭 = '2024뒤 전부개정'
        elif 첫해 and int(첫해.group(1)) >= 2024: 까닭 = '2024뒤 제정·전부개정(첫 부칙)'
        elif any(re.search(r'전부\s*개정', h) and re.search(r'202[456]', h) for h in 머): 까닭 = '2024뒤 전부개정(부칙)'
        elif r['공포일자'] >= '2024' and not 첫해 and not 옛해: 까닭 = '제정 해 모름'
        표.append(dict(r, 조=조들(본문), 뺌=까닭, 갈래종류=종류(r['자치법규명'])))
    return 표


if __name__ == '__main__':
    표 = 읽기(sys.argv[1] if len(sys.argv) > 1 else 기본)
    C = collections.Counter
    print('조례', len(표), C(r['갈래종류'] for r in 표))
    print('뺀 까닭', C(r['뺌'] or '씀' for r in 표))
    print('전부개정이 마지막(2023까지)', sum(r['제개정구분'] == '전부개정' and r['공포일자'] < '2024' for r in 표))
    for 이름, 묶음 in (('모두', 표), ('쓸 것', [r for r in 표 if not r['뺌']])):
        n = [(r, a) for r in 묶음 for a in r['조'] if a[3] and a[3] >= 2024]
        print(이름, '신설 조', len(n), '제목 있음', sum(bool(a[1]) for _, a in n), '조례', len({r['자치법규ID'] for r, _ in n}),
              '해', sorted(C(a[3] for _, a in n).items()), C(r['갈래종류'] for r, _ in n))
