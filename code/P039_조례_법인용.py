"""P039 첫 바퀴: 작은도서관 조례가 부르는 「도서관법」·「작은도서관 진흥법」 조번호 세기, 부칙 마지막 날짜 읽기.

쓰는 법: python3 code/P039_조례_법인용.py <gov-lib-data 경로> <출력 폴더>
원천: gov-lib-data data/ordinance(index.csv·text/, 2026-12-21 수집, 국가법령정보센터 자치법규, 공공저작물)
      gov-lib-data data/law(도서관법 20261203_286441.md·20261029_285639.md, 작은도서관 진흥법 20250801_268855.md,
      2026-12-21 수집, 법제처 국가법령정보센터, 저작권법 제7조 비보호 저작물)

규칙(주장 C039 의 정의와 같다):
 - 대상: index.csv 종류=조례, 자치법규명에서 공백을 모두 지운 값에 '작은도서관'이 든 것(공백무시판). 붙여쓴판(원문 그대로)도 따로 센다.
 - 본문: text/<경로>.md 에서 머리(맨 앞 --- … --- 사이)와 '## 부칙' 줄부터 끝을 뺀 나머지.
 - 법 인용: ① 「도서관법」 제N조(의M) / 「작은도서관 진흥법」 제N조(의M) (낫표 뒤 공백·'(이하 … 한다)' 괄호를 건너뜀)
            ② 별칭: 본문의 「X」(이하 "Y"라 한다) 꼴에서 X 가 두 법 중 하나면 Y→X. 이어서 Y 제N조 를 찾는다(Y 앞 글자가 한글이 아닐 때).
              한 조례 안에서 같은 별칭이 두 법에 걸리면 그 별칭 인용은 '판단 못 함'.
   '같은 조', '시행령'·'시행규칙'(「도서관법 시행령」 등)은 세지 않는다. 조례 하나에서 같은 (법, 조번호)는 한 번만 센다.
 - 맞춤: 인용한 조번호가 현행 법(도서관법 2026-12-03 시행판, 작은도서관 진흥법 2025-08-01 시행판)에 있으면 그 조 제목을 붙인다.
   제목 낱말(2글자 이상, '및·등·의·에·관한' 따위로 자른 것) 하나라도 인용 자리 앞뒤 60자(공백 지운 글) 또는 인용을 담은 조례 조 제목에 있으면 '맞음(낱말)',
   없으면 '판단 못 함', 그 조번호가 법에 없으면 '법에 그 조 없음'. '다름'은 사람이 문맥을 읽고 정한 것만 쓴다(이 스크립트는 정하지 않음).
 - 부칙 날짜: '## 부칙' 아래에서 YYYY.M.D(점 뒤 공백 허용)·YYYY-MM-DD 꼴 날짜를 모두 뽑아 가장 늦은 날. 없으면 '못 읽음'.
"""
import csv, json, os, re, sys
from collections import Counter, defaultdict

LAWS = {"도서관법": "law/도서관법/20261203_286441.md", "작은도서관 진흥법": "law/작은도서관 진흥법/20250801_268855.md"}
OLD = {"도서관법": "law/도서관법/20261029_285639.md"}
STOP = {"및", "등", "의", "에", "관한", "대한", "위한", "ㆍ", "·", "그", "밖의"}


def law_titles(path):
    t = open(path, encoding="utf-8").read().split("## 부칙")[0]
    out = {}
    for m in re.finditer(r"^제(\d+)조(?:의(\d+))?\(([^)]*)\)", t, re.M):
        k = m.group(1) + ("의" + m.group(2) if m.group(2) else "")
        out.setdefault(k, m.group(3))
    return out


def title_words(title):
    parts = re.split(r"[\sㆍ·,]+", title)
    return [p for p in parts if len(p) >= 2 and p not in STOP]


def body_of(txt):
    if txt.startswith("---"):
        e = txt.find("\n---", 3)
        txt = txt[e + 4:] if e > 0 else txt
    return txt.split("## 부칙")[0], (txt.split("## 부칙", 1)[1] if "## 부칙" in txt else "")


DATE = re.compile(r"(\d{4})\s*[.\-]\s*(\d{1,2})\s*[.\-]\s*(\d{1,2})")


def last_date(buchik):
    ds = []
    for m in DATE.finditer(buchik):
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1950 <= y <= 2030 and 1 <= mo <= 12 and 1 <= d <= 31:
            ds.append(f"{y:04d}-{mo:02d}-{d:02d}")
    return max(ds) if ds else ""


def article_title_at(body, pos):
    last = None
    for m in re.finditer(r"^#*\s*제\d+조(?:의\d+)?\s*\(([^)]*)\)", body[:pos], re.M):
        last = m.group(1)
    return last or ""


def main(root, out):
    os.makedirs(out, exist_ok=True)
    titles = {k: law_titles(os.path.join(root, "data", v)) for k, v in LAWS.items()}
    old_titles = {k: law_titles(os.path.join(root, "data", v)) for k, v in OLD.items()}
    rows = list(csv.DictReader(open(os.path.join(root, "data/ordinance/index.csv"), encoding="utf-8-sig")))
    sel = [r for r in rows if r["종류"] == "조례" and "작은도서관" in r["자치법규명"].replace(" ", "")]
    n_strict = sum("작은도서관" in r["자치법규명"] for r in sel)
    cites, per_ord = [], []
    for r in sel:
        p = os.path.join(root, "data/ordinance/text", r["경로"] + ".md")
        txt = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        body, buchik = body_of(txt)
        alias = defaultdict(set)
        for m in re.finditer(r"「(도서관법|작은도서관\s*진흥법)」\s*\(이하\s*[\"“”']([^\"“”']+)[\"“”']", body):
            alias[m.group(2).strip()].add("작은도서관 진흥법" if "진흥" in m.group(1) else "도서관법")
        found = {}
        for m in re.finditer(r"「(도서관법|작은도서관\s*진흥법)」\s*(?:\([^)]*\)\s*)?제\s*(\d+)\s*조(?:\s*의\s*(\d+))?", body):
            law = "작은도서관 진흥법" if "진흥" in m.group(1) else "도서관법"; k = m.group(2) + ("의" + m.group(3) if m.group(3) else "")
            found.setdefault((law, k), m.start())
        for a, laws in alias.items():
            for m in re.finditer(r"(?<![가-힣])" + re.escape(a) + r"\s*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?", body):
                k = m.group(1) + ("의" + m.group(2) if m.group(2) else "")
                law = next(iter(laws)) if len(laws) == 1 else "판단 못 함(별칭 겹침)"
                found.setdefault((law, k), m.start())
        for (law, k), pos in sorted(found.items()):
            ctx = re.sub(r"\s+", "", body[max(0, pos - 60):pos + 80])
            atitle = article_title_at(body, pos)
            if law not in titles:
                judge, lt = "판단 못 함", ""
            elif k not in titles[law]:
                judge, lt = "법에 그 조 없음", ""
                if law == "도서관법" and "등록" in re.sub(r"\s+", "", body[pos:pos + 70]) + atitle:
                    judge = "법에 그 조 없음(등록 문맥)"
            else:
                lt = titles[law][k]
                ws = title_words(lt)
                judge = "맞음(낱말)" if any(w in ctx or w in atitle.replace(" ", "") for w in ws) else "판단 못 함"
                if lt == "정의" and judge == "판단 못 함" and re.search(r"이란|정의|말한다", ctx):
                    judge = "맞음(낱말)"
            after = re.sub(r"\s+", "", body[pos:pos + 40])
            near = re.sub(r"\s+", "", body[pos:pos + 70])
            # 옛 번호 추정(도서관법만): 인용 바로 뒤가 '…가목'(작은도서관 정의 꼴)인데 현행 그 자리(제4조) 아닌 조, 또는 바로 뒤 70자에 '등록'이 있는데 제36·38조가 아닌 조
            if law == "도서관법" and k == "4" and judge != "맞음(낱말)" and re.search(r"^[^가-힣]*[^.]{0,30}가목", after) and "작은도서관" in ctx:
                judge = "맞음(작은도서관 정의 자리)"
            if law == "도서관법" and not judge.startswith("맞음"):
                if re.search(r"^[^가-힣]*[^.]{0,30}가목", after) and "작은도서관" in ctx and k != "4":
                    judge = "다름(옛 번호 추정: 작은도서관 정의는 현행 제4조제2항제1호가목)"
                elif "등록" in near and k not in ("36", "38"):
                    judge = "다름(옛 번호 추정: 등록은 현행 제36조, 취소는 제38조)"
            cites.append({"광역": r["광역"], "기초": r["기초"], "자치법규명": r["자치법규명"], "법": law, "조": k,
                          "현행_조제목": lt, "조례_조제목": atitle, "판정": judge})
        ld = last_date(buchik)
        b = re.sub(r"\s+", "", body)
        per_ord.append({"광역": r["광역"], "기초": r["기초"], "자치법규명": r["자치법규명"], "index_공포일자": r["공포일자"],
                        "부칙_마지막날짜": ld or "못 읽음", "같음": ("예" if ld == r["공포일자"] else ("못 읽음" if not ld else "아니오")),
                        "공포_20261029이후": "예" if r["공포일자"] >= "2026-10-29" else "아니오",
                        "공포_20260428이후": "예" if r["공포일자"] >= "2026-04-28" else "아니오",
                        "본문_국공립작은도서관": "예" if "국공립작은도서관" in b else "아니오",
                        "본문_공립작은도서관": "예" if "공립작은도서관" in b else "아니오",
                        "법인용수": sum(1 for c in cites if c["자치법규명"] == r["자치법규명"] and c["기초"] == r["기초"])})
    with open(os.path.join(out, "P039_법인용_명단.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cites[0].keys())); w.writeheader(); w.writerows(cites)
    with open(os.path.join(out, "P039_조례별.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per_ord[0].keys())); w.writeheader(); w.writerows(per_ord)
    freq = Counter((c["법"], c["조"], c["현행_조제목"]) for c in cites)
    judge = Counter((c["법"], c["조"], c["판정"]) for c in cites)
    summ = {
        "조례수_공백무시": len(sel), "조례수_붙여쓴": n_strict,
        "광역본청": sum(r["기초"] == "_본청" for r in sel),
        "공포_20261029이후": sum(o["공포_20261029이후"] == "예" for o in per_ord),
        "공포_20260428이후": sum(o["공포_20260428이후"] == "예" for o in per_ord),
        "부칙날짜_못읽음": sum(o["부칙_마지막날짜"] == "못 읽음" for o in per_ord),
        "부칙날짜_index와같음": sum(o["같음"] == "예" for o in per_ord),
        "부칙_20261029이후": sum(o["부칙_마지막날짜"] >= "2026-10-29" and o["부칙_마지막날짜"] != "못 읽음" for o in per_ord),
        "본문_국공립작은도서관": sum(o["본문_국공립작은도서관"] == "예" for o in per_ord),
        "본문_공립작은도서관": sum(o["본문_공립작은도서관"] == "예" for o in per_ord),
        "법인용_있는조례": sum(o["법인용수"] > 0 for o in per_ord),
        "인용수": len(cites),
        "판정": dict(Counter(c["판정"] for c in cites)),
        "조번호별": [[a, b, t, n] for (a, b, t), n in freq.most_common()],
        "조번호_판정": [[a, b, j, n] for (a, b, j), n in sorted(judge.items(), key=lambda x: -x[1])],
        "도서관법_20261029판과_제목다른조": {k: [old_titles["도서관법"].get(k), v] for k, v in titles["도서관법"].items() if old_titles["도서관법"].get(k) != v},
    }
    json.dump(summ, open(os.path.join(out, "P039_요약.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in summ.items() if k not in ("조번호별", "조번호_판정")}, ensure_ascii=False))
    print(summ["조번호_판정"][:40])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
