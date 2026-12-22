#!/usr/bin/env python3
"""P067 둘째 바퀴 — 맞춘 셈 다시(반올림 한 번)·권차 되붙임판·구군 안팎. 정의: lab/board/P067/정의_1421.md
사용: python3 code/P067_둘째_1421.py [culture-files 경로] [--표본 <저장소 밖 파일>]   (numpy 는 이름표 섞기에만)
결과: lab/board/P067/{맞춤_해별,되붙임_해별,구군가름}_1421.csv (제목·관별 값 없음)
"""
import csv, gzip, importlib.util, random, re, sys
from collections import Counter, defaultdict
from math import lgamma, exp
from pathlib import Path
import numpy as np

여기 = Path(__file__).resolve().parent
인 = sys.argv[1:]
표본길 = 인[인.index("--표본") + 1] if "--표본" in 인 else None
자리 = [a for a in 인 if not a.startswith("--") and a != 표본길]
저장 = Path(자리[0]) if 자리 else 여기.parent.parent / "culture-files"
sys.argv = [sys.argv[0], str(저장)]
_s = importlib.util.spec_from_file_location("p1321", 여기 / "P067_겹침_1321.py")
옛 = importlib.util.module_from_spec(_s); _s.loader.exec_module(옛)
게시 = 옛.게시
해들 = [str(y) for y in range(2020, 2026)]

끝 = r"[\s.,:\-–—]"; 단위 = r"(?:권|편|부|집|호|화)"
규칙 = [re.compile(p) for p in (
    rf"^(?:제\s*)?(\d{{1,3}})\s*{단위}?(?={끝}|$)",
    rf"(?:^|{끝})(?<!전\s)(?:제\s*)?(\d{{1,3}})\s*{단위}?$",
    rf"(?:제\s*(\d{{1,3}})\s*{단위}|vol(?:ume)?\.?\s*(\d{{1,3}}))(?!\d)",
    rf"^([상중하])권?(?={끝}|$)", rf"{끝}([상중하])권?$")]


def 권찾기(토막):
    토막 = 옛.판.sub(" ", 토막).strip()
    for p in 규칙:
        m = p.search(토막)
        if m:
            v = next(x for x in m.groups() if x)
            return str(int(v)) if v.isdigit() else v


def 되붙임(원, 가운데, 괄호도=True):
    두단계 = 옛.권괄호.sub(r" \1 ", 옛.꼬리표.sub("", 옛.밑(원)))
    s = 옛.덜기(두단계)
    토막들 = []
    m = 옛.부제.search(s)
    if m and len(옛.글자(s[:m.start()])) >= 2:
        if 옛.숫자만.match(s[m.end():]):
            return 가운데
        토막들.append(s[m.end():])
    if 괄호도: 토막들 += re.findall(r"[(\[{]([^()\[\]{}]*)[)\]}]", 두단계)
    for t in 토막들:
        v = 권찾기(t)
        if v:
            꼬 = re.search(r"\d+$", 가운데)
            같 = (꼬 and 꼬.group().lstrip("0") == v) if v.isdigit() else 가운데.endswith(v)
            return 가운데 if 같 else 가운데 + v
    return 가운데


def 셈식(짝):
    T = len(짝); 책 = defaultdict(Counter)
    for b, g in 짝: 책[b][g] += 1
    def h만들기(N):
        기억 = {}
        def h(c):
            if c not in 기억:
                기억[c] = 0.0 if T - c < N else exp(lgamma(T - c + 1) - lgamma(T - c - N + 1) - lgamma(T + 1) + lgamma(T - N + 1)) if c else 1.0
            return 기억[c]
        return h
    def f(N):
        h = h만들기(N); 위 = 아래 = 0.0
        for gs in 책.values():
            c = sum(gs.values()); 안 = h(c); 아래 += 1 - 안
            위 += 1 - 안 - sum(h(c - v) - 안 for v in gs.values())
        return 위 / 아래 * 100
    return f


def 가름(짝, 이름표, 섞기=1000):
    관 = sorted({g for _, g in 짝}); 번 = {g: i for i, g in enumerate(관)}
    책 = defaultdict(set)
    for b, g in 짝: 책[b].add(번[g])
    B = len(책); M = sum(map(len, 책.values()))
    겹 = [v for v in 책.values() if len(v) >= 2]
    A = np.zeros((len(겹), len(관)), np.float32)
    for i, v in enumerate(겹): A[i, list(v)] = 1
    크기 = A.sum(1); 둘 = 크기 == 2; 쌍 = float((크기 * (크기 - 1) / 2).sum())
    def 재(표):
        G = sorted(set(표)); Z = np.zeros((len(관), len(G)), np.float32)
        for i, g in enumerate(표): Z[i, G.index(g)] = 1
        C = A @ Z; 구수 = (C > 0).sum(1)
        return float((크기 - 구수).sum()), int((구수[둘] == 1).sum()), float((C * (C - 1) / 2).sum())
    표 = [이름표[g] for g in 관]; 참 = 재(표)
    분모 = (M - B, int(둘.sum()), 쌍)
    rng = random.Random(67); 모 = [[], [], []]
    for _ in range(섞기):
        rng.shuffle(표)
        for k, v in enumerate(재(표)): 모[k].append(v)
    r = dict(관=len(관), 묶음=len(set(표)), B=B, M=M, 거듭짝=M - B, 안거듭=int(참[0]), 넘은거듭=int(M - B - 참[0]), 두관책=분모[1], 두관_안=참[1])
    for 이름, v, d, 모든 in zip(("안거듭", "두관책", "관쌍"), 참, 분모, 모):
        q = sorted(모든)
        r |= {f"{이름}_pct": v / d * 100, f"{이름}_섞음평균": sum(q) / len(q) / d * 100, f"{이름}_섞음아래": q[24] / d * 100,
              f"{이름}_섞음위": q[974] / d * 100, f"{이름}_p": (sum(x >= v for x in q) + 1) / (len(q) + 1)}
    return r


def 쓰기(이름, 표):
    with open(게시 / 이름, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, 표[0].keys()); w.writeheader()
        w.writerows({k: f"{v:.4f}" if isinstance(v, float) else v for k, v in r.items()} for r in 표)
    print("\n==", 이름); print(open(게시 / 이름, encoding="utf-8").read())


def main():
    줄 = [x for x in csv.DictReader(gzip.open(옛.자료, "rt", encoding="utf-8-sig", newline=""))]
    갈래 = {x["도서관명"]: x for x in csv.DictReader(open(게시 / "관갈래.csv", encoding="utf-8"))}
    공공 = {g for g, x in 갈래.items() if x["갈래"] == "공공"}
    기, 출, 행 = {}, {}, []
    for x in 줄:
        t, p, g, y = x["서명"], x["출판사"] or "", x["도서관명"], x["신청일자"][:4]
        if not t.strip() or 옛.취소.search(t) or g not in 공공 or y not in 해들: continue
        if t not in 기:
            a, b, c = 옛.서명열쇠(t); 기[t] = (a, b, c, 되붙임(t, b), 되붙임(t, b, False))
        if p not in 출: 출[p] = 옛.출판열쇠(p)
        k, q = 기[t], 출[p]
        행.append((y, g, dict(엄격=k[0] + "\t" + q[0], 가운데=k[1] + "\t" + q[1], 넓은=k[2] + "\t" + q[2], 되붙임=k[3] + "\t" + q[1], 좁은되붙임=k[4] + "\t" + q[1]), t, x["저자"] or "", p))
    print("공공 2020~2025 줄", len(행))
    # 1. 맞춘 셈
    있 = defaultdict(set)
    for y, g, *_ in 행: 있[g].add(y)
    늘 = {g for g, v in 있.items() if len(v) == 6}
    풀 = {y: [(k["가운데"], g) for yy, g, k, *_ in 행 if yy == y and g in 늘] for y in 해들}
    N = min(map(len, 풀.values())); print("36관?", len(늘), "N", N)
    rng = random.Random(67); 표 = []
    for y in 해들:
        r, _ = 옛.재기(풀[y])
        q = [옛.재기(rng.sample(풀[y], N))[0] for _ in range(50)]
        둘 = [d["이관이상_pct"] for d in q]; 위 = [d["상위1_몫"] for d in q]
        평 = sum(둘) / 50
        표.append(dict(해=y, 관=len(늘), 그대로신청=r["신청"], 뽑은수=N, 그대로_2관=r["이관이상_pct"], 셈식_2관=셈식(풀[y])(N), 뽑기_2관=평, 뽑기_작은=min(둘), 뽑기_큰=max(둘),
                      뽑기_상위1=sum(위) / 50, 상위1_작은=min(위), 상위1_큰=max(위), 한번줄임=f"{평:.1f}", 두번줄임=str(__import__("decimal").Decimal(f"{평:.2f}").quantize(__import__("decimal").Decimal("0.1"), "ROUND_HALF_UP"))))
    쓰기("맞춤_해별_1421.csv", 표)
    if "--셈식확인" in 인:
        r2 = random.Random(2); q = [옛.재기(r2.sample(풀["2025"], N))[0]["이관이상_pct"] for _ in range(400)]
        print("셈식 확인 2025: 다른 씨앗(2) 400번 평균", sum(q) / 400, "· 셈식", 표[-1]["셈식_2관"])
    # 2. 되붙임
    표 = []
    for y in 해들:
        for 열 in ("가운데", "좁은되붙임", "되붙임"):
            r, _ = 옛.재기([(k[열], g) for yy, g, k, *_ in 행 if yy == y])
            표.append(dict(해=y, 열쇠=열, 바뀐줄=sum(k["가운데"] != k[열] for yy, _, k, *_ in 행 if yy == y), **r))
    쓰기("되붙임_해별_1421.csv", 표)
    # 3. 구군 안팎
    놓인 = {g: x["구군"] for g, x in 갈래.items()}
    운영 = {g: "교육청" if x["운영주체"] == "교육청" else "시" if g == "대구도서관" else x["구군"] for g, x in 갈래.items()}
    표 = []
    for y in 해들:
        for 열, 이름, 표지 in [("가운데", "놓인 구군", 놓인), ("가운데", "운영하는 쪽", 운영)] + ([("엄격", "놓인 구군", 놓인), ("되붙임", "놓인 구군", 놓인)] if y == "2025" else []):
            표.append(dict(해=y, 열쇠=열, 묶는법=이름, **가름([(k[열], g) for yy, g, k, *_ in 행 if yy == y], 표지)))
    쓰기("구군가름_1421.csv", 표)
    if 표본길:
        묶 = defaultdict(lambda: defaultdict(Counter)); 갈 = defaultdict(lambda: defaultdict(Counter)); 좁 = defaultdict(lambda: defaultdict(Counter))
        for _, _, k, t, a, p in 행:
            묶[k["되붙임"]][k["엄격"]][(t, a, p)] += 1; 갈[k["가운데"]][k["되붙임"]][(t, a, p)] += 1; 좁[k["가운데"]][k["좁은되붙임"]][(t, a, p)] += 1
        with open(표본길, "w") as f:
            for 이름, 사, 씨 in (("가 묶음", 묶, 1421), ("나 갈림", 갈, 1422), ("다 좁은 갈림", 좁, 1423)):
                후 = sorted(k for k in 사 if len(사[k]) > 1); f.write(f"## {이름} 후보 {len(후)} / {len(사)}\n")
                for j, k in enumerate(random.Random(씨).sample(후, 40), 1):
                    f.write(f"#{j}\n")
                    for s in 사[k].values():
                        (t, c), = s.most_common(1); f.write(f"  {sum(s.values())} | " + " | ".join(t) + "\n")


if __name__ == "__main__":
    main()
