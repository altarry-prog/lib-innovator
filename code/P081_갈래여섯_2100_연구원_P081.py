"""P081 C081-04 큰 갈래 여섯의 12월 몫 — 정의: lab/board/P081/정의_2100_연구원_P081.md (앞 코드를 쓰지 않고 새로 셈, pandas 없음)
사용: python3 code/P081_갈래여섯_2100_연구원_P081.py [gov-lib-data 경로]"""
import csv
import json
import sys
from collections import Counter, defaultdict
from urllib.parse import parse_qs, urlparse

R = (sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gov-lib-data") + "/data/g2b_culture/"
n, first, reyear = 0, {}, defaultdict(list)
for f in [f"contract-{y}.csv" for y in range(2016, 2025)] + ["contract.csv"]:
    for r in csv.DictReader(open(R + f, encoding="utf-8-sig", newline="")):
        n += 1
        if "도서관" not in r["cntrctNm"]:
            continue
        q = parse_qs(urlparse(r["cntrctDtlInfoUrl"]).query)
        no, o = q["ctrtNo"][0], int(q["ctrtChgOrd"][0])
        key = (o, r["rgstDt"], r["_id"])
        if o == 0:
            reyear[no].append((r["rgstDt"][:4], r["cntrctCnclsDate"][:4]))
        if no not in first or key < first[no][0]:
            first[no] = (key, r)
assert n == json.load(open(R + "meta.json"))["건수"]["contract"]
C = [r for k, r in first.values() if k[0] == 0 and r["cntrctCnclsDate"][:4] in ("2022", "2023", "2024")]


def whole(r):
    s, e, y = r["wbgnDate"][:10], r["thtmScmpltDate"][:10], int(r["cntrctCnclsDate"][:4])
    return (s[:4] == e[:4] == str(y + 1) and "01-01" <= s[5:] <= "01-05" and "12-26" <= e[5:] <= "12-31")


p = lambda a, b: f"{100 * a / b:.1f}% ({a}/{b})"
dec = lambda x: [r for r in x if r["cntrctCnclsDate"][5:7] == "12"]


def show(name, x):
    d = dec(x)
    ys = [[r for r in x if r["cntrctCnclsDate"][:4] == y] for y in ("2022", "2023", "2024")]
    print(name, len(x), "| 12월", p(len(d), len(x)), "| 그중 통째", p(sum(map(whole, d)), len(d)), "| 해마다", [p(len(dec(y)), len(y)) for y in ys])


show("모두", C)
G = defaultdict(list)
for r in C:
    G[r["pubPrcrmntLrgClsfcNm"].strip()].append(r)
for g, x in sorted(G.items(), key=lambda t: -len(t[1])):
    if len(x) >= 500:
        show(g or "(빈칸)", x)
rest = [r for x in G.values() if len(x) < 500 for r in x]
show("나머지(500건 미만 갈래 합)", rest)
print("500건 미만 갈래 큰 것", [(g, len(x)) for g, x in sorted(G.items(), key=lambda t: -len(t[1])) if len(x) < 500][:3])
again = Counter()
for no, v in reyear.items():
    if len(v) > 1 and min(v)[1] in ("2022", "2023", "2024"):
        again.update(a for a, _ in sorted(v)[1:])
print("차수 0 이 겹친 계약의 뒤 줄 등록 해", dict(again))
