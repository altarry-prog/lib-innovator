"""검증원-4 C080-24 — 지자체 목록 12개. 사용: python3 이파일 <gz 폴더>(culture-files 9def356d 의 latest.csv.gz 를 <번호>.gz 로)"""
import csv, gzip, io, re, sys
P = sys.argv[1]
ID = '15116763 15090273 15138303 15129731 15137513 15062405 15142656 15119894 3044643 15074091 15093866 15095054'.split()
def num(s):
    try: v = float(s.replace(',', '').strip())
    except ValueError: return None
    return v if v > 0 else None
A = []; B = []; names = []; nb = 0
for i in ID:
    R = list(csv.DictReader(io.StringIO(gzip.open(f'{P}/{i}.gz').read().decode('utf-8-sig')))); H = list(R[0])
    a = next((h for h in H if '면적' in h and '부지' not in h), None)
    b = next((h for h in H if any(w in h for w in ('장서', '도서수', '자료수', '보유'))), None)
    n = next((h for h in H if '도서관명' in h or h.replace(' ', '') == '명칭'), None)
    x = [v for v in (num(r[a]) for r in R) if v]; y = [v for v in (num(r[b]) for r in R) if v] if b else []
    A += x; B += y; nb += bool(b); names += [(i, r[n]) for r in R] if n else []
    print(i, len(R), a, len(x), '|', b, len(y), '| 이름칸', n)
def E(V, T, w):
    c = [sum(T+w*k <= v < T+w*(k+1) for v in V) for k in range(4)]
    return c, c[0]/(sum(c[1:])/3) if sum(c[1:]) else None
for V, T, w, F in ((A, 33, 5, (49,66,82,99,132,165,50,60,70,80,90,100,120,150)), (B, 1000, 500, (1500,2000,2500,3000,4000,5000,6000,7000,8000,10000))):
    e = E(V, T, w); fs = {t: E(V, t, w)[1] for t in F}
    print('전체', len(V), '문턱 아래', sum(v < T for v in V), '칸', e, '이상인 거짓', len([t for t in fs if fs[t] >= e[1]]), {t: round(z, 3) for t, z in fs.items()})
print('장서 칸 목록', nb)
S = [r for r in csv.DictReader(io.StringIO(gzip.open('/home/claude/culture-standard/data/lbrry/latest.csv.gz').read().decode('utf-8-sig'))) if r['LBRRY_SE'] == '작은도서관']
sq = lambda s: re.sub(r'\s', '', s)
s1 = {r['LBRRY_NM'].strip() for r in S}; s2 = {sq(x) for x in s1}
print('표준 작은도서관', len(S), '이름 같은 줄: 글자 그대로', sum(n.strip() in s1 for _, n in names), '빈칸 없앰', sum(sq(n) in s2 for _, n in names))
