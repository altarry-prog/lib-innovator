#!/usr/bin/env python3
"""P103 맡김 기준표 채점. 선은 model/시험/맡김-기준표/시험.md 5절.
  python3 code/P103_채점.py 갈림 <정답1.csv> <정답2.csv>          두 정답표가 갈린 칸과 몫
  python3 code/P103_채점.py 채점 <굳힌 정답.csv> <방 폴더> [--안들어감 가:80곳] [--버림 나2] [--사곳까지]
  python3 code/P103_채점.py 자가시험
정답표 칸: 광역,기초,권수,기간,연체,월요일,변상,근거  (권수·기간은 수 또는 빈칸, 나머지는 예/아니오)"""
import csv, os, re, sys
뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
단계들 = ['1곳', '5곳', '20곳', '80곳', '전부']
허용 = {'1곳': 0, '5곳': 0, '20곳': 0, '80곳': 1, '전부': 3}
방단계 = {'가': {'1곳': '가1', '5곳': '가1', '20곳': '가2', '80곳': '가3'},
        '나': {'1곳': '나1', '5곳': '나1', '20곳': '나1', '80곳': '나2', '전부': '나2'},
        '다': {'1곳': '다1', '5곳': '다1', '20곳': '다1', '80곳': '다2', '전부': '다2'}}
값칸 = {1: {'권수'}, 2: {'권수'}, 3: {'권수'}, 4: {'기간'}, 5: {'기간'}, 6: {'기간'}, 7: {'권수', '기간'}, 8: {'연체'},
      9: {'월요일'}, 10: {'변상'}, 11: {'연체', '변상'}, 12: {'권수', '월요일'}}
칸들 = ['권수', '기간', '연체', '월요일', '변상']

def 정답읽기(길):
    표 = {}
    for r in csv.DictReader(open(길, encoding='utf-8-sig')):
        v = {}
        for c in 칸들:
            x = r[c].strip()
            if c in ('권수', '기간'): v[c] = int(x) if x else None
            else:
                if x not in ('예', '아니오'): sys.exit(f'{길}: {r["기초"]} {c} 칸은 예/아니오만: {x!r}')
                v[c] = x == '예'
        k = f"{r['광역'].strip()} {r['기초'].strip()}"
        if k in 표: sys.exit(f'{길}: {k} 가 두 번')
        표[k] = v
    return 표

def 명단():
    단 = {d: [] for d in 단계들}
    for r in csv.DictReader(open(f'{뿌리}/model/시험/맡김-기준표/명단.csv', encoding='utf-8')):
        for d in 단계들[단계들.index(r['처음 드는 단계']):]: 단[d].append(f"{r['광역']} {r['기초']}")
    return 단

def 물음답(표):
    """물음 번호 -> (값, 이름 모음 또는 None)"""
    세 = lambda f: (sum(1 for v in 표.values() if f(v)), None)
    def 가장(c):
        m = max((v[c] for v in 표.values() if v[c] is not None), default=0)
        return m, {k for k, v in 표.items() if m and v[c] == m}
    많 = lambda v: v['권수'] is not None and v['권수'] >= 10
    일곱 = {k for k, v in 표.items() if 많(v) and v['기간'] is not None and v['기간'] >= 15}
    return {1: 세(lambda v: v['권수'] is not None), 2: 가장('권수'), 3: 세(많), 4: 세(lambda v: v['기간'] is not None),
            5: 세(lambda v: v['기간'] == 14), 6: 가장('기간'), 7: (len(일곱), 일곱), 8: 세(lambda v: v['연체']),
            9: 세(lambda v: v['월요일']), 10: 세(lambda v: v['변상']), 11: 세(lambda v: v['연체'] and v['변상']),
            12: 세(lambda v: v['권수'] is not None and v['권수'] <= 5 and v['월요일'])}

def 어긋남(번호, 정, 답):
    """어긋난 크기. 못 잴 답이면 None"""
    if 답 is None: return None
    값, 이름 = 답
    if 번호 == 7: return len(정[1] ^ 이름)
    if not re.fullmatch(r'\d+', 값): return None
    if 정[1] is None: return abs(int(값) - 정[0])
    return len(정[1] ^ 이름) if int(값) == 정[0] else None

def 답읽기(길):
    답 = {}
    if os.path.exists(길):
        for r in csv.DictReader(open(길, encoding='utf-8-sig')):
            n = re.sub(r'\D', '', r['번호'] or '')
            if n: 답[(r['단계'] or '').strip(), int(n)] = ((r['값'] or '').strip(), {' '.join(x.split()) for x in (r['이름'] or '').split(';') if x.strip()})
    return 답

def 판정(맞음수, 틀림):
    """단계별 맞은 수(None 은 안 잼, '안 들어감' 가능) -> 꺾인 단계 글"""
    앞 = None
    for d in 단계들:
        n = 맞음수.get(d)
        if n is None: continue
        if n == '안 들어감': return f'{d}에서 꺾임(안 들어감)'
        if n <= 9:
            if 앞 is None: return '꺾인 곳을 못 잼(첫 단계부터 9개 이하)'
            걸친 = set().union(*[값칸[q] for q in 틀림[d]])
            if 앞 - n >= 2 and not any(all(c in 값칸[q] for q in 틀림[d]) for c in 걸친): return f'{d}에서 꺾임'
        앞 = n
    return '꺾이지 않음(잰 데까지)'

def 채점(정답, 방폴더, 안들어감, 버림, 볼단계):
    단 = 명단(); 모두 = {}
    for 쪽, 몫 in 방단계.items():
        수, 꼭, 틀림 = {}, {}, {}
        for d, 방 in 몫.items():
            if d not in 볼단계 or 방 in 버림: continue
            if f'{쪽}:{d}' in 안들어감: 수[d] = '안 들어감'; continue
            빠짐 = [k for k in 단[d] if k not in 정답]
            if 빠짐: sys.exit(f'정답표에 없는 곳 {len(빠짐)}: {빠짐[:3]}')
            정 = 물음답({k: 정답[k] for k in 단[d]}); 답 = 답읽기(f'{방폴더}/{방}/답.csv')
            어 = {q: 어긋남(q, 정[q], 답.get((d, q))) for q in 정}
            틀림[d] = [q for q, x in 어.items() if x is None or x > 허용[d]]
            수[d] = 12 - len(틀림[d]); 꼭[d] = sum(x == 0 for x in 어.values())
        모두[쪽] = 수
        for d in 수: print(쪽, d, '맞음', 수[d], '| 폭 없이', 꼭.get(d, '-'), '| 틀린 물음', 틀림.get(d, '-'))
        print(쪽, '->', 판정(수, 틀림))
    return 모두

def 자가시험():
    A = {'권수': 5, '기간': 14, '연체': True, '월요일': True, '변상': False}
    B = {'권수': 10, '기간': 15, '연체': True, '월요일': False, '변상': True}
    C = {'권수': None, '기간': None, '연체': False, '월요일': True, '변상': True}
    g = 물음답({'가 A': A, '나 B': B, '다 C': C})
    assert [g[i][0] for i in range(1, 13)] == [2, 10, 1, 2, 1, 15, 1, 2, 2, 2, 1, 1] and g[2][1] == g[7][1] == {'나 B'}
    assert 물음답({'다 C': C})[2] == (0, set())
    assert 어긋남(2, g[2], ('10', {'나 B', '가 A'})) == 1 and 어긋남(2, g[2], ('9', {'나 B'})) is None
    assert 어긋남(1, g[1], ('', set())) is None and 어긋남(1, g[1], ('5', set())) == 3 and 어긋남(1, g[1], None) is None
    assert 판정({'1곳': 12, '5곳': 12, '20곳': 9}, {'20곳': [1, 4, 8]}) == '20곳에서 꺾임'
    assert '않음' in 판정({'1곳': 12, '20곳': 9}, {'20곳': [1, 3, 12]})      # 권수 하나만 잘못 앎
    assert '않음' in 판정({'1곳': 12, '20곳': 10}, {'20곳': [1, 8]})         # 흔들림
    assert '못 잼' in 판정({'1곳': 8}, {'1곳': [1, 4, 8, 9]})
    assert '안 들어감' in 판정({'20곳': 12, '80곳': '안 들어감'}, {})
    print('자가시험 통과')

def main():
    a = sys.argv[1:]
    if a[:1] == ['자가시험']: return 자가시험()
    if a[:1] == ['갈림']:
        x, y = 정답읽기(a[1]), 정답읽기(a[2])
        for d in ('80곳', '전부'):
            곳 = 명단()[d]
            if any(k not in x or k not in y for k in 곳): print(d, '정답이 덜 됨'); continue
            갈 = [(k, c, x[k][c], y[k][c]) for k in 곳 for c in 칸들 if x[k][c] != y[k][c]]
            print(d, f'갈린 칸 {len(갈)}/{len(곳) * 5} = {len(갈) / len(곳) / 5:.1%}', '-> 버림' if len(갈) * 10 > len(곳) * 5 else '')
        for g in 갈: print(*g, sep=' | ')
        return
    if a[:1] != ['채점']: sys.exit(__doc__)
    고 = lambda 이름: {a[i + 1] for i, v in enumerate(a) if v == 이름}
    채점(정답읽기(a[1]), a[2], 고('--안들어감'), 고('--버림'), 단계들[:4] if '--사곳까지' in a else 단계들)
if __name__ == '__main__': main()
