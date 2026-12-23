"""P130 문지기 선 1 과 정규식 채점. 쓰는 법: python3 code/P130_1223_1221_문지기.py [list.csv] [--표 나갈.csv]"""
import csv, sys, re, datetime as D, importlib.util, pathlib, collections as C
여기 = pathlib.Path(__file__).parent
def 불러(n):
    s = importlib.util.spec_from_file_location(n, 여기/f'P130_1223_1221_{n}.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
A, R = 불러('정답'), 불러('정규식')
인 = [a for a in sys.argv[1:]]
나갈 = 인.pop(인.index('--표')+1) if '--표' in 인 else None
길 = next((a for a in 인 if a != '--표'), '/home/claude/gov-lib-data/data/reading-rooms/list.csv')
줄 = [r['clsrInfoExpln'].strip() for r in csv.DictReader(open(길, encoding='utf-8-sig'))]
관 = C.Counter(줄); 글 = sorted(set(줄)-{''}); assert len(글) == 101 == len(A.부호)
assert len(A.공휴) == 24 and set(R.공휴) == A.공휴
날 = [D.date(2027,*map(int,x.split('/'))) for x in '3/9 4/21 6/17 11/12 3/20 11/20 4/18 8/22 3/1 5/5 6/6 10/9 2/9 8/16 2/6 2/7 4/5 6/14 9/20 10/25'.split()]
몫 = ['평일']*4+['토일']*4+['공휴일']*4+['대체']*2+['명절주말']*2+['몇째월']*4
해 = [D.date(2027,1,1)+D.timedelta(i) for i in range(365)]
def 셈(날들, 글들=None):
    out = []
    for i, t in enumerate(글, 1):
        if 글들 is not None and t not in 글들: continue
        for d in 날들: out.append((i, t, d, *A.정답(i, d), '닫' if R.닫나(t, d) else '엶'))
    return out
def 보고(이름, v):
    못 = [x for x in v if x[3] == '못']; 정 = [x for x in v if x[3] != '못']; 맞 = sum(x[3] == x[5] for x in 정)
    print(f'{이름}: 칸 {len(v)}, 못 정함 {len(못)} ({len(못)/len(v):.1%}) {dict(C.Counter(x[4] for x in 못))} 글 {len({x[0] for x in 못})}가지 관 {sum(관[t] for t in {x[1] for x in 못})}'
          f' | 답 {dict(C.Counter(x[3] for x in v))} | 정규식 맞음 {맞}/{len(v)}={맞/len(v):.1%}, 정해지는 칸만 {맞}/{len(정)}={맞/len(정):.1%}')
V = 셈(날); 보고('20날', V)
for k in dict.fromkeys(몫): 보고('  '+k, [x for x in V if 몫[날.index(x[2])] == k])
print('  날짜별 못 정함', {f'{d.month}/{d.day}': sum(x[3]=='못' for x in V if x[2]==d) for d in 날})
보고('365날', 셈(해))
n = C.Counter(x[4] for x in V if x[3]=='못'); T = sum(n.values())
print('좁힘1(ㄱ 뺌)', T-n['ㄱ'], '/ 좁힘2(ㄴ 뺌)', T-n['ㄴ'])
일 = sum(1 for i,t in enumerate(글,1) for d in 날 if d.weekday()==6 and (d.month,d.day) not in A.공휴 and A.정답(i,d)[0]=='엶' and 'H' in A.부호[i].split() and not re.search('겹|중복|동일', t))
print('넓힘(보통 일요일도)', T+일)
묶 = {}
for t in 글: 묶.setdefault(re.sub(r'[\s+,·]', '', t), t)
보고(f'같은 글 묶음 {len(묶)}가지', 셈(날, set(묶.values())))
print('관 수로 잰 못 정함(20날)', sum(관[x[1]] for x in V if x[3]=='못'), '/', sum(관[t] for t in 글)*20)
틀림 = C.defaultdict(list)
for x in V:
    if x[3] != '못' and x[3] != x[5]: 틀림[x[0], x[1]].append((f'{x[2].month}/{x[2].day}', x[3], x[5]))
print('정규식이 틀린, 정해지는 칸:'); [print(' ', *k, v) for k, v in 틀림.items()]
if 나갈:
    with open(나갈, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['번호','쉬는 날 글','관 수','풀이 부호']+[str(d) for d in 날])
        for i, t in enumerate(글, 1):
            w.writerow([i, t, 관[t], A.부호[i]]+[{'닫':'닫음','엶':'엶'}.get(a, '못 정함('+b+')') for a, b in (A.정답(i, d) for d in 날)])
