#!/usr/bin/env python3
"""P067 — 대구 희망도서 신청: 같은 책을 몇 관이 따로 신청받나. 정의: lab/board/P067/정의_1321.md
사용: python3 code/P067_겹침_1321.py <culture-files 경로>   (표준 라이브러리만, 난수는 열쇠 시험 표본뿐)
결과: lab/board/P067/겹침_해별.csv, 구군_안밖.csv (책 제목·관별 값 없음)
"""
import csv, gzip, html, random, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

뿌리 = Path(__file__).resolve().parent.parent
게시 = 뿌리 / "lab/board/P067"
자료 = Path(sys.argv[1] if len(sys.argv) > 1 else 뿌리.parent / "culture-files") / "data/15089207/latest.csv.gz"

글자 = lambda s: "".join(c for c in s if c.isalnum())
밑 = lambda s: unicodedata.normalize("NFKC", html.unescape(s)).lower()
취소 = re.compile(r"^\s*\[[^\]]*취소[^\]]*\]")
꼬리표 = re.compile(r"^(\s*\[[^\]]*\])+")
권괄호 = re.compile(r"[(\[{]\s*(제?\s*\d{1,3}\s*권?|[상중하]권?)\s*[)\]}]")
괄호 = re.compile(r"[(\[{][^()\[\]{}]*[)\]}]")
안닫힘 = re.compile(r"[(\[{].*$", re.S)
부제 = re.compile(r"(?<!\d):|:(?!\d)|\s[-–—~|=]\s")
숫자만 = re.compile(r"^\s*(\d{1,3})\s*권?\s*$")
판 = re.compile(r"((전면|최신|완전|수정|증보|확대|개정)\s*)*(개정|증보|수정|확장|보급|양장|특별|리커버|초|제?\s*\d+)\s*(증보)?\s*판"
               r"|양장본?|hardcover|리커버(\s*에디션)?|스페셜\s*에디션|\d+\s*주년\s*(기념)?\s*(특별)?\s*(판|에디션)|큰\s*글(자|씨)?\s*(도서|책)")
권끝 = [re.compile(p) for p in (r"[\s.,~\-]*(세트|전집)\s*$", r"[\s.,~\-]*(제\s*)?\d{1,3}\s*(권|편|호|부|집|화)?\s*$", r"[\s.,]+[상중하]권?\s*$")]


def 덜기(s):
    while True:
        t = 괄호.sub(" ", s)
        if t == s:
            return 안닫힘.sub("", s)
        s = t


def 서명열쇠(원):
    엄격 = 글자(밑(원)) or 원.strip()
    s = 덜기(권괄호.sub(r" \1 ", 꼬리표.sub("", 밑(원))))
    m = 부제.search(s)
    if m and len(글자(s[:m.start()])) >= 2:
        뒤 = 숫자만.match(s[m.end():])
        s = s[:m.start()] + (" " + 뒤.group(1) if 뒤 else "")
    s = 판.sub(" ", s)
    가운데 = 글자(re.sub(r"(\d+)\s*권", r"\1", s)) or 엄격
    while True:
        t = s
        for p in 권끝:
            t = p.sub("", t)
        if t == s:
            break
        s = t
    return 엄격, 가운데, 글자(s) or 가운데


def 출판열쇠(원):
    엄격 = 글자(밑(원))
    s = 글자(re.sub("주식회사|도서출판", "", 덜기(밑(원))))
    s = re.sub("출판사$", "", s) or 엄격
    return 엄격, s, s


def 재기(짝들):
    """짝들: [(책, 관)]"""
    n = len(짝들)
    신청 = Counter(b for b, _ in 짝들)
    관들 = defaultdict(set)
    for b, g in 짝들:
        관들[b].add(g)
    B, M = len(신청), sum(map(len, 관들.values()))
    줄 = sorted(신청.values(), reverse=True)
    위 = lambda d: sum(줄[: -(-B // d)]) / n * 100
    한번 = sum(v == 1 for v in 줄)
    둘 = [b for b in 관들 if len(관들[b]) >= 2]
    다섯 = [b for b in 관들 if len(관들[b]) >= 5]
    r = dict(신청=n, 고유책=B, 이관이상=len(둘), 이관이상_pct=len(둘) / B * 100, 오관이상=len(다섯), 오관이상_pct=len(다섯) / B * 100,
             이관이상_신청몫=sum(신청[b] for b in 둘) / n * 100, 관안되풀이=n - M, 관안_pct=(n - M) / n * 100, 관사이겹침=M - B,
             관사이_pct=(M - B) / n * 100, 상위1_권=-(-B // 100), 상위1_몫=위(100), 상위10_몫=위(10), 한번책=한번, 한번책_pct=한번 / B * 100, 한번_신청몫=한번 / n * 100,
             관수=len({g for _, g in 짝들}), 가장많은관수=max(map(len, 관들.values())))
    return r, 관들


def 민감도(행, 공공):
    """값을 본 뒤 더한 셈(정의 글 '고친 것'). 가운데판, 2020~2025."""
    해들 = [str(y) for y in range(2020, 2026)]
    있는해 = defaultdict(set)
    for y, g, _, _ in 행:
        if g in 공공 and y in 해들: 있는해[g].add(y)
    늘 = {g for g, v in 있는해.items() if len(v) == 6}
    해별 = {y: [(k[1], g) for yy, g, k, _ in 행 if yy == y and g in 늘] for y in 해들}
    N = min(map(len, 해별.values()))
    print(f"\n== 민감도: 여섯 해 모두 신청이 있는 공공 {len(늘)}관, 해마다 {N:,}건씩 되돌려 넣지 않고 50번 뽑음(씨앗 67)")
    난 = random.Random(67)
    for y in 해들:
        r, 관들 = 재기(해별[y])
        둘, 위, 다 = [], [], []
        for _ in range(50):
            q, _x = 재기(난.sample(해별[y], N))
            둘.append(q["이관이상_pct"]); 위.append(q["상위1_몫"]); 다.append(q["오관이상_pct"])
        # 관 안 되풀이를 지우고(관·책 짝 1번씩) 센 상위 1%
        w = sorted(map(len, 관들.values()), reverse=True)
        print(y, f"그대로 n={r['신청']:,} 2관+ {r['이관이상_pct']:.2f} 5관+ {r['오관이상_pct']:.2f} 상위1% {r['상위1_몫']:.2f} | 짝으로 센 상위1% {sum(w[:r['상위1_권']])/sum(w)*100:.2f}"
              f" | 같은 수로 2관+ {sum(둘)/50:.2f} ({min(둘):.2f}~{max(둘):.2f}) 5관+ {sum(다)/50:.2f} 상위1% {sum(위)/50:.2f}")


def main():
    줄 = list(csv.DictReader(gzip.open(자료, "rt", encoding="utf-8-sig", newline="")))
    날 = [x["신청일자"] for x in 줄]
    갈래 = {x["도서관명"]: x for x in csv.DictReader(open(게시 / "관갈래.csv", encoding="utf-8"))}
    assert {x["도서관명"] for x in 줄} == set(갈래)
    공공 = {g for g, x in 갈래.items() if x["갈래"] == "공공"}
    구 = {g: x["구군"] for g, x in 갈래.items()}
    print(f"줄 {len(줄):,} · 관 {len(갈래)} (공공 {len(공공)}) · {min(날)} ~ {max(날)}")
    쓸 = [x for x in 줄 if x["서명"].strip() and not 취소.search(x["서명"])]
    print("뺀 줄: 서명 빈칸", sum(not x["서명"].strip() for x in 줄), "· 취소", sum(bool(취소.search(x["서명"])) for x in 줄), "→ 대상", len(쓸))
    print("다섯 칸이 모두 같은 줄의 덤:", len(쓸) - len({tuple(x.values()) for x in 쓸}), "· 공공 관 줄:", sum(x["도서관명"] in 공공 for x in 쓸))
    기억, 출기억, 행 = {}, {}, []
    for x in 쓸:
        t, p = x["서명"], x["출판사"] or ""
        if t not in 기억: 기억[t] = 서명열쇠(t)
        if p not in 출기억: 출기억[p] = 출판열쇠(p)
        행.append((x["신청일자"][:4], x["도서관명"], [a + "\t" + b for a, b in zip(기억[t], 출기억[p])], x["저자"] or ""))
    해들 = sorted({h[0] for h in 행})
    표, 구표 = [], []
    for 관판 in ("공공", "전부"):
        for j, 열쇠 in enumerate(("엄격", "가운데", "넓은")):
            for 해 in 해들 + ["2020-2025합"]:
                짝 = [(k[j], g) for y, g, k, _ in 행 if (y == 해 or (해 == "2020-2025합" and y < "2026")) and (관판 == "전부" or g in 공공)]
                r, 관들 = 재기(짝)
                표.append(dict(관판=관판, 열쇠=열쇠, 해=해, **{k: round(v, 2) if isinstance(v, float) else v for k, v in r.items()}))
                if 관판 == "공공" and 해 != "2020-2025합":
                    M = Counter(g for s in 관들.values() for g in s)
                    안 = 모두 = 0
                    둘안 = 둘밖 = 0
                    for s in 관들.values():
                        if len(s) < 2: continue
                        c = Counter(구[g] for g in s)
                        안 += sum(v * (v - 1) // 2 for v in c.values()); 모두 += len(s) * (len(s) - 1) // 2
                        둘안 += len(c) == 1; 둘밖 += len(c) > 1
                    T = sum(M.values()); G = defaultdict(int)
                    for g, v in M.items(): G[구[g]] += v
                    제곱 = sum(v * v for v in M.values())
                    기대 = (sum(v * v for v in G.values()) - 제곱) / (T * T - 제곱) * 100
                    구표.append(dict(열쇠=열쇠, 해=해, 관쌍=모두, 같은구군쌍=안, 같은구군_pct=round(안 / 모두 * 100, 2), 상관없을때_pct=round(기대, 2),
                                    이관이상책=둘안 + 둘밖, 한구군안에서만=둘안, 두구군이상=둘밖, 두구군이상_pct=round(둘밖 / (둘안 + 둘밖) * 100, 2)))
    for 이름, t in (("겹침_해별.csv", 표), ("구군_안밖.csv", 구표)):
        with open(게시 / 이름, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, t[0].keys()); w.writeheader(); w.writerows(t)
        print("\n==", 이름)
        print(",".join(t[0]))
        for r in t: print(",".join(map(str, r.values())))
    if "--민감도" in sys.argv:
        민감도(행, 공공)
    # 열쇠 시험
    print("\n== 열쇠 시험")
    for j, 이름 in ((1, "가운데"), (2, "넓은")):
        묶음 = defaultdict(dict)
        for _, _, k, 저 in 행:
            묶음[k[j]].setdefault(k[0], 글자(밑(덜기(저))).removeprefix("글")[:2])
        합 = {k: v for k, v in 묶음.items() if len(v) > 1}
        쌍 = [(a, b) for v in 합.values() for a, b in zip(list(v.values()), list(v.values())[1:]) if a and b]
        print(이름, "여러 엄격 열쇠가 묶인 책", len(합), "· 저자 앞 두 글자 같은 쌍", sum(a == b for a, b in 쌍), "/", len(쌍))
        if "--표본" in sys.argv:
            random.seed(67)
            for k in random.sample(sorted(합), 40): print("  ", list(합[k].items())[:4])


if __name__ == "__main__":
    main()
