#!/usr/bin/env python3
"""P072 — 대구 시립 7관 신착 가운데 희망도서 신청이 있던 책. 정의: lab/board/P072/정의_1521.md
사용: python3 code/P072_이음_1521.py [culture-files 경로] [--표본]
관별 값과 책 제목은 파일로 남기지 않는다(범위·가운데 값만 lab/board/P072/이음_1521.csv)."""
import csv, gzip, importlib.util, json, random, re, statistics as st, sys
from collections import defaultdict
from pathlib import Path

뿌리 = Path(__file__).resolve().parent.parent
인자 = [a for a in sys.argv[1:] if not a.startswith("--")]
곳 = Path(인자[0] if 인자 else 뿌리.parent / "culture-files") / "data"
sp = importlib.util.spec_from_file_location("p067", 뿌리 / "code/P067_겹침_1321.py")
argv, sys.argv = sys.argv, ["x"]
p067 = importlib.util.module_from_spec(sp); sp.loader.exec_module(p067); sys.argv = argv

관 = {"3049536": "북부", "15061735": "두류", "15073975": "달성", "15005090": "수성", "15074536": "남부", "15073852": "동부", "3049525": "서부"}
관 = {k: f"대구광역시립{v}도서관" for k, v in 관.items()}
밖 = {"3075601": "해운대", "15099803": "강서"}
머리 = dict(zip(관, ("BAW", "BJX", "BPG", "BDS", "BMK", "BGK", "BRP")))
권 = re.compile(r"\.\s*(?:제|v\.?|vol\.?|part\.?)?\s*(\d{1,3}|[상중하])\s*(?:권)?\s*(?:[,:].*)?$", re.I)
비도서 = re.compile("녹화자료|녹음자료|전자자료")


def 읽기(n):
    L = list(csv.DictReader(gzip.open(곳 / n / "latest.csv.gz", "rt", encoding="utf-8-sig", newline="")))
    건 = json.load(open(곳 / n / "meta.json"))["건수"]
    print(f"재현 {n}: 줄 {len(L):,} meta {건:,}", "같음" if len(L) == 건 else "다름")
    return L


def 신착열쇠(t):
    m = 권.search(t); v = ""
    if m: v = m.group(1).lstrip("0") or "0"; t = t[:m.start()]
    t = re.sub(r"=.*?(?=\s:\s|$)", "", t, flags=re.S) or t
    k = p067.서명열쇠(t)[1]
    if v:
        끝 = re.search(r"\d+$", k)
        if not (끝 and 끝.group() == v): k += v
    return k


def 신착(n):
    r = []
    for x in 읽기(n):
        t = x["서명"] or ""
        if not t.strip() or 비도서.search(t): continue
        r.append(dict(n=n, t=t, a=x.get("저자") or "", p=x.get("발행자") or x.get("출판사") or "", y=(re.search(r"\d{4}", x.get("발행년") or x.get("출판연도") or "") or [""])[0],
                      r=x.get("등록번호") or ""))
        r[-1]["k"] = (신착열쇠(t), p067.출판열쇠(r[-1]["p"])[1])
    return r


요약 = lambda v: (min(v), st.median(v), max(v))


def 더한셈(신, 청):
    """값을 본 뒤 더한 셈(정의 글 '고친 것'). 제목+발행자판, 모든 신청, 모든 발행년 — 끝의 하나만 제목판도."""
    for 판, 열 in (("제목+발행자", lambda k: k), ("제목", lambda k: k[0])):
        관별 = defaultdict(set)
        for x in 청: 관별[x["도서관명"]].add(열(x["k"]))
        몫 = {(n, m): sum(열(b["k"]) in 관별[관[m]] for b in 신[n]) / len(신[n]) * 100 for n in 관 for m in 관}
        가 = [몫[n, n] - st.median(몫[n, m] for m in 관 if m != n) for n in 관]
        나 = [몫[n, n] - st.median(몫[m, n] for m in 관 if m != n) for n in 관]
        print(f"\n== 더한 셈 {판}: ① − 같은 신착을 다른 여섯 관 신청에 이은 가운데 값(%p)", *[f"{v:.2f}" for v in sorted(가)],
              "| ① − 같은 신청에 다른 여섯 관 신착을 이은 가운데 값", *[f"{v:.2f}" for v in sorted(나)])
        print("  자기 신청이 일곱 신청 가운데 몇째로 큰가", sorted(sorted((몫[n, m] for m in 관), reverse=True).index(몫[n, n]) + 1 for n in 관),
              "| 자기 신착이 일곱 신착 가운데 몇째", sorted(sorted((몫[m, n] for m in 관), reverse=True).index(몫[n, n]) + 1 for n in 관))
    첫 = {}
    for x in 청:
        if x["신청일자"] >= "2025": 첫[x["k"]] = min(첫.get(x["k"], "9"), x["신청일자"])
    관별 = defaultdict(set)
    for x in 청: 관별[x["도서관명"]].add(x["k"])
    print("== 시 전체 신청일 시계: 2026년 발행 신착이 대구에서 처음 신청된 날(2025년부터)의 가운데, 등록번호 열 토막 | 토막 차례와의 순위상관 | ①로 이은 줄이 가장 많은 두 토막에 든 몫")
    for n in 관:
        L = sorted((b for b in 신[n] if b["r"].startswith(머리[n])), key=lambda b: b["r"])
        줄, 짝, 셈 = [], [], []
        for i in range(10):
            T = L[len(L) * i // 10: len(L) * (i + 1) // 10]
            d = sorted(첫[b["k"]] for b in T if b["y"] == "2026" and b["k"] in 첫)
            줄.append(f"{d[len(d) // 2][2:]}({len(d)})" if d else "-"); 짝 += [(i, v) for v in d]
            셈.append(sum(b["k"] in 관별[관[n]] for b in T))
        print(n, *줄, f"| {순위상관(짝):.2f} | {sum(sorted(셈)[-2:]) / sum(셈) * 100:.1f}")
    v1 = [len({b['k'] for b in 신[n]} & 관별[관[n]]) / len({b['k'] for b in 신[n]}) * 100 for n in 관]
    v2 = [len({b['k'] for b in 신[n]} & set().union(*관별.values())) / len({b['k'] for b in 신[n]}) * 100 for n in 관]
    print("== 권이 아니라 서로 다른 책으로 셈(제목+발행자) ①", 요약(v1), "②", 요약(v2))


def 순위상관(짝):
    def 순(v):
        차 = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(차):
            j = i
            while j + 1 < len(차) and v[차[j + 1]] == v[차[i]]: j += 1
            for t in 차[i:j + 1]: r[t] = (i + j) / 2
            i = j + 1
        return r
    return st.correlation(순([a for a, _ in 짝]), 순([b for _, b in 짝]))


def main():
    신 = {n: 신착(n) for n in {**관, **밖}}
    print("비도서·빈칸 뺀 줄:", sum(len(신[n]) for n in 관), {밖[n]: len(신[n]) for n in 밖})
    청 = [x for x in 읽기("15089207") if x["서명"].strip() and not p067.취소.search(x["서명"])]
    기, 출 = {}, {}
    for x in 청:
        t, p = x["서명"], x["출판사"] or ""
        if t not in 기: 기[t] = p067.서명열쇠(t)[1]
        if p not in 출: 출[p] = p067.출판열쇠(p)[1]
        x["k"] = (기[t], 출[p])
    print("신청 대상 줄", len(청), min(x["신청일자"] for x in 청), max(x["신청일자"] for x in 청))
    표 = []
    for 판, 열 in (("제목", lambda k: k[0]), ("제목+발행자", lambda k: k)):
        for 창, 부터 in (("모든 신청", "0"), ("2025년부터", "2025")):
            모, 관별 = set(), defaultdict(set)
            for x in 청:
                if x["신청일자"] >= 부터: 모.add(열(x["k"])); 관별[x["도서관명"]].add(열(x["k"]))
            for 발, 거름 in (("모든 발행년", lambda b: True), ("2026년 발행", lambda b: b["y"] == "2026")):
                몫 = lambda n, S: (lambda L: sum(열(b["k"]) in S for b in L) / len(L) * 100)([b for b in 신[n] if 거름(b)])
                칸 = dict(열쇠=판, 신청=창, 신착=발)
                def 넣(이름, v): 표.append({**칸, "재는것": 이름, "가장작은": v[0], "가운데": v[1], "가장큰": v[2]})
                넣("① 그 관", 요약([몫(n, 관별[관[n]]) for n in 관]))
                넣("①의 바닥(다른 여섯 관)", 요약([몫(n, 관별[관[m]]) for n in 관 for m in 관 if m != n]))
                넣("② 대구 어느 관", 요약([몫(n, 모) for n in 관]))
                L = [b for n in 관 for b in 신[n] if 거름(b)]
                a = sum(열(b["k"]) in 관별[관[b["n"]]] for b in L); c = sum(열(b["k"]) in 모 for b in L)
                for 이름, z in (("①", a), ("②", c)): 넣(f"일곱 관을 한데 합친 {이름} ({z}/{len(L)})", (z / len(L) * 100,) * 3)
                for n in 밖: v = 몫(n, 모); 넣(f"②의 바닥 {밖[n]}", (v, v, v))
    f1 = lambda v: v if isinstance(v, str) else f"{v:.4f}"
    with open(뿌리 / "lab/board/P072/이음_1521.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(표[0])
        for r in 표: w.writerow([f1(v) for v in r.values()]); print(*[f1(v) for v in r.values()], sep=" | ")
    # 때: 등록번호 토막 × 신청일
    print("\n== 신청일 시계 (2026년 발행, 같은 관, 제목+발행자)")
    날 = defaultdict(list)
    for x in 청: 날[x["도서관명"], x["k"]].append(x["신청일자"])
    for n in 관:
        L = sorted((b for b in 신[n] if b["r"].startswith(머리[n])), key=lambda b: b["r"])
        줄 = []
        for i in range(10):
            T = L[len(L) * i // 10: len(L) * (i + 1) // 10]
            d = sorted(min(날[관[n], b["k"]]) for b in T if b["y"] == "2026" and (관[n], b["k"]) in 날)
            줄.append(f"{d[len(d)//2][2:]}({len(d)})" if d else "-")
        print(n, *줄)
    더한셈(신, 청)
    if "--표본" in sys.argv:
        짝 = defaultdict(list)
        for x in 청: 짝[x["k"][0]].append(x)
        후 = {}
        for n in 관:
            for b in 신[n]:
                if b["k"][0] in 짝: 후.setdefault((n, b["k"][0]), b)
        for i, q in enumerate(random.Random(72).sample(sorted(후), 50), 1):
            b = 후[q]
            x = max(짝[q[1]], key=lambda x: (x["k"][1] == b["k"][1], x["도서관명"] == 관[b["n"]], x["신청일자"]))
            print(i, "발행자같음" if x["k"][1] == b["k"][1] else "발행자다름", "|", b["t"][:80], "/", b["a"][:30], "/", b["p"], b["y"], "||", x["서명"][:70], "/", x["저자"][:25], "/", x["출판사"], x["신청일자"])


main()
