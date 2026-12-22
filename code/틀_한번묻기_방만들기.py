#!/usr/bin/env python3
"""P104 한 번 묻기: 방 여덟(ㄱ1~ㄱ4, ㄴ1~ㄴ4)을 저장소 밖에 만든다. 열쇠는 넣지 않는다.
쓰기: python3 code/틀_한번묻기_방만들기.py <저장소 밖 새 폴더> [gov-lib-data 폴더]
gov-lib-data 사본은 방들 옆에 하나만 둔다(이력 포함. 옛 총람 판이 이력에 있다)."""
import csv, os, shutil, subprocess, sys
뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
꾸 = os.path.join(뿌리, 'model/시험/한번-묻기/꾸러미')
커밋 = ['56124fd99595f7bb2491706bf463c19e0549af55', 'ad29c103977e4a369aa0fcc9077e7ae179cd42f8', '5daeb51fb58412cd68fb0178560600bc48d33626']
def 나누기(번호들):
    방 = {k + str(j + 1): [] for k in 'ㄱㄴ' for j in range(4)}
    for i, q in enumerate(번호들):
        방['ㄱ%d' % (i % 4 + 1)].append(q); 방['ㄴ%d' % ((i + i // 4) % 4 + 1)].append(q)
    return 방
def main():
    곳 = os.path.abspath(sys.argv[1]); 자료 = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/gov-lib-data'
    if (곳 + '/').startswith(뿌리 + '/'): sys.exit('방은 저장소 밖에 만든다')
    if os.path.exists(곳) and os.listdir(곳): sys.exit('빈 폴더가 아니다: ' + 곳)
    for c in 커밋:
        if subprocess.run(['git', '-C', 자료, 'cat-file', '-e', c + ':data/chongram-lib/list.csv'], capture_output=True).returncode:
            sys.exit(f'자료 저장소에 커밋 {c[:7]} 이 없다. 먼저: git -C {자료} fetch --depth 1 origin {c}')
    줄 = list(csv.DictReader(open(os.path.join(꾸, '물음.csv'), encoding='utf-8')))
    os.makedirs(곳, exist_ok=True)
    print('자료 사본 만드는 중'); shutil.copytree(자료, os.path.join(곳, 'gov-lib-data'), symlinks=True)
    글 = open(os.path.join(꾸, '과제.md'), encoding='utf-8').read()
    for 이름, 몫 in 나누기([r['번호'] for r in 줄]).items():
        d = os.path.join(곳, 이름); os.makedirs(d)
        open(os.path.join(d, '과제.md'), 'w', encoding='utf-8').write(글)
        with open(os.path.join(d, '물음.csv'), 'w', encoding='utf-8', newline='') as g:
            w = csv.DictWriter(g, 줄[0].keys()); w.writeheader(); w.writerows(r for r in 줄 if r['번호'] in 몫)
        print(d, len(몫), ' '.join(몫))
if __name__ == '__main__': main()
