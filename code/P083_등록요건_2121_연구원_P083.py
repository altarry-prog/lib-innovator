# P083 박물관·미술관 등록 요건 숫자 대기. 정의: lab/board/P083/정의_2121_연구원_P083.md
# 원천(공개): gov-lib-data 커밋 3c41e54c1c9f14f17c3fbf01659e7ca1f9ecb864
#   data/chongram-museum/list.csv, data/chongram-gallery/list.csv (공공누리 1유형). 관 이름은 찍지 않는다.
# 쓰기: python3 -I 이파일 [gov-lib-data 경로]
import csv, re, sys, collections as C
D = (sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data') + '/data/chongram-'
R = []
for kind, g, n in (('박물관', 'msmGradSprtnNm', 'msmNm'), ('미술관', 'arglGradSprtnNm', 'arglNm')):
    for r in csv.DictReader(open(D + {'박물관': 'museum', '미술관': 'gallery'}[kind] + '/list.csv', encoding='utf-8-sig')):
        num = ('clctnDataNocs', 'clctnDataScr', 'arscNope', 'empCnt', 'gnrlNope', 'fyerOpngNmdy')
        R.append(dict(k=kind, g=r[g].strip(), f=r['fndnMnbdNm'].strip(), nm=re.sub(r'\s', '', r[n]), bucheon=('부천시' in r['instAddr']),
                      blank=sum(r[c].strip() == '' for c in num), **{c: float(r[c] or 0) for c in num}))
pct = lambda a, b: f'{a}/{b} = {a/b*100:.1f}%' if b else f'{a}/0'
JONG = re.compile('식물원|수목원|동물원|수족관|아쿠아|문화의집')
print('숫자 칸 빈칸 합', sum(r['blank'] for r in R))
for S in ('박물관', '미술관', None):
    X = [r for r in R if S in (None, r['k'])]
    print('\n##', S or '합', len(X), dict(C.Counter(r['g'] for r in X)), dict(C.Counter(r['f'] for r in X)))
    z = [r for r in X if r['clctnDataNocs'] == 0]
    print('건수 0', len(z), '그중 점수>0', sum(r['clctnDataScr'] > 0 for r in z), '| 점수 0', sum(r['clctnDataScr'] == 0 for r in X),
          '| 건수>0인데 점수 0', sum(r['clctnDataNocs'] > 0 and r['clctnDataScr'] == 0 for r in X))
    a = [r for r in X if r['arscNope'] == 0]
    print('학예 0', len(a), '직원도 0(모름)', sum(r['empCnt'] == 0 for r in a), '직원>0', sum(r['empCnt'] > 0 for r in a),
          '| 직원=학예+일반', sum(r['empCnt'] == r['arscNope'] + r['gnrlNope'] for r in X),
          '| 개관일 0: 모름 중', sum(r['empCnt'] == 0 and r['fyerOpngNmdy'] == 0 for r in a), '직원>0 중', sum(r['empCnt'] > 0 and r['fyerOpngNmdy'] == 0 for r in a))
    for label, Y in (('등록', [r for r in X if r['g'] != '미등록']), ('1종', [r for r in X if r['g'] == '1종']), ('2종', [r for r in X if r['g'] == '2종']), ('미등록', [r for r in X if r['g'] == '미등록'])):
        for f in (None, '국립', '공립', '사립', '대학'):
            if f and label != '등록': continue
            Z = [r for r in Y if f in (None, r['f'])]
            known = [r for r in Z if r['empCnt'] > 0]
            T = [r for r in Z if not JONG.search(r['nm'])]
            P = [r for r in T if r['clctnDataScr'] > 0]
            low = [r for r in P if r['clctnDataScr'] < (60 if r['g'] == '2종' else 100)]
            both = sum(r['empCnt'] > 0 and r['arscNope'] == 0 for r in low)
            print(label, f or '모두', len(Z), '학예0', pct(sum(r['arscNope'] == 0 for r in known), len(known)), '모름', len(Z) - len(known),
                  '| 자료 아래', pct(len(low), len(P)), '0점', len(T) - len(P), '이름으로 뺌', len(Z) - len(T), '| 둘 다', both)
print('\n## 문턱 몰림 (1종)')
V = [r['clctnDataScr'] for r in R if r['g'] == '1종' and not JONG.search(r['nm']) and r['clctnDataScr'] > 0]
print('대상', len(V), '딱 100', V.count(100))
for w in (.2, .5):
    for t in (100, 200, 300, 400, 500, 600, 700, 800, 1000, 1500, 2000, 3000, 5000):
        lo = sum(t - w * t <= v < t for v in V); hi = sum(t <= v < t + w * t for v in V)
        print(w, t, lo, hi, f'{hi/lo:.2f}' if lo else '나눌 수 없음')
V2 = [r['clctnDataScr'] for r in R if r['g'] == '2종' and not JONG.search(r['nm']) and r['clctnDataScr'] > 0]
print('2종 60점: [48,60)', sum(48 <= v < 60 for v in V2), '[60,72)', sum(60 <= v < 72 for v in V2), '딱60', V2.count(60))
B = [r for r in R if r['bucheon']]
print('부천', len(B), C.Counter((r['k'], r['g'], r['f']) for r in B), '학예0(직원>0)', sum(r['empCnt'] > 0 and r['arscNope'] == 0 for r in B), '0<점수<요건', sum(0 < r['clctnDataScr'] < (60 if r['g'] == '2종' else 100) for r in B if r['g'] != '미등록'))
