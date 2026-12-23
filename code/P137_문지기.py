"""P137 문지기: 휠체어석 많이 찾을 공연 미리 알림. 규칙은 출품/시연/휠체어석-미리-알림/시험.md
쓰는 법: python3 code/P137_문지기.py <culture-files 경로>   (집계만 찍는다)"""
import csv, gzip, hashlib, io, re, sys
from collections import Counter, defaultdict
from datetime import date

뿌리 = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/culture-files"
홀들 = {"콘서트홀", "리사이틀홀", "IBK기업은행챔버홀", "인춘아트홀", "오페라극장", "자유소극장", "CJ 토월극장"}
뺄장르 = {"전시", "미술", "서예", "디자인", "체험"}


def 읽기(번호):
    with gzip.open(f"{뿌리}/data/{번호}/latest.csv.gz") as f:
        return list(csv.DictReader(io.TextIOWrapper(f, "utf-8-sig")))


def sn(주소):
    return re.search(r"SN=(\d+)", 주소)[1]


안내, 예매 = 읽기("3076480"), 읽기("15116351")
날별, 통틀어 = defaultdict(Counter), Counter()
for x in 예매:
    s = sn(x["홈페이지링크"])
    날별[s][x["공연일"]] += 1
    통틀어[s] += 1
안내sn = {sn(x["상세 링크"]) for x in 안내}
빠짐 = [s for s in 통틀어 if s not in 안내sn]
print(f"② 예매 SN {len(통틀어)}, 안내에 없음 {len(빠짐)} ({len(빠짐)/len(통틀어):.1%})")

대상 = []
for x in 안내:
    홀 = x["공연장"].split(",")[0].strip()
    if 홀 not in 홀들 or x["장르"] in 뺄장르:
        continue
    s = sn(x["상세 링크"])
    a, b = x["공연시작일"], x["공연종료일"]
    대상.append(dict(s=s, 홀=홀, 장르=x["장르"], 기업=x["대관 기업명"], 기획=x["구분"] == "기획", a=a, b=b,
                   길이=(date.fromisoformat(b) - date.fromisoformat(a)).days,
                   최다=max(날별[s].values()) if s in 날별 else 0, 합=통틀어[s]))
익힘 = [x for x in 대상 if "2022-01-01" <= x["a"] <= "2024-12-31"]
시험 = [x for x in 대상 if x["a"] >= "2025-01-01" and x["b"] <= "2026-03-31"]


def 재기(정답, 이름):
    def 비율(열쇠):
        n, k = Counter(), Counter()
        for x in 익힘:
            n[열쇠(x)] += 1
            k[열쇠(x)] += 정답(x)
        return n, k
    hn, hk = 비율(lambda x: x["홀"])
    h = lambda x: hk[x["홀"]] / hn[x["홀"]] if hn[x["홀"]] else 0
    gn, gk = 비율(lambda x: (x["홀"], x["장르"]))
    cn, ck = 비율(lambda x: x["기업"])
    방법 = {
        "1 홀": h,
        "2 홀×장르": lambda x: (gk[x["홀"], x["장르"]] + 5 * h(x)) / (gn[x["홀"], x["장르"]] + 5),
        "3 대관 기업": lambda x: (ck[x["기업"]] + 5 * h(x)) / (cn[x["기업"]] + 5),
        "4 기간": lambda x: x["길이"],
        "5 기획 먼저": lambda x: (x["기획"], h(x)),
    }
    p, n = sum(map(정답, 시험)), len(시험)
    짚 = round(n * 0.1)
    print(f"\n[{이름}] 익힘 {sum(map(정답, 익힘))}/{len(익힘)} · 시험 {p}/{n} = {p/n:.1%} · 짚는 수 {짚}")
    for 이, f in 방법.items():
        줄 = sorted(시험, key=lambda x: hashlib.sha256(x["s"].encode()).hexdigest())
        줄.sort(key=f, reverse=True)
        맞 = sum(map(정답, 줄[:짚]))
        print(f"  {이}: {맞}/{짚} = {맞/짚:.1%} (무작위보다 {100*(맞/짚-p/n):+.1f}%p, 가장 좋을 때의 {맞/max(1, min(짚, p)):.1%})")


재기(lambda x: x["최다"] >= 3, "본 뜻: 하루 최다 3 이상")
print("\n아래는 판정에 안 쓰는 뜻 바꿔 보기")
재기(lambda x: x["최다"] >= 1, "한 자리 이상")
재기(lambda x: x["최다"] >= 2, "하루 최다 2 이상")
재기(lambda x: x["최다"] >= 4, "하루 최다 4 이상")
재기(lambda x: x["합"] >= 3, "기간 통틀어 3 이상")
반기 = defaultdict(lambda: [0, 0])
for x in 익힘 + 시험:
    칸 = 반기[x["a"][:4] + ("상" if x["a"][5:7] <= "06" else "하")]
    칸[0] += x["최다"] >= 3
    칸[1] += 1
print("\n반기별 본 뜻", dict(sorted(반기.items())))
print("시험 몫 홀별", {h: (sum(x["최다"] >= 3 for x in 시험 if x["홀"] == h), sum(x["홀"] == h for x in 시험)) for h in 홀들})

# 약한 곳 살피기(판정에 안 씀): 여덟 칸이 모두 같은 줄을 하나로 치면
묶음 = Counter(tuple(x.values()) for x in 예매)
print(f"\n서로 다른 줄 {len(묶음)}, 겹친 줄 {len(예매)-len(묶음)}")
원래 = {x["s"]: x["최다"] for x in 대상}
날별2 = defaultdict(Counter)
for x in {tuple(x.values()): x for x in 예매}.values():
    날별2[sn(x["홈페이지링크"])][x["공연일"]] += 1
for x in 대상:
    x["최다"] = max(날별2[x["s"]].values()) if x["s"] in 날별2 else 0
재기(lambda x: x["최다"] >= 3, "겹친 줄을 하나로: 하루 최다 3 이상")
재기(lambda x: x["최다"] >= 2, "겹친 줄을 하나로: 하루 최다 2 이상")
for x in 대상:
    x["최다"] = 원래[x["s"]]
