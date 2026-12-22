#!/usr/bin/env python3
"""P108 채점. 기준은 model/시험/바닥선-깨끗한가/시험.md 4~6절(돌리기 전에 적음).
python3 code/P108_채점.py 옛답              옛 답 네 벌로 채점기 확인(글자 기준은 C092-04 의 119·114·49·24)
python3 code/P108_채점.py 채점 <방 폴더>     안-1~3, 밖-1~3 의 답.csv
python3 code/P108_채점.py 기록 <jsonl> ...   실행 기록: 모델, 저절로 붙은 규칙 글, 연 것·돌린 명령"""
import csv, hashlib, json, os, re, sys
뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
둘째 = os.path.join(뿌리, '출품/시연/도서관-규칙-답하기/채점/둘째')
정답지 = {'첫': ('정답.csv', '2b2f01e31b06c8840603d4df466b4ddb1aeec82536fda488a4fed3ac5de8c831'),
       '둘째': ('둘째채점/정답2.csv', '6b9ced8918dbeaa49e218de6952f1503f9550ea5511ac7c5e7e7b5f8cdc71403')}
못늘림 = {'0', '0일', '없음', '불가', '연장없음', '연장불가', '연장안됨', '연장할수없음', '늘릴수없음'}
빈 = lambda s: re.sub(r'\s', '', s or '')
def 문서(s): return re.sub(r'[ㆍ·]', '', re.sub(r'\.md$', '', 빈((s or '').split('/')[-1])))
def 조(s):
    m = re.search(r'제\d+조(의\d+)?', 빈(s)); return m.group() if m else ''
def 뜻(v, 물음):
    v = 빈(v)
    if 물음 == 'Q4' and v in 못늘림: return '못늘림'
    m = re.fullmatch(r'(\d+)(권|책|점|일간|일)?(이내|이하|까지)?', v)
    if m: return m.group(1)
    m = re.fullmatch(r'(\d+)주(일|간)?(이내|까지)?', v)
    return str(int(m.group(1)) * 7) if m else v
def 읽기(p):
    d = {}
    for r in csv.DictReader(open(p, encoding='utf-8-sig')):
        d.setdefault((int(r['차례']), r['물음'].strip()), []).append(((r['문서'] or '').strip(), (r['조'] or '').strip(), (r['값'] or '').strip()))
    return d
def 정답읽기(k):
    p, h = 정답지[k]; p = os.path.join(둘째, p)
    if hashlib.sha256(open(p, 'rb').read()).hexdigest() != h: sys.exit('정답지 지문이 다르다: ' + p)
    d = 읽기(p); assert len(d) == 120; return d
def 맞나(q, 답, 키들, 기준):
    a문, a조, a값 = 답
    for k문, k조, k값 in 키들:
        if not k조:
            if not a문 and not a조 and 빈(a값) == '조문에없음': return True
            continue
        if 문서(a문) != 문서(k문) or 조(a조) != 조(k조): continue
        if q in ('Q1', 'Q5', 'Q6'): return True
        if (a값 == k값) if 기준 == '글자' else (뜻(a값, q) == 뜻(k값, q)): return True
    return False
def 세기(답, 정):
    r = {b: {k: k in 답 and 맞나(k[1], 답[k][0], v, b) for k, v in 정.items()} for b in ('글자', '조문')}
    헛 = sum(1 for k, v in 정.items() if not any(x[1] for x in v) and k in 답 and (답[k][0][1] or 빈(답[k][0][2]) != '조문에없음'))
    return r, 헛
def 보이기(이름, 답):
    빠짐 = 120 - len(답); 줄 = [이름]
    for g in 정답지:
        r, 헛 = 세기(답, 정답읽기(g)); 줄.append(f"{g} 정답지: 글자 {sum(r['글자'].values())} 조문 {sum(r['조문'].values())} 헛근거 {헛}")
        if g == '첫': 첫 = r
    print(' | '.join(줄), f'| 빠진 문항 {빠짐}')
    정 = 정답읽기('첫')
    for k in sorted(정):
        if not 첫['글자'][k] and 이름[:1] in '안밖ㄷ': print('   ', k, '답', 답.get(k, ['빠짐'])[0], '정답', 정[k][0], '| 조문 기준', '맞음' if 첫['조문'][k] else '틀림')
    return 첫['조문']
def 채점(방):
    결 = {}
    for n in [f'{k}-{i}' for k in ('안', '밖') for i in (1, 2, 3)]:
        p = os.path.join(방, n, '답.csv')
        if not os.path.exists(p): print(n, '답 없음'); continue
        결[n] = 보이기(n, 읽기(p))
    if len(결) < 6: print('여섯 벌이 다 있어야 D·W 를 낸다'); return
    합 = {n: sum(r.values()) for n, r in 결.items()}
    군 = {k: [합[n] for n in 결 if n.startswith(k)] for k in ('안', '밖')}
    D = sum(군['안']) / 3 - sum(군['밖']) / 3; W = max(max(v) - min(v) for v in 군.values())
    갈 = [k for k in next(iter(결.values())) if len({r[k] for r in 결.values()}) > 1]
    print(f'조문 기준: 안 {군["안"]} 밖 {군["밖"]} | D={D:+.2f}문항 | W={W} | 여섯 번 최저 {min(합.values())} 최고 {max(합.values())} | 갈린 문항 {len(갈)} {갈}')
    a = abs(D)
    print('6절 나:', '차이가 보이지 않음' if a <= 2 else '조건에 따라 다를 수 있음' if a < 6 else '다시 재기 전에는 견줌으로 쓰지 않음')
    print('6절 다:', '틈 그대로, 한 번' if W <= 2 else '틈 그대로, 두 번 이상' if W < 6 else f'틈을 {-(-W * 100 // 120) + 1}%포인트로, 세 번')
    print('6절 라:', '여섯 번 모두 졌다' if min(합.values()) > 114 else '가르지 못함')
    print('6절 가(규칙 글)는 기록 명령으로 따로 본다. 붙어 있으면 D 를 규칙 글의 효과로 읽지 않는다.')
def 기록(p):
    모델, 규칙, 한 = set(), set(), []
    for l in open(p, encoding='utf-8'):
        d = json.loads(l); m = d.get('message') or {}
        if d.get('type') == 'assistant' and m.get('model'): 모델.add(m['model'])
        if d.get('type') == 'attachment' and (d.get('attachment') or {}).get('type') == 'instructions':
            규칙 |= set(re.findall(r'Contents of (/\S*?\.md)', json.dumps(d, ensure_ascii=False)))
        if isinstance(m.get('content'), list):
            한 += [(b['name'], json.dumps(b['input'], ensure_ascii=False)) for b in m['content'] if b.get('type') == 'tool_use']
    print(os.path.basename(p), '| 모델', sorted(모델), '| 저절로 붙은 규칙 글', len(규칙), sorted(규칙), '| 도구', len(한))
    for n, i in 한: print('   ', n, i[:400])
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['옛답']:
        for k in ('바닥선ㄷ', '해법', '바닥선ㄱ', '바닥선ㄴ'): 보이기('ㄷ(옛 답)' if k == '바닥선ㄷ' else k, 읽기(os.path.join(둘째, f'답/답_{k}.csv')))
    elif a[:1] == ['채점'] and len(a) == 2: 채점(a[1])
    elif a[:1] == ['기록'] and len(a) > 1: [기록(p) for p in a[1:]]
    else: sys.exit(__doc__)
