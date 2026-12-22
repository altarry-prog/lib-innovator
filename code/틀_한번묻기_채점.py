#!/usr/bin/env python3
"""P104 한 번 묻기 채점. 규칙은 model/시험/한번-묻기/시험.md 1·4·5절.
쓰기: python3 code/틀_한번묻기_채점.py <방들이 있는 폴더> [--판정 판정.csv] [--버림 ㄱ1,ㄴ3] [--한조]
      python3 code/틀_한번묻기_채점.py --스스로
판정.csv(검증원): 번호,판정,방,풀이 — 판정은 '정의가 갈림'(물음을 통째로 뺌)·'장부가 틀림'(그 방의 답을 맞음으로. 방을 비우면 두 방 모두)·'답이 틀림'"""
import argparse, csv, os, sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
방만 = importlib.import_module('틀_한번묻기_방만들기')
열쇠길 = os.path.join(방만.뿌리, 'model/시험/한번-묻기/열쇠/정답.csv')
def 읽기(p): return list(csv.DictReader(open(p, encoding='utf-8-sig')))
def 다듬(v): return str(v or '').strip().replace(',', '').replace('−', '-').rstrip('%')
def 맞나(답, 값, 꼴):
    답 = 다듬(답)
    if 꼴 == '날짜': return 답 == 값
    try: a, k = Decimal(답), Decimal(값)
    except InvalidOperation: return False
    if not a.is_finite(): return False
    if 꼴 == '정수': return a == k
    return abs(a - k) <= Decimal(1).scaleb(k.as_tuple().exponent) / 2
def 채점(답들, 열쇠, 판정=(), 버림=(), 조들='ㄱㄴ', 만=None):
    칸 = defaultdict(list)
    for r in 열쇠: 칸[r['번호']].append(r)
    몫 = {k: v for k, v in 방만.나누기(list(칸)).items() if k[0] in 조들 and k not in 버림}
    뺄 = {r['번호'] for r in 판정 if r['판정'] == '정의가 갈림'}
    봐줌 = {(r['번호'], (r.get('방') or '').strip()) for r in 판정 if r['판정'] == '장부가 틀림'}
    줄, 풀이 = [], defaultdict(dict)
    for 방, qs in 몫.items():
        내 = {(r['번호'].strip(), str(r['빈칸']).strip()): r['값'] for r in 답들.get(방, [])}
        for q in qs:
            if 만 is not None and q not in 만: continue
            틀 = [k['빈칸'] for k in 칸[q] if not 맞나(내.get((q, k['빈칸'])), k['값'], k['꼴'])]
            줄.append((방, q, len(칸[q]), 틀, bool(틀) and (q, 방) not in 봐줌 and (q, '') not in 봐줌))
            풀이[q][방] = {b: 다듬(내.get((q, b))) for b in 틀}
    def 셈(rs, 뒤):
        n = len(rs); t = sum(1 for r in rs if (r[4] if 뒤 else r[3])); b = sum(r[2] for r in rs); bt = sum(len(r[3]) for r in rs if r[4] or not 뒤)
        qs = defaultdict(list)
        for r in rs: qs[r[1]].append(r)
        둘 = {q: v for q, v in qs.items() if len(v) == 2}
        def 함께틀림(q, v):
            if not all((r[4] if 뒤 else r[3]) for r in v): return False
            A, B = (풀이[q][r[0]] for r in v)
            return any(b in B and A[b] and A[b] == B[b] for b in A)
        return dict(답=n, 틀린답=t, 몫=t / n if n else None, 빈칸=b, 틀린빈칸=bt, 둘이푼물음=len(둘), 함께틀림=sum(함께틀림(q, v) for q, v in 둘.items()))
    return 줄, 셈(줄, False), 셈([r for r in 줄 if r[1] not in 뺄], True), len(뺄 & (만 or set(칸))), len(만 or 칸)
def 선(m): return '못 섬' if m is None else '검증이 값을 한다' if m >= .10 else '한 번 묻기로 충분했다' if m < .05 else '가르지 못했다'
def 결론(전, 후, 뺀, 모두, 판정있음):
    if 뺀 * 4 > 모두: return '못 섬(정의가 갈린 물음이 4분의 1을 넘음)'
    if not 판정있음 and 전['틀린답']: return '아직 모름(틀린 답을 검증원이 보기 전)'
    a, b = 선(전['몫']), 선(후['몫'])
    if a != b: return f'가르지 못했다(거르기 전 "{a}", 거른 뒤 "{b}")'
    if b == '검증이 값을 한다' and 후['둘이푼물음'] and 후['함께틀림'] / 후['둘이푼물음'] > 후['몫'] / 2: b += ' + 두 번 물어 맞춰 보는 것만으로는 절반도 못 거른다'
    return b
def 보이기(결과, 판정있음):
    줄, 전, 후, 뺀, 모두 = 결과
    for 이름, d in (('거르기 전', 전), ('거른 뒤', 후)):
        if d['몫'] is None: print(이름, '답 없음'); continue
        print(f"{이름}: 답 {d['답']} 가운데 틀림 {d['틀린답']} ({d['몫']:.1%}) / 빈칸 {d['빈칸']} 가운데 {d['틀린빈칸']} ({d['틀린빈칸'] / d['빈칸']:.1%}) / 둘이 푼 물음 {d['둘이푼물음']} 가운데 함께 같은 값으로 틀림 {d['함께틀림']}")
    print('뺀 물음(정의가 갈림)', 뺀, '/', 모두); print('판정:', 결론(전, 후, 뺀, 모두, 판정있음))
def 스스로(열쇠):
    몫 = 방만.나누기(list(dict.fromkeys(r['번호'] for r in 열쇠)))
    만 = lambda: {방: [dict(번호=r['번호'], 빈칸=r['빈칸'], 값=r['값']) for r in 열쇠 if r['번호'] in qs] for 방, qs in 몫.items()}
    _, 전, 후, _, _ = r = 채점(만(), 열쇠); assert 전['틀린답'] == 후['틀린답'] == 전['틀린빈칸'] == 0 and 전['답'] == 2 * len(set(k['번호'] for k in 열쇠))
    print('[1] 열쇠를 답으로 넣음'); 보이기(r, True)
    q = 열쇠[0]['번호']; 두방 = [k for k, v in 몫.items() if q in v]; assert len(두방) == 2
    답 = 만()
    for 방 in 두방: next(x for x in 답[방] if x['번호'] == q)['값'] = '1'
    _, 전, 후, _, _ = 채점(답, 열쇠); assert (전['틀린답'], 전['틀린빈칸'], 전['함께틀림']) == (2, 2, 1); print('[2] 한 칸을 둘 다 같은 값으로 틀림: 2·2·1 맞음')
    _, _, 후, 뺀, _ = 채점(답, 열쇠, [dict(번호=q, 판정='정의가 갈림')]); assert 후['틀린답'] == 0 and 뺀 == 1 and 후['답'] == 전['답'] - 2
    _, _, 후, _, _ = 채점(답, 열쇠, [dict(번호=q, 판정='장부가 틀림', 방=두방[0])]); assert 후['틀린답'] == 1; print('[3] 검증원 판정 두 가지 맞음')
    답 = 만(); 답['ㄱ1'] = []; _, 전, _, _, _ = 채점(답, 열쇠); assert 전['틀린답'] == len(몫['ㄱ1']) and 전['함께틀림'] == 0; print('[4] 답을 안 낸 방은 모두 틀림: 맞음')
    assert 맞나('45.56', '45.6', '소수1자리') and not 맞나('45.4', '45.6', '소수1자리') and 맞나('1,234', '1234', '정수') and not 맞나('1235', '1234', '정수') and 맞나('−0.010', '-0.010', '소수3자리') and not 맞나('', '0', '정수')
    겹 = max(len(set(a) & set(b)) for i, a in 몫.items() for j, b in 몫.items() if i < j); print('[5] 허용 오차 맞음. 두 방이 함께 푸는 물음은 많아야', 겹)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('방들', nargs='?'); p.add_argument('--판정'); p.add_argument('--버림', default=''); p.add_argument('--한조', action='store_true'); p.add_argument('--스스로', action='store_true')
    a = p.parse_args(); 열쇠 = 읽기(열쇠길)
    if a.스스로: 스스로(열쇠); sys.exit()
    if not a.방들: p.error('방들이 있는 폴더를 준다')
    답들 = {}
    for 방 in 방만.나누기(['x']):
        f = os.path.join(a.방들, 방, '답.csv')
        if os.path.exists(f): 답들[방] = 읽기(f)
        elif not (a.한조 and 방[0] == 'ㄴ'): print('답.csv 없음:', 방)
    결과 = 채점(답들, 열쇠, 읽기(a.판정) if a.판정 else (), set(a.버림.split(',')), 'ㄱ' if a.한조 else 'ㄱㄴ')
    보이기(결과, bool(a.판정))
    print('--- 본 표본만 (참고) ---')
    보이기(채점(답들, 열쇠, 읽기(a.판정) if a.판정 else (), set(a.버림.split(',')), 'ㄱ' if a.한조 else 'ㄱㄴ', {r['번호'] for r in 열쇠 if r['표본'] == '본'}), bool(a.판정))
    for 방, q, n, 틀, _ in 결과[0]:
        if 틀: print('  틀림', 방, q, f'{len(틀)}/{n}칸:', ' '.join(틀))
