#!/usr/bin/env python3
"""문서 쓰기 쌍의 기계 검사 (사용자 결정 2026-12-26, 4단계). 흠이 하나라도 있으면 종료값 1.

  python3 code/모델준비_쓰기검사.py <gov-lib-data> <파일.jsonl …>
보는 것
  꼴      열쇠 이름·id·종류, 꼭있을사실 4~8개
  자료    글이 원문에서 꺼낸 것과 글자까지 같은가, 시험용 시군구·시험 쪽 조를 썼는가
  수      답의 수가 모두 자료나 지시에 있는가(셈해서 새로 만든 수는 안 됨)
  이름    따옴 구절·기관·지역·영문이 자료나 지시에 있는가
  조항    답이 든 조·항이 자료에 있는 조·항인가
  사실    꼭있을사실의 수가 답과 자료(또는 지시)에 모두 있는가
  서식    종류마다 정한 큰 제목 차례·기호·말끝·"끝."
  개인정보 전화번호·이메일
알림(흠은 아님): 지시+자료+답이 3,200자(2,048토큰 어림)를 넘음
"""
import collections, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 모델준비_말투검사 import 어긋난끝  # noqa: E402
from 모델준비_쓰기자료 import 자료집, 시험곳  # noqa: E402
from 모델준비_지문검사 import 검사, 눌림, 수들  # noqa: E402

종류표 = {
    "사업계획 초안": ("계획", ["추진 목적", "추진 근거", "사업 개요", "세부 추진계획", "확인이 필요한 사항"]),
    "결과보고": ("결과", ["추진 목적", "개요", "세부내용", "시사점", "향후계획"]),
    "민원 답변": ("민원", None),
    "조례·규칙 검토 의견": ("검토", ["검토 개요", "관련 규정", "검토 내용", "검토 의견", "확인이 필요한 사항"]),
}
열쇠 = ["id", "종류", "지시", "자료", "답", "꼭있을사실", "갈래", "이용조건", "만든이", "검증"]
로마 = "ⅠⅡⅢⅣⅤ"
줄머리 = re.compile(r"^\s*(□|○|-|→|※|\|)")
조항말 = re.compile(r"제(\d+)조(?:의(\d+))?(?:\s?제(\d+)항)?")


def 서식(종, 답):
    흠 = []
    줄들 = [x for x in 답.split("\n") if x.strip()]
    if 종 == "민원 답변":
        if not 줄들[0].startswith("안녕하십니까"):
            흠.append('첫 줄이 "안녕하십니까"로 시작하지 않음')
        if not 줄들[-1].startswith("감사합니다"):
            흠.append('마지막 줄이 "감사합니다."가 아님')
        if re.search(r"[ⅠⅡⅢⅣⅤ□○※→]", 답):
            흠.append("민원 답변에 보고서 기호")
        본 = re.sub(r"(?m)^\d+\. ", "", 답).replace("\n", " ").replace("안녕하십니까.", "", 1)
        흠 += [f"말끝: …{x}" for x in 어긋난끝(본)]
        return 흠
    제목 = 종류표[종][1]
    나온 = [(x.strip()[0], x.strip()[1:].strip(" .")) for x in 줄들 if x.strip()[0] in 로마]
    if 나온 != list(zip(로마, 제목)):
        흠.append(f"큰 제목이 다름: {나온}")
    if 줄들[0].strip()[0] in 로마 or 줄머리.match(줄들[0]):
        흠.append("첫 줄에 문서 제목이 없음")
    if not 답.rstrip().endswith("끝."):
        흠.append('마지막이 "끝."이 아님')
    for x in 줄들[1:]:
        y = x.strip()
        if y[0] in 로마 or y == "끝.":
            continue
        if not 줄머리.match(x):
            흠.append(f"기호 없는 줄: {y[:30]}")
            continue
        if y[0] == "|":
            continue
        본 = re.sub(r"(\s*\([^()]*\)|\s*끝\.)+$", "", y).rstrip()
        if re.search(r"(니다|한다|이다|된다|있다|없다|하다|않다|(?<!필)요)\.?$", 본):
            흠.append(f"개조식이 아님: …{본[-20:]}")
    if 종 in ("결과보고", "사업계획 초안"):
        가운데 = 답.split(제목[2 if 종 == "결과보고" else 3], 1)[-1].split(로마[3 if 종 == "결과보고" else 4])[0]
        if "□" not in 가운데:
            흠.append(f"'{제목[2 if 종 == '결과보고' else 3]}'에 □ 가 없음")
    if "○" not in 답 or not re.search(r"(?m)^\s*- ", 답):
        흠.append("○ 나 - 기호가 없음")
    return 흠


def 한줄(집, 지역, o):
    흠, 알림 = [], []
    if list(o) != 열쇠:
        흠.append(f"열쇠가 다름: {list(o)}")
        return 흠, 알림
    if o["종류"] not in 종류표 or not re.fullmatch(rf"쓰기-{종류표[o['종류']][0]}-\d{{6}}", o["id"]) or o["갈래"] != "쓰기":
        흠.append("id·종류·갈래가 맞지 않음")
        return 흠, 알림
    if not 4 <= len(o["꼭있을사실"]) <= 8:
        흠.append(f"꼭있을사실이 {len(o['꼭있을사실'])}개(4~8개)")
    for g in o["자료"]:
        if sorted(g) != sorted(["출처", "위치", "주소", "글"]):
            흠.append(f"자료 열쇠: {list(g)}")
            continue
        m = re.search(r"ordinSeq=(\d+)", g["주소"])
        이름 = m.group(1) if m else re.sub(r"\(시행 [\d-]+\)$", "", g["출처"])
        try:
            if m or 이름 in 집.법:
                원 = 집.조문(이름, [g["위치"]])[0]
            elif "인구통계" in 이름:
                원 = 집.인구(g["위치"].split(" 시군구 줄")[0].split("·"))[0]
            else:
                원 = None  # 학습 통계 표는 아래에서 글로 찾는다
                if g["글"] not in 집.통계글():
                    흠.append(f"통계 표가 학습 통계에 없음: {g['위치'][:40]}")
            if 원 and 원 != {k: g[k] for k in 원}:
                흠.append(f"자료 글이 원문과 다름: {g['출처']} {g['위치']}")
        except SystemExit as e:
            흠.append(f"자료를 못 꺼냄: {e}")
    자료글 = "\n".join(f"[{g['출처']}] {g['위치']}\n{g['글']}" for g in o["자료"])
    아는 = 자료글 + "\n" + o["지시"]
    답 = o["답"]
    답수 = re.sub(r"(?m)^\s*\d+\. ", "", 답)
    for v in dict.fromkeys(수들(답수)):
        if v not in set(수들(아는)):
            흠.append(f"자료에 없는 수: {v}")
    _, 이름없, _, _ = 검사(답, 자료글, o["지시"], "쓰기", 지역)
    큰제목 = {눌림(x) for v in 종류표.values() if v[1] for x in v[1]}
    흠 += [f"자료에 없는 이름: {x}" for x in 이름없 if 눌림(x) not in 큰제목]
    있는조 = {m.groups()[:2] for m in 조항말.finditer(아는)}
    for m in 조항말.finditer(답):
        if m.groups()[:2] not in 있는조:
            흠.append(f"자료에 없는 조: {m.group(0)}")
    for s in o["꼭있을사실"]:
        for v in 수들(s):
            if v not in 수들(답수):
                흠.append(f"꼭있을사실의 수가 답에 없음: {s[:40]}")
                break
            if v not in 수들(아는):
                흠.append(f"꼭있을사실의 수가 자료에 없음: {s[:40]}")
                break
    흠 += 서식(o["종류"], 답)
    if re.search(r"(?<!\d)0\d{1,2}[-)·. ]\s?\d{3,4}[-. ]\d{4}(?!\d)|[\w.]+@[\w.]+", 답 + o["지시"] + 자료글):
        흠.append("전화번호나 이메일이 있음")
    길이 = len(o["지시"]) + len(자료글) + len(답)
    if 길이 > 3200:
        알림.append(f"길이 {길이}자(2,048토큰 어림 3,200자를 넘음)")
    return 흠, 알림


def main():
    집 = 자료집(sys.argv[1])
    담, 온 = [None], collections.Counter()

    def 통계글():
        if 담[0] is None:
            import glob
            담[0] = set()
            뿌 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            for f in glob.glob(os.path.join(뿌, "모델준비", "학습", "통계-*.jsonl")):
                if "인구" not in f:
                    담[0] |= {집.통계(json.loads(l)["id"])[0][0]["글"] for l in open(f, encoding="utf-8")}
        return 담[0]

    집.통계글 = 통계글
    지역 = {x for r in 집.자치.values() for x in (r["광역"], r["기초"]) if x and not x.startswith("_") and len(x) >= 2}
    나쁨, 본것 = 0, collections.Counter()
    for f in sys.argv[2:]:
        for 줄 in open(f, encoding="utf-8"):
            if not 줄.strip():
                continue
            o = json.loads(줄)
            흠, 알림 = 한줄(집, 지역, o)
            본것[o["id"]] += 1
            if 본것[o["id"]] > 1:
                흠.append("id 가 겹침")
            온[o["종류"]] += 1
            나쁨 += bool(흠)
            for x in 흠:
                print(o["id"], "흠", x, sep="\t")
            for x in 알림:
                print(o["id"], "알림", x, sep="\t")
    print("본 것", dict(온), "· 흠 있는 쌍", 나쁨)
    sys.exit(bool(나쁨))


if __name__ == "__main__":
    main()
