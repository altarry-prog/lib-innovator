"""P028(+P039) 0921 — 작은도서관 조례 분모를 지금 지자체 189개로 고쳐 C039-06·07·08 을 다시 세기.

쓰는 법: python3 code/P028_작은도서관189_0921.py <gov-lib-data 경로> <출력 폴더>
원천: gov-lib-data data/ordinance(index.csv·text/, 2026-12-21 수집, 국가법령정보센터 자치법규)
세기 전에 정한 것:
 - 본 분모 = 종류 '조례' + 자치법규명(공백 지움)에 '작은도서관' - 인천광역시 중구·동구(없어진 두 구) .
 - 판정 규칙(judge)·인용 뽑기는 code/P039_문맥판정_0521.py 것 그대로. 첫 바퀴 판정과의 교차표는 만들지 않는다.
 - 견줌: 옛 191 판이 C039-06·07 값(486·74·378·30·4·49, 0/16·0/13·12/90…)을 그대로 내는지 먼저 본다.
"""
import csv, json, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P039_조례_법인용 as A
import P039_문맥판정_0521 as B
S, SM, CUT = B.S, B.SM, B.CUT
ROOT, OUT = sys.argv[1], sys.argv[2]
RANK = {"옛": 0, "현행": 1, "모름": 2, "목적 조": 3}
N = r"제\s*(\d+)\s*조(?:\s*의\s*(\d+))?"
num = lambda a, b: a + ("의" + b if b else "")


def cites(body):
    alias, occ = defaultdict(set), defaultdict(list)
    for m in re.finditer(r"「(도서관법|작은도서관\s*진흥법)」\s*\(이하\s*[\"“”']([^\"“”']+)[\"“”']", body):
        alias[m[2].strip()].add(SM if "진흥" in m[1] else "도서관법")
    for m in re.finditer(r"「(도서관법|작은도서관\s*진흥법)」\s*(?:\([^)]*\)\s*)?" + N, body):
        occ[(SM if "진흥" in m[1] else "도서관법", num(m[2], m[3]))].append(m)
    for a, laws in alias.items():
        for m in re.finditer(r"(?<![가-힣])" + re.escape(a) + r"\s*" + N, body):
            occ[(next(iter(laws)) if len(laws) == 1 else "겹침", num(m[1], m[2]))].append(m)
    out = []
    for (law, k), ms in sorted(occ.items()):
        js = [B.judge(law, k, S(body[m.end():m.end() + 120])[:70], A.article_title_at(body, m.start())) for m in sorted(ms, key=lambda m: m.start())]
        out.append((law, k) + min(js, key=lambda x: RANK[x[0]]))
    return out


rows = [r for r in csv.DictReader(open(ROOT + "/data/ordinance/index.csv", encoding="utf-8-sig"))
        if r["종류"] == "조례" and "작은도서관" in S(r["자치법규명"])]
for r in rows:
    r["body"] = A.body_of(open(f"{ROOT}/data/ordinance/text/{r['경로']}.md", encoding="utf-8").read())[0]
    r["c"] = cites(r["body"])


def stat(g):
    c = [x for r in g for x in r["c"]]
    o = {"조례": len(g), "붙여쓴 이름": sum("작은도서관" in r["자치법규명"] for r in g), "지자체": len({(r["광역"], r["기초"]) for r in g}),
         "본청": sum(r["기초"] == "_본청" for r in g), "인용 있는 조례": sum(bool(r["c"]) for r in g), "인용": len(c),
         "법별": {f"{a}|{b}": n for (a, b), n in sorted(Counter((x[0], x[2]) for x in c).items())}, "판정": dict(Counter(x[2] for x in c)),
         "옛 조별": dict(Counter(x[1] for x in c if x[2] == "옛")), "옛 있는 조례": sum(any(x[2] == "옛" for x in r["c"]) for r in g),
         "국공립작은도서관": sum("국공립작은도서관" in S(r["body"]) for r in g), "국ㆍ공립 꼴": sum(bool(re.search(r"국[ㆍ·・,]공립작은도서관", S(r["body"]))) for r in g),
         "제36조제1항제3호": sum("제36조제1항제3호" in S(r["body"]) for r in g), "공립작은도서관": sum("공립작은도서관" in S(r["body"]) for r in g),
         "공포 2026-10-29 이후": sum(r["공포일자"] >= "2026-10-29" for r in g)}
    d, z = lambda r: r["공포일자"], {}
    for nm, f in {"제정·시행 뒤": lambda r: r["제개정구분"] == "제정" and d(r) >= CUT, "전부개정·시행 뒤": lambda r: r["제개정구분"] == "전부개정" and d(r) >= CUT,
                  "그 밖·시행 뒤": lambda r: r["제개정구분"] not in ("제정", "전부개정") and d(r) >= CUT, "2021-12-07~2022-12-07": lambda r: "2021-12-07" <= d(r) < CUT,
                  "2021-12-07 전": lambda r: d(r) < "2021-12-07"}.items():
        h = [r for r in g if f(r)]
        q = [{x[2] for x in r["c"] if x[0] == "도서관법" and x[3] != "i"} for r in h]
        z[nm] = {"조례": len(h), "가를 수 있음": sum(bool(x & {"옛", "현행"}) for x in q), "옛만": sum("옛" in x and "현행" not in x for x in q),
                 "둘 다": sum({"옛", "현행"} <= x for x in q), "현행만": sum("현행" in x and "옛" not in x for x in q),
                 "구분": dict(Counter(r["제개정구분"] for r in h)), "옛 명단(시행 뒤만)": [r["기초"] for r, x in zip(h, q) if "옛" in x] if "뒤" in nm else ""}
    o["0시험"] = z
    return o


gone = lambda r: r["광역"] == "인천광역시" and r["기초"] in ("중구", "동구")
res = {"수집본 191": stat(rows), "지금 지자체 189": stat([r for r in rows if not gone(r)])}
res["뺀 두 구"] = [[r["기초"], r["공포일자"], r["c"]] for r in rows if gone(r)]
res["부천"] = [x for r in rows if r["기초"] == "부천시" for x in r["c"]]
json.dump(res, open(os.path.join(OUT, "P028_작은도서관189_0921.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
