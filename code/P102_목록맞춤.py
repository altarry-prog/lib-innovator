#!/usr/bin/env python3
"""P102: 총람 박물관 ↔ 인허가 박물관·미술관. 표본 뽑기, 꾸러미 만들기, 쉬운 방법 바닥선.
정의는 출품/시연/문화시설-목록-맞춤/시험.md. 저장소에는 주소를 싣지 않는다.
  python3 code/P102_목록맞춤.py 꾸러미 <저장소 밖 폴더>
  python3 code/P102_목록맞춤.py 바닥선 [답을 쓸 저장소 밖 폴더]
  python3 code/P102_목록맞춤.py 채점 <정답.csv: 문항,관리번호(;로 여럿, 없으면 '짝 없음')> <답.csv: 문항,관리번호>
자료 위치: 환경변수 GOV_LIB_DATA (없으면 저장소 옆 ../gov-lib-data)
"""
import collections, csv, hashlib, os, random, re, shutil, sys
from pathlib import Path

뿌리 = Path(__file__).resolve().parent.parent
자료 = Path(os.environ.get("GOV_LIB_DATA", 뿌리.parent / "gov-lib-data")) / "data"
없음 = "짝 없음"


def 읽기(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


총람 = 읽기(자료 / "chongram-museum/list.csv")
인허가 = 읽기(자료 / "localdata-museums_and_art_galleries/list.csv")


def 표본():
    갈래 = collections.defaultdict(list)
    for r in 총람:
        시도 = r["instAddr"].split()[0]
        if 시도 != "서울특별시":
            갈래[시도].append(r)
    전체 = sum(map(len, 갈래.values()))
    몫 = {s: 200 * len(v) / 전체 for s, v in 갈래.items()}
    수 = {s: int(x) for s, x in 몫.items()}
    for s in sorted(몫, key=lambda s: (-(몫[s] - 수[s]), s))[: 200 - sum(수.values())]:
        수[s] += 1
    rnd = random.Random(102)
    뽑힘 = []
    for s in sorted(갈래):
        뽑힘 += rnd.sample(sorted(갈래[s], key=lambda r: r["instId"]), 수[s])
    뽑힘.sort(key=lambda r: r["instId"])
    본 = {r["instId"] for r in 뽑힘}
    return 뽑힘, [r for v in 갈래.values() for r in v if r["instId"] not in 본]


def 곳(주소):
    t = 주소.split()
    시도 = "전남광주" if t[0] in ("전라남도", "광주광역시", "전남광주통합특별시") else t[0]
    return 시도, "" if 시도.startswith("세종") else (t[1] if len(t) > 1 else "")


def 다듬기(n):
    n = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", n)
    n = re.sub(r"[\s·ㆍ・‧\-]", "", n)
    n = re.sub(r"재단법인|사단법인", "", n)
    return re.sub(r"시립|군립|구립|도립|국립|공립|사립", "", n)


def 길(주소):
    m = re.search(r"(\S*[가-힣\d](?:로|길)(?:\s?\d+(?:번)?길)?)\s*(\d+)(?:\s*-\s*(\d+))?(?![\d]*번?길)", 주소)
    if not m:
        return None
    부 = int(m[3] or 0)
    return re.sub(r"\s", "", m[1]), int(m[2]), 부


def 인주소(r):
    return r["ROAD_NM_ADDR"] or r["LOTNO_ADDR"]


색인 = [collections.defaultdict(list) for _ in range(3)]
for r in 인허가:
    g = 곳(인주소(r))
    색인[0][g, r["BPLC_NM"]].append(r)
    색인[1][g, 다듬기(r["BPLC_NM"])].append(r)
    if r["ROAD_NM_ADDR"] and 길(r["ROAD_NM_ADDR"]):
        색인[2][g, 길(r["ROAD_NM_ADDR"])].append(r)


def 고르기(줄들):
    return max(줄들, key=lambda r: (r["SALS_STTS_CD"] == "01", r["MNG_NO"])) if 줄들 else None


def 잇기(r):
    g = 곳(r["instAddr"])
    가 = 고르기(색인[0].get((g, r["msmNm"])))
    나 = 고르기(색인[1].get((g, 다듬기(r["msmNm"]))))
    길값 = 길(r["instAddr"])
    주 = 고르기(색인[2].get((g, 길값))) if 길값 else None
    return 가, 나, 나 or 주, 주


def 쓰기(p, 머리, 줄들):
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(머리)
        w.writerows(줄들)
    print(Path(p).name, len(줄들), hashlib.sha256(Path(p).read_bytes()).hexdigest())


def 밖(p):
    p = Path(p).resolve()
    if p == 뿌리 or 뿌리 in p.parents:
        sys.exit("주소가 든 파일이라 저장소 밖 폴더에만 만든다")
    p.mkdir(parents=True, exist_ok=True)
    return p


def main():
    일 = sys.argv[1] if len(sys.argv) > 1 else ""
    시험, 연습 = 표본()
    if 일 == "꾸러미":
        d = 밖(sys.argv[2])
        쓰기(d / "총람.csv", ["문항", "이름", "주소", "설립"],
            [[i, r["msmNm"], r["instAddr"], r["fndnMnbdNm"]] for i, r in enumerate(시험, 1)])
        쓰기(d / "인허가.csv", ["관리번호", "이름", "도로명주소", "지번주소", "종류", "설립", "상태", "인허가일", "폐업일"],
            [[r[k] for k in ("MNG_NO", "BPLC_NM", "ROAD_NM_ADDR", "LOTNO_ADDR", "CULTR_SPTS_TPBIZ_NM",
                             "FNDN_OPER_MNBD_SE_NM", "SALS_STTS_NM", "LCPMT_YMD", "CLSBIZ_YMD")] for r in 인허가])
        shutil.copy(뿌리 / "출품/시연/문화시설-목록-맞춤/꾸러미/과제.md", d)
    elif 일 == "바닥선":
        for 이름, 줄들 in (("시험", 시험), ("연습", 연습)):
            답 = [잇기(r) for r in 줄들]
            print(이름, len(줄들), "이은 수 가/나/다", [sum(a[k] is not None for a in 답) for k in range(3)])
            나 = [(r, a) for r, a in zip(줄들, 답) if a[1]]
            같 = sum(길(r["instAddr"]) is not None and any(길(x["ROAD_NM_ADDR"]) == 길(r["instAddr"])
                    for x in 색인[1][곳(r["instAddr"]), 다듬기(r["msmNm"])]) for r, _ in 나)
            print("  이름으로 이은 줄 중 주소도 같음", 같, "/", len(나),
                  "| 주소로만", sum(a[1] is None and a[3] is not None for a in 답),
                  "| ①다 짝 없음", sum(a[2] is None for a in 답),
                  "| ①다가 고른 줄이 폐업·말소", sum(a[2] is not None and a[2]["SALS_STTS_CD"] != "01" for a in 답))
            if 이름 == "시험" and len(sys.argv) > 2:
                d = 밖(sys.argv[2])
                for k, 글 in enumerate("가나다"):
                    쓰기(d / f"바닥선1{글}.csv", ["문항", "관리번호"],
                        [[i, a[k]["MNG_NO"] if a[k] else 없음] for i, a in enumerate(답, 1)])
    elif 일 == "채점":
        정답 = {r["문항"]: {x.strip() for x in r["관리번호"].split(";")} for r in 읽기(sys.argv[2])}
        답 = {r["문항"]: r["관리번호"].strip() for r in 읽기(sys.argv[3])}
        맞 = sum(답.get(q) in s for q, s in 정답.items())
        틀이음 = sum(답.get(q, 없음) not in s | {없음} for q, s in 정답.items())
        무 = [q for q, s in 정답.items() if s == {없음}]
        print(f"맞은 몫 {맞}/{len(정답)}, 잘못 이음 {틀이음}, 짝 없음 맞힘 {sum(답.get(q) == 없음 for q in 무)}/{len(무)}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
