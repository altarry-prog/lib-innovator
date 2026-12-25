#!/usr/bin/env python3
"""학습 답의 말투가 모두 "~합니다"인지 센다 (사용자 결정 2026-12-26).

쓰는 법: python3 code/모델준비_말투검사.py [파일 …]
  파일을 안 주면 모델준비/학습/*.jsonl 을 본다. lib-model-data 의 학습 파일도 같은 방법으로 준다.
맞는 꼴: 따옴표 밖의 문장 끝이 "…니다"(괄호 풀이가 뒤에 붙어도 됨).
허용하는 짧은 말: "네.", "아니요.", "근거 자료에 없음."
어긋난 답이 하나라도 있으면 종료값 1. 답 글은 찍지 않고 id 와 문장 끝 몇 글자만 찍는다.
"""
import glob, json, os, re, sys

여는, 닫는 = "‘“「『《〈", "’”」』》〉"
짧은말 = re.compile(r"(^|[.!?]\s+)(네|아니요|아닙니다|근거 자료에 없음)$")
문장끝 = re.compile(r"(?<!\d)[.!?](?=\s|$)|(?<=\d)[.!?](?=\s+\D|$)")


def 문장들(글):
    """(문장 끝 자리, 그 앞까지의 글) 목록. 숫자 사이 점(3.5)과 '1. ' 같은 번호는 세지 않는다."""
    나온 = []
    for m in 문장끝.finditer(글):
        앞 = 글[: m.start()]
        깊이 = sum(앞.count(a) for a in 여는) - sum(앞.count(b) for b in 닫는)
        if 깊이 > 0 or 앞.count('"') % 2:
            continue
        if re.search(r"(^|\s)\d{1,2}$|\d{4}\.\s?\d{1,2}\.\s?\d{1,2}$", 앞):  # 번호 "1. ", 날짜 "2026. 10. 6."
            continue
        나온.append((m.start(), 앞))
    return 나온


def 어긋난끝(글):
    어긋남 = []
    끝들 = 문장들(글)
    for _, 앞 in 끝들:
        본 = 앞
        while 본.endswith(")") and re.search(r"\([^()]*\)$", 본):
            본 = re.sub(r"\s*\([^()]*\)$", "", 본)
        if 본.endswith("니다") and not 본.endswith("아니다"):
            continue
        if 짧은말.search(본):
            continue
        어긋남.append(앞[-20:])
    if not 끝들 or 끝들[-1][0] != len(글.rstrip()) - 1:
        if not re.search(r"니다[.!?]?[\"'”’)]*$", 글.rstrip()):
            어긋남.append(글.rstrip()[-20:])
    # 문장 끝에 붙은 괄호 풀이가 문장이면 그것도 "~니다" (문장 가운데 조문을 옮긴 괄호는 그대로 둔다)
    for m in re.finditer(r"\s(\S*다)\)(?=[.!?](\s|$))", 글):
        if not m.group(1).endswith("니다"):
            어긋남.append("(" + m.group(1)[-12:] + ")")
    return 어긋남


def main(파일들):
    if not 파일들:
        뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        파일들 = sorted(glob.glob(os.path.join(뿌리, "모델준비", "학습", "*.jsonl")))
    모두 = 맞음 = 0
    for f in 파일들:
        for 줄 in open(f, encoding="utf-8"):
            if not 줄.strip():
                continue
            o = json.loads(줄)
            모두 += 1
            어 = 어긋난끝(o["답"])
            if 어:
                print(f"{os.path.basename(f)}\t{o['id']}\t{어}")
            else:
                맞음 += 1
    print(f"답 {모두}개 가운데 '~합니다' {맞음}개 ({맞음 / 모두 * 100 if 모두 else 0:.1f}%), 어긋남 {모두 - 맞음}개")
    return 0 if 맞음 == 모두 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
