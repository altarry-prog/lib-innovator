#!/usr/bin/env python3
"""P099 바닥선 ①(흔한 조 순) 재기와 눈가림 꾸러미·열쇠 만들기. 규칙: 출품/시연/다음에-넣을-조/시험.md
쓰는 법: python3 code/시연_다음조_바닥선.py [gov-lib-data 경로] [--꾸러미]"""
import sys, os, re, csv, random, importlib.util
from collections import Counter
여기 = os.path.dirname(os.path.abspath(__file__))


def 부름(n):
    s = importlib.util.spec_from_file_location('m', f'{여기}/{n}.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


되 = 부름('시연_다음조_되살리기'); 갈 = 부름('시연_다음조_갈래')
인자 = [a for a in sys.argv[1:] if not a.startswith('--')]
모두 = 되.읽기(인자[0] if 인자 else 되.기본)
표 = [r for r in 모두 if not r['뺌']]
새것 = lambda a: a[3] and a[3] >= 2024
for r in 표:
    r['옛'] = [a for a in r['조'] if a[1] and not 새것(a)]
    r['새'] = [a for a in r['조'] if a[1] and 새것(a)]
    r['옛갈'] = {갈.갈래(a[1]) for a in r['옛']}; r['옛제'] = {갈.다듬기(a[1]) for a in r['옛']}
    r['연습'] = any(a[3] == 2024 for a in r['새'])
    r['정답'] = [a for a in r['새'] if 갈.갈래(a[1]) not in r['옛갈'] and (r['연습'] or a[3] >= 2025)]
연습 = [r for r in 표 if r['연습'] and r['정답']]
신설시험 = [r for r in 표 if not r['연습'] and r['새']]
시험 = sorted((r for r in 신설시험 if r['정답']), key=lambda r: int(r['자치법규ID']))


def 센것(묶음, 칸): return Counter(k for r in 묶음 for k in r[칸])
def 다섯(r, 수, 칸): return [k for k, _ in sorted(((k, n) for k, n in 수.items() if k not in r[칸]), key=lambda x: (-x[1], x[0]))[:5]]


def 재기(묶음, 같은종류, 칸='옛갈', f=갈.갈래):
    맞 = []
    수들 = {}
    for r in 묶음:
        t = r['갈래종류'] if 같은종류 else ''
        if t not in 수들: 수들[t] = 센것([x for x in 표 if not t or x['갈래종류'] == t], 칸)
        d = 다섯(r, 수들[t], 칸)
        맞.append(bool(set(d) & {f(a[1]) for a in r['정답']}))
    return 맞


def 구간(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/2/n)/d; h = z*((p*(1-p)/n + z*z/4/n/n)**.5)/d
    return f'{100*(c-h):.0f}~{100*(c+h):.0f}'


뽑힘 = random.Random(99).sample(시험, 30) if len(시험) >= 30 else 시험
print('조례', len(모두), '쓸 것', len(표), '신설 조', sum(len(r['새']) for r in 표), '신설 조가 있는 조례', sum(bool(r['새']) for r in 표))
print('2024 없고 25~26 신설 있는 조례', len(신설시험), '→ 정답 있는 시험 조례', len(시험), '정답 조', sum(len(r['정답']) for r in 시험), '| 연습 조례', len(연습))
이름붙은 = sum(갈.갈래(a[1])[0] != '=' for r in 표 for a in r['옛']); print('갈래 붙은 옛 조', 이름붙은, '/', sum(len(r['옛']) for r in 표), '갈래 수', len(갈.규칙))
for 이름, 묶음 in (('시험', 시험), ('꾸러미30', 뽑힘), ('연습', 연습)):
    for 라벨, 같 in (('①가 전체', False), ('①나 같은종류', True)):
        m = 재기(묶음, 같); m2 = 재기(묶음, 같, '옛제', 갈.다듬기)
        print(이름, 라벨, f'{sum(m)}/{len(m)} = {100*sum(m)/len(m):.1f}% (95% {구간(sum(m), len(m))}) | 글자 같음 {sum(m2)}/{len(m2)}')
print('정답 갈래(시험, 많은 순)', Counter(갈.갈래(a[1]) for r in 시험 for a in r['정답']).most_common(15))
print('전체에서 흔한 갈래', [(k, n) for k, n in 센것(표, '옛갈').most_common(15)])

if '--꾸러미' in sys.argv:
    밑 = os.path.join(여기, '..', '출품/시연/다음에-넣을-조'); os.makedirs(밑 + '/꾸러미', exist_ok=True)
    def 씻기(글):
        줄 = [l for l in 글.split('\n') if not re.search(r'신\s*설[^\]>〕〉]{0,12}202[456]', l) or re.search(r'본\s*[조장]\s*신\s*설', l)]
        t = '\n'.join(줄)
        t = re.sub(r'</?br ?/?>', '', t)
        t = re.sub(r'[\[<〔〈(][^\[\]<>〔〕〈〉()]*(?:신\s*설|개\s*정|이동|이전|삭\s*제)[^\[\]<>〔〕〈〉()]*[\]>〕〉)]', '', t)
        t = re.sub(r'[\[<〔〈][^\]>〕〉\n]*(?:19|20)\d\d[^\]>〕〉\n]*[\]>〕〉]', '', t)
        t = re.sub(r'(?<!」)(?<!」 )제\d+조(의\d+)?', '제○조', t)
        return re.sub(r'\n{2,}', '\n', t).strip()
    with open(밑 + '/열쇠.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['번호', '자치법규ID', '자치법규명', '종류', '정답 조 제목', '정답 갈래', '신설 해', '원천주소'])
        for i, r in enumerate(뽑힘, 1):
            w.writerow([f'{i:02d}', r['자치법규ID'], r['자치법규명'], r['갈래종류'], ' / '.join(a[1] for a in r['정답']), ' / '.join(갈.갈래(a[1]) for a in r['정답']), ' / '.join(str(a[3]) for a in r['정답']), r['원천주소']])
            with open(f'{밑}/꾸러미/{i:02d}.md', 'w', encoding='utf-8') as g:
                g.write(f"# {r['자치법규명']}\n\n(2023년 말에 있던 조만 남긴 판. 조 번호와 개정 표시는 지웠다. 출처: 국가법령정보센터 자치법규)\n")
                for a in r['옛']: g.write(f'\n## {a[1]}\n{씻기(a[2])}\n')
    print('꾸러미', len(뽑힘))
