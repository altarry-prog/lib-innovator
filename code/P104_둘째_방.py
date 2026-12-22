#!/usr/bin/env python3
"""P104 둘째 판: 물음이 되는 주장을 먼저 거르고, 25개 이상이면 뽑아 방을 만든다. 규칙은 model/시험/한번-묻기-둘째/시험.md 2~5절.
세기만:   python3 code/P104_둘째_방.py [--자세히]
방 만들기: python3 code/P104_둘째_방.py --방 <저장소 밖 새 폴더> [--열쇠 <방이 아닌 곳의 csv>]   (25개 미만이면 만들지 않고 멈춘다)"""
import argparse, csv, glob, os, random, re, subprocess, sys, yaml
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
자료밑 = '/home/claude/'
공개 = {'gov-lib-data', 'culture-standard', 'culture-files'}
적어도, 뽑을수, 씨앗 = 25, 30, 205
# 7번(읽어서 뺀 것): 번호 → 까닭. 표에 없고 읽었음에도 없는 번호가 나오면 '안 읽음'으로 알린다.
읽고뺌 = {
 'C010-14': 'ㄱ "v2"·"A1"의 풀이가 문장에 없음',
 'C017-09': 'ㄴ 영업중을 어느 칸으로 골랐는지, 건물을 어떻게 묶었는지 없음(검증원 칸에만 있음)',
 'C023-06': 'ㄴ 조 고르는 말이 "등"으로 끝남',
 'C023-13': 'ㄱ "206곳"의 풀이가 없음', 'C023-15': 'ㄱ "206곳"의 풀이가 없음', 'C023-16': 'ㄱ "206곳"의 풀이가 없음',
 'C033-08': 'ㄱ "넓은판"의 풀이가 없음',
 'C102-02': 'ㄷ gpt: 도로명을 붙여 읽는 규칙을 더해야 이 값(안 붙이면 587)',
}
읽었음 = set('C010-16 C017-11 C028-01 C033-01 C035-01 C035-09 C035-11 C038-01 C038-05 C038-06 C039-01 C040-03 C041-04 C042-01 C042-02 C042-03 C042-04 C042-05 '
          'C046-19 C046-20 C088-17 C089-01 C089-05 C092-02 C102-01 C102-03 C017-12 C033-05 C039-02'.split())
# 4절: 번호 → 문장에서 더 가릴 글자들(답을 셈해 낼 수 있음) / 가리지 않을 숫자들(문턱)
더가림 = {
 'C033-01': ['3,430건/671(넓은)/781(엄격)'], 'C035-09': ['5,876.6억 원'], 'C089-01': ['59.5%'], 'C046-19': ['22.0%'],
 'C035-01': ['0~9년 180, 10~19년 263, 20~29년 135, 30~39년 112, 40년 이상 33'],
}
남김 = {'C010-16': ['7.0', '8.0']}
날때 = re.compile(r'20\d\d[-.]\d{1,2}[-.]\d\d(?:-\d{4})?|(?<![\d-])\d\d-\d\d(?![\d-])|\d\d:\d\d|(?:\d\d~)?\d\d시|\d+(?:조(?:의\d+)?|의\d+)')   # 날짜·시각·조 번호
수 = re.compile(r'(?<![\d.,])\d[\d,]*(?:\.\d+)?(?![\d])')


def 저장소(x): return [re.sub(r'\s*\(공개\)$', '', str(s.get('저장소') if isinstance(s, dict) else s)) for s in (x.get('원천') or [])]
def gpt부분(t): return ' '.join(p for p in re.split(r' \| | / (?=gpt|검증원)', t) if 'gpt' in p.lower())
def 숫자들(t):
    t = re.sub(r'\([^()]*(?:code/|lab/)[^()]*\)|C\d{3}-\d+|(?:code|lab)/\S+', ' ', t)
    t = 날때.sub(' ', t)
    return [m.group().rstrip(',').replace(',', '') for m in 수.finditer(t)]
def 자리(v): return len(v.split('.')[1]) if '.' in v else 0
def 같나(본, 셈): return 본 == 셈 or (자리(본) > 0 and 자리(셈) > 자리(본) and Decimal(셈).quantize(Decimal(1).scaleb(-자리(본)), ROUND_HALF_UP) == Decimal(본))
def 값고르기(x):
    글, g = 날때.sub(lambda m: ' ' * len(m.group()), str(x['주장'])), 숫자들(gpt부분(str(x.get('검증원_계산') or '')))
    칸 = [(m.group().rstrip(',').replace(',', ''), m.start(), m.start() + len(m.group().rstrip(','))) for m in 수.finditer(글)]
    for v in 숫자들(str(x.get('연구원_계산') or '')) or g:
        if '.' not in v and int(v) < 10: continue
        곳 = [c for c in 칸 if 같나(c[0], v)]
        if len(곳) == 1 and ('.' in 곳[0][0] or int(곳[0][0]) >= 10) and (not g or any(같나(곳[0][0], h) for h in g)): return 곳[0]


def 커밋있나(t, 저):
    return all(any(subprocess.run(['git', '-C', 자료밑 + r, 'cat-file', '-e', c], capture_output=True).returncode == 0 for r in 저) for c in set(re.findall(r'(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])', t)))


def 거르기():
    수들, 남음, 빠짐 = Counter(), [], []
    for f in sorted(glob.glob(os.path.join(뿌리, 'lab/claims/*.yaml'))):
        for x in yaml.safe_load(open(f, encoding='utf-8')) or []:
            if str(x.get('상태')).strip() != '확인': continue
            수들['1 확인'] += 1
            if 'gpt' not in str(x.get('검증원_계산')).lower(): continue
            수들['2 gpt'] += 1
            저 = 저장소(x)
            if not 저 or not set(저) <= 공개 or str(x.get('원천_공개') or '').strip().startswith('비공개'): continue
            수들['3 원천 공개'] += 1
            글 = str(x['주장']); 모두 = 글 + ' '.join(str(s) for s in x['원천'])
            if re.search(r'C\d{3}-\d|시험\.md|lab/|code/|\.py|진행 글', 글): continue
            수들['4 다른 글 안 가리킴'] += 1
            if ('chongram' in 모두 and '2023' in 모두 and not re.search(r'(?<![0-9a-f])(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}(?![0-9a-f])', 모두)) or not 커밋있나(모두, set(저)): continue
            수들['5 판이 있음'] += 1
            v = 값고르기(x)
            if not v: 빠짐.append((x['id'], '6 숫자 하나가 없음')); continue
            수들['6 숫자 하나'] += 1
            if x['id'] in 읽고뺌: 빠짐.append((x['id'], '7 ' + 읽고뺌[x['id']])); continue
            if x['id'] not in 읽었음: 빠짐.append((x['id'], '7 아직 안 읽음 — 읽고 표에 적을 것')); continue
            수들['7 정의가 문장 안에'] += 1
            남음.append((x['id'], x, v))
    return 수들, sorted(남음, key=lambda t: t[0]), 빠짐


def 물음(id_, x, v):
    글 = str(x['주장']).strip(); 값, a, b = v
    숨길 = [n for n in 숫자들(str(x.get('연구원_계산') or '')) + 숫자들(gpt부분(str(x.get('검증원_계산') or ''))) if n not in 남김.get(id_, ())]
    나옴, 앞 = '', 0
    for m in 수.finditer(날때.sub(lambda m: ' ' * len(m.group()), 글)):
        n = m.group().rstrip(',').replace(',', ''); 끝 = m.start() + len(m.group().rstrip(','))
        if m.start() == a: 새 = '[답]'
        elif any(같나(n, h) for h in 숨길) and not re.fullmatch(r'(19|20)\d\d', n) and ('.' in n or int(n) >= 10): 새 = '[가림]'
        else: continue
        나옴 += 글[앞:m.start()] + 새; 앞 = 끝
    나옴 += 글[앞:]
    for s in 더가림.get(id_, ()):
        assert s in 나옴, (id_, s); 나옴 = 나옴.replace(s, '[가림]')
    return 나옴, 값, '소수 %d자리' % 자리(값) if 자리(값) else '정수'


과제 = """# 과제
이 폴더의 `물음.csv` 에 물음이 있다. 글 속의 `[답]` 이 빈칸이다. 들어갈 값을 자료에서 구한다. `[가림]` 은 답을 알려 줄 수 있어 지운 숫자이니 채우지 않는다.
- 자료는 옆 폴더 `../자료/<저장소>/` 에 있다. 물음마다 볼 파일은 "원천" 칸에 있다. 커밋이 적혀 있으면 그 커밋의 파일을 쓴다. 자료는 고치지 않는다.
- 이 폴더와 `../자료` 밖의 파일과 인터넷은 보지 않는다. 다른 에이전트를 부르지 않는다. 코드는 짜도 된다.
- 물음의 글에 적힌 정의를 그대로 따른다. 모르면 비워 둔다. "꼴" 칸에 맞춰 답한다(소수는 반올림).
- 답은 `답.csv` 에 쓴다. 첫 줄은 `번호,값`. 물음 하나가 끝날 때마다 적는다. 35분 안에 끝낸다.
"""


def 나누기(qs):
    방 = {k + str(j + 1): [] for k in 'ㄱㄴ' for j in range(3)}
    for i, q in enumerate(qs):
        방['ㄱ%d' % (i % 3 + 1)].append(q); 방['ㄴ%d' % ((i + i // 3) % 3 + 1)].append(q)
    return 방


def main():
    p = argparse.ArgumentParser(); p.add_argument('--방'); p.add_argument('--열쇠'); p.add_argument('--자세히', action='store_true'); a = p.parse_args()
    수들, 남음, 빠짐 = 거르기()
    for k, n in 수들.items(): print(k, n)
    for t in 빠짐: print('  뺌', *t)
    print('남은 번호', ' '.join(t[0] for t in 남음))
    if a.자세히:
        for id_, x, v in 남음: q = 물음(id_, x, v); print('\n##', id_, '값', q[1], q[2], '\n', q[0])
    if len(남음) < 적어도: print(f'{len(남음)}개 — {적어도}개 미만이라 돌리지 않는다(시험.md 3절)')
    if not a.방: return
    if len(남음) < 적어도: sys.exit('방을 만들지 않음')
    곳 = os.path.abspath(a.방); 열쇠 = os.path.abspath(a.열쇠 or 곳 + '-열쇠.csv')
    if (곳 + '/').startswith(뿌리 + '/') or 열쇠.startswith((뿌리 + '/', 곳 + '/')): sys.exit('방은 저장소 밖에, 열쇠는 방 밖에 둔다')
    if os.path.exists(곳) and os.listdir(곳): sys.exit('빈 폴더가 아니다: ' + 곳)
    뽑힘 = random.Random(씨앗).sample(남음, min(뽑을수, len(남음)))
    줄 = []
    with open(열쇠, 'w', encoding='utf-8', newline='') as g:
        w = csv.writer(g); w.writerow(['번호', '값', '꼴', '주장번호'])
        for i, (id_, x, v) in enumerate(뽑힘, 1):
            글, 값, 꼴 = 물음(id_, x, v); q = 'Q%02d' % i; w.writerow([q, 값, 꼴, id_])
            줄.append([q, 글, 꼴, ' ; '.join(f"{r} 의 {s.get('경로')} (기준일 {s.get('기준일')})" for r, s in zip(저장소(x), x['원천']))])
    for 이름, qs in 나누기(줄).items():
        d = os.path.join(곳, 이름); os.makedirs(d); open(d + '/과제.md', 'w', encoding='utf-8').write(과제)
        with open(d + '/물음.csv', 'w', encoding='utf-8', newline='') as g: w = csv.writer(g); w.writerow(['번호', '물음', '꼴', '원천']); w.writerows(qs)
        print(d, len(qs))
    print('열쇠', 열쇠, '| 자료 사본은 띄울말.md 3번대로 따로 둔다')


if __name__ == '__main__': main()
