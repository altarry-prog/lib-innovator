#!/usr/bin/env python3
"""P112 문지기. 정의는 출품/시연/문화-빈자리-미리-알림/시험.md 2~5절.
곳 이름·주소는 찍지 않는다. 쓰는 법: python3 code/P112_문지기.py [gov-lib-data 경로]"""
import csv, hashlib, math, re, sys
from collections import Counter, defaultdict

뿌리 = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gov-lib-data"
앞날, 뒷날 = "2023-12-31", "2025-12-31"
자료 = {"영화관": "localdata-movie_theaters", "공연장": "localdata-performance_halls"}
지번꼴 = re.compile(r"(\S+)\s+(산\s*)?(\d+)(?:-(\d+))?")


def 열쇠(줄):
    글 = 줄["LOTNO_ADDR"].strip()
    m = 지번꼴.search(글)
    if not m:
        return 줄["OPN_ATMY_GRP_CD"], re.sub(r"\s", "", 글)
    부 = int(m[4] or 0)
    return 줄["OPN_ATMY_GRP_CD"], f"{m[1]} {'산' if m[2] else ''}{int(m[3])}" + (f"-{부}" if 부 else "")


def 열림(줄, 날):
    if 줄["LCPMT_YMD"] > 날:
        return False
    닫은날 = 줄["CLSBIZ_YMD"]
    return 닫은날 > 날 if 닫은날 else True   # 폐업일 빈 줄은 01·02 만 남아 있음


def 마지막(곳들):
    return {s for s, n in Counter(k[0] for k in 곳들).items() if n == 1}


def 세기(종류, 줄들, 짧게=False):
    묶음 = defaultdict(list)
    for z in 줄들:
        묶음[열쇠(z)].append(z)
    후보 = {k: [z for z in v if 열림(z, 앞날)] for k, v in 묶음.items()}
    후보 = {k: v for k, v in 후보.items() if v}
    뒤 = {k for k, v in 묶음.items() if any(열림(z, 뒷날) for z in v)}
    정답 = {k for k in 후보 if k not in 뒤}
    기저 = len(정답) / len(후보)
    print(f"[{종류}] 후보 {len(후보)}곳({sum(map(len, 후보.values()))}줄), 닫음 {len(정답)}곳, 기저 {기저:.2%}")
    if 짧게:
        return len(정답)
    시군구수 = Counter(k[0] for k in 후보)

    def 이른날(k):
        return int(min(z["LCPMT_YMD"] for z in 후보[k]).replace("-", ""))

    def 크기(k):
        if 종류 == "영화관":
            return len(후보[k])
        return sum(float(z["FCLT_SCL"] or 0) for z in 후보[k]) or math.inf

    방법 = {"오래된 순": 이른날, "새로 연 순": lambda k: -이른날(k), "작은 순": 크기,
          "시군구에 많은 순": lambda k: -시군구수[k[0]]}
    동점 = lambda k: hashlib.sha256(f"P112|{종류}|{k[0]} {k[1]}".encode()).hexdigest()
    짚는수 = math.ceil(len(후보) * 0.1)
    몫 = {}
    for 이름, 식 in 방법.items():
        차례 = sorted(후보, key=lambda k: (식(k), 동점(k)))
        맞음 = sum(k in 정답 for k in 차례[:짚는수])
        몫[이름] = 맞음 / 짚는수
        끝값 = 식(차례[짚는수 - 1])                      # 곁들임: 동점을 고루 나눈 기댓값
        앞 = [k for k in 후보 if 식(k) < 끝값]
        같 = [k for k in 후보 if 식(k) == 끝값]
        기대 = (sum(k in 정답 for k in 앞) + (짚는수 - len(앞)) * sum(k in 정답 for k in 같) / len(같)) / 짚는수
        print(f"  {이름}: {맞음}/{짚는수} = {몫[이름]:.2%} (동점 고루 {기대:.2%})")
    으뜸 = max(몫, key=몫.get)
    틈 = 몫[으뜸] - 기저
    print(f"  문지기1(닫음 100곳 이상): {'넘음' if len(정답) >= 100 else '걸림'}")
    print(f"  문지기2({으뜸} - 기저 = {틈 * 100:.2f}%p, 5 이상): {'넘음' if 틈 >= 0.05 else '걸림'}")
    앞끝, 뒤끝 = 마지막(후보), 마지막(뒤)
    뒤시군구 = {k[0] for k in 뒤}
    print(f"  열린 곳 있는 시군구: {앞날} {len(시군구수)} / {뒷날} {len(뒤시군구)}")
    print(f"  마지막 한 곳인 시군구: {앞날} {len(앞끝)} / {뒷날} {len(뒤끝)}")
    print(f"  {앞날} 에 한 곳뿐이던 시군구 중 {뒷날} 에 하나도 없는 곳: {len(앞끝 - 뒤시군구)}")
    return len(정답)


합 = 0
for 종류, 폴더 in 자료.items():
    전체 = list(csv.DictReader(open(f"{뿌리}/data/{폴더}/list.csv", encoding="utf-8-sig")))
    쓸 = [z for z in 전체 if z["SALS_STTS_CD"] != "05"
         and (z["SALS_STTS_CD"] in ("01", "02") or z["CLSBIZ_YMD"])]
    print(f"{종류}: {len(전체)}줄, 뺀 줄 {len(전체) - len(쓸)}, 지번 못 읽은 줄 {sum(not 지번꼴.search(z['LOTNO_ADDR']) for z in 쓸)}")
    합 += 세기(종류, 쓸)
    print("  곁들임 — 직권말소 줄을 뺀 수:", end=" ")
    세기(종류, [z for z in 쓸 if z["DTL_SALS_STTS_NM"] != "직권말소"], 짧게=True)
print("둘을 더한 닫음(판정에 안 씀):", 합)
