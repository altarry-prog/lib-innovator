"""P073(나) 빌려 간 책 가운데 새로 들어온 책의 몫(안양) — 정의 lab/board/P073/정의_1721_연구원_P073나.md
원천: culture-files data/15078121·3080743 (제한 없음), gov-lib-data data/chongram-lib (공공누리 1유형). 모두 공개.
쓰는 법: python3 code/P073_새책몫_1721_연구원_P073나.py [자료 저장소들이 있는 폴더] [--눈]"""
import csv, gzip, json, random, re, statistics as S, sys, unicodedata as U
from collections import Counter, defaultdict

뿌리 = next((a for a in sys.argv[1:] if not a.startswith("--")), "/home/claude")
비도서 = re.compile(r"[(\[](CD|CD-ROM|DVD)[)\]]", re.I)
다듬 = lambda s: re.sub(r"[\W_]", "", U.normalize("NFKC", s).lower())
퍼 = lambda a, b, d=1: round(100 * a / b, d)


def 읽기(i):
    p = f"{뿌리}/culture-files/data/{i}"
    R = list(csv.DictReader(gzip.open(f"{p}/latest.csv.gz", "rt", encoding="utf-8-sig")))
    m = json.load(open(f"{p}/meta.json"))
    assert len(R) == m["건수"] and m["이용조건"] == "제한 없음"
    return R


def 해(s):
    m = re.search(r"(19|20)\d\d", s or "")
    return int(m[0]) if m and int(m[0]) <= 2025 else None


def 묶기(R):  # (관, 서명, 출판사, 해) -> 첫 줄
    d = {}
    for r in R:
        k = (r["도서관명"].strip(), 다듬(r["도서명"]), 다듬(r["출판사"]), 해(r["출판연도"]))
        if k[1] and k[3]:
            d.setdefault(k, r)
    return d


대줄, 새줄 = 읽기("15078121"), 읽기("3080743")
assert (len(대줄), len(새줄)) == (360333, 56694)
print("새 책 목록 속 기준일", Counter(r["데이터기준일"] for r in 새줄), Counter(r["자료유형코드"] for r in 새줄))
대 = 묶기([r for r in 대줄 if not 비도서.search(r["도서명"])])
새줄 = [r for r in 새줄 if r["자료유형코드"] == "BK" and not 비도서.search(r["도서명"])]
새 = 묶기(새줄)
print("대출 책(관·서명·출판사·해)", len(대), "/ 새 책 목록 줄", len(새줄), "책", len(새))
print("새 책 목록의 발행", {y: 퍼(sum(k[3] >= y for k in 새), len(새)) for y in (2024, 2023, 2020)})

장서 = {}
for r in csv.DictReader(open(f"{뿌리}/gov-lib-data/data/chongram-lib/list.csv", encoding="utf-8-sig")):
    if "안양시" in r["instAddr"]:
        m = re.search(r"(석수|만안|삼덕|박달|큰샘어린이|평촌|관양|비산|호계|안양어린이|벌말)도서관", r["lbrryNm"])
        if m:
            assert m[0] not in 장서
            장서[m[0]] = int(r["clctnBkDataCnt"])
assert len(장서) == 11 and set(장서) == {k[0] for k in 대} == {k[0] for k in 새}
총 = sum(장서.values())
앞쪽 = {k: 다듬(r["출판사"].split(":")[0]) for d in (대, 새) for k, r in d.items()}
print("총람 도서 수 11관", 총)

판 = {"좁은(서명+출판사+해)": lambda k: k, "출판사 앞쪽만(: 앞)": lambda k: (k[0], k[1], 앞쪽[k], k[3]), "해 뺌": lambda k: k[:3], "출판사 뺌": lambda k: (k[0], k[1], k[3]), "넓은(서명만)": lambda k: k[:2]}
print("\n[이음 판별] 대출 책 가운데 새 책 % / 새 책 가운데 대출에 나온 %")
맞음 = {}
for 이름, f in 판.items():
    a, b = {f(k) for k in 대}, {f(k) for k in 새}
    맞음[이름] = {k for k in 대 if f(k) in b}
    n대, n새 = len(맞음[이름]), sum(f(k) in a for k in 새)
    남 = 퍼(len(대) - n대, 총 - len(새줄))
    print(이름, n대, 퍼(n대, len(대)), "/", n새, 퍼(n새, len(새)), "/ 나머지 장서", 남, "배", round(n새 / len(새) / ((len(대) - n대) / (총 - len(새줄))), 2))
print("장서 가운데 새 책 목록 줄", 퍼(len(새줄), 총), "| 온 장서(권)로 나눈 대출 책", 퍼(len(대), 총))
c = len(새줄) / len(새)
print("새 책 몫이 같아지려면 장서가 책으로 몇 종이어야 하나", round(len(새) * len(대) / len(맞음['좁은(서명+출판사+해)'])), "→ 한 책에", round(총 / (len(새) * len(대) / len(맞음['좁은(서명+출판사+해)'])), 2), "권 / 새 책 목록은 한 책에", round(c, 3))

print("\n[관마다] 대출 속 새 책 %, 장서 속 새 책 %, 그 비, 새 책이 대출에 나온 %, 나머지 장서 %")
V = []
좁 = 맞음["좁은(서명+출판사+해)"]
줄수 = Counter(r["도서관명"].strip() for r in 새줄)
for g in 장서:
    d, n, m = sum(k[0] == g for k in 대), sum(k[0] == g for k in 새), sum(k[0] == g for k in 좁)
    V.append((100 * m / d, 100 * 줄수[g] / 장서[g], (m / d) / (줄수[g] / 장서[g]), 100 * m / n, 100 * (d - m) / (장서[g] - 줄수[g])))
for i, 이름 in enumerate(("대출 속 새 책 %", "장서 속 새 책 %", "비", "새 책이 나간 %", "나머지 %")):
    v = [x[i] for x in V]
    print(이름, round(min(v), 1), round(S.median(v), 1), round(max(v), 1))
print("비가 1보다 큰 관", sum(x[2] > 1 for x in V))
print("새 책이 나간 %가 나머지보다 큰 관", sum(x[3] > x[4] for x in V))
흠 = [g for g, x in zip(장서, V) if x[4] > 50]  # 나머지 장서의 절반 넘게 나간 셈인 관 = 총람 장서 수가 자료와 안 맞음
print("총람 장서 수가 안 맞아 보이는 관", [(g, 장서[g], sum(k[0] == g for k in 대), 줄수[g]) for g in 흠])
쓸 = [g for g in 장서 if g not in 흠]
d, m, n = sum(k[0] in 쓸 for k in 대), sum(k[0] in 쓸 for k in 좁), sum(k[0] in 쓸 for k in 새)
s, w = sum(장서[g] for g in 쓸), sum(줄수[g] for g in 쓸)
print("흠 있는 관을 뺀", len(쓸), "관: 대출 속 새 책 %", 퍼(m, d), "장서 속 %", 퍼(w, s), "새 책 나간 %", 퍼(m, n), "나머지 %", 퍼(d - m, s - w), "배", round(m / n / ((d - m) / (s - w)), 2))
for 이름, 좁넓 in 맞음.items():  # 흠 있는 관을 뺀 10관, 이음 판마다
    f = 판[이름]; a = {f(k) for k in 대}
    W = []
    for g in 쓸:
        d1, m1 = sum(k[0] == g for k in 대), sum(k[0] == g for k in 좁넓)
        n1, h1 = sum(k[0] == g for k in 새), sum(k[0] == g and f(k) in a for k in 새)
        W.append((100 * h1 / n1, 100 * (d1 - m1) / (장서[g] - 줄수[g]), h1 / n1 / ((d1 - m1) / (장서[g] - 줄수[g]))))
    D, M = sum(k[0] in 쓸 for k in 대), sum(k[0] in 쓸 for k in 좁넓)
    N, H = sum(k[0] in 쓸 for k in 새), sum(k[0] in 쓸 and f(k) in a for k in 새)
    print("10관", 이름, "새 책", 퍼(H, N), "나머지", 퍼(D - M, s - w), "배", round(H / N / ((D - M) / (s - w)), 2), "| 관마다 최소/가운데/최대", [[round(t([x[i] for x in W]), 1) for t in (min, S.median, max)] for i in range(3)])
for g in 장서:
    q = [k for k in 대 if k[0] == g and k[3] == 2025]; print("  확인용", g, "장서", 장서[g], "2025년 발행 대출 책", len(q), "이음 %", 퍼(sum(k in 좁 for k in q), len(q)))

print("\n[발행 해마다] 대출 책, 좁은 이음 %, 넓은 이음 %")
넓 = 맞음["넓은(서명만)"]
for 이름, f in (("2025", lambda y: y == 2025), ("2024", lambda y: y == 2024), ("2023", lambda y: y == 2023), ("2020~2022", lambda y: 2020 <= y <= 2022),
              ("2020~2025", lambda y: y >= 2020), ("2019 이전", lambda y: y < 2020)):
    q = [k for k in 대 if f(k[3])]
    print(이름, len(q), 퍼(sum(k in 좁 for k in q), len(q)), 퍼(sum(k in 넓 for k in q), len(q)), "| 새 목록", sum(f(k[3]) for k in 새), "나간 %", 퍼(sum(f(k[3]) and k in 대 for k in 새), sum(f(k[3]) for k in 새)))
f5 = [k for k in 대 if k[3] >= 2020]
print("0~5년 몫", 퍼(len(f5), len(대)), "새 책 목록 이음 빼면", 퍼(sum(k[3] >= 2020 for k in 대 if k not in 좁), len(대) - len(좁)), "넓은 이음 빼면", 퍼(sum(k[3] >= 2020 for k in 대 if k not in 넓), len(대) - len(넓)))

if "--눈" in sys.argv:  # 넓은 이음에만 있는 것 50쌍, 2025년 발행인데 어디에도 안 이어진 것 20
    짝 = defaultdict(list)
    for k in 새: 짝[k[:2]].append(k)
    q = sorted(넓 - 좁, key=repr)
    보 = lambda r: f"{r['도서명'][:45]} | {r['저자'][:22]} | {r['출판사'][:14]} | {r['출판연도'][:10]}"
    for k in random.Random(73).sample(q, 50): print(k[0], "\n  대", 보(대[k]), "\n  새", 보(새[짝[k[:2]][0]]))
    q = sorted((k for k in 대 if k[3] == 2025 and k not in 넓), key=repr)
    print("---- 2025 안 이어짐", len(q))
    앞 = lambda s: 다듬(re.split(r"[:=/(]", re.sub(r"^\s*[(\[][^)\]]*[)\]]", "", s))[0])
    앞새 = defaultdict(list)
    for k, r in 새.items(): 앞새[k[0], 앞(r["도서명"])].append(r)
    관밖 = defaultdict(set)
    for k in 새: 관밖[k[1]].add(k[0])
    print("앞머리 서명으로는 같은 관에 있음", sum((k[0], 앞(대[k]["도서명"])) in 앞새 for k in q), "/ 다른 관 목록에 같은 서명", sum(k[1] in 관밖 for k in q))
    for k in random.Random(73).sample(q, 20): print(k[0], 보(대[k]), "→", [보(x) for x in 앞새.get((k[0], 앞(대[k]["도서명"])), [])[:1]])
