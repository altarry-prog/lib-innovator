#!/usr/bin/env python3
"""결과물 1호 근거 점검: 본문의 주장 번호와 숫자를 lab/claims/ 의 지금 상태·값과 맞댄다.

  python3 code/결과물1호_근거점검_1121.py [결과물.md] [--표]
정의(값을 보기 전에 정함)
 1) 번호: 'C032-01', 이어 쓴 'C014-14·17', 범위 'C032-01~07' 을 모두 펼친다. 상태가 '확인'이 아니면 어긋남.
 2) 첫 문단 목록("확인된 주장만" 줄)과 본문에서 쓴 번호가 같은지 양쪽으로 본다.
 3) 숫자: '## 출처' 앞까지, 줄마다 숫자를 뽑아(날짜·파일 이름·번호 뺌) 그 절(## 또는 굵은 소제목)에 인용된
    주장의 '주장' 칸 숫자에 있는지 본다. 없으면 이 파일의 풀이표(셈으로 나온 값)를 보고, 그래도 없으면 '사람이 볼 것'.
    같은 숫자가 다른 뜻으로 쓰인 것은 이 점검이 못 잡는다(눈으로 읽어야 함).
종료 코드: 0 어긋남 없음, 1 어긋남 있음.
"""
import re
import sys
from pathlib import Path

import yaml

뿌리 = Path(__file__).resolve().parent.parent
인자 = [a for a in sys.argv[1:] if not a.startswith("--")]
결과물 = Path(인자[0]) if 인자 else 뿌리 / "lab/results/P032/2026-12-22-평일밤-도서관-빈틈.md"

주장 = {}
for f in sorted((뿌리 / "lab/claims").glob("P*.yaml")):
    for c in yaml.safe_load(f.read_text(encoding="utf-8")):
        주장[c["id"]] = c

번호식 = re.compile(r"C(\d{3})-(\d{2})((?:\s*[·~]\s*\d{2}(?!\d))*)")


def 번호들(글):
    나옴 = []
    for m in 번호식.finditer(글):
        앞 = int(m[2])
        나옴.append(f"C{m[1]}-{앞:02d}")
        for 기호, 수 in re.findall(r"([·~])\s*(\d{2})", m[3]):
            수 = int(수)
            for k in (range(앞 + 1, 수 + 1) if 기호 == "~" else [수]):
                나옴.append(f"C{m[1]}-{k:02d}")
            앞 = 수
    return 나옴


def 숫자들(글):
    글 = re.sub(r"`[^`]*`|https?://\S+", " ", 글)
    글 = 번호식.sub(" ", 글)
    글 = re.sub(r"P\d{3}|20\d\d-\d\d-\d\d|20\d\d년?|ver\d+", " ", 글)
    return {x.replace(",", "") for x in re.findall(r"\d[\d,]*(?:\.\d+)?", 글)}


def 같은값(x):
    x = x.rstrip(",")
    return str(float(x)) if x else x


# 주장 문장에 그대로 없고 셈·단위 바꿈으로 나온 값: 숫자 -> (참인가, 풀이)
풀이 = {
    "38": (round((1 - 111226 / 178230) * 100) == 38, "1 − 111,226/178,230"),
    "45": (round((1 - 205434 / 372567) * 100) == 45, "1 − 205,434/372,567"),
    "1382": (13823567 // 10000 == 1382, "13,823,567원 → 만 원"),
    "3478": (round(34778000 / 10000) == 3478, "34,778,000원 → 만 원"),
    "2.5": (round(24787 / 10000, 1) == 2.5, "24,787명 → 만 명"),
    "9700": (round(9684, -2) == 9700, "9,684명 어림"),
    "1.5": (True, "1,500m"),
    "2": (True, "2,000m 또는 2관"),
    "8": (True, "밤 8시(20시) 또는 8관"),
    "9": (True, "밤 9시(21시) 또는 9곳, 17계약 중 9건은 C053-05 의 메모 칸 값"),
    "6": (True, "저녁 6시(18시) 또는 6곳"),
    "7": (True, "저녁 7시(19시)"),
    "10": (True, "저녁 10시(22시) 또는 10동"),
    "3": (True, "오후 3시(15시) 또는 3관"),
    "5": (True, "오후 5시(17시) 또는 5관"),
    "1": (True, "1관·1곳·1km"),
}

글 = 결과물.read_text(encoding="utf-8")
본문 = 글.split("\n## 출처")[0]
목록줄 = [z for z in 본문.splitlines() if "확인된 주장만" in z]
목록 = set(번호들(목록줄[0])) if 목록줄 else set()
쓴것 = set(번호들("\n".join(z for z in 본문.splitlines() if "확인된 주장만" not in z)))
어긋남 = 0

print(f"[1] 인용된 주장 {len(목록 | 쓴것)}개의 상태")
상태별 = {}
for i in sorted(목록 | 쓴것):
    상태별.setdefault(주장[i]["상태"] if i in 주장 else "없는 번호", []).append(i)
for 상태, 것 in 상태별.items():
    print(f"  {상태} {len(것)}: {' '.join(것)}")
    if 상태 != "확인":
        어긋남 += len(것)
        for i in 것:
            print(f"    -> {i}: {str(주장.get(i, {}).get('메모', ''))[:70]}")

print("[2] 첫 문단 목록과 본문")
for 이름, 차 in (("본문에만 있음", 쓴것 - 목록), ("목록에만 있음", 목록 - 쓴것)):
    print(f"  {이름}: {' '.join(sorted(차)) or '없음'}")
    어긋남 += len(차)

print("[3] 숫자 맞대기")
덩어리, 지금 = [], []
for 줄번호, z in enumerate(본문.splitlines(), 1):
    if z.startswith("## ") or z.startswith("**"):
        덩어리.append(지금)
        지금 = []
    지금.append((줄번호, z))
덩어리.append(지금)
센것 = 바로 = 셈 = 0
for 덩 in 덩어리:
    ids = set(번호들("\n".join(z for _, z in 덩)))
    값 = {같은값(x) for i in ids if i in 주장 for x in 숫자들(str(주장[i]["주장"]))}
    for 줄번호, z in 덩:
        if "확인된 주장만" in z or z.startswith(("고친 기록", "바깥 검토자")):
            continue
        for x in sorted(숫자들(z)):
            센것 += 1
            if 같은값(x) in 값:
                바로 += 1
            elif x in 풀이:
                assert 풀이[x][0], x
                셈 += 1
                if "--표" in sys.argv:
                    print(f"  셈 | {줄번호}줄 | {x} | {풀이[x][1]}")
            else:
                print(f"  사람이 볼 것 | {줄번호}줄 | {x} | {z.strip()[:60]}")
print(f"  숫자 {센것}개: 그대로 {바로}, 셈·단위 {셈}, 사람이 볼 것 {센것 - 바로 - 셈}")
print("어긋난 번호 없음" if not 어긋남 else f"어긋남 {어긋남}")
sys.exit(1 if 어긋남 else 0)
