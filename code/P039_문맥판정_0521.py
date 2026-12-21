"""P039 둘째 바퀴: 조례가 부르는 「도서관법」·「작은도서관 진흥법」 조번호가 2022년 전부개정 전/후 어느 쪽 번호인지 문맥으로 나누기.

쓰는 법: python3 code/P039_문맥판정_0521.py <gov-lib-data 경로> <출력 폴더(lab/board/P039)>
원천·조례 고르기·본문 범위·인용 뽑는 정규식은 첫 바퀴(code/P039_조례_법인용.py)와 같다. 첫 바퀴는 (조례,법,조)의 첫 자리만 봤고,
여기는 모든 자리를 보고 신호가 있는 자리로 정한다(옛 > 현행 > 신호 없음).

옛 도서관법 조문은 gov-lib-data·gov-ax-lab 어디에도 없다. 대신 현행 파일의 부칙<제18547호,2021.12.7> 제9조(다른 법률의 개정)가
적은 '옛 번호→새 번호' 바꿈표를 쓴다: 2조4호가목→4조2항1호가목, 2조→3조, 12조→11조, 18조→19조, 30조1항→34조1항, 31조→36조,
33조→48조, 5조3항(시설·자료 기준)·6조1항→45조, 21조→23조, 38조→40조2항. (시행 2022-12-08)

규칙(인용 둘레 = 공백 지운 글, 뒤 = 조번호 바로 뒤 70자, 둘레 = 앞 40자 + 뒤 70자, 제목 = 인용이 든 조례 조의 제목)
 도서관법
 [옛] a 제2조 바로 뒤가 '제N호'(현행 제2조 기본이념에는 호가 없다)
      b 제31조·제31조의2 이고 뒤나 제목에 '등록|폐관'(현행 31조=설립타당성 사전평가, 31조의2 없음)
      c 제5조·제6조 이고 뒤에 '시설' 또는 '사서', 그리고 '기준'
      d 제12조+'도서관정보정책위원회' / 제18조+'국립중앙도서관' / 제30조+'운영위원회' / 제33조+'사용료|이용료' / 제38조+'학교도서관'
 [현행] e 제4조 뒤가 '제1항|제2항' 이고 뒤에 '도서관', 또는 제4조 뒤에 '주민의참여와자치'
      f 제3조 뒤가 '제N호' 이고 뒤에 '도서관|자료|사서'
      g 제36조·제38조 이고 뒤나 제목에 '등록|폐관' / 제37조+'평가' / 제34조+'운영위원회' / 제48조+'사용료|이용료|복사' / 제11조+'국가도서관위원회'
        / 제45조+'시설|사서|자료' / 제29조 뒤 '제1항' 이고 '설립|설치' / 제43조+'사서' / 제46조+'개인정보' / 제47조+'기부|기증' / 제32조+'업무'
      i 제14조+'종합계획' / 제15조+'시행계획' / 제35조+'지원' / 제43조+'자격요건' (뒤나 제목) — 현행 주제와는 맞지만 바꿈표에 옛 번호가 없어
        옛 번호와 같은지 모른다. 그래서 '0 이어야 하는 값' 시험에서는 세지 않는다.
 작은도서관 진흥법(저장소에 번호가 바뀐 기록이 없어 옛/현행으로 못 가른다 — 현행 조 주제와 맞는지만)
 [현행] h 2조+'도서관' / 3조+'책무|지원|시책' / 5조+'설치|운영|지원' / 6조+'위원회|운영' / 7조+'협력' / 8조+'시범지구'
        / 9조+'대부|재산' / 10조+'후원|기부' / 12조+'실태조사|조사' / 13조+'협회' / 14조+'포상'   (뒤 또는 제목)
 [목적 조] 위 신호가 없고 제목에 '목적' (주제를 댈 수 없음)
 [모름] 나머지
"""
import csv, json, os, re, sys, random
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
A = importlib.import_module("P039_조례_법인용")
CUT = "2022-12-08"
SM = "작은도서관 진흥법"
TOPIC = {"2": "도서관", "3": "책무|지원|시책", "5": "설치|운영|지원", "6": "위원회|운영", "7": "협력", "8": "시범지구", "9": "대부|재산",
         "10": "후원|기부", "12": "조사", "13": "협회", "14": "포상"}
NEW = {"37": "평가", "34": "운영위원회", "48": "사용료|이용료|복사", "11": "국가도서관위원회", "45": "시설|사서|자료", "43": "사서",
       "46": "개인정보", "47": "기부|기증", "32": "업무"}
SAME = {"14": "종합계획", "15": "시행계획", "35": "지원", "43": "자격요건"}
OLD = {"12": "도서관정보정책위원회", "18": "국립중앙도서관", "30": "운영위원회", "33": "사용료|이용료", "38": "학교도서관"}
S = lambda x: re.sub(r"\s+", "", x)


def judge(law, k, after, title):
    t = S(title)
    if law == "도서관법":
        if k == "2" and re.match(r"제\d+호", after): return "옛", "a"
        if k in ("31", "31의2") and re.search("등록|폐관", after + t): return "옛", "b"
        if k in ("5", "6") and re.search("시설|사서", after) and "기준" in after: return "옛", "c"
        if k in OLD and re.search(OLD[k], after): return "옛", "d"
        if k == "4" and ((re.match(r"제[12]항", after) and "도서관" in after) or "주민의참여와자치" in after): return "현행", "e"
        if k == "3" and re.match(r"제\d+호", after) and re.search("도서관|자료|사서", after): return "현행", "f"
        if k in ("36", "38") and re.search("등록|폐관", after + t): return "현행", "g"
        if k == "29" and re.match("제1항", after) and re.search("설립|설치", after): return "현행", "g"
        if k in NEW and re.search(NEW[k], after + t): return "현행", "g"
        if k in SAME and re.search(SAME[k], after + t): return "현행", "i"
    elif law == SM and "목적" not in t:
        if k in TOPIC and re.search(TOPIC[k], after + t): return "현행", "h"
    elif law == SM and k == "12" and "조사" in after: return "현행", "h"
    return ("목적 조", "-") if "목적" in t else ("모름", "-")


def main(root, out):
    rows = [r for r in csv.DictReader(open(os.path.join(root, "data/ordinance/index.csv"), encoding="utf-8-sig"))
            if r["종류"] == "조례" and "작은도서관" in S(r["자치법규명"])]
    prev = {(x["광역"], x["기초"], x["자치법규명"], x["법"], x["조"]): x["판정"]
            for x in csv.DictReader(open(os.path.join(out, "P039_법인용_명단.csv"), encoding="utf-8-sig"))}
    res, perord = [], []
    for r in rows:
        body, bu = A.body_of(open(os.path.join(root, "data/ordinance/text", r["경로"] + ".md"), encoding="utf-8").read())
        alias = defaultdict(set)
        for m in re.finditer(r"「(도서관법|작은도서관\s*진흥법)」\s*\(이하\s*[\"“”']([^\"“”']+)[\"“”']", body):
            alias[m.group(2).strip()].add(SM if "진흥" in m.group(1) else "도서관법")
        occ = defaultdict(list)
        N = r"제\s*(\d+)\s*조(?:\s*의\s*(\d+))?"
        for m in re.finditer(r"「(도서관법|작은도서관\s*진흥법)」\s*(?:\([^)]*\)\s*)?" + N, body):
            occ[(SM if "진흥" in m.group(1) else "도서관법", m.group(2) + ("의" + m.group(3) if m.group(3) else ""))].append(m)
        for a, laws in alias.items():
            for m in re.finditer(r"(?<![가-힣])" + re.escape(a) + r"\s*" + N, body):
                occ[(next(iter(laws)) if len(laws) == 1 else "판단 못 함(별칭 겹침)", m.group(1) + ("의" + m.group(2) if m.group(2) else ""))].append(m)
        ds = sorted(f"{int(m[1]):04d}-{int(m[2]):02d}-{int(m[3]):02d}" for m in A.DATE.finditer(bu) if 1950 <= int(m[1]) <= 2030 and 1 <= int(m[2]) <= 12 and 1 <= int(m[3]) <= 31)
        first = ds[0] if ds else ""
        for (law, k), ms in sorted(occ.items()):
            js = []
            for m in sorted(ms, key=lambda m: m.start()):
                aft = S(body[m.end():m.end() + 120])[:70]; ti = A.article_title_at(body, m.start())
                js.append(judge(law, k, aft, ti) + (ti, S(body[max(0, m.start() - 60):m.start()])[-30:] + "【" + S(m.group(0)) + "】" + aft[:45]))
            rank = {"옛": 0, "현행": 1, "목적 조": 3, "모름": 2}
            j = min(js, key=lambda x: rank[x[0]])
            res.append({"광역": r["광역"], "기초": r["기초"], "자치법규명": r["자치법규명"], "공포일자": r["공포일자"], "제개정구분": r["제개정구분"],
                        "부칙첫날짜": first, "법": law, "조": k, "자리수": len(js), "첫바퀴판정": prev.get((r["광역"], r["기초"], r["자치법규명"], law, k), "없음"),
                        "판정": j[0], "규칙": j[1], "조례_조제목": j[2], "문맥": j[3]})
        mine = [x for x in res if (x["광역"], x["기초"], x["자치법규명"]) == (r["광역"], r["기초"], r["자치법규명"]) and x["법"] == "도서관법"]
        perord.append((r, first, Counter(x["판정"] for x in mine if x["규칙"] != "i")))
    with open(os.path.join(out, "P039_문맥판정_0521.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, list(res[0])); w.writeheader(); w.writerows(res)
    P = lambda x: "맞음" if x.startswith("맞음") else ("다름" if x.startswith("다름") else x)
    o = {"인용": len(res), "첫바퀴→이번": {f"{a}→{b}": n for (a, b), n in sorted(Counter((P(x["첫바퀴판정"]), x["판정"]) for x in res).items())},
         "법별": {f"{a}|{b}": n for (a, b), n in sorted(Counter((x["법"], x["판정"]) for x in res).items())},
         "규칙별": dict(Counter(x["법"][:2] + x["규칙"] + x["판정"] for x in res)),
         "옛_조별": dict(Counter(x["조"] for x in res if x["판정"] == "옛")),
         "현행_조별(도서관법)": dict(Counter(x["조"] for x in res if x["판정"] == "현행" and x["법"] == "도서관법")),
         "모름목적_조별(도서관법)": {f"{a}|{b}": n for (a, b), n in Counter((x["조"], x["판정"]) for x in res if x["판정"] in ("모름", "목적 조") and x["법"] == "도서관법").items()}}
    def tab(name, f):
        g = [p for p in perord if f(*p[:2])]; h = [p for p in g if p[2]["옛"] + p[2]["현행"]]
        o.setdefault("0시험", {})[name] = {"조례": len(g), "옛이나 현행 번호를 가른 조례": len(h), "옛 있음": sum(p[2]["옛"] > 0 for p in h),
                                        "현행 있음": sum(p[2]["현행"] > 0 for p in h), "둘 다": sum(p[2]["옛"] > 0 and p[2]["현행"] > 0 for p in h),
                                        "옛 명단": [p[0]["기초"] + "/" + p[0]["광역"] + " " + p[0]["공포일자"] for p in h if p[2]["옛"]] if len(g) < 60 else "",
                                        "현행 명단": [p[0]["기초"] + "/" + p[0]["광역"] + " " + p[0]["공포일자"] for p in h if p[2]["현행"]] if name.startswith("D") else ""}
    tab("전체", lambda r, f: True)
    tab("A 제정·공포 2022-12-08 이후", lambda r, f: r["제개정구분"] == "제정" and r["공포일자"] >= CUT)
    tab("B 부칙 첫 날짜 2022-12-08 이후", lambda r, f: f >= CUT)
    tab("A2 전부개정·공포 2022-12-08 이후", lambda r, f: r["제개정구분"] == "전부개정" and r["공포일자"] >= CUT)
    tab("C 일부개정 등·공포 2022-12-08 이후", lambda r, f: r["제개정구분"] not in ("제정", "전부개정") and r["공포일자"] >= CUT)
    tab("D 마지막 공포 2021-12-07 전", lambda r, f: r["공포일자"] < "2021-12-07")
    tab("E 마지막 공포 2021-12-07~2022-12-07", lambda r, f: "2021-12-07" <= r["공포일자"] < CUT)
    o["옛 있는 지자체수"] = len({(x["광역"], x["기초"]) for x in res if x["판정"] == "옛"})
    o["제개정구분"] = dict(Counter(r["제개정구분"] for r in rows))
    json.dump(o, open(os.path.join(out, "P039_문맥요약_0521.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(o, ensure_ascii=False, indent=1))
    rnd = random.Random(39)
    a = [x for x in res if not x["첫바퀴판정"].startswith("맞음")]; b = [x for x in res if x["첫바퀴판정"].startswith("맞음")]
    for nm, g in (("137", a), ("349", b)):
        for i in sorted(rnd.sample(range(len(g)), 15)):
            x = g[i]; print(nm, i, x["기초"], x["공포일자"], x["법"], x["조"], x["판정"], x["규칙"], "|", x["조례_조제목"], "|", x["문맥"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
