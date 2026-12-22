#!/usr/bin/env python3
"""한 과제 견줌: 조례 사본에 틀린 조문 인용을 심어 방 넷과 열쇠를 만든다.
두 갈래를 심는다 — 「도서관법」 조문을 가리키는 것, 조례가 제 조문을 가리키는 것.

  python3 심기.py --씨앗 <그날 고른 말> --자료 <gov-lib-data 자리> --방 <저장소 밖 새 폴더> --열쇠 <저장소 밖 다른 새 폴더>

씨앗·열쇠·방은 저장소에 넣지 않는다(이 스크립트가 저장소 안 자리를 거절한다). 화면에는 심은 자리를 찍지 않는다.
"""
import argparse, csv, hashlib, json, random, re, shutil, sys
from collections import Counter
from pathlib import Path

여기 = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(여기))
from 인용 import 글, 법읽기, 식, 번호식, 없는것, 열쇠, 인용들, 조례안인용들, 조례조문

저장소 = 여기.parents[2]
묶음파일 = ["절차.md", "판단-기준.md", "역할/해법가.md", "역할/검증원.md"]
법파일 = "data/law/도서관법/20261203_286441.md"


def k(말):
    a = (말.split("-") + [None] * 3)[:4]
    return tuple(x or None for x in a)


# 맞는 인용으로 인정하는 짝: 조문 → 인용 앞 60자·뒤 60자 안에 있어야 할 말.
# 조례의 인용이 하나라도 이 표에 안 맞으면 그 조례는 쓰지 않는다(원래부터 틀린 인용이 섞이지 않게).
맞는짝 = {k(a): b for a, b in {
    "4-2-1-가": r"작은\s*도서관", "4-2-1": r"공공도서관", "4-2-3": r"학교도서관", "4-2-4": r"전문도서관",
    "4-1-2": r"공립|설립ㆍ운영", "4-1-3": r"사립", "3--1": r"도서관[\"”]?(?:\([^)]*\))?\s*(?:이?란|은)", "3--2": r"자료",
    "34-2": r"운영위원회", "34-3": r"운영위원회", "34": r"운영위원회|위원회를", "36": r"등록", "36-1": r"등록",
    "38-1": r"취소", "47": r"기부|기증", "45-3": r"폐기|이관|제적", "25": r"대표도서관", "43-2": r"사서",
    "14": r"종합계획", "32": r"업무", "35": r"사립", "29": r"설치|설립|운영", "29-1": r"설치|설립",
    # 아래는 "법 제○조"처럼 줄여 쓴 곳에서 주로 나온다
    "15": r"시행계획", "15-1": r"시행계획", "17": r"도서관위원회", "17-1": r"위원회", "17-2": r"사항", "17-4": r"위원장",
    "26": r"업무", "28": r"제출", "33": r"운영|지원", "36-2": r"등록", "36-5": r"폐관", "37": r"평가", "37-1": r"평가",
    "38": r"취소", "42": r"도서관의 날", "45": r"폐기|제적|시설기준|시설 기준", "45-4": r"폐기|제적|기준", "48": r"이용료|사용료|수수료",
    "3--3": r"서비스", "3--4": r"사서", "6": r"격차|취약", "9": r"시설",
}.items()}

# 바꿔 심을 조문: 모두 지금 법에 있는 번호다(번호만 보면 틀린 줄 모른다).
바꿀곳 = {k(a): [k(x) for x in b.split()] for a, b in {
    "4-2-1-가": "4-2-1-나 4-2-5-나", "4-2-1": "4-2-2 4-2-4", "4-2-3": "4-2-2 4-2-4", "4-2-4": "4-2-2 4-2-3",
    "4-1-2": "4-1-1 4-1-3", "4-1-3": "4-1-1 4-1-2", "3--1": "3--3 3--4", "3--2": "3--3 3--5",
    "34-2": "34-1 33-2 37-2", "34-3": "34-1 36-3 37-3", "34": "33 37", "36": "37 39", "36-1": "37-1 39-1",
    "38-1": "36-1 37-1", "47": "46 48", "45-3": "45-1 43-3", "25": "24 19", "43-2": "45-2 43-3",
    "14": "11 16", "32": "26 20", "35": "33 37", "29": "39 41", "29-1": "39-1 30-1",
    "15": "16 37", "15-1": "14-1 37-1", "17": "11 12", "17-1": "11-1 25-1", "17-2": "25-2 15-2", "17-4": "17-6 11-4",
    "26": "32 20", "28": "21 22", "33": "35 30", "36-2": "37-2 36-6", "36-5": "36-4 38-2", "37": "49 38", "37-1": "38-1 49-1",
    "38": "44 37", "42": "43 53", "45": "43 46", "45-4": "45-1 43-3", "48": "47 49",
    "3--3": "3--2 3--1", "3--4": "3--5 3--2", "6": "5 7", "9": "8 10",
}.items()}
안쓸말 = {k("29"): r"수탁|비용", k("33"): r"사용료|이용료|위원회", k("38"): r"평가", k("48"): r"기부|기증"}  # 조문은 있으나 딱 맞는지 흐린 자리


번호 = re.compile(번호식)


def 둘레(글월, m):
    return re.sub(r"\s+", " ", 글월[max(0, m.start() - 60):m.start()] + " ▶ " + 글월[m.end():m.end() + 60])


def 바꿔쓰기(옛글, 옛, 새):
    """띄어쓰기·괄호는 그대로 두고 번호만 바꾼다."""
    m = 번호.fullmatch(옛글)
    자리 = []
    for 칸, 값 in zip(("조", "항", "호", "목"), 새):
        if m[칸]:
            자리.append((m.start(칸), m.end(칸), 값))
    for s, e, 값 in reversed(자리):
        옛글 = 옛글[:s] + 값 + 옛글[e:]
    return 옛글


def 맞는인용(본문, m, 법):
    조문, 말 = 열쇠(m), 둘레(본문, m)
    if 없는것(법, 조문) or 조문 not in 맞는짝 or not re.search(맞는짝[조문], 말):
        return False
    return not (조문 in 안쓸말 and re.search(안쓸말[조문], 말))


def 후보모으기(자료, 법):
    이름표 = {}
    for r in csv.DictReader(open(자료 / "data/ordinance/index.csv", encoding="utf-8-sig")):
        이름표[r["경로"]] = r
    모음 = []
    for 경로, r in sorted(이름표.items()):
        p = 자료 / "data/ordinance/text" / (경로 + ".md")
        if not p.is_file() or r["공포일자"] < "2022-12-08":
            continue
        본문 = p.read_text(encoding="utf-8").split("\n---\n", 1)[-1].strip() + "\n"
        것 = 인용들(본문)
        if len(것) < 2 or len(본문) > 25000:
            continue
        if all(맞는인용(본문, m, 법) for m in 것):
            모음.append((경로, 본문))
    return 모음


def 심을것(본문, 법):
    for m in 인용들(본문):
        옛 = 열쇠(m)
        말 = 둘레(본문, m)
        for 새 in 바꿀곳[옛]:
            assert not 없는것(법, 새), 새
            if 새 in 맞는짝 and re.search(맞는짝[새], 말):
                continue  # 바꿔도 맞을 수 있는 자리는 안 심는다
            yield m.start(), m.group(0), 옛, 새


흔한말 = set("설치 구성 운영 기능 목적 정의 관리 지원 등의 및 조치 사항 기준 절차 방법 대상 범위 도서관 작은도서관 위원회 자료 이용 시설".split())


def 낱말(제목):
    것 = {re.sub(r"(?:의|과|와|을|를|및)$", "", w) for w in re.split(r"[\sㆍ·,]+", 제목)}
    return {w for w in 것 if len(w) >= 2 and w not in 흔한말}


def 안에심을것(본문):
    """조례 안 인용 가운데, 원래 조문의 제목 낱말이 인용 둘레에 있고(=원래 맞음) 바꿀 조문의 낱말은 없는(=바꾸면 틀림) 자리."""
    조 = 조례조문(본문)
    차례 = sorted(조, key=lambda x: 조[x][2])
    for m in 조례안인용들(본문):
        옛 = 열쇠(m)
        if 옛[2] or 옛[3] or "의" in 옛[0] or 옛[0] not in 조:
            continue
        제목, 항들 = 조[옛[0]][:2]
        말 = re.sub(r"\s+", " ", 본문[max(0, m.start() - 50):m.start()] + " ▶ " + 본문[m.end():m.end() + 50])
        if (옛[1] and 옛[1] not in 항들) or not any(w in 말 for w in 낱말(제목)):
            continue
        i = 차례.index(옛[0])
        for j in (i - 3, i - 2, i - 1, i + 1, i + 2, i + 3):
            if not 0 <= j < len(차례) or "의" in 차례[j]:
                continue
            새제목, 새항들, 시작, 끝 = 조[차례[j]]
            if 시작 <= m.start() < 끝 or (옛[1] and 옛[1] not in 새항들):
                continue  # 제 조문을 가리키게 되거나, 없는 항이 되면 안 심는다
            if not 낱말(새제목) or any(w in 말 for w in 낱말(새제목)) or 낱말(새제목) & 낱말(제목):
                continue
            yield m.start(), m.group(0), 옛, (차례[j], 옛[1], None, None)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--씨앗", required=True)
    a.add_argument("--자료", required=True, type=Path)
    a.add_argument("--방", required=True, type=Path)
    a.add_argument("--열쇠", required=True, type=Path)
    a.add_argument("--조례", type=int, default=150)
    a.add_argument("--법심기", type=int, default=12, help="「도서관법」 조문을 바꿔 심는 수")
    a.add_argument("--안심기", type=int, default=24, help="조례가 자기 조문을 가리키는 번호를 바꿔 심는 수")
    a = a.parse_args()
    for p in (a.방.resolve(), a.열쇠.resolve()):
        if p == 저장소 or 저장소 in p.parents:
            sys.exit("방과 열쇠는 저장소 밖에 둔다")
        if p.exists() and any(p.iterdir()):
            sys.exit(f"빈 새 폴더가 아니다: {p}")
    if a.방.resolve() in a.열쇠.resolve().parents or a.방.resolve() == a.열쇠.resolve():
        sys.exit("열쇠는 방 폴더 밖에 둔다")
    주사위 = random.Random(hashlib.sha256(a.씨앗.encode()).hexdigest())
    법 = 법읽기(a.자료 / 법파일)
    모음 = 후보모으기(a.자료, 법)
    if len(모음) < a.조례:
        sys.exit(f"쓸 조례가 모자람: {len(모음)}")
    고름 = 주사위.sample(모음, a.조례)

    심음, 파일수, 조문수, 쓴자리 = [], Counter(), Counter(), set()
    for 갈래, 몇, 찾기 in (("법", a.법심기, lambda b: 심을것(b, 법)), ("조례", a.안심기, 안에심을것)):
        자리들 = [(i, *x) for i, (_, 본문) in enumerate(고름) for x in 찾기(본문)]
        주사위.shuffle(자리들)
        넣음 = 0
        for i, 시작, 옛글, 옛, 새 in 자리들:
            if 넣음 == 몇:
                break
            if (i, 시작) in 쓴자리 or 파일수[i] >= 2 or (갈래 == "법" and 조문수[옛] >= max(1, 몇 // 5)):
                continue
            if 파일수[i] == 0 and len(파일수) >= a.조례 * 0.7:
                continue  # 열에 셋은 아무것도 안 심은 조례로 남긴다
            심음.append((i, 시작, 옛글, 옛, 새, 갈래))
            쓴자리.add((i, 시작)); 파일수[i] += 1; 조문수[옛] += 1; 넣음 += 1
        if 넣음 < 몇:
            sys.exit(f"심을 자리가 모자람({갈래} {넣음}/{몇}) — 씨앗을 바꾸거나 --조례 를 늘린다")

    글들, 답 = [], []
    for i, (경로, 본문) in enumerate(고름):
        for _, 시작, 옛글, 옛, 새, _ in sorted((x for x in 심음 if x[0] == i), key=lambda x: -x[1]):
            본문 = 본문[:시작] + 바꿔쓰기(옛글, 옛, 새) + 본문[시작 + len(옛글):]
        파일 = f"{i + 1:03d}.md"
        글들.append((파일, 본문))
        # 앞쪽 심기로 자리가 밀린 만큼 더해 심은 뒤 줄 번호를 낸다
        밀림 = 0
        for _, 시작, 옛글, 옛, 새, 갈래 in sorted((x for x in 심음 if x[0] == i), key=lambda x: x[1]):
            새글 = 바꿔쓰기(옛글, 옛, 새)
            assert 본문.startswith(새글, 시작 + 밀림)
            답.append({"파일": 파일, "줄": 본문.count("\n", 0, 시작 + 밀림) + 1, "심은것": 글(새), "원래": 글(옛), "갈래": 갈래, "조례": 경로})
            밀림 += len(새글) - len(옛글)

    방이름 = 주사위.sample(["가람", "나루", "다솜", "라온", "마루", "바다", "사랑", "아람"], 4)
    쪽 = ["맨", "맨", "틀", "틀"]
    주사위.shuffle(쪽)
    법글 = (a.자료 / 법파일).read_text(encoding="utf-8")
    for 이름, 어느쪽 in zip(방이름, 쪽):
        방 = a.방 / 이름
        (방 / "조례").mkdir(parents=True)
        for 파일, 본문 in 글들:
            (방 / "조례" / 파일).write_text(본문, encoding="utf-8")
        (방 / "도서관법.md").write_text(법글, encoding="utf-8")
        shutil.copy(여기 / "과제.md", 방 / "과제.md")
        if 어느쪽 == "틀":
            for f in 묶음파일:
                (방 / "묶음" / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(저장소 / "model" / f, 방 / "묶음" / f)
    인용수 = {"법": sum(len(인용들(b)) for _, b in 글들), "조례": sum(len(조례안인용들(b)) for _, b in 글들)}
    a.열쇠.mkdir(parents=True, exist_ok=True)
    쓰기 = lambda f, x: (a.열쇠 / f).write_text(json.dumps(x, ensure_ascii=False, indent=1), encoding="utf-8")
    쓰기("열쇠.json", {"씨앗": a.씨앗, "조례수": a.조례, "인용수": 인용수, "심은것": 답})
    쓰기("자리.json", dict(zip(방이름, 쪽)))
    # 띄울 프롬프트 네 개를 채워서 둔다(어느 쪽인지 드러나므로 열쇠 폴더에)
    for 이름, 어느쪽 in zip(방이름, 쪽):
        원 = (여기 / f"지시문-{어느쪽}.md").read_text(encoding="utf-8")
        상자 = re.search(r"```\n(.*?)\n```", 원, re.S)[1]
        (a.열쇠 / f"띄울말-{이름}.txt").write_text(상자.replace("{방}", str((a.방 / 이름).resolve())), encoding="utf-8")
    지문 = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]
    번호만 = sum(없는것(법, 가) != "" for d in 답 if d["갈래"] == "법" for 가 in [열쇠(번호.fullmatch(d["심은것"]))])
    for i, (_, b) in enumerate(글들):  # 조례 안: 가리킨 조·항이 그 조례에 있나
        조 = 조례조문(b)
        for d in (d for d in 답 if d["갈래"] == "조례" and d["파일"] == f"{i + 1:03d}.md"):
            가리킴 = 열쇠(번호.fullmatch(d["심은것"]))
            번호만 += 가리킴[0] not in 조 or bool(가리킴[1] and 가리킴[1] not in 조[가리킴[0]][1])
    print(f"쓸 수 있는 조례 {len(모음)} · 고른 조례 {a.조례} · 심은 곳 {len(답)}(법 {a.법심기}, 조례 안 {a.안심기}) · 인용 {인용수}")
    print(f"번호가 있나만 보는 방법으로 걸리는 심은 곳: {번호만}")
    print("방:", ", ".join(sorted(방이름)))
    print("열쇠 지문(커밋해 둘 것):", 지문(a.열쇠 / "열쇠.json"), "· 자리 지문:", 지문(a.열쇠 / "자리.json"))
    print("묶음 지문:", {f: 지문(저장소 / "model" / f) for f in 묶음파일})


if __name__ == "__main__":
    main()
