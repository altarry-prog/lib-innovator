#!/usr/bin/env python3
"""P121 여러 도시 규칙 한꺼번에 묻기: 조문 묶음의 글자 수를 재고, 저장소 밖에 방 셋을 만든다. 정의는 model/시험/여러-도시-묻기/시험.md 1절.
쓰기: python3 code/P121_방.py                    글자 수만 (C121-01)
      python3 code/P121_방.py <저장소 밖 새 폴더>  방 가·나·다도 만든다.   자료 자리는 환경변수 ORD"""
import csv, os, re, shutil, sys
뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
꾸러미 = os.path.join(뿌리, 'model/시험/여러-도시-묻기/꾸러미')
ORD = os.environ.get('ORD', '/home/claude/gov-lib-data/data/ordinance')
빼는말 = re.compile('작은도서관|학교도서관|위원회|기금|장애|점자|등록|장난감|이동도서관|기증')
한이름 = {'전라남도': '전남광주통합특별시', '광주광역시': '전남광주통합특별시'}

def 본문(경로):
    t = open(f'{ORD}/text/{경로}.md', encoding='utf-8').read()
    m = re.match(r'\s*---\n.*?\n---\n', t, re.S)
    return (t[m.end():] if m else t).strip()

def 읽기():
    표 = {}
    for r in csv.DictReader(open(f'{ORD}/index.csv', encoding='utf-8-sig')):
        if not r['기초'] or r['기초'].startswith('_') or '도서관' not in r['자치법규명'] or 빼는말.search(r['자치법규명']): continue
        표.setdefault((한이름.get(r['광역'], r['광역']), r['기초']), []).append((r['경로'], 본문(r['경로'])))
    return {k: sorted(표[k]) for k in sorted(표)}

def 조들(글):
    """'#' 으로 시작하고 '제N조'가 이어지는 줄부터, '#' 으로 시작하는 다음 줄 바로 앞까지가 한 조. (조 이름, 토막)"""
    지금, 모음 = None, []
    for 줄 in 글.splitlines(keepends=True):
        if 줄.startswith('#'):
            m = re.match(r'#+\s*(제\d+조(?:의\d+)?)', 줄)
            지금 = [m.group(1), ''] if m else None
            if m: 모음.append(지금)
        if 지금: 지금[1] += 줄
    return 모음

def 크기(표, 곳들):
    글 = [t for k in 곳들 for _, t in 표[k]]
    조 = [x for t in 글 for _, x in 조들(t) if '대출' in x]
    return len(곳들), len(글), sum(map(len, 글)), len(조), sum(map(len, 조))

def main():
    표 = 읽기(); 경기 = [k for k in 표 if k[0] == '경기도']
    print('묶음 | 곳 | 문서 | 전문 글자 | 대출이 든 조 | 그 조들의 글자')
    print('경기도 |', *크기(표, 경기)); print('전국 |', *크기(표, list(표)))
    if len(sys.argv) < 2: return
    곳 = os.path.realpath(sys.argv[1])
    if (곳 + '/').startswith(os.path.realpath(뿌리) + '/'): sys.exit('방은 저장소 밖에 만든다')
    if os.path.exists(곳) and os.listdir(곳): sys.exit('빈 폴더가 아니다: ' + 곳)
    for 방 in '가나다':
        os.makedirs(f'{곳}/{방}')
        shutil.copy(f'{꾸러미}/물음.md', f'{곳}/{방}/')
        # '낱말' 칸은 채점용이라 방에는 넣지 않는다
        줄 = list(csv.reader(open(f'{꾸러미}/문항.csv', encoding='utf-8')))
        csv.writer(open(f'{곳}/{방}/문항.csv', 'w', encoding='utf-8', newline='')).writerows(r[:4] for r in 줄)
        if 방 == '가':
            글 = '\n\n'.join(f'# [{k[1]}] {os.path.basename(p)}\n\n{t}' for k in 경기 for p, t in 표[k])
            open(f'{곳}/가/묶음.md', 'w', encoding='utf-8').write(글); print('가 묶음 글자', len(글)); continue
        for k in 경기:
            os.makedirs(f'{곳}/{방}/조문/{k[1]}')
            for p, t in 표[k]: open(f'{곳}/{방}/조문/{k[1]}/{os.path.basename(p)}.md', 'w', encoding='utf-8').write(t + '\n')
    print('방 셋', 곳)
if __name__ == '__main__': main()
