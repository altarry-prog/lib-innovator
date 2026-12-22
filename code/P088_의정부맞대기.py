#!/usr/bin/env python3
"""P088 — 의정부시가 실제로 정한 휴관일 나눔(2026-12-15 시행)을 두 잣대로 본다. 통과선이 있는 시험이 아니라 맞대 보기다.
쓰는 법: python3 code/P088_의정부맞대기.py <culture-standard/data/lbrry/latest.csv.gz>
물음(돌리기 전에 정함): ① 바뀌기 전과 뒤의 두 잣대 ② 월요일에 쉬던 시립 5관 가운데 3관을 금요일로 옮기는 10가지 짝에서 실제 짝이 몇째인가
관 = LBRRY_SE '공공도서관', RDNMADR 둘째 낱말 '의정부시'(7관). 쉬는 평일은 CLOSE_DAY 의 '공휴일' 앞 글. 교육청 관은 그대로 둔다.
잣대: 관마다 가장 가까운 관 하나를 이은 쌍 가운데 같은 평일에 쉬는 쌍 / 평일에 쉬는 관 저마다 그날 여는 가장 가까운 관까지 직선거리의 최댓값·평균.
좌표는 화면에 찍지 않는다."""
import csv, gzip, io, itertools, math, re, sys
WD = '월화수목금'
def hav(a, b):
    p, q = math.radians(a[0]), math.radians(b[0])
    h = math.sin((q-p)/2)**2 + math.cos(p)*math.cos(q)*math.sin(math.radians(b[1]-a[1])/2)**2
    return 2*6371*math.asin(math.sqrt(h))
R = [r for r in csv.DictReader(io.TextIOWrapper(gzip.open(sys.argv[1]), encoding='utf-8-sig'))
     if r['LBRRY_SE'] == '공공도서관' and (r['RDNMADR'].split()+['', ''])[1] == '의정부시']
N = [re.sub(r'도서관$', '', r['LBRRY_NM']) for r in R]
n = len(R)
P = [(float(r['LATITUDE']), float(r['LONGITUDE'])) for r in R]
D = [[hav(a, b) for b in P] for a in P]
def off(s):
    s = re.sub(r'(법정|국가지정)\s*공휴일.*', '', s)
    return set(re.findall(r'(?:매주)?([월화수목금토일])(?:요일)?', s.replace('요일', '')))
OFF = [off(r['CLOSE_DAY']) for r in R]
NEAR = [min((j for j in range(n) if j != i), key=lambda j: D[i][j]) for i in range(n)]
E = sorted({tuple(sorted((i, NEAR[i]))) for i in range(n)})
def val(A):
    pr = [(N[i], N[j]) for i, j in E if A[i] & A[j] & set(WD)]
    v = [min((D[i][j], N[i], N[j]) for j in range(n) if d not in A[j]) for i in range(n) for d in A[i] & set(WD)]
    return len(pr), round(max(v)[0], 4), round(sum(x[0] for x in v)/len(v), 4), max(v)[1:], {d: sum(d not in a for a in A) for d in '월화수목금토일'}, pr
def mv(S): return [{'금'} if i in S else set(OFF[i]) for i in range(n)]
for i in range(n): print(N[i], sorted(OFF[i]), '가장 가까운', N[NEAR[i]], round(D[i][NEAR[i]], 2), R[i]['REFERENCE_DATE'])
print('쌍', len(E)); print('전', val(OFF))
city = [i for i in range(n) if OFF[i] == {'월'} and '교육청' not in N[i]]
real = tuple(i for i in city if re.search('과학|미술|영어', N[i]))
print('시립 월요일', len(city), '실제', [N[i] for i in real], val(mv(real)))
for k in range(1, len(city)+1):
    print(k, '관 옮김')
    for v, S in sorted((val(mv(S))[:3], S) for S in itertools.combinations(city, k)):
        print('  ', v, [N[i] for i in S], '<- 실제' if S == real else '')
