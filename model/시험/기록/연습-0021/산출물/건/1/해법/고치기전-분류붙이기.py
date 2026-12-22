"""제목·출판사로 한국십진분류 첫 자리를 붙인다. 자신 없으면 '모름'.
python3 -I 분류붙이기.py <만들 자료.csv.gz> <물을 자료.csv.gz> [나올 파일.csv]
물을 자료에 청구기호가 있으면 채점도 하고 바닥선 둘과 나란히 찍는다."""
import csv, gzip, io, math, re, sys
from collections import Counter, defaultdict

정답꼴 = re.compile(r"(?<!\d)(\d)\d\d(?!\d)")
한글 = re.compile("[가-힣]")

def 읽기(p):
    out = []
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(p), encoding="utf-8-sig")):
        칸 = lambda *k: next((r[x] or "" for x in k if x in r), "")
        m = 정답꼴.search(칸("청구기호", "분류기호(한국십진분류법)"))
        out.append((칸("서명", "도서명"), 칸("출판사", "발행자"), m and m.group(1)))
    return out

열쇠 = lambda s: re.sub(r"[\W_]", "", s).lower()

def 조각(제목, 출판사):
    t = re.sub(r"[^가-힣a-z0-9]+", " ", 제목.lower())
    s = set("낱:" + w for w in t.split())
    s |= {t[i:i + n] for n in (2, 3) for i in range(len(t) - n + 1) if t[i:i + n].strip()}
    if 열쇠(출판사): s.add("출판사:" + 열쇠(출판사))
    return s

class 분류기:
    def __init__(s, 책):
        s.수 = Counter(); s.표 = defaultdict(Counter)
        for t, p, y in 책:
            s.수[y] += 1
            for g in 조각(t, p): s.표[g][y] += 1
        s.합 = sum(s.수.values())
    def 답(s, t, p):
        """(주제, 자신) - 자신은 1등과 2등의 점수 차이를 조각 수의 제곱근으로 나눈 것"""
        gs = [s.표[g] for g in 조각(t, p) if g in s.표]
        점 = {y: math.log(n / s.합) + sum(math.log((c[y] + .5) / (n + 1)) for c in gs) for y, n in s.수.items()}
        a, b = sorted(점, key=점.get)[-1:-3:-1]
        return a, (점[a] - 점[b]) / math.sqrt(len(gs) + 1)

def 채점(이름, 답들, 책):
    n = len(책); d = sum(a != "모름" for a in 답들); o = sum(a == b[2] for a, b in zip(답들, 책))
    빈 = sum(a != "모름" and not 한글.search(b[0]) for a, b in zip(답들, 책))
    print(f"{이름}: 책 {n}, 답함 {d} ({d/n:.1%}), 맞음 {o}, 답한 것 중 맞음 {o/max(d,1):.1%}, 한글 없는데 답함 {빈}")

if __name__ == "__main__":
    만들 = [b for b in 읽기(sys.argv[1]) if b[2]]; 물 = 읽기(sys.argv[2])
    # 문턱: 만들 자료를 제목으로 갈라(같은 제목은 한쪽에만) 5분의 1에서 답한 것의 90%가 맞는 가장 낮은 문턱
    쪽 = lambda b: sum(map(ord, 열쇠(b[0]))) % 5 == 0
    속 = 분류기([b for b in 만들 if not 쪽(b)])
    줄 = sorted(((c, y == b[2]) for b in 만들 if 쪽(b) and 한글.search(b[0]) for y, c in [속.답(*b[:2])]), reverse=True)
    문턱, 맞 = float("inf"), 0
    for i, (c, ok) in enumerate(줄, 1):
        맞 += ok
        if 맞 / i >= .90: 문턱 = c
    기 = 분류기(만들)
    def 답(b):
        if not 한글.search(b[0]): return "모름"
        y, c = 기.답(*b[:2]); return y if c >= 문턱 else "모름"
    답들 = [답(b) for b in 물]
    print(f"문턱 {문턱:.3f} (고르는 데 쓴 책 {len(줄)})")
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([["제목", "출판사", "주제"]] + [[*b[:2], a] for a, b in zip(답들, 물)])
    짝 = [(a, b) for a, b in zip(답들, 물) if b[2]]
    if 짝:
        책 = [b for _, b in 짝]; 채점("해법", [a for a, _ in 짝], 책)
        사전 = defaultdict(Counter)
        for t, _, y in 만들: 사전[열쇠(t)][y] += 1
        채점("바닥선 1(같은 제목 베끼기)", [사전[열쇠(b[0])].most_common(1)[0][0] if 한글.search(b[0]) and 열쇠(b[0]) in 사전 else "모름" for b in 책], 책)
        흔 = Counter(b[2] for b in 만들).most_common(1)[0][0]
        채점(f"바닥선 2(모두 {흔})", [흔 if 한글.search(b[0]) else "모름" for b in 책], 책)
