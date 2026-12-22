#!/usr/bin/env python3
"""P088 밤배정 v2 — 평일 밤 8시에 더 여는 '관×밤'을 B개만 쓸 때의 배정과, 같은 B 밤을 쓰는 바닥선 넷의 견줌.

시험(이 코드보다 먼저 커밋): lab/board/P088/2026-12-22-2321-시험-둘째.md. 표준 라이브러리만 쓴다.
시간표와 직선거리로 본 값이다. 이용이 느는지, 인력·예산이 되는지는 말하지 않는다. 좌표는 찍지 않는다.
쓰는 법(저장소 맨 위에서): python3 code/P088_밤배정_v2.py <gov-lib-data> <culture-standard> <경계 geojson>
"""
import itertools, math, os, random, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P088_밤배정 import 동읽기, 관읽기, 최단거리, 칸점, 평일

밤들, 차이선, 씨앗 = (1, 2, 3, 5), 1000, 20261222

class 밤문제:
    def __init__(s, dongs, libs, T=1500.0, m=1200):
        s.dongs, s.libs, s.pop = dongs, libs, [d.pop for d in dongs]
        s.거리 = [[최단거리(d.polys, L.x, L.y) for d in dongs] for L in libs]
        s.동닿음 = [sum(1 << j for j, v in enumerate(r) if v <= T) for r in s.거리]
        pts = [칸점(d.polys) for d in dongs]; s.칸수 = [len(c) for c in pts]
        s.칸닿음 = [[sum(1 << i for i, (x, y) in enumerate(c) if math.hypot(x-L.x, y-L.y) <= T) for c in pts] for L in libs]
        s.지금 = {d: tuple(i for i, L in enumerate(libs) if L.연다(d, m)) for d in 평일}
        s.닫힘 = {d: [i for i, L in enumerate(libs) if not L.연다(d, m)] for d in 평일}
        s.짝 = [(d, i) for d in 평일 for i in s.닫힘[d]]
        s.cache = {}
    def 밖동(s, d, 더=()):
        b = 0
        for i in s.지금[d] + tuple(더): b |= s.동닿음[i]
        return [j for j in range(len(s.pop)) if not b >> j & 1]
    def 하루(s, d, 더=()):
        """(하한, 추정)"""
        k = (d, tuple(sorted(더)))
        if k not in s.cache:
            e = 0.0; 연 = s.지금[d] + k[1]
            for j, p in enumerate(s.pop):
                b = 0
                for i in 연: b |= s.칸닿음[i][j]
                e += p * (1 - b.bit_count() / s.칸수[j])
            s.cache[k] = (sum(s.pop[j] for j in s.밖동(d, 더)), round(e, 6))
        return s.cache[k]
    def 요일별(s, 안): return {d: s.하루(d, [i for q, i in 안 if q == d]) for d in 평일}
    def W(s, 안):
        v = s.요일별(안).values(); return max(h for h, _ in v), max(e for _, e in v)
    def 열쇠(s, 안):
        v = list(s.요일별(안).values())
        return (max(h for h, _ in v), max(e for _, e in v), sum(h for h, _ in v), round(sum(e for _, e in v), 4),
                sorted((평일.index(d), s.libs[i].name) for d, i in 안))

    # ── 도구: 요일별로 고른 관 묶음을 다 센 뒤, 요일마다 몇 밤을 줄지를 모두 견줌(빠짐없음) ──
    def 풀기(s, B):
        표 = {(d, b): [(*s.하루(d, c), c) for c in itertools.combinations(s.닫힘[d], b)] for d in 평일 for b in range(B + 1)}
        나눔 = [n for n in itertools.product(range(B + 1), repeat=5) if sum(n) == B and all(표[d, b] for d, b in zip(평일, n))]
        def 최소최대(칸): 
            m = {k: min((t[칸] for t in v), default=math.inf) for k, v in 표.items()}
            return min(max(m[d, b] for d, b in zip(평일, n)) for n in 나눔)
        def 수(): return sum(math.prod(len(표[d, b]) for d, b in zip(평일, n)) for n in 나눔)
        w = 최소최대(0); 표 = {k: [t for t in v if t[0] <= w] for k, v in 표.items()}; 동점 = 수()
        u = 최소최대(1); 표 = {k: [t for t in v if t[1] <= u] for k, v in 표.items()}; 둘다동점 = 수()
        이름 = lambda c: sorted(s.libs[i].name for i in c)
        꼭 = {k: min(v, key=lambda t: (t[0], t[1], 이름(t[2]))) for k, v in 표.items() if v}
        안들 = [[(d, i) for d, b in zip(평일, n) for i in 꼭[d, b][2]] for n in 나눔 if all((d, b) in 꼭 for d, b in zip(평일, n))]
        return min(안들, key=s.열쇠), 동점, 둘다동점

    # ── 바닥선 ──
    def 나쁜날(s, 안):
        v = s.요일별(안); 열린 = [d for d in 평일 if any((d, i) not in 안 for i in s.닫힘[d])]
        return max(열린, key=lambda d: (v[d], -평일.index(d)))
    def 하나씩(s, B, 고름):
        안 = []
        for _ in range(B): 안.append(고름(안))
        return 안
    def 큰관(s, 안):
        d = s.나쁜날(안); return d, min((i for i in s.닫힘[d] if (d, i) not in 안), key=lambda i: (-s.libs[i].크기, s.libs[i].name))
    def 인구동(s, 안):
        d = s.나쁜날(안); 밖 = s.밖동(d, [i for q, i in 안 if q == d]) or range(len(s.pop))
        j = max(밖, key=lambda j: s.pop[j])
        return d, min((i for i in s.닫힘[d] if (d, i) not in 안), key=lambda i: (s.거리[i][j], -s.libs[i].크기))
    def 차례(s, 안): return min((x for x in s.짝 if x not in 안), key=lambda x: s.열쇠(안 + [x]))
    def 차례추정(s, 안):
        def k(x): a = s.열쇠(안 + [x]); return a[1], a[0], a[3], a[2], a[4]
        return min((x for x in s.짝 if x not in 안), key=k)
    def 무작위(s, B):
        if math.comb(len(s.짝), B) <= 200000: 뽑음, 법 = itertools.combinations(s.짝, B), '다 셈'
        else: r = random.Random(씨앗); 뽑음, 법 = (r.sample(s.짝, B) for _ in range(20000)), '2만 번'
        v = [s.W(c) for c in 뽑음]
        return (statistics.median(a for a, _ in v), statistics.median(b for _, b in v)), 법
    def 글(s, 안):
        return ' '.join(f"{d}:{'·'.join(sorted(s.libs[i].name.replace('도서관', '') for q, i in 안 if q == d))}" for d in 평일 if any(q == d for q, _ in 안))
    def 밤수(s, 안):
        쉼 = sum(s.libs[i].시간[d] is None for d, i in 안); return f'쉬는 날 {쉼}·늦추기 {len(안) - 쉼}'

def main():
    G, C, GEO = sys.argv[1:4]
    dongs, 빠짐 = 동읽기(f'{G}/data/sgis/emd_2025.csv', GEO, '부천시')
    자료실 = dict(시간표='lab/board/P032/P032_관별_시간표.csv', 판='자료실(누리집)')
    앎 = {('가', '표준판'): (178230, 0, 0, 0, 115538), ('가', '자료실판'): (178230, 84022, 84022, 84022, 372567),
         ('나', '표준판'): (94208, 0, 0, 0, 62875), ('나', '자료실판'): (94208, 0, 0, 0, 129337)}
    바름, 통과 = [], {}
    for 조건, 더 in (('가', []), ('나', ['시정담벼락'])):
        셈 = dict(이김=0, 비김=0, 갈림=0, 짐=0)
        for 판, kw in (('표준판', {}), ('자료실판', 자료실)):
            libs, 못 = 관읽기(f'{C}/data/lbrry/latest.csv.gz', '부천시', 더, **kw); p = 밤문제(dongs, libs)
            v = p.요일별([]); 바름.append(tuple(h for h, _ in v.values()) == 앎[조건, 판])
            print(f"\n## 조건 {조건} · {판}: {len(dongs)}동 {len(libs)}관, 닫힌 짝 {len(p.짝)}, 못 푼 글자 {len(못)} | 지금 하한 "
                  + ' '.join(f'{d}{h:,}' for d, (h, _) in v.items()) + ' | 추정 ' + ' '.join(f'{d}{e:,.0f}' for d, (_, e) in v.items())
                  + f" | 확인된 값과 {'같음' if 바름[-1] else '다름!'}")
            for B in 밤들:
                안, n1, n2 = p.풀기(B); t = p.W(안); r, 법 = p.무작위(B)
                if B == 2:
                    바름.append(min(p.열쇠(c) for c in itertools.combinations(p.짝, 2)) == p.열쇠(안))
                    print(f"  [B=2 그대로 다 센 답과 {'같음' if 바름[-1] else '다름!'}]")
                상대 = {n: p.하나씩(B, f) for n, f in (('큰 관', p.큰관), ('인구 동', p.인구동), ('차례로', p.차례))}
                값 = {'무작위': r, **{n: p.W(a) for n, a in 상대.items()}}
                차 = [min(x[g] for x in 값.values()) - t[g] for g in (0, 1)]
                판정 = '짐' if min(차) <= -차이선 else '이김' if min(차) >= 차이선 else '갈림' if max(차) >= 차이선 else '비김'
                if B > 1: 셈[판정] += 1
                print(f"B={B} 도구 하한 {t[0]:,} 추정 {t[1]:,.0f} | {p.글(안)} | {p.밤수(안)} | 하한 동점 {n1}, 둘 다 동점 {n2}")
                for n, x in 값.items(): print(f"    {n:5} 하한 {x[0]:,.0f} 추정 {x[1]:,.0f} | {법 if n == '무작위' else p.글(상대[n])}")
                a = p.하나씩(B, p.차례추정); x = p.W(a); print(f"    (참고, 시험 밖) 추정으로 차례로: 하한 {x[0]:,} 추정 {x[1]:,.0f} | {p.글(a)}")
                print(f"    → 차이 하한 {차[0]:,.0f} 추정 {차[1]:,.0f}: {판정}{' (세지 않음)' if B == 1 else ''}")
        통과[조건] = 셈['이김'] >= 4 and 셈['짐'] == 0; print(f"\n조건 {조건}: {셈} → {'통과' if 통과[조건] else '통과 아님'}")
    print(f"\n바른지 보기 {sum(바름)}/{len(바름)} | 해법 시험: {'무효' if not all(바름) else '통과' if all(통과.values()) else '통과 아님'}")

if __name__ == '__main__': main()
