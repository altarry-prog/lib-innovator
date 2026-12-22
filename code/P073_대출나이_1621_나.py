"""P073(나) 빌려 간 책의 나이 — 정의 lab/board/P073/정의_1621_나.md
원천: culture-files data/15078121 (제한 없음), gov-lib-data data/chongram-lib (공공누리 1유형)
쓰는 법: python3 code/P073_대출나이_1621_나.py [자료 저장소들이 있는 폴더]"""
import csv, gzip, json, re, statistics as S, sys, unicodedata as U
from collections import Counter, defaultdict

뿌리 = next((a for a in sys.argv[1:] if not a.startswith("--")), "/home/claude")
폴더 = f"{뿌리}/culture-files/data/15078121"
줄 = list(csv.DictReader(gzip.open(f"{폴더}/latest.csv.gz", "rt", encoding="utf-8-sig")))
건수 = json.load(open(f"{폴더}/meta.json"))["건수"]
assert len(줄) == 건수 == 360333
칸들 = ("도서명", "저자", "출판사", "출판연도")
비도서 = re.compile(r"[(\[](CD|CD-ROM|DVD)[)\]]", re.I)


def 해(s):
    m = re.search(r"(19|20)\d\d", s or "")
    return int(m[0]) if m and int(m[0]) <= 2025 else None


def 요약(해들):
    a = [2025 - y for y in 해들 if y is not None]
    n = len(a)
    p = lambda f: round(100 * sum(map(f, a)) / n, 1)
    return {"책": len(해들), "못읽음": len(해들) - n, "분모": n, "가운데": S.median(a),
            "0~5": p(lambda x: x <= 5), "6~10": p(lambda x: 6 <= x <= 10),
            "11~20": p(lambda x: 11 <= x <= 20), "21~": p(lambda x: x >= 21), "10넘음": p(lambda x: x > 10)}


연간 = {}
for r in csv.DictReader(open(f"{뿌리}/gov-lib-data/data/chongram-lib/list.csv", encoding="utf-8-sig")):
    if "안양시" in r["instAddr"]:
        m = re.search(r"(석수|만안|삼덕|박달|큰샘어린이|평촌|관양|비산|호계|안양어린이|벌말)도서관", r["lbrryNm"])
        연간[m[0]] = int(r["utlzBkCnt"])
assert len(연간) == 11

관줄, 관책, 뺌 = defaultdict(list), defaultdict(dict), 0
원줄 = defaultdict(list)
for r in 줄:
    g = r["도서관명"].strip()
    원줄[g].append(tuple(r[c] for c in 칸들))
    if 비도서.search(r["도서명"]):
        뺌 += 1
        continue
    y = 해(r["출판연도"])
    관줄[g].append(y)
    관책[g][tuple(re.sub(r"\s", "", U.normalize("NFKC", r[c])) for c in 칸들)] = y
print("줄", len(줄), "= meta 건수 / 관", len(원줄), "/ 뺀 비도서 줄", 뺌)

print("\n[한 줄의 뜻] 관: 줄, 서로 다른 줄, 최다 되풀이, 줄/연간 이용 책 수 %, 1/3 거리 몫 %")
대출같음 = []
for g, q in 원줄.items():
    c, 앞, 거리 = Counter(q), {}, []
    for i, x in enumerate(q):
        if x in 앞:
            거리.append((i - 앞[x]) / len(q))
        앞[x] = i
    비 = 100 * len(q) / 연간[g]
    몫 = round(100 * sum(.28 <= d <= .40 for d in 거리) / len(거리), 1) if 거리 else None
    print(g, len(q), len(c), max(c.values()), round(비, 1), 몫, "되풀이", len(거리))
    if 20 <= 비 <= 30 and len(c) < .9 * len(q):
        대출같음.append(g)
print("전체 줄/연간", round(100 * len(줄) / sum(연간.values()), 1))

모두 = lambda 표, 관들: [y for g in 관들 for y in (표[g].values() if isinstance(표[g], dict) else 표[g])]
관들 = list(원줄)
어린이 = [g for g in 관들 if "어린이" in g]
일반 = [g for g in 관들 if g not in 어린이]
print("\n[나이]")
for 이름, 묶음 in (("11관", 관들), ("어린이 2관", 어린이), ("나머지 9관", 일반), ("대출 한 건=한 줄에 가까운 관 " + "·".join(대출같음), 대출같음)):
    print(이름, "\n  서로 다른 책", 요약(모두(관책, 묶음)), "\n  줄 그대로  ", 요약(모두(관줄, 묶음)))
for 이름, 묶음 in (("11관", 관들), ("나머지 9관", 일반)):
    v = [요약(list(관책[g].values())) for g in 묶음]
    print("관마다 최소/가운데/최대", 이름, {k: (min(x[k] for x in v), S.median(x[k] for x in v), max(x[k] for x in v)) for k in ("가운데", "0~5", "6~10", "11~20", "21~", "10넘음")})
for g in 어린이 + 대출같음:
    print(" 확인용", g, 요약(list(관책[g].values())), 요약(관줄[g]))
# 관을 지우고 시 전체에서 서로 다른 책
시 = {k: y for g in 관들 for k, y in 관책[g].items()}
print("시 전체 서로 다른 책", 요약(list(시.values())))
# 되풀이 수에 따른 나이 (대출같음 관)
for a, b in ((1, 1), (2, 2), (3, 4), (5, 99)):
    ys = [해(x[3]) for g in 대출같음 for x, n in Counter(원줄[g]).items() if a <= n <= b and not 비도서.search(x[0])]
    print(" 되풀이", a, b, 요약(ys))
# 기준 해 민감도: 2025년 발행을 빼면
print("2025년 발행 뺌", 요약([y for y in 모두(관책, 관들) if y != 2025]))
