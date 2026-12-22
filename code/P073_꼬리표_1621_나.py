"""P073(나) 덧셈 — 다른 도시 소장 목록에서 어린이/일반·주제 꼬리표를 빌려 안양 대출 책의 나이를 가름.
정의 lab/board/P073/정의_1621_나.md 8절. 원천 셋 모두 culture-files, 이용조건 "제한 없음"."""
import contextlib, csv, gzip, io, os, re, sys, unicodedata as U
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import P073_대출나이_1621_나 as 본

읽기 = lambda i: csv.DictReader(gzip.open(f"{본.뿌리}/culture-files/data/{i}/latest.csv.gz", "rt", encoding="utf-8-sig"))
n = lambda s: U.normalize("NFKC", s or "").lower()
글자만 = lambda s: re.sub(r"[\W_]", "", s)


def 열쇠(제목, 출판사, 연도):
    t = re.sub(r"^\s*[(\[][^)\]]*[)\]]", "", n(제목))
    t = 글자만(re.split(r"[:=/]| \. |\. ", t)[0])
    p = 글자만(re.sub(r"\(주\)|주식회사|도서출판|출판사", "", n(출판사)))
    y = 본.해(연도)
    return (t, p, y) if t and p and y else None


실, 주제 = defaultdict(Counter), defaultdict(Counter)
for i, 방, 사, 년 in (("15088655", "자료실", "출판사", "출판년"), ("15053055", "자료실명", "발행자", "발행년")):
    c = 0
    for r in 읽기(i):
        c += 1
        k = 열쇠(r["서명"], r[사], r[년])
        if not k:
            continue
        실[k]["어린이" if re.search("어린이|유아|아동", r[방] or "") else "일반"] += 1
        m = re.search(r"(?<!\d)(\d)\d\d(?!\d)", r["청구기호"] or "")
        if m:
            주제[k][m[1]] += 1
    print(i, "줄", c)


def 고름(c):
    a = c.most_common(2)
    return None if not a or (len(a) > 1 and a[0][1] == a[1][1]) else a[0][0]


책 = {}
for g, q in 본.원줄.items():
    for x in q:
        if not 본.비도서.search(x[0]):
            책[(g, tuple(re.sub(r"\s", "", U.normalize("NFKC", v)) for v in x))] = 열쇠(x[0], x[2], x[3])
갈래, 주갈래, 이은 = defaultdict(list), defaultdict(list), Counter()
온 = Counter()
칸 = lambda y: "0~5" if y >= 2020 else "6~10" if y >= 2015 else "11~20" if y >= 2005 else "21~"
for (g, x), k in 책.items():
    y = 본.해(x[3])
    if y:
        온[칸(y)] += 1
    if k and k in 실:
        이은[칸(y)] += 1
        if 고름(실[k]):
            갈래[고름(실[k])].append(y)
        if 고름(주제[k]):
            주갈래[고름(주제[k])].append(y)
print("책", len(책), "이은", sum(이은.values()), {k: round(100 * 이은[k] / 온[k], 1) for k in 온})
for k, v in 갈래.items():
    print(k, 본.요약(v))
for k in sorted(주갈래):
    print("KDC", k, 본.요약(주갈래[k]))
# 이은 몫이 나이에 따라 다른 것을 고른 판: 나이 칸마다 (온 책 ÷ 이은 책)을 곱함
for k, v in 갈래.items():
    c = Counter(칸(y) for y in v)
    w = {a: c[a] * 온[a] / 이은[a] for a in c}
    print("고른 판", k, {a: round(100 * w[a] / sum(w.values()), 1) for a in ("0~5", "6~10", "11~20", "21~")},
          "10넘음", round(100 * (w["11~20"] + w["21~"]) / sum(w.values()), 1))
for 이름, 관 in (("비산·호계 줄 그대로", {"비산도서관", "호계도서관"}),):
    d = defaultdict(list)
    for g in 관:
        for x in 본.원줄[g]:
            k = 열쇠(x[0], x[2], x[3])
            if not 본.비도서.search(x[0]) and k in 실 and 고름(실[k]):
                d[고름(실[k])].append(k[2])
    for k, v in d.items():
        print(이름, k, 본.요약(v))
if "--표본" in sys.argv:
    import random
    곳 = defaultdict(list)
    for i, 사, 년 in (("15088655", "출판사", "출판년"), ("15053055", "발행자", "발행년")):
        for r in 읽기(i):
            k = 열쇠(r["서명"], r[사], r[년])
            if k:
                곳[k].append(r["서명"])
    for (g, x), k in random.Random(73).sample(sorted(((a, b) for a, b in 책.items() if b in 실), key=repr), 50):
        print("·", x[0][:45], "|", k[1], k[2], "|", 곳[k][0][:45])
