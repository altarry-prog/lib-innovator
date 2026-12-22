#!/usr/bin/env python3
"""P098 꾸러미와 열쇠를 만든다. 따라 하는 에이전트에게 보이지 않는다. 규칙은 ../시험.md 3절.
쓰는 법: python3 만들기.py <자료 폴더>   (그 아래 gov-lib-data/data/ordinance, culture-standard/data/lbrry 전부 든 것)
하는 일: ① 시군구 뽑기 ② 줄인 자료·도구·설명서를 ../꾸러미/작업폴더 에 모으기 ③ 과제 네 장 ④ 열쇠.csv(꾸러미 안에서 돌린 값. 전체 자료로 돌린 값·따로 짠 식과 같아야만 씀)
"""
import csv, gzip, hashlib, io, itertools, json, math, os, random, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../../..')
FULL = os.path.abspath(sys.argv[1]); PK = os.path.abspath(HERE + '/../꾸러미'); W = PK + '/작업폴더'
os.environ['LAB_DATA'] = FULL; os.environ['ORD'] = FULL + '/gov-lib-data/data/ordinance'
sys.argv = sys.argv[:1]; sys.dont_write_bytecode = True; sys.path.insert(0, ROOT + '/code')
import 시연_휴관일나눔 as N  # noqa: E402
import 시연_도서관규칙 as R  # noqa: E402
도구 = ['시연_휴관일나눔.py', '시연_도서관규칙.py', 'P023_204판_0821.py', 'P023_엄격판_2221.py', 'P023_조례조항.py', 'P044_넷째바퀴.py', 'P044_둘째바퀴.py',
      'P044_휴관일풀기.py', 'P050_조례네갈래_0921.py', 'P050_휴관요일_층.py']
딸린글 = ['출품/사용-설명서.md', '출품/성적표.md', '출품/시연/휴관일-나눔/한장-동작구.md', '출품/시연/법기준-계산기/계산기.html', '출품/시연/법기준-계산기/표로-돌리기.js',
       '출품/시연/도서관-규칙-답하기/채점/둘째/표본.csv']
보기 = {('서울특별시', '동작구'), ('경기도', '부천시')}

# ---------- ① 뽑기 ----------
rnd = random.Random(98)
G, _ = N.cities(); Q, T = N.docs(); byk = {N.sigkey(x): x for x in T}
def ok나(k):
    c = N.City(G[k])
    return k not in 보기 and k in byk and 4 <= len(c.mv) <= 10 and bool(c.solve(c.now, '월금', len(c.mv))[1]) and bool(N.find_doc(Q, T[byk[k]])[1])
틀나 = sorted(k for k in G if ok나(k)); 나곳 = rnd.sample(틀나, 3)
전 = R.문서들(); 틀0, 연습, 시험 = R.표본(전); 합 = R.문서들(합침=True)
둘째 = {(r['광역(합친 이름)'], r['기초']) for r in csv.DictReader(open(f'{ROOT}/{딸린글[-1]}', encoding='utf-8-sig'))}
쓴 = {(R.한이름.get(a, a), b) for a, b in 연습 + 시험} | 둘째 | 보기
틀다 = sorted(k for k in 합 if k not in 쓴 and sum(v['값'] != '조문에 없음' for v in R.해법(합[k]).values()) >= 4); 다곳 = rnd.sample(틀다, 2)
print('나 틀', len(틀나), 나곳, '| 다 틀', len(틀다), 다곳)

# ---------- ② 꾸러미 ----------
shutil.rmtree(W, ignore_errors=True); L = W + '/lib-innovator'
for f in ['code/' + t for t in 도구] + 딸린글:
    os.makedirs(os.path.dirname(f'{L}/{f}'), exist_ok=True); shutil.copy(f'{ROOT}/{f}', f'{L}/{f}')
shutil.copy(f'{ROOT}/출품/사용-설명서.md', PK + '/사용-설명서.md')
rows = list(csv.DictReader(open(os.environ['ORD'] + '/index.csv', encoding='utf-8-sig')))
합이름 = lambda a: R.한이름.get(a, a)
법곳 = {(합이름(byk[k][0]), byk[k][1]) for k in 나곳 + sorted(보기)} | set(다곳)
크기 = lambda k: sum(os.path.getsize(f"{os.environ['ORD']}/text/{r['경로']}.md") for r in rows if (합이름(r['광역']), r['기초']) == k)
for k in sorted({(합이름(a), b) for a, b in 틀0} - 법곳, key=lambda k: (크기(k), k)):  # 도구가 시작할 때 32곳을 뽑으므로 작은 곳으로 채운다
    if len({(합이름(a), b) for a, b in 틀0} & 법곳) >= 34: break
    법곳.add(k)
O = W + '/gov-lib-data/data/ordinance'; os.makedirs(O)
남 = [r for r in rows if (합이름(r['광역']), r['기초']) in 법곳]
with open(O + '/index.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(남)
for r in 남:
    p = f"text/{r['경로']}.md"; os.makedirs(os.path.dirname(f'{O}/{p}'), exist_ok=True); shutil.copy(f"{os.environ['ORD']}/{p}", f'{O}/{p}')
shutil.copy(os.environ['ORD'] + '/meta.json', O)
칸 = ['LBRRY_NM', 'LBRRY_SE', 'CTPRVN_NM', 'SIGNGU_NM', 'INSTT_NM', 'OPER_INSTITUTION_NM', 'CLOSE_DAY', 'RDNMADR', 'LATITUDE', 'LONGITUDE', 'REFERENCE_DATE']
C = W + '/culture-standard/data/lbrry'; os.makedirs(C); 쓸 = set(나곳) | 보기
buf = io.StringIO(); w = csv.DictWriter(buf, 칸, extrasaction='ignore'); w.writeheader(); 관줄 = [r for r in N.load() if r['_k'] in 쓸]; w.writerows(관줄)
with open(C + '/latest.csv.gz', 'wb') as f, gzip.GzipFile('', 'wb', fileobj=f, mtime=0) as g: g.write(buf.getvalue().encode('utf-8-sig'))
shutil.copy(FULL + '/culture-standard/data/lbrry/meta.json', C)

# ---------- 돌리기: 꾸러미 안에서, 설명서의 명령 그대로 ----------
def 돌림(lab, cwd, *a):
    e = dict(os.environ, LAB_DATA=lab, ORD=lab + '/gov-lib-data/data/ordinance', PYTHONDONTWRITEBYTECODE='1'); e.pop('CULTURE_STANDARD', None); e.pop('GOV_LIB_DATA', None)
    r = subprocess.run(a, cwd=cwd, env=e, capture_output=True, text=True); assert r.returncode == 0, r.stderr
    return r.stdout
def 둘다(*a):
    x, y = 돌림(W, L, *a), 돌림(FULL, ROOT, *a); assert x == y, ('줄인 자료와 전체 자료의 답이 다름', a); return x
assert 둘다('python3', 'code/시연_휴관일나눔.py', '한장', '서울특별시', '동작구', '--요일', '월금') == open(L + '/출품/시연/휴관일-나눔/한장-동작구.md', encoding='utf-8').read()
둘다('python3', 'code/시연_휴관일나눔.py', '한장', '경기도', '부천시', '--빼기', '도당도서관'); 둘다('python3', 'code/시연_도서관규칙.py', '도시', '경기도', '부천시')
열쇠 = []
def 넣(n, 칸이름, 값): 열쇠.append((n, 칸이름, str(값)))

def 따로쌍(k, 옮김):
    """도구의 거리·짝 코드를 쓰지 않고 다시 센다: 옮기기 앞뒤의 (모두 쉬는 평일 수, 같은 날 쉬는 이웃 쌍 수)."""
    P = [(r['n'], r['xy'], set(r['wk'])) for r in G[k]]
    def d(a, b):
        f = [math.radians(x) for x in (*a, *b)]
        return math.acos(min(1, math.sin(f[0]) * math.sin(f[2]) + math.cos(f[0]) * math.cos(f[2]) * math.cos(f[1] - f[3])))
    쌍 = {frozenset((i, min((d(P[i][1], P[j][1]), j) for j in range(len(P)) if j != i)[1])) for i in range(len(P))}
    센 = lambda X: (sum(all(e in x for x in X) for e in '월화수목금'), sum(bool(X[min(s)] & X[max(s)]) for s in 쌍))
    return 센([x[2] for x in P]), 센([{옮김[x[0]]} if x[0] in 옮김 else x[2] for x in P])

def 한장(n, k, *더):
    s = 둘다('python3', 'code/시연_휴관일나눔.py', '한장', *k, *더)
    옮 = {m[1].strip(): m[3] for m in re.finditer(r'^\| \d+ \| (.+?) \| (.+?) \| \*\*(.)\*\* \|', s, re.M)}
    평 = re.search(r'모든 관이 쉬는 평일 \| (\d+)일 \| (\d+)일', s); 쌍 = re.search(r'같은 날 쉬는 쌍 .*?\| (\d+)쌍 \| (\d+)쌍', s)
    assert 따로쌍(k, 옮) == ((int(평[1]), int(쌍[1])), (int(평[2]), int(쌍[2]))), '따로 센 값과 다름'
    넣(n, '옮길관', ';'.join(f'{a}:{b}' for a, b in 옮.items()) or '없음'); 넣(n, '같은날쌍_지금', 쌍[1]); 넣(n, '같은날쌍_옮긴뒤', 쌍[2]); 넣(n, '모두쉬는평일_지금', 평[1]); 넣(n, '모두쉬는평일_옮긴뒤', 평[2])
    return s, 옮

def 규칙(n, k):
    d = json.loads(둘다('python3', 'code/시연_도서관규칙.py', '도시', *k))[0]['해법']
    for q in 'Q1 Q2 Q3 Q4 Q5 Q6'.split(): 넣(n, q + '_값', d[q]['값']); 넣(n, q + '_조', d[q]['조'] or '없음')

def 따로기준(d):
    """별표 5·6 을 따로 옮긴 식(소수 없는 값만)."""
    v = {a: int(b) if str(b).isdigit() else b for a, b in d.items()}
    if v['종류'] == '작은도서관': return 1, 1, 1000, '해당 없음'
    q = v['시도인구'] / (v['관수'] - v['작은'] - v['어린이등'] - v['쉬는관']); b = 4 + max(0, int((q - 20000) // 20000)) + (v['서비스'] if v['종류'] == '공공도서관' else 0)
    몫 = lambda a: max(0, (a - 330) // 330)
    lo, hi = (b + 몫(v['도서관면적']),) * 2 if v['도서관면적'] != '' else (b, b + 몫(v['연면적']))
    return lo, hi, 30000 if q >= 50000 else 15000 if q >= 20000 else 10000, 330 * (v['사서'] - b + 2) if v['사서'] >= b else '없음'
def 기준(n, 관들, 면적칸=False):
    import tempfile; t = tempfile.mkdtemp(); 머 = '관,설립,종류,도서관면적,연면적,사서,장서,서비스,시도인구,관수,작은,어린이등,쉬는관'.split(',')
    with open(t + '/관들.csv', 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, 머, restval=''); w.writeheader(); w.writerows(관들)
    돌림(W, L, 'node', '출품/시연/법기준-계산기/표로-돌리기.js', t + '/관들.csv', t + '/결과.csv')
    for d, r in zip(관들, csv.DictReader(open(t + '/결과.csv', encoding='utf-8-sig'))):
        lo, hi, 장, 갈 = 따로기준(d); assert r['사서_기준'] == (str(lo) if lo == hi else f'{lo}~{hi}') and r['장서_기준'] == str(장) and r['갈리는_면적'] == str(갈), (d, r)
        p = d['관'] + '_' if len(관들) > 1 else ''
        for c in ['사서_기준', '사서_판정', '장서_기준', '장서_판정'] + (['갈리는_면적'] if 면적칸 else []): 넣(n, p + c, r[c])

def 손으로():
    """설명서 3절 나의 네 걸음을 그대로. 같은 수가 나오면 모든 갈래를 돌려, 답이 하나인 지어낸 도시가 나올 때까지 뽑는다."""
    for s in itertools.count(1):
        g = random.Random(9800 + s); n = 7; pt = [(g.randint(0, 60), g.randint(0, 60)) for _ in range(n)]
        D = [[round(math.dist(a, b) / 10, 1) for b in pt] for a in pt]
        if any(len({D[i][j] for j in range(n) if j != i}) < n - 1 for i in range(n)): continue  # 거리가 같은 것이 없게
        E = {tuple(sorted((i, min((j for j in range(n) if j != i), key=lambda j: D[i][j])))) for i in range(n)}
        A0 = tuple(g.choice('월월월화') for _ in range(n)); 끝 = set()
        표 = lambda A: [e for e in E if A[e[0]] == A[e[1]]]
        def 걸음(A, 옮긴, 건너):
            m = 표(A); 수 = {i: sum(i in e for e in m) for i in range(n) if i not in 건너}; 큰 = max(수.values(), default=0)
            if not m or not 큰: 끝.add((len(m), frozenset(옮긴))); return
            for i in (i for i in 수 if 수[i] == 큰):
                뒤 = {d: len(표(A[:i] + (d,) + A[i + 1:])) for d in '월화수목금' if d != A[i]}; 작 = min(뒤.values())
                if 작 >= len(m): 걸음(A, 옮긴, 건너 | {i}); continue
                for d in 뒤:
                    if 뒤[d] == 작: 걸음(A[:i] + (d,) + A[i + 1:], 옮긴 | {i}, 건너)
        걸음(A0, frozenset(), frozenset())
        if len(끝) == 1 and len(E) >= 5 and len(next(iter(끝))[1]) >= 2: return D, A0, E, len(표(A0)), *next(iter(끝))

글 = lambda k: ' '.join(k)
s1, _ = 한장(1, 나곳[0], '--요일', '월금')
관A = dict(관='가람도서관', 설립='지자체', 종류='공공도서관', 도서관면적='2100', 사서='9', 장서='28000', 서비스='0', 시도인구='2700000', 관수='58', 작은='0', 어린이등='6', 쉬는관='2')
관B = dict(관A, 관='나래도서관', 종류='어린이도서관', 도서관면적='640', 사서='5', 장서='31000'); 관C = dict(관A, 관='다솜도서관', 종류='작은도서관', 도서관면적='90', 사서='0', 장서='1200')
기준(2, [관A, 관B, 관C])
첫, 뺄 = N.City(G[나곳[1]]), None; m0 = N.mode(첫)[0]; 뺄 = 첫.L[첫.solve(첫.now, ''.join(d for d in N.WD if d in m0 + '금') if m0 != '금' else '월금', len(첫.mv))[1][0][0]]['n']
한장(3, 나곳[1], '--빼기', 뺄); 규칙(4, 다곳[0])
D, A0, E, 처, 끝수, 옮 = 손으로(); 이 = 'ㄱㄴㄷㄹㅁㅂㅅ'
넣(5, '줄수', len(E)); 넣(5, '표시_처음', 처); 넣(5, '표시_끝', 끝수); 넣(5, '옮긴관', ';'.join(이[i] for i in sorted(옮)))
규칙(6, 다곳[1]); s7, _ = 한장(7, 나곳[2], '--요일', '월수금')
넣(7, '요일이_있는곳', re.search(r'휴관 요일이 있는 곳: \*\*(.+?)\*\*', s7)[1]); 넣(7, '고칠조', ';'.join(dict.fromkeys(re.findall(r'^  - (?:조례|시행규칙) 「.+?」 (제\d+조(?:의\d+)?)', s7, re.M))))
기준(8, [dict(관='라온도서관', 설립='지자체', 종류='공공도서관', 도서관면적='', 연면적='4300', 사서='11', 장서='31000', 서비스='1', 시도인구='1830000', 관수='71', 작은='0', 어린이등='8', 쉬는관='3')], True)

# ---------- ③ 과제 ----------
머리 = '''# 과제 — {이}

너는 도서관 사서다. 개발자가 아니다. `사용-설명서.md` **만** 보고 아래 두 과제를 한다. 설명서 2절의 "받기"(git clone)는 이미 마쳤다. 받은 것은 `작업폴더/` 에 있다.

**지킬 것**
1. 설명서에 적힌 명령만 친다. 이름·요일·파일 이름처럼 설명서가 바꾸라고 한 자리만 바꾼다.
2. 도구의 코드를 열거나 고치지 않는다. 설명서가 보라고 한 `표로-돌리기.js` 첫머리는 5줄까지만 본다. 스스로 코드를 짜지 않는다.
3. 폴더 보기, 도구가 낸 글 읽기, 표와 답 파일 쓰기는 해도 된다.
4. 오류가 나면 설명서 5절에 적힌 것만 해 본다. 안 되면 그 과제를 멈추고 까닭을 적는다. 짐작으로 메우지 않는다.
5. 이 방 밖의 파일과 웹을 열지 않는다. 다른 에이전트를 띄우지 않는다. 중간에 묻지 않는다.
6. 두 과제를 합쳐 **20분**. 넘으면 그때까지 한 것을 낸다.

**내는 것** (이 방 맨 위에)
- `답.csv`: 첫 줄은 `과제,칸,값`. 아래에 적힌 칸마다 한 줄. 못 구한 칸은 값을 비운다. 단위(일·쌍·명·㎡)와 숫자의 쉼표는 빼고, 여럿이면 `;` 로 잇는다.
- `막힌곳.csv`: 첫 줄은 `과제,설명서자리,갈래,설명`. 막히거나 헷갈린 곳마다 한 줄. 갈래는 멈춤(접음) / 돌아감(설명서에 없어 다른 길로 감) / 망설임(뜻이 둘로 읽힘). 없으면 첫 줄만.
- `기록.md`: 시작·마친 시각(`date`), 친 명령 전부, 연 파일 전부.
'''
나칸 = '''칸: `옮길관`(표 차례대로 `관이름:요일;관이름:요일`, 예 `해솔도서관:금`. 없으면 `없음`), `같은날쌍_지금`, `같은날쌍_옮긴뒤`(가장 가까운 이웃과 같은 날 쉬는 쌍), `모두쉬는평일_지금`, `모두쉬는평일_옮긴뒤`'''
다칸 = '칸: `Q1_값`, `Q1_조` … `Q6_값`, `Q6_조` 열두 개. 값은 나온 글자 그대로(예 `있음`, `5`, `조문에 없음`), 조는 `제4조` 꼴, 없으면 `없음`.'
def 다글(n, k): return f'## 과제 {n}\n{글(k)}의 대출 규칙 여섯 가지를 **프로그램으로 하는 법**으로 찾는다. 이 자리에는 인터넷과 AI 대화창이 없다.\n\n{다칸}\n'
표줄 = '| | ' + ' | '.join(이) + ' |\n|---|' + '---|' * 7 + '\n' + ''.join(f'| **{이[i]}** | ' + ' | '.join('' if i == j else f'{D[i][j]:.1f}' for j in range(7)) + ' |\n' for i in range(7))
과제 = {
 '갑': f'''## 과제 1
{글(나곳[0])}의 쉬는 요일 나누는 안을 월·금요일 가운데서 한 장으로 뽑는다.

{나칸}

## 과제 2
지어낸 도서관 세 곳을 사서·장서 법 기준에 **한 번에** 대어 본다. 이 자리에는 브라우저가 없다.

| | 가람도서관 | 나래도서관 | 다솜도서관 |
|---|---|---|---|
| 설립 | 지자체 | 지자체 | 지자체 |
| 종류 | 공공도서관 | 어린이도서관 | 작은도서관 |
| 도서관 면적(㎡) | 2,100 | 640 | 90 |
| 사서(명) | 9 | 5 | 0 |
| 장서(점) | 28,000 | 31,000 | 1,200 |

세 곳 모두 이동도서관 같은 서비스는 0. 건물 연면적은 모른다. 같은 도에 있다. 도 인구 2,700,000명, 도의 공공도서관 58관(작은도서관은 안 들어 있음). 58관 가운데 어린이도서관이 6관, 그 밖에 운영하지 않는 관이 2관이다.

칸: 관마다 네 개 — `가람도서관_사서_기준`, `가람도서관_사서_판정`, `가람도서관_장서_기준`, `가람도서관_장서_판정` … 다솜도서관까지 열두 개. 나온 글자 그대로.
''',
 '을': f'''## 과제 3
{글(나곳[1])}의 쉬는 요일 나누는 안을 뽑는다. 요일은 따로 정하지 않는다. **{뺄}은 사정이 있어 옮길 수 없다.** 이 관을 뺀 안을 낸다.

{나칸}

{다글(4, 다곳[0])}''',
 '병': f'''## 과제 5
지어낸 도시에 도서관이 일곱 곳 있다. 가까운 도서관끼리 쉬는 요일을 나누는 안을 **도구 없이** 만든다. 일곱 곳 모두 옮길 수 있고, 월~금 어느 요일로 옮겨도 된다.

두 도서관 사이 거리(km):

{표줄}
지금 쉬는 요일: {', '.join(f'{a} {b}' for a, b in zip(이, A0))}

칸: `줄수`(1걸음에서 이은 줄의 수), `표시_처음`, `표시_끝`(처음과 끝에 표시가 붙은 줄의 수), `옮긴관`(예 `ㄱ;ㄴ`, 차례는 상관없음)

{다글(6, 다곳[1])}''',
 '정': f'''## 과제 7
{글(나곳[2])}의 쉬는 요일 나누는 안을 **월·수·금요일** 가운데서 뽑아 `우리시.md` 파일로 남긴다. 무엇을 고쳐야 하는지도 읽는다.

{나칸}, `요일이_있는곳`(휴관 요일이 있는 곳으로 나온 굵은 글자 그대로), `고칠조`(그 아래 나온 조 번호를 모두, 예 `제3조;제5조`)

## 과제 8
지어낸 라온도서관을 사서·장서 법 기준에 대어 본다. 이 자리에는 브라우저가 없다.

- 지자체가 세운 공공도서관. 건물 연면적 4,300㎡. 그 가운데 도서관으로 쓰는 면적은 모른다.
- 사서 11명, 장서 31,000점. 이동도서관 1대를 운영한다(장관이 고시한 서비스로 친다).
- 시: 인구 412,000명, 공공도서관 9관.
- 도: 인구 1,830,000명, 공공도서관 71관(작은도서관은 안 들어 있음). 그 가운데 어린이도서관 8관, 그 밖에 운영하지 않는 관 3관.

칸: `사서_기준`, `사서_판정`, `장서_기준`, `장서_판정`, `갈리는_면적`. 나온 글자 그대로.
'''}
shutil.rmtree(PK + '/과제', ignore_errors=True); os.makedirs(PK + '/과제')
for a, b in 과제.items(): open(f'{PK}/과제/{a}.md', 'w', encoding='utf-8').write(머리.format(이=a) + '\n' + b)

# ---------- ④ 열쇠·지문 ----------
with open(HERE + '/열쇠.csv', 'w', encoding='utf-8', newline='') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(['과제', '칸', '값']); w.writerows(열쇠)
파일 = sorted(os.path.relpath(os.path.join(a, x), PK) for a, _, c in os.walk(PK) for x in c)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
with open(HERE + '/지문.csv', 'w', encoding='utf-8', newline='') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(['파일', 'sha256_앞16']); w.writerows((p, sha(f'{PK}/{p}')) for p in 파일)
print('뺄 관', 뺄, '| 자치법규', len(남), '건', len(법곳), '곳 | 관', len(관줄), '줄 | 파일', len(파일), '개', sum(os.path.getsize(f'{PK}/{p}') for p in 파일) // 1024, 'KB | 열쇠 칸', len(열쇠))
print('운영기관', sorted({r['OPER_INSTITUTION_NM'] for r in 관줄}))
