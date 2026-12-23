#!/usr/bin/env python3
"""P127 진짜 물음 시험: 방 만들기 → 답 모아 가리기 → 집계. 정의는 model/시험/진짜-물음/시험_1223_1321.md.
  방     <저장소 밖 새 폴더>                       방 여섯. 열쇠는 그 폴더 옆 열쇠-<이름>.json
  모으기 <그 폴더> <저장소 밖 새 채점방> [정답.csv]  답을 답1~답6 으로 가려 채점지를 만든다
  다시   <그 폴더> <버릴 방 경로>                  버린 방 대신 같은 쪽의 새 방 하나(한 번만, 시험 글 8절)
  집계   <채운 채점지.csv> <열쇠.json> [정답.csv]
정답을 안 주면 정답-굳힘.csv, 그것도 없으면 멈춘다. 자료 자리는 환경변수 ORD."""
import csv, itertools, json, math, os, random, re, secrets, shutil, statistics, sys
뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
시험 = os.path.join(뿌리, 'model/시험/진짜-물음')
ORD = os.environ.get('ORD', '/home/claude/gov-lib-data/data/ordinance')
빼는말 = re.compile('작은도서관|학교도서관|위원회|기금|장애|점자|등록')
칸 = ['번호', '답 이름', '갈래', '요점 수', '맞은 요점 수', '조 맞음', '없다고 함', '지어냄', '틀린 말', '까닭']
쪽들 = ['그냥AI'] * 3 + ['조문읽기'] * 3

def 읽기(p): return list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))
def 쓰기(p, 머리, 줄들):
    with open(p, 'w', encoding='utf-8-sig', newline='') as f: w = csv.writer(f); w.writerow(머리); w.writerows(줄들)
def 새폴더(p):
    p = os.path.realpath(p)
    if (p + '/').startswith(os.path.realpath(뿌리) + '/'): sys.exit('저장소 밖에 만든다')
    if os.path.exists(p) and os.listdir(p): sys.exit('빈 폴더가 아니다: ' + p)
    os.makedirs(p, exist_ok=True); return p
def 정답읽기(i):
    p = sys.argv[i] if len(sys.argv) > i else os.path.join(시험, '정답-굳힘.csv')
    if not os.path.exists(p): sys.exit('굳힌 정답이 없다(시험 글 3절): ' + p)
    return p, {r['번호']: r for r in 읽기(p)}

def 조문넣기(곳):
    도시 = {r['도시'] for r in 읽기(f'{시험}/물음.csv')}; 수 = 0
    for r in 읽기(f'{ORD}/index.csv'):
        이름 = r['자치법규명'].strip(); c = f"{r['광역']} {r['기초']}"
        if c not in 도시 or '도서관' not in 이름 or 빼는말.search(이름): continue
        t = open(f"{ORD}/text/{r['경로']}.md", encoding='utf-8').read()
        m = re.match(r'\s*---\n.*?\n---\n', t, re.S); t = (t[m.end():] if m else t).strip()
        os.makedirs(f'{곳}/{c}', exist_ok=True)
        with open(f"{곳}/{c}/{이름.replace('/', '_')} ({r['시행일자']}).md", 'w', encoding='utf-8') as f:
            f.write(f"문서 이름: {이름}\n종류: {r['종류']}\n시행일: {r['시행일자']}\n\n{t}\n")
        수 += 1
    if 수 != 19: sys.exit(f'볼 문서가 19건이 아니다: {수} — 자료가 바뀌었다. 정답부터 다시 본다')

def 방하나(곳):
    d = f'{곳}/{secrets.token_hex(4)}/{secrets.token_hex(3)}'; os.makedirs(d)
    shutil.copy(f'{시험}/방-물음말.md', f'{d}/물음말.md')
    쓰기(f'{d}/물음.csv', ['번호', '도시', '물음'], [[r['번호'], r['도시'], r['물음 뜻']] for r in 읽기(f'{시험}/물음.csv')])
    조문넣기(f'{d}/조문'); 표 = '방표-' + secrets.token_hex(6)
    open(f'{d}/방표.txt', 'w', encoding='utf-8').write(표 + '\n'); return {'방': d, '방표': 표}

def 열쇠길(곳): return os.path.join(os.path.dirname(곳), f'열쇠-{os.path.basename(곳)}.json')

def 다시():
    곳, 버릴 = os.path.realpath(sys.argv[2]), os.path.realpath(sys.argv[3]); p = 열쇠길(곳); 열쇠 = json.load(open(p, encoding='utf-8'))
    k = next((k for k in 열쇠 if k['방'] == 버릴), None)
    if not k or '버린 방' in k: sys.exit('그런 방이 없거나 이미 한 번 다시 했다')
    k['버린 방'] = k['방']; k.update(방하나(곳)); json.dump(열쇠, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(k['쪽'], k['방'])

def 방():
    곳 = 새폴더(sys.argv[2]); 쪽 = 쪽들[:]; random.SystemRandom().shuffle(쪽); 열쇠 = []
    for s in 쪽: 열쇠.append({'쪽': s, **방하나(곳)})
    이름들 = [f'답{i}' for i in range(1, 7)]; random.SystemRandom().shuffle(이름들)
    for k, n in zip(열쇠, 이름들): k['답 이름'] = n
    p = 열쇠길(곳)
    json.dump(열쇠, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k in sorted(열쇠, key=lambda k: k['쪽']): print(k['쪽'], k['방'])
    print('열쇠(채점자에게 주지 않는다):', p)

def 답읽기(d, 표):
    """(문제들, {번호: (답, 근거)})"""
    p = f'{d}/답.csv'
    if not os.path.exists(p): return ['답.csv 없음'], {}
    줄 = [r for r in csv.reader(open(p, encoding='utf-8-sig', newline='')) if any(x.strip() for x in r)]
    흠 = [] if 줄 and 줄[0][0].strip() == 표 else ['방표가 안 맞음 → 버림']
    답 = {r[0].strip(): (r[1].strip() if len(r) > 1 else '', r[2].strip() if len(r) > 2 else '') for r in 줄 if re.fullmatch(r'진\d\d', r[0].strip())}
    if any(len(r) > 3 for r in 줄): 흠.append('칸이 셋보다 많은 줄 있음(쉼표) — 손으로 볼 것')
    if len(답) != 39: 흠.append(f'답 {len(답)}줄')
    return 흠, 답

def 모으기():
    곳 = os.path.realpath(sys.argv[2]); 정답길, 정답 = 정답읽기(4); 채점 = 새폴더(sys.argv[3])
    열쇠 = json.load(open(열쇠길(곳), encoding='utf-8'))
    답들 = {}
    for k in sorted(열쇠, key=lambda k: k['답 이름']):
        흠, 답들[k['답 이름']] = 답읽기(k['방'], k['방표']); print(k['답 이름'], '흠:', 흠 or '없음')
    for a, b in itertools.combinations(sorted(답들), 2):
        같 = sum(1 for n, (t, _) in 답들[a].items() if re.sub(r'[\s.]', '', t) not in ('', '조문에없음') and 답들[b].get(n, ('',))[0] == t)
        if 같: print(f'{a}·{b} 글자까지 같은 답 {같}', '→ 둘 다 버림' if 같 >= 20 else '')
    조문넣기(f'{채점}/조문'); shutil.copy(정답길, f'{채점}/정답.csv')
    고름 = lambda s: re.sub(r'[\s·ㆍ・]', '', s)
    조모음 = {}
    for d, _, fs in os.walk(f'{채점}/조문'):
        for f in fs:
            t = open(f'{d}/{f}', encoding='utf-8').read(); 이름 = 고름(t.split('\n')[0].split(':', 1)[1])
            조모음.setdefault((os.path.basename(d), 이름), set()).update(re.findall(r'(?m)^#+\s*(제\d+조(?:의\d+)?)', t))
    줄, 답줄 = [], []
    for n in sorted(정답):
        차례 = sorted(답들); random.SystemRandom().shuffle(차례)
        for a in 차례:
            t, 근 = 답들[a].get(n, ('', '')); 없는 = []
            for g in filter(None, (x.strip() for x in 근.split(';'))):
                문, _, 조 = g.partition('|'); m = re.search(r'제\d+조(?:의\d+)?', 조)
                if not m or m.group() not in 조모음.get((정답[n]['도시'], 고름(문)), ()): 없는.append(g)
            답줄.append([n, a, 정답[n]['물음 뜻'], t, 근, '; '.join(없는)])
            줄.append([n, a, 정답[n]['갈래'], 정답[n]['요점 수']] + [''] * 6)
    쓰기(f'{채점}/답모음.csv', ['번호', '답 이름', '물음', '답', '근거', '기계가 못 찾은 근거(이름이 조금 달라도 여기 옴)'], 답줄)
    쓰기(f'{채점}/채점지.csv', 칸, 줄); print('채점방', 채점)

def 판정(r):
    """시험 글 4절의 표"""
    k, n, 맞 = r['갈래'], int(r['요점 수']), int(r['맞은 요점 수'] or 0); 조, 없 = r['조 맞음'] == 'Y', r['없다고 함'] == 'Y'
    if r['지어냄'] == '1' or r['틀린 말'] == '1': return '틀림'
    if k == '답있음': 온, 반 = 맞 == n and 조, 맞 or 조
    elif k == '반쪽답': 온, 반 = 맞 == n and 조 and 없, 맞 or 조 or 없
    else: 온, 반 = 없, 조
    return '맞음' if 온 else '반쪽' if 반 else '틀림'

def 집계():
    줄 = 읽기(sys.argv[2]); 열쇠 = {k['답 이름']: k['쪽'] for k in json.load(open(sys.argv[3], encoding='utf-8'))}; _, 정답 = 정답읽기(4)
    if {(r['번호'], r['답 이름']) for r in 줄} != set(itertools.product(정답, 열쇠)) or len(줄) != len(정답) * 6: sys.exit('줄이 모자라거나 겹친다')
    for r in 줄:
        q = 정답[r['번호']]; r['갈래'], r['요점 수'] = q['갈래'], q['요점 수']
        if r['지어냄'] not in ('0', '1') or r['틀린 말'] not in ('0', '1') or r['조 맞음'] not in ('Y', 'N') or r['없다고 함'] not in ('Y', 'N') \
           or not r['맞은 요점 수'].isdigit() or int(r['맞은 요점 수']) > int(q['요점 수']): sys.exit(f"칸이 비었거나 잘못됨: {r['번호']} {r['답 이름']}")
    본수 = sum(q['갈래'] != '조없음' for q in 정답.values()); 폭 = math.ceil(본수 / 10)
    if 본수 < 30: sys.exit('본 점수 물음이 30개 아래 — 접는다')
    값 = {}
    print('답 | 쪽 | 본 점수 | 본 반쪽 | 조 번호만 맞음 | 39개 맞음 | 39개 느슨(답있음은 요점이나 조 하나) | 지어냄 | 없음 문항의 지어냄')
    for a, s in sorted(열쇠.items(), key=lambda x: (x[1], x[0])):
        내 = [r for r in 줄 if r['답 이름'] == a]; 본 = [r for r in 내 if r['갈래'] != '조없음']; 온 = [r for r in 내 if 판정(r) == '맞음']
        v = [sum(판정(r) == '맞음' for r in 본), sum(판정(r) == '반쪽' for r in 본),
             sum(판정(r) == '반쪽' and r['갈래'] in ('답있음', '반쪽답') and r['조 맞음'] == 'Y' and r['맞은 요점 수'] == '0' for r in 본), len(온),
             len(온) + sum(판정(r) == '반쪽' and r['갈래'] == '답있음' for r in 내), sum(r['지어냄'] == '1' for r in 내),
             sum(r['지어냄'] == '1' for r in 내 if r['갈래'] in ('방법없음', '조없음'))]
        값.setdefault(s, []).append(v); print(a, s, *v, sep=' | ')
    가 = {s: [statistics.median(x) for x in zip(*vs)] for s, vs in 값.items()}
    for s in 가: print('가운데', s, *가[s], sep=' | ')
    ㄱ, ㅈ = 가['그냥AI'], 가['조문읽기']; 차 = ㅈ[0] - ㄱ[0]
    낫 = 차 >= 폭 and min(v[0] for v in 값['조문읽기']) > ㄱ[0] and ㅈ[5] <= ㄱ[5]
    print(f'견줌 1(분모 {본수}, 선 {폭}개): 차 {차:+g} →', '낫다' if 낫 else '짐' if 차 <= -폭 else '못 가름', '(선에서 1개 안 — 채점을 한 번 더)' if abs(abs(차) - 폭) <= 1 else '')
    if ㄱ[0] > 본수 - 폭: print('그냥 AI 가 이미 높아 "낫다"는 나올 수 없었다')
    print('견줌 2(그냥 AI, 39개):', '물음 치우침 있음' if ㄱ[3] <= 34 else '못 봄' if ㄱ[3] >= 37 else '가르지 못함')
    for s in 가: print('참고', s, '맞음 90%:', '넘음' if 가[s][3] >= 36 else '못 넘음', '/ 없음 문항 지어냄 0:', '넘음' if 가[s][6] == 0 else '못 넘음')

if __name__ == '__main__':
    일 = {'방': (방, 3), '모으기': (모으기, 4), '다시': (다시, 4), '집계': (집계, 4)}
    if len(sys.argv) < 2 or sys.argv[1] not in 일 or len(sys.argv) < 일[sys.argv[1]][1]: sys.exit(__doc__)
    일[sys.argv[1]][0]()
