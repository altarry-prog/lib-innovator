#!/usr/bin/env python3
"""P103 맡김 기준표: 표본 명단·묶음 크기를 내고, 저장소 밖에 방을 만든다. 정의는 model/시험/맡김-기준표/시험.md 3·4절.
쓰기: python3 code/P103_방.py                      명단.csv·방크기.csv 만 쓴다
      python3 code/P103_방.py <저장소 밖 새 폴더>    방 일곱과 정답 방 둘도 만든다
자료 자리는 ORD 환경변수로 바꿀 수 있다."""
import csv, os, random, re, sys
뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
시험 = os.path.join(뿌리, 'model/시험/맡김-기준표')
ORD = os.environ.get('ORD', '/home/claude/gov-lib-data/data/ordinance')
빼는말 = re.compile('작은도서관|학교도서관|위원회|기금|장애|점자|등록|장난감|이동도서관|기증')
한이름 = {'전라남도': '전남광주통합특별시', '광주광역시': '전남광주통합특별시'}
단계들 = ['1곳', '5곳', '20곳', '80곳', '전부']
방들 = {'가1': ['1곳', '5곳'], '가2': ['20곳'], '가3': ['80곳'],
       '나1': ['1곳', '5곳', '20곳'], '나2': ['80곳', '전부'],
       '다1': ['1곳', '5곳', '20곳'], '다2': ['80곳', '전부'],
       '정답1': ['80곳', '전부'], '정답2': ['80곳', '전부']}

def 본문(경로):
    t = open(f'{ORD}/text/{경로}.md', encoding='utf-8').read()
    m = re.match(r'\s*---\n.*?\n---\n', t, re.S)   # 머리말(공포일·담당부서·첨부 주소)은 뺀다
    return (t[m.end():] if m else t).strip() + '\n'

def 읽기():
    표 = {}
    for r in csv.DictReader(open(f'{ORD}/index.csv', encoding='utf-8-sig')):
        if not r['기초'] or r['기초'].startswith('_') or '도서관' not in r['자치법규명'] or 빼는말.search(r['자치법규명']): continue
        표.setdefault((한이름.get(r['광역'], r['광역']), r['기초']), []).append((r['경로'], 본문(r['경로'])))
    return {k: sorted(표[k]) for k in sorted(표)}

def 뽑기(표):
    안쓴 = {(r['광역(합친 이름)'], r['기초']) for r in csv.DictReader(open(os.path.join(뿌리, '출품/시연/도서관-규칙-답하기/시군구-명단.csv'), encoding='utf-8-sig')) if not r['쓰임']}
    틀 = [k for k, v in 표.items() if k in 안쓴 and any('대출' in t for _, t in v)]
    s = random.Random(103).sample(틀, 80)
    return 틀, {'1곳': s[:1], '5곳': s[:5], '20곳': s[:20], '80곳': s, '전부': list(표)}

def 묶음(표, 곳들):
    return '\n'.join(f'\n# [{" ".join(k)}] {os.path.basename(p)}\n\n{t}' for k in 곳들 for p, t in 표[k])

def 쓰기(길, 글):
    os.makedirs(os.path.dirname(길), exist_ok=True)
    open(길, 'w', encoding='utf-8').write(글)

def main():
    표 = 읽기(); 틀, 단 = 뽑기(표)
    with open(f'{시험}/명단.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['차례', '광역', '기초', '처음 드는 단계', '볼 문서 수', '글자 수'])
        순 = 단['80곳'] + [k for k in 단['전부'] if k not in set(단['80곳'])]
        for i, k in enumerate(순, 1):
            w.writerow([i, *k, next(d for d in 단계들 if k in 단[d]), len(표[k]), sum(len(t) for _, t in 표[k])])
    with open(f'{시험}/방크기.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['단계', '곳 수', '볼 문서 수', '묶음 글자 수', '묶음 바이트'])
        for d in 단계들:
            g = 묶음(표, 단[d]); 줄 = [d, len(단[d]), sum(len(표[k]) for k in 단[d]), len(g), len(g.encode())]
            w.writerow(줄); print(*줄)
    print('뽑는 틀', len(틀))
    if len(sys.argv) < 2: return
    곳 = os.path.realpath(sys.argv[1])
    if (곳 + '/').startswith(os.path.realpath(뿌리) + '/'): sys.exit('방은 저장소 밖에 만든다')
    if os.path.exists(곳) and os.listdir(곳): sys.exit('빈 폴더가 아니다: ' + 곳)
    물음 = open(f'{시험}/물음.md', encoding='utf-8').read()
    for 방, 몫 in 방들.items():
        쓰기(f'{곳}/{방}/물음.md', 물음)
        for d in 몫:
            if 방[0] == '가': 쓰기(f'{곳}/{방}/{d}/묶음.md', 묶음(표, 단[d])); continue
            쓰기(f'{곳}/{방}/{d}/곳-명단.txt', '\n'.join(' '.join(k) for k in 단[d]) + '\n')
            for k in 단[d]:
                for p, t in 표[k]:
                    종류 = p.split('/')[-2]
                    쓰기(f'{곳}/{방}/{d}/조문/{" ".join(k)}/{종류}_{os.path.basename(p)}.md', t)
    print('방', len(방들), 곳)
if __name__ == '__main__': main()
