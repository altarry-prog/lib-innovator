#!/usr/bin/env python3
"""학습 묶음에 근거 지문을 붙인 묶음을 따로 만든다 (사용자 결정 2026-12-26, 2단계).

  python3 code/모델준비_지문붙이기.py <gov-lib-data 경로>            # 만들고 센다
  python3 code/모델준비_지문붙이기.py <gov-lib-data 경로> --보기만    # 쓰지 않고 센다

읽는 것: 모델준비/학습/*.jsonl (고치지 않는다), 모델준비/대기/검증/*조문발췌*.jsonl, gov-lib-data 의 법령·자치법규 원문
만드는 것: 모델준비/학습-지문/<같은 이름>.jsonl — 원래 줄 그대로에 "지문"·"지문범위" 두 칸을 더한 것
          모델준비/학습-지문/빠진것.csv — 검사를 못 넘은 줄(id 와 까닭), 모델준비/학습-지문/요약.json
지문을 잡는 차례(앞에서 검사를 넘으면 거기서 멈춘다):
  조항    근거 칸이 가리키는 조·항. 발췌 자리가 이미 옮긴 조문 글이 원문에 그대로 있으면 그 글이 든 줄도 함께("조항+발췌")
  조      그 조 전체
  넓힘    그 조가 부르는 같은 법규의 조와 앞뒤 조까지
  관련조  같은 법규에서 물음·답과 낱말이 겹치는 조(길이 상한까지) — "전체"를 근거로 댄 답은 짧으면 "전체", 길면 이것
  긴지문  "근거 자료에 없음" 쌍은 지문이 길어서 길이만 보고 없음을 맞힐 수 있다. 그래서 없음의 맞짝과, 답이 있는 줄 여덟에 하나(id 로 정함)는
          그 조에 같은 법규의 관련 조를 상한까지 보태 길게 붙인다
  물음안표 통계 묶음은 물음에 실린 표가 근거다
나눔은 원래 줄을 따른다 — 나라 법령의 시험 쪽 조는 넓힘·관련조에 넣지 않는다.
기계 검사는 모델준비_지문검사.py. 원문이 바뀌어 못 찾으면 전에 만든 지문을 그대로 쓴다.
"""
import collections
import csv
import glob
import json
import os
import re
import subprocess
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 모델준비_지문검사 import 검사, 눌림, 원문자  # noqa: E402

뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
길이상한 = 2500  # 글자. 지문+물음+답이 2,048토큰 안에 들도록(어림 1토큰 1.6자)
항머리 = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳㉑㉒㉓㉔㉕"


class 법규:
    """원문 하나를 조·별표로 가른다."""

    def __init__(self, 글, 자치):
        글 = 글.replace("\r", "")
        if 글.startswith("---"):
            글 = 글.split("\n---", 1)[1].split("\n", 1)[1]
        글 = 글.replace("&lt;", "<").replace("&gt;", ">")
        self.조, self.별표, self.차례 = {}, {}, []
        self.시험조 = set()
        머리 = re.compile(r"^(?:#{2,6} |(?=제\d+조(?:의\d+)?\s?[(（]))제(\d+)조(?:의(\d+))?") if 자치 else re.compile(r"^(?:#+ )?제(\d+)조(?:의(\d+))?\s?(?=\(|삭제)")
        지금 = None
        부칙 = False
        for 줄 in 글.split("\n"):
            if re.match(r"^#+ .*(부\s*칙|제개정이유|개정문)", 줄) or re.match(r"^부\s*칙\s*[<(]", 줄):
                부칙, 지금 = True, None
            m2 = re.match(r"^#+ \[?별표\s*(\d+)?(?:의(\d+))?", 줄)
            if m2:
                지금 = ("별표", int(m2.group(1) or 1), int(m2.group(2) or 0))
                부칙 = False
                if 지금 not in self.별표:
                    self.별표[지금] = []
                self.별표[지금].append(re.sub(r"^#+ ", "", 줄))
                continue
            m = None if 부칙 else 머리.match(줄)
            if m:
                k = (int(m.group(1)), int(m.group(2) or 0))
                if k in self.조:  # 같은 조 번호가 또 나오면(시행 전 판 등) 이어 붙인다
                    지금 = k
                else:
                    self.조[k] = []
                    self.차례.append(k)
                    지금 = k
                self.조[k].append(re.sub(r"^#+ ", "", 줄))
                continue
            if re.match(r"^#+ |^```", 줄) or re.match(r"^제\d+(장|절|관)", 줄):
                지금 = None
                continue
            m3 = re.match(r"^■ .*\[별표\s*(\d+)의(\d+)\]", 줄)
            if m3 and 지금 and 지금[0] == "별표" and 지금[2] == 0:  # 제목에는 '별표 1' 로만 적히고 첫 줄에 '별표 1의2' 로 적힌 것
                제목 = self.별표[지금].pop()
                지금 = ("별표", int(m3.group(1)), int(m3.group(2)))
                self.별표[지금] = [제목.replace(f"별표 {지금[1]} ", f"별표 {지금[1]}의{지금[2]} ")]
            if 지금 is None or 부칙 or not 줄.strip():
                continue
            (self.별표 if 지금[0] == "별표" else self.조)[지금].append(줄.strip())

    def 조글(self, k, 항들=None):
        줄들 = self.조[k]
        if not 항들:
            return "\n".join(줄들)
        묶음 = self.항묶음(k)
        if not any(h in 묶음 for h in 항들):
            return "\n".join(줄들)
        머리줄 = 줄들[0]
        if 묶음["머리끝"] is not None:  # 법령은 '제3조(정의) ① …' 처럼 머리와 첫 항이 한 줄이다
            머리줄 = 머리줄[: 묶음["머리끝"]].rstrip()
        return "\n".join([머리줄] + [x for h in sorted(set(항들)) if h in 묶음 for x in 묶음[h]])

    def 부르는항(self, k, 항들):
        """고른 항이 '제1항제3호에 해당하는' 처럼 같은 조의 다른 항을 부르면 그 항도 넣는다."""
        if not 항들:
            return 항들
        묶음 = self.항묶음(k)
        더 = set(항들)
        for h in 항들:
            for m in re.finditer(r"(?<!조)(?<!조의\d)제(\d+)항", "\n".join(묶음.get(h, []))):
                if int(m.group(1)) in 묶음:
                    더.add(int(m.group(1)))
        return 더

    def 항묶음(self, k):
        묶음, 지금 = {"머리끝": None}, None
        for i, 줄 in enumerate(self.조[k]):
            if i == 0:
                m = re.search(r"[①②]", 줄)
                if m:
                    묶음["머리끝"] = m.start()
                    줄 = 줄[m.start() :]
                else:
                    continue
            if 줄[0] in 항머리:
                지금 = 항머리.index(줄[0]) + 1
                묶음.setdefault(지금, [])
            if 지금:
                묶음[지금].append(줄)
        return 묶음


def 위치풀기(위치):
    """'제3조제1항·제2항, 별표 1 제2호' → [(조, 가지, {항…})], [별표], 전체인가"""
    글 = re.sub(r"\((?!제\d+조~)[^)]*관련\)", "", 위치)
    조들, 별표들 = [], []
    전체 = "전체" in 글
    for m in re.finditer(r"별표\s*(\d+)?(?:의(\d+))?", 글):
        별표들.append(("별표", int(m.group(1) or 1), int(m.group(2) or 0)))
    글 = re.sub(r"별(표|지)[^,]*", "", 글)
    토막 = list(re.finditer(r"제(\d+)조(?:의(\d+))?", 글))
    for i, m in enumerate(토막):
        끝 = 토막[i + 1].start() if i + 1 < len(토막) else len(글)
        속 = 글[m.end() : 끝]
        항들 = {int(x) for x in re.findall(r"제(\d+)항", 속)}
        범 = re.search(r"제(\d+)항(?:부터\s*|\s*[~∼-]\s*)제(\d+)항", 속)
        if 범:
            항들 |= set(range(int(범.group(1)), int(범.group(2)) + 1))
        조들.append((int(m.group(1)), int(m.group(2) or 0), 항들))
        if i and re.search(r"[~∼]\s*$|부터\s*$", 글[토막[i - 1].end() : m.start()]):
            전체 = True if 전체 else 전체
            for n in range(조들[-2][0] + 1, int(m.group(1))):
                조들.append((n, 0, set()))
    return 조들, 별표들, 전체


낱말 = re.compile(r"[가-힣]{2,}")
버릴 = {"조례", "규칙", "어떻게", "무엇", "있나요", "있습니다", "합니다", "도서관", "근거", "자료에", "없음", "하나요", "되나요", "따르면", "경우", "정한", "적혀", "않습니다", "없습니다", "조항이"}


def 뿌리말(글):
    return {w[:2] for w in 낱말.findall(글)} | {w[:3] for w in 낱말.findall(글) if len(w) >= 3} - 버릴


def 관련조(법, 질문답, 꼭, 상한):
    """물음·답과 낱말이 겹치는 조를 상한까지 고른다(원문 차례대로)."""
    q = 뿌리말(질문답)
    점 = []
    for k in 법.차례:
        글 = 법.조글(k)
        if k in 법.시험조 and k not in 꼭 or re.search(r"^제\d+조(의\d+)?\s*\(?삭제", 글) or len(글) < 15:
            continue
        w = 뿌리말(글)
        점.append((k in 꼭, len(q & w) / (len(w) ** 0.5 + 3), k))
    점.sort(key=lambda t: (-t[0], -t[1], t[2]))
    고른, 합 = [], 0
    for _, p, k in 점:
        n = len(법.조글(k)) + 1
        if 합 + n > 상한 and 고른:
            continue
        고른.append(k)
        합 += n
    return [k for k in 법.차례 if k in 고른]


def main():
    인자 = [a for a in sys.argv[1:] if not a.startswith("--")]
    보기만 = "--보기만" in sys.argv
    자료 = os.path.join(인자[0], "data")
    자치색인 = {}
    지역 = set()
    for r in csv.DictReader(open(os.path.join(자료, "ordinance", "index.csv"), encoding="utf-8-sig")):
        자치색인[r["자치법규일련번호"]] = os.path.join(자료, "ordinance", "text", r["경로"] + ".md")
        지역 |= {r["광역"], r["기초"]}
    지역 = {z for z in 지역 if len(z) >= 3 and not z.startswith("_")}
    법색인 = {}
    for d, _, fs in os.walk(os.path.join(자료, "law")):
        for f in fs:
            m = re.match(r"\d+_(\d+)\.md$", f)
            if m:
                법색인[m.group(1)] = os.path.join(d, f)
    나눔 = json.load(open(os.path.join(뿌리, "모델준비", "나눔.json"), encoding="utf-8"))
    커밋 = subprocess.run(["git", "-C", 인자[0], "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()

    발췌 = {}
    for f in sorted(glob.glob(os.path.join(뿌리, "모델준비", "대기", "검증", "*조문발췌*.jsonl"))):
        for 줄 in open(f, encoding="utf-8"):
            try:
                o = json.loads(줄)
            except ValueError:
                continue
            if o.get("id") and o.get("발췌") and "해당 내용 없음" not in o["발췌"] and o.get("위치맞음", True):
                발췌[o["id"]] = o["발췌"]

    연것 = {}

    def 열기(g):
        m = re.search(r"(ordinSeq|lsiSeq)=(\d+)", g.get("주소", ""))
        if not m:
            return None
        p = (자치색인 if m.group(1) == "ordinSeq" else 법색인).get(m.group(2))
        if not p or not os.path.exists(p):
            return None
        if p not in 연것:
            연것[p] = 법규(open(p, encoding="utf-8").read(), m.group(1) == "ordinSeq")
            if m.group(1) == "lsiSeq":  # 나라 법령의 시험 쪽 조(짝수 조·법령 1판이 쓴 조)는 넓힐 때 넣지 않는다
                일판 = set(나눔["법령_1판이_쓴_조"].get(os.path.basename(os.path.dirname(p)), []))
                연것[p].시험조 = {k for k in 연것[p].차례 if k[0] % 2 == 0 or k[0] in 일판}
        return 연것[p]

    낼곳 = os.path.join(뿌리, "모델준비", "학습-지문")
    전것 = {}
    for f in glob.glob(os.path.join(낼곳, "*.jsonl")):
        for 줄 in open(f, encoding="utf-8"):
            o = json.loads(줄)
            전것[o["id"]] = o

    def 엮기(조각들):
        """[(출처, [글…])] → 지문 글"""
        return "\n\n".join(f"[{출처}]\n" + "\n".join(글들) for 출처, 글들 in 조각들)

    빠짐, 범위수, 긴 = [], collections.Counter(), 0
    갈래수, 갈래통과 = collections.Counter(), collections.Counter()
    물음온, 셈온 = 0, 0
    결과 = {}
    맞짝들 = {json.loads(줄).get("맞짝") for f in glob.glob(os.path.join(뿌리, "모델준비", "학습", "*.jsonl")) for 줄 in open(f, encoding="utf-8") if 줄.strip()} - {None}
    for f in sorted(glob.glob(os.path.join(뿌리, "모델준비", "학습", "*.jsonl"))):
        이름 = os.path.basename(f)
        결과[이름] = []
        for 줄 in open(f, encoding="utf-8"):
            if not 줄.strip():
                continue
            o = json.loads(줄)
            갈래수[o["갈래"]] += 1
            질, 답 = o["질문"], o["답"]
            후보 = []
            if "|---" in 질.replace(" ", ""):
                끝 = max(m.end() for m in re.finditer(r"^\|.*\|[ \t]*$", 질, re.M))
                후보.append(("물음안표", 질[:끝].strip()))
            else:
                묶 = collections.OrderedDict()
                못엶 = False
                for g in o["근거"]:
                    법 = 열기(g)
                    if 법 is None:
                        못엶 = True
                        continue
                    묶.setdefault((g["출처"], id(법)), [법, [], [], False])
                    조들, 별, 전 = 위치풀기(g["위치"])
                    b = 묶[(g["출처"], id(법))]
                    b[1] += 조들
                    b[2] += 별
                    b[3] = b[3] or 전
                if 못엶:
                    if o["id"] in 전것 and 전것[o["id"]]["답"] == 답:
                        결과[이름].append({**o, "지문": 전것[o["id"]]["지문"], "지문범위": 전것[o["id"]]["지문범위"]})
                        갈래통과[o["갈래"]] += 1
                        범위수["전에 만든 것"] += 1
                    else:
                        빠짐.append((이름, o["id"], o["갈래"], "원문을 못 찾음", ""))
                    continue
                더한, 안잡힌 = [], []

                def 만들기(단계):
                    조각들 = []
                    꾹 = 눌림(발췌.get(o["id"], ""))
                    for (출처, _), (법, 조들, 별, 전) in 묶.items():
                        글들 = []
                        있는, 못잡음 = {}, []
                        for n, 가, 항 in 조들:
                            if (n, 가) in 법.조:
                                있는.setdefault((n, 가), []).append(항)
                            else:
                                못잡음.append(f"제{n}조" + (f"의{가}" if 가 else ""))
                        못잡음 += [f"별표 {b[1]}" + (f"의{b[2]}" if b[2] else "") for b in 별 if b not in 법.별표]
                        if 못잡음 and not 전:
                            안잡힌.extend(x for x in 못잡음 if x not in 안잡힌)
                            return None
                        if 전 and not (단계 == "관련조"):
                            if 단계 != "조항":
                                return None
                            온 = "\n".join(법.조글(k) for k in 법.차례)
                            if len(온) > 길이상한 or 법.시험조:
                                return None
                            글들.append(온)
                        elif 단계 == "조항":
                            for k in 법.차례:
                                if k in 있는:
                                    항 = set().union(*있는[k]) if all(있는[k]) else None
                                    if 항 and 꾹:  # 발췌 자리가 옮긴 글이 든 항도 더한다
                                        for h, 줄들 in 법.항묶음(k).items():
                                            if h != "머리끝" and h not in 항 and any(len(눌림(x)) > 8 and 눌림(x) in 꾹 for x in 줄들):
                                                항.add(h)
                                                더한.append(k)
                                    글들.append(법.조글(k, 법.부르는항(k, 항)))
                                elif 꾹 and any(len(눌림(x)) > 12 and 눌림(x) in 꾹 for x in 법.조[k][1:]):
                                    글들.append(법.조글(k))
                                    더한.append(k)
                        elif 단계 == "조":
                            글들 += [법.조글(k) for k in 법.차례 if k in 있는]
                        elif 단계 == "넓힘":
                            넣 = set(있는)
                            for k in 있는:
                                i = 법.차례.index(k)
                                넣 |= set(법.차례[max(0, i - 1) : i + 2])
                                for m in re.finditer(r"(?<!」 )(?<!」)제(\d+)조(?:의(\d+))?", 법.조글(k)):
                                    넣.add((int(m.group(1)), int(m.group(2) or 0)))
                            글들 += [법.조글(k) for k in 법.차례 if k in 있는 or k in 넣 and k not in 법.시험조]
                        elif 단계 == "관련조":
                            글들 += [법.조글(k) for k in 관련조(법, 질 + " " + 답, set(있는) if not 전 else set(), 길이상한 // max(1, len(묶)))]
                        for b in dict.fromkeys(별):
                            if b in 법.별표:
                                글들.append("\n".join(법.별표[b]))
                        if 글들:
                            조각들.append((출처, 글들))
                    if not 조각들 or len(조각들) < len(묶):
                        return None
                    return 엮기(조각들)

                전체근거 = any(b[3] for b in 묶.values())
                for 단계 in ("조항", "조", "넓힘", "관련조"):
                    if 전체근거 and 단계 in ("조", "넓힘"):
                        continue
                    글 = 만들기(단계)
                    if 글:
                        후보.append(("전체" if 전체근거 and 단계 == "조항" else "조항+발췌" if 단계 == "조항" and 더한 else 단계, 글))
            if not 답.startswith("근거 자료에 없음") and 후보 and 후보[0][0] == "조항" and "관련조" in dict(후보) and (o["id"] in 맞짝들 or zlib.crc32(o["id"].encode()) % 8 == 0):
                후보.insert(0, ("긴지문", dict(후보)["관련조"]))
            처음실패 = None
            for 범위, 글 in 후보:
                수없, 이름없, 물, 셈 = 검사(답, 글, 질, o["갈래"], 지역)
                if not 수없 and not 이름없:
                    결과[이름].append({**o, "지문": 글, "지문범위": 범위})
                    갈래통과[o["갈래"]] += 1
                    범위수[범위] += 1
                    물음온 += bool(물)
                    셈온 += bool(셈)
                    긴 += len(글) + len(질) + len(답) > 2048 * 1.6
                    break
                처음실패 = (수없, 이름없)
            else:
                if not 후보:
                    빠짐.append((이름, o["id"], o["갈래"], "지문을 못 잡음", " · ".join(안잡힌) or " / ".join(g["위치"] for g in o["근거"])))
                else:
                    수없, 이름없 = 처음실패
                    빠짐.append((이름, o["id"], o["갈래"], "수가 지문에 없음" if 수없 and not 이름없 else "이름이 지문에 없음" if 이름없 and not 수없 else "수와 이름이 지문에 없음",
                                " · ".join(수없 + 이름없)))
    모두, 통과 = sum(갈래수.values()), sum(갈래통과.values())
    요약 = {"만든 날": __import__("datetime").datetime.now(__import__("datetime").timezone(__import__("datetime").timedelta(hours=9))).strftime("%Y-%m-%d %H:%M"),
          "gov-lib-data": 커밋, "학습 줄": 모두, "지문 붙음": 통과, "몫(%)": round(통과 / 모두 * 100, 1),
          "갈래별": {k: [갈래통과[k], 갈래수[k]] for k in 갈래수}, "지문 범위별": dict(범위수.most_common()),
          "빠진 까닭": dict(collections.Counter(b[3] for b in 빠짐)), "물음에서 온 수·이름이 있는 답": 물음온, "셈으로 나온 수가 있는 답": 셈온,
          "2048토큰을 넘을 듯한 줄(1토큰 1.6자 어림)": 긴}
    print(json.dumps(요약, ensure_ascii=False, indent=1))
    if not 보기만:
        os.makedirs(낼곳, exist_ok=True)
        for f in glob.glob(os.path.join(낼곳, "*.jsonl")):
            if os.path.basename(f) not in 결과 and not os.path.basename(f).startswith("빗나간지문"):  # 빗나간 지문 묶음은 다른 코드가 만든다(모델준비_빗나간지문.py)
                os.remove(f)
        for 이름, 줄들 in 결과.items():
            with open(os.path.join(낼곳, 이름), "w", encoding="utf-8") as w:
                w.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in 줄들)
        with open(os.path.join(낼곳, "빠진것.csv"), "w", encoding="utf-8", newline="") as w:
            c = csv.writer(w)
            c.writerow(["파일", "id", "갈래", "까닭", "없는 것"])
            c.writerows(빠짐)
        json.dump(요약, open(os.path.join(낼곳, "요약.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    else:
        for b in 빠짐[: int(os.environ.get("N", "60"))]:
            print(*b, sep="\t")


if __name__ == "__main__":
    main()
