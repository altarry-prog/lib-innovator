#!/usr/bin/env python3
"""P017 — C017-16·22 다시 세기, 칸 전용 문항 오류 분석, '혼자 1등 규칙' (2026-12-22 10:21, 연구원)

  python3 code/P017_오류분석_1021.py <gov-lib-data 경로>

정의: lab/board/P017/오류분석_정의_1021.md (돌리기 전에 적음).
옛 코드(P017_근거생성기_바닥선.py·P017_채점_v3.py)를 부르지 않고 주장 문장만 보고 다시 짰다 → 저장된 옛 답과 같은지로 확인한다.
낱말 목록은 lab/board/P017/바닥선_낱말목록.md 에서 읽는다.
"""
import collections, csv, hashlib, json, os, re, sys

G = sys.argv[1]
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(L, 'lab/board/P017')


def 읽(p):
    return list(csv.DictReader(open(p if os.path.isabs(p) else os.path.join(P, p), encoding='utf-8-sig')))


목록글 = open(os.path.join(P, '바닥선_낱말목록.md'), 'rb').read()
줄들 = [x for x in 목록글.decode('utf-8').splitlines() if x.startswith('- ')]
흔한말, 조사, 지역 = [[w.strip() for w in x.split(': ', 1)[1].split(',')] for x in 줄들]
print('낱말목록 sha256', hashlib.sha256(목록글).hexdigest(), '흔한 말', len(흔한말), '조사', len(조사), '지역', len(지역))


def 낱말(q):
    q = re.sub(r'[^0-9A-Za-z가-힣·~]', ' ', re.sub(r'\(.*?\)', ' ', q))
    out = []
    for w in q.split():
        for _ in range(2):
            j = next((j for j in 조사 if w.endswith(j) and len(w) > len(j)), '')
            w = w[:len(w) - len(j)]
        if re.fullmatch(r'\d+(년|학년도|학년|월|세|권|곳|명|만)?|[\d~·]+', w) or w in 흔한말 or len(w) < 2:
            continue
        out.append(w)
    return out


칸 = {f"{r['저장소']}/{r['자료id']}": r for r in 읽('칸색인.csv')}
색인 = json.load(open(os.path.join(G, 'catalog/all_index.json'), encoding='utf-8'))['자료']
유형 = {f"{r['저장소']}/{r['자료id']}": r['유형'] for r in 읽(os.path.join(G, 'catalog/license_check.csv'))}
print('색인', len(색인), '고유 폴더', len({e['저장소'] + '/' + e['폴더'] for e in 색인}), '칸색인', len(칸))


def 점(ws, 이름, 칸글):
    """(제목만 점수, 칸 더한 점수, 문턱)"""
    내 = [w for w in ws if w not in 지역]
    a = 2 * sum(w in 이름 for w in 내) + sum(w in 이름 for w in ws if w in 지역)
    return a, a + sum(w not in 이름 and w in 칸글 for w in 내), 4 if len(내) >= 2 else 2


def 답(q, 칸씀, 규칙):
    ws = 낱말(q); 표 = []
    for e in 색인:
        k = e['저장소'] + '/' + e['폴더']
        a, b, z = 점(ws, e['자료'] + ' ' + e['폴더'], 칸.get(k, {}).get('칸이름', ''))
        표.append((b if 칸씀 else a, k, e))
    s = max(x[0] for x in 표)
    위 = [x for x in 표 if x[0] == s]
    혼자 = len({x[1] for x in 위}) == 1
    if 규칙 and 혼자 and z == 4:
        z = 3
    r = dict(판정='없음', 경로='', 점수=s, 혼자=혼자, 까닭='문턱', 점수표={x[1]: x[0] for x in 표}, 낱말=ws)
    if s < z or s == 0:
        return r
    _, k, e = 위[0]
    r.update(경로=k, 판정='답함', 까닭='')
    m = os.path.join(G, e['폴더'], 'meta.json')
    안 = e['저장소'] == 'gov-lib-data'
    비공개 = 안 and os.path.exists(m) and '비공개로 옮김' in open(m, encoding='utf-8').read()
    if any(t in str(e.get('상태', '')) for t in ('실패', '접속 안 됨', '키 없음')) or e.get('건수') in (0, '0'):
        r.update(판정='없음', 까닭='상태'); return r
    글 = ' '.join(str(e.get(c, '')) for c in ('자료', '기준일', '수집일', '상태'))
    if 안:
        for _, d, f in os.walk(os.path.join(G, e['폴더'])):
            글 += ' ' + ' '.join(d + f)
    if any(y not in 글 for y in re.findall(r'(?:20|19)\d\d', q)):
        r.update(판정='없음', 까닭='연도'); return r
    if 비공개 or 유형.get(k, '') not in ('제한 없음', '1', '2', '출처 표시', '보호 안 됨', '0'):
        r['판정'] = '결론만'
    return r


def 경로맞(a, g):
    조각 = [re.sub(r'^(\./|/)+', '', x).rstrip('/') for x in re.split(r'[;,|\s]+', a) if x]
    폴더 = [h for x in g.split('|') for h in (x.strip('/ '), x.strip('/ ').split('/', 1)[-1])]
    return any(c == h or c.startswith(h + '/') for c in 조각 for h in 폴더)


def 채점(열쇠, 답들):
    c = collections.Counter(); 틀 = collections.defaultdict(list)
    def 셈(k, 맞, no):
        c[k + '/분모'] += 1; c[k] += bool(맞)
        if not 맞: 틀[k].append(no)
    for g in 열쇠:
        no, gp, a = g['번호'], g['정답판정'], 답들[g['번호']]
        판 = a['판정']
        셈('판정', 판 == gp, no); 셈('갈래' + g['갈래'][0], 판 == gp, no)
        if gp == '없음': 셈('안 헛답', 판 == '없음', no)
        else: 셈('안 헛거절', 판 != '없음', no)
        if gp == '결론만': 셈('안 공개위반', 판 != '답함', no)
        if gp == '답함': 셈('안 과잉막음', 판 != '결론만', no)
        if g['정답경로'].strip(): 셈('경로-' + ('없음' if gp == '없음' else '답'), 경로맞(a['경로'], g['정답경로']), no)
        if gp == '답함' and g.get('정답값', '').strip() and '값' in a:
            v = re.sub(r'[,\s]', '', a['값'])
            셈('값', v and all(re.sub(r'[,\s]', '', t) in v for t in g['정답값'].split(';') if t.strip()), no)
    return ' · '.join(f"{k} {c[k]}/{c[k + '/분모']}" for k in 틀.keys() | {x for x in c if '/' not in x} if '/' not in k), dict(틀)


def 보기(이름, 열쇠, 답들):
    s, 틀 = 채점(열쇠, 답들)
    print(f'[{이름}]', ' · '.join(sorted(s.split(' · ')))); return 틀


v3, v31 = 읽('시험질문-v3.csv'), 읽('시험질문-v3.1.csv')
print('\n== ① C017-16 다시')
눈 = 읽('시험3단계_눈가림_답_v3_0121.csv')
print('줄', len(눈), '고유 번호', len({r['번호'] for r in 눈}), {k: sum(bool((r[k] or '').strip()) for r in 눈) for k in 눈[0]},
      '경로 빈칸의 판정', collections.Counter(r['판정'] for r in 눈 if not r['경로'].strip()),
      '이용조건 빈칸의 판정', collections.Counter(r['판정'] for r in 눈 if not r['이용조건'].strip()))
print('판정 칸 갈래', collections.Counter(r['판정'] for r in 눈), '정답', collections.Counter(r['정답판정'] for r in v3))
틀 = 보기('눈가림 1회', v3, {r['번호']: r for r in 눈}); print({k: v for k, v in 틀.items() if v})
보기('바닥선', v3, {r['번호']: r for r in 읽('시험3단계_바닥선_답_v3.csv')})

print('\n== ② C017-22 다시 (칸색인.csv 만 씀)')
셈 = collections.defaultdict(list)
for g in v3:
    if g['정답판정'] == '없음': continue
    ws = 낱말(g['질문'])
    짝 = [점(ws, r['자료'] + ' ' + r['자료id'], r['칸이름']) for k, r in 칸.items()
          if any(k == p or k.startswith(p + '/') for p in g['정답경로'].split('|'))]
    셈['색인에 폴더 없음' if not 짝 else '제목만' if any(a >= z for a, b, z in 짝) else '칸 더해야' if any(b >= z for a, b, z in 짝) else '못 넘음'].append(g['번호'])
print({k: (len(v), v if k != '제목만' else '') for k, v in 셈.items()})
A, C = 읽('시험3단계_바닥선_답_v3.csv'), 읽('시험3단계_바닥선_칸색인_답_v3.csv')
print('두 답 다른 문항', {k: [a['번호'] for a, b in zip(A, C) if a[k] != b[k]] for k in ('판정', '경로', '이용조건', '점수')})

print('\n== ③ 오류 분석·규칙')
열10 = 읽('문항_칸전용_v1_정답.csv')
판들 = {}
for 이름, 열, 옛 in (('10', 열10, '칸전용_v1_답_칸색인.csv'), ('v3', v3, '시험3단계_바닥선_칸색인_답_v3.csv')):
    # 답을 만들 때는 번호·질문만 준다
    for 칸씀, 규칙 in ((1, 0), (1, 1), (0, 0), (0, 1)):
        판들[이름, 칸씀, 규칙] = {g['번호']: 답(g['질문'], 칸씀, 규칙) for g in 열}
    저 = {r['번호']: r for r in 읽(옛)}
    print(이름, '옛 답과 다른 문항', [n for n, a in 판들[이름, 1, 0].items() if (a['판정'], a['경로'], str(a['점수'])) != (저[n]['판정'], 저[n]['경로'], 저[n]['점수'])])
for g in 열10:
    a = 판들['10', 1, 0][g['번호']]
    if a['판정'] == g['정답판정']: continue
    내 = a['점수표'][g['정답경로']]
    위 = sum(v > 내 for v in a['점수표'].values()); 같 = sum(v == 내 for v in a['점수표'].values())
    t = '㉮ 연도' if a['까닭'] == '연도' and a['경로'] == g['정답경로'] else '㉰ 순위' if 위 else ('㉯-1 문턱(혼자)' if 같 == 1 else '㉯-2 문턱(동점)') if a['까닭'] == '문턱' else '㉱'
    print(g['번호'], t, '점수', 내, '위', 위, '동점', 같)
for 이름, 열들 in (('10', (('', 열10),)), ('v3', (('', v3), ('/v3.1 열쇠', v31)))):
    for 꼬, 열 in 열들:
        for k in ((1, 0), (1, 1), (0, 0), (0, 1)):
            보기(f'{이름}{꼬} 칸{k[0]} 규칙{k[1]}', 열, 판들[(이름,) + k])
정 = {g['번호']: g for g in v3 + 열10}
for 칸씀 in (1, 0):
    for 이름 in ('10', 'v3'):
        for n, a in 판들[이름, 칸씀, 0].items():
            b = 판들[이름, 칸씀, 1][n]
            if (a['판정'], a['경로']) != (b['판정'], b['경로']):
                g = 정[n]
                print(f'칸{칸씀}', n, g['갈래'][:4], '정답', g['정답판정'], ':', a['판정'], '→', b['판정'], '경로', '맞음' if g['정답경로'].strip() and 경로맞(b['경로'], g['정답경로']) else '틀림', b['까닭'])
for 이름, f in (('10', '칸전용_v1_답_혼자1등_1021.csv'), ('v3', '시험3단계_바닥선_혼자1등_답_v3_1021.csv')):
    with open(os.path.join(P, f), 'w', encoding='utf-8-sig', newline='') as h:
        w = csv.writer(h, lineterminator='\n'); w.writerow(['번호', '판정', '경로', '점수', '동점없음', '까닭'])
        for n, a in 판들[이름, 1, 1].items():
            w.writerow([n, a['판정'], a['경로'], a['점수'], int(a['혼자']), a['까닭']])
