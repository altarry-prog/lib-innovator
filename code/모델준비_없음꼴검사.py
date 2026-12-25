#!/usr/bin/env python3
"""학습 묶음의 "근거 자료에 없음" 쌍이 원문을 안 보고도 갈리는지 잰다 (심화 2026-12-25 15:25 가 만듦).

설계 글: lab/board/_모델준비/2026-12-25-1525-심화-감사와-없음꼴.md
시험 쪽 '없음' 꼴은 code/모델준비_없음검사.py·요령검사.py 가 본다. 이 도구는 학습(질문·답) 쪽이다.

재는 것
 1) 근거 위치: '없음' 쌍과 답 있는 쌍에서 위치가 "전체"인 비율 (위치가 입력에 들어가면 그대로 새는 길)
 2) 질문 꼴: 값을 묻는 말(몇·얼마·언제·며칠) / 법규 이름을 적은 물음 / "규정·조항·정해져" 낱말의 비율을 두 쪽에서 견줌
 3) 질문만 보고 '없음'을 가리는 셈(낱말·낱말쌍 나이브 베이즈, 5겹)의 AUC 와, 점수 위쪽 N개 가운데 진짜 '없음' 수
 4) 묶음 파일을 주면(--묶음 <파일>…): '없음' 쌍마다 "맞짝" 칸이 있고, 맞짝이 같은 파일에 있고,
    맞짝은 답이 있는 쌍이고, 두 물음이 값을 묻는지·법규 이름을 적었는지가 서로 같은지

쓰기: python3 code/모델준비_없음꼴검사.py                (모델준비/학습 전체를 잼 — 종료값 0, 알림)
      python3 code/모델준비_없음꼴검사.py --묶음 모델준비/대기/<파일>.jsonl   (4번을 봄 — 어긋나면 종료값 1)
화면에는 수와 id 만 찍는다(문항 글은 찍지 않는다).
"""
import collections, glob, json, math, os, random, re, sys

뿌리 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '모델준비')
값말 = r'몇|얼마|언제|며칠'
이름말 = r'조례|법|규칙|시행령'
규정말 = r'규정|조항|정해져|정하고|되어 있'


def 읽기(길들):
    out = []
    for p in 길들:
        for l in open(p, encoding='utf-8'):
            if l.strip():
                x = json.loads(l)
                if '질문' in x and '답' in x:
                    x['_파일'] = os.path.basename(p)
                    out.append(x)
    return out


def 없음(x):
    return bool(re.match(r'\s*근거 자료에 없음', x['답']))


def 위치들(x):
    g = x.get('근거', [])
    return [d.get('위치', '') for d in g] if isinstance(g, list) else [str(g)]


def 전체뿐(x):
    w = 위치들(x)
    return bool(w) and all('전체' in v and not re.search(r'제\s*\d+\s*조', v) for v in w)


def 낱말(q):
    w = re.sub(r'\s+', ' ', q).split()
    return set(w) | {a + ' ' + b for a, b in zip(w, w[1:])} | {'끝:' + ' '.join(w[-2:])}


def 가르기(X):
    """질문만 본 5겹 나이브 베이즈 점수"""
    random.seed(1)
    idx = list(range(len(X)))
    random.shuffle(idx)
    점수 = [0.0] * len(X)
    for k in range(5):
        시험 = set(idx[k::5])
        c1, c0, n1, n0 = collections.Counter(), collections.Counter(), 0, 0
        for i in idx:
            if i in 시험:
                continue
            if 없음(X[i]):
                n1 += 1
                c1.update(낱말(X[i]['질문']))
            else:
                n0 += 1
                c0.update(낱말(X[i]['질문']))
        if not n1 or not n0:
            continue
        for i in 시험:
            s = math.log(n1 / n0)
            for f in 낱말(X[i]['질문']):
                if c1[f] + c0[f] >= 3:
                    s += math.log((c1[f] + .5) / (n1 + 1)) - math.log((c0[f] + .5) / (n0 + 1))
            점수[i] = s
    return 점수


def auc(pos, neg):
    if not pos or not neg:
        return float('nan')
    줄 = sorted([(s, 1) for s in pos] + [(s, 0) for s in neg])
    합, i = 0.0, 0
    while i < len(줄):  # 같은 점수는 평균 순위
        j = i
        while j < len(줄) and 줄[j][0] == 줄[i][0]:
            j += 1
        r = (i + j + 1) / 2
        합 += r * sum(l for _, l in 줄[i:j])
        i = j
    return (합 - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def 재기(X, 이름):
    N = [x for x in X if 없음(x)]
    Y = [x for x in X if not 없음(x)]
    print(f'[{이름}] 쌍 {len(X)} · "근거 자료에 없음" {len(N)} ({len(N) / max(1, len(X)):.0%})')
    if not N or not Y:
        return
    print(f' 1) 근거 위치가 "전체"뿐: 없음 {sum(map(전체뿐, N))}/{len(N)} · 답 있는 쌍 {sum(map(전체뿐, Y))}/{len(Y)}')
    for 말, p in [('값을 묻는 말', 값말), ('법규 이름을 적음', 이름말), ('규정·조항 낱말', 규정말)]:
        a = sum(1 for x in N if re.search(p, x['질문'])) / len(N)
        b = sum(1 for x in Y if re.search(p, x['질문'])) / len(Y)
        print(f' 2) {말}: 없음 {a:.0%} · 답 있는 쌍 {b:.0%} (차 {abs(a - b) * 100:.0f}%포인트)')
    s = 가르기(X)
    lab = [없음(x) for x in X]
    A = auc([v for v, l in zip(s, lab) if l], [v for v, l in zip(s, lab) if not l])
    위 = sorted(range(len(X)), key=lambda i: -s[i])[:len(N)]
    print(f' 3) 질문만 본 가르기 AUC {A:.2f} (0.5 = 못 가름) · 점수 위 {len(N)}개 가운데 진짜 없음 {sum(lab[i] for i in 위)}')


def 묶음보기(길):
    X = 읽기([길])
    by = {x.get('id'): x for x in X}
    걸림 = []
    for x in X:
        if not 없음(x):
            continue
        m = x.get('맞짝')
        if not m:
            걸림.append(f'{x.get("id")}: 맞짝 칸 없음')
            continue
        y = by.get(m)
        if y is None:
            걸림.append(f'{x.get("id")}: 맞짝 {m} 이 같은 파일에 없음')
            continue
        if 없음(y):
            걸림.append(f'{x.get("id")}: 맞짝 {m} 도 없음 쌍')
        for 말, p in [('값을 묻는 말', 값말), ('법규 이름', 이름말)]:
            if bool(re.search(p, x['질문'])) != bool(re.search(p, y['질문'])):
                걸림.append(f'{x.get("id")}: 맞짝 {m} 과 물음 꼴이 다름({말})')
    n = sum(1 for x in X if 없음(x))
    print(f'[{os.path.basename(길)}] 쌍 {len(X)} · 없음 {n} · 맞짝 어긋남 {len(걸림)}')
    for g in 걸림:
        print('   ' + g)
    return len(걸림)


def main():
    if '--묶음' in sys.argv:
        길들 = sys.argv[sys.argv.index('--묶음') + 1:]
        sys.exit(1 if sum(묶음보기(p) for p in 길들) else 0)
    X = 읽기(sorted(glob.glob(os.path.join(뿌리, '학습', '*.jsonl'))))
    재기(X, '학습 전체')
    for 갈래 in ['법령', '조례', '실무', '통계']:
        재기([x for x in X if x.get('갈래') == 갈래], '갈래 ' + 갈래)


if __name__ == '__main__':
    main()
