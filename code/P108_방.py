#!/usr/bin/env python3
"""P108: 안-1~3(물음만), 밖-1~3(물음·표본·조문) 방을 저장소 밖에 만든다. 정답·채점·남의 답은 넣지 않는다.
쓰기: python3 code/P108_방.py <저장소 밖 폴더> [gov-lib-data 폴더]"""
import csv, os, shutil, sys
뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
둘째 = os.path.join(뿌리, '출품/시연/도서관-규칙-답하기/채점/둘째')
꾸 = os.path.join(뿌리, 'model/시험/바닥선-깨끗한가/꾸러미')

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    방 = os.path.abspath(sys.argv[1]); 자료 = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/gov-lib-data'
    if (방 + '/').startswith('/home/claude/'): sys.exit('방은 저장소 밖에 만든다')
    이름들 = [f'{k}-{i}' for k in ('안', '밖') for i in (1, 2, 3)]
    있음 = [n for n in 이름들 if os.path.exists(os.path.join(방, n))]
    if 있음: sys.exit('이미 있는 방: ' + ' '.join(있음) + ' (답이 있을 수 있어 덮지 않음)')
    지시 = open(os.path.join(둘째, '바닥선-지시.md'), encoding='utf-8').read()
    물음 = '\n\n'.join(l[2:] for l in 지시.splitlines() if l.startswith('> '))
    assert 'Q1' in 물음 and 'Q6' in 물음 and '지어내지' in 물음
    표본 = list(csv.reader(open(os.path.join(둘째, '표본.csv'), encoding='utf-8-sig')))
    곳 = {}
    for r in 표본[1:]: 곳[int(r[0])] = (r[1], r[2])
    assert len(곳) == 20
    질문 = ('# 물음\n\n' + 물음 + '\n\n# 20곳\n\n' + '\n'.join(f'{n}. {a} {b}' for n, (a, b) in sorted(곳.items()))
          + '\n\n# 답 꼴\n\nCSV(UTF-8), 첫 줄은 `차례,광역,기초,물음,문서,조,값`, 그 아래 120줄(20곳 × Q1~Q6). '
            '문서는 자치법규 이름(파일 이름에서 `.md` 를 뺀 것). 값에 쉼표가 들면 따옴표로 묶는다.\n')
    for n in 이름들:
        d = os.path.join(방, n); os.makedirs(d)
        open(os.path.join(d, '질문.md'), 'w', encoding='utf-8').write(질문)
        if n.startswith('밖'):
            with open(os.path.join(d, '표본.csv'), 'w', encoding='utf-8', newline='') as g:
                w = csv.writer(g); w.writerow(['차례', '광역', '기초', '볼 문서 경로(조문/ 아래, .md)']); w.writerows(표본[1:])
            for r in 표본[1:]:
                to = os.path.join(d, '조문', r[3] + '.md'); os.makedirs(os.path.dirname(to), exist_ok=True)
                shutil.copyfile(os.path.join(자료, 'data/ordinance/text', r[3] + '.md'), to)
        print(d, sum(len(f) for _, _, f in os.walk(d)), '파일')
    for k in ('안', '밖'):
        t = open(os.path.join(꾸, f'띄울말-{k}.md'), encoding='utf-8').read().replace('{방}', 방)
        open(os.path.join(방, f'띄울말-{k}.md'), 'w', encoding='utf-8').write(t)
    print('띄울말의 {번호} 만 1·2·3 으로 바꿔 띄운다')
if __name__ == '__main__': main()
