#!/usr/bin/env python3
"""검증원-2 (2026-12-23 13:21): C131-01·02·03, C130-01 을 처음부터 다시 센다.
쓰기: python3 -I code/검증_1223_1321_2.py [유찰|강좌|세답|달력|맞댐]
연구원 스크립트는 보지 않고 주장 문장과 시험.md 의 정의로 씀. 관 이름·주소는 찍지 않는다."""
import csv, glob, gzip, hashlib, io, math, random, re, subprocess, sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
csv.field_size_limit(10**9)
집 = "/home/claude/"; 나 = 집 + "lib-innovator/"
H = lambda s: hashlib.sha256(s.encode()).hexdigest()

def 줄들(길):
    with open(길, encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f))

def 셈(짚음셋, 정답, 번호들):
    갈, 틀, 틀갈, 하나, 셋다 = 0, 0, 0, 0, 0
    for n in 번호들:
        답 = [n in s for s in 짚음셋]; 틀린 = sum(a != 정답[n] for a in 답)
        다름 = len(set(답)) > 1
        갈 += 다름; 틀 += 틀린; 틀갈 += 틀린 * 다름; 하나 += 틀린 > 0; 셋다 += 틀린 == 3
    print(f"칸 {len(번호들)} 정답 {sum(정답.values())} | 갈린 칸 {갈} ({갈/len(번호들):.1%}) | 틀린 답 {틀}, 갈린 칸에 {틀갈} ({틀갈/틀:.1%}) | 하나라도 틀림 {하나}, 셋 다 {셋다} ({셋다/하나:.1%})")

def 유찰():
    길 = 집 + "gov-lib-data/data/g2b_culture/"
    # 공고번호마다 _id 가 가장 작은 줄, 앞 공고를 가리킨 번호는 여기서는 안 쓴다
    첫 = {}
    for f in sorted(glob.glob(길 + "bid*.csv")):
        for r in 줄들(f):
            k = r["bidNtceNo"]
            if k not in 첫 or r["_id"] < 첫[k]["_id"]: 첫[k] = r
    끝 = {}
    for f in sorted(glob.glob(길 + "result*.csv")):
        for r in 줄들(f): 끝[r["bidNtceNo"]] = r["progrsDivCdNm"]
    이름 = lambda r: (r["dminsttCd"], "".join(filter(str.isalnum, r["bidNtceNm"])))
    묶 = defaultdict(list)
    for r in 첫.values(): 묶[이름(r)].append(r["bidNtceDt"])
    날 = lambda s: datetime.strptime(s[:10], "%Y-%m-%d")
    시험 = {}
    for k, r in 첫.items():
        t = r["bidNtceDt"]
        if t < "2023": continue
        if not r["_id"].endswith("-000") or r["ntceKindNm"] != "등록공고" or r["reNtceYn"] != "N" or r["befBidBbancNo"]: continue
        if any(w in r["bidNtceNm"] for w in ("재공고", "재입찰", "재공모")): continue
        if any(u < t and (날(t) - 날(u)).days <= 180 for u in 묶[이름(r)]): continue
        if r["bidMethdNm"].startswith("전자시담") or r["sucsfbidMthdNm"].startswith("수의시담"): continue
        if 끝.get(k) not in ("유찰", "개찰완료"): continue
        시험[k] = 끝[k] == "유찰"
    차례 = sorted(시험, key=lambda k: H("P111|섞기" + k)); M = math.ceil(len(차례) / 10)
    셋 = []
    for i in (1, 2, 3):
        점 = {int(r["줄번호"]): float(r["점수"]) for r in 줄들(나 + f"출품/시연/유찰-미리-알림/그냥AI-1121/나-{i}-답.csv")}
        assert set(점) == set(range(1, len(차례) + 1)), (len(점), len(차례))
        s = sorted(점, key=lambda n: (-점[n], H("P111|" + 차례[n - 1])))[:M]
        셋.append({차례[n - 1] for n in s}); print("나", i, "짚음", len(s), "맞음", sum(시험[k] for k in 셋[-1]))
    셈(셋, 시험, 차례)

def 강좌():
    길 = next((a[4:] for a in sys.argv if a.startswith("--f=")), 집 + "culture-files/data/15061655/latest.csv.gz")
    with gzip.open(길) as f: b = f.read()
    try: t = b.decode("utf-8-sig")
    except UnicodeDecodeError: t = b.decode("cp949")
    줄 = list(csv.DictReader(io.StringIO(t))); 칸 = list(줄[0]); print("칸", 칸, len(줄))
    찾 = lambda w: next(c for c in 칸 if w in c.replace(" ", ""))
    상, 총, 접, 기 = 찾("상태"), 찾("총인원"), 찾("접수인원"), 찾("교육기간")
    수 = lambda s: int(float(s.replace(",", "") or 0))
    고 = [r for r in 줄 if r[상].strip() == "마감" and 수(r[총]) >= 1 and r[기].strip()[:10] > "2017-12-31"]
    random.Random(120).shuffle(고)
    정답 = {i: 수(r[접]) * 2 < 수(r[총]) for i, r in enumerate(고, 1)}
    셋 = []
    for i in (1, 2, 3):
        v = [int(r["번호"]) for r in 줄들(나 + f"출품/시연/빈자리-강좌-미리-알림/답/그냥AI_{i}.csv")]
        assert sorted(v) == sorted(정답), (len(v), len(정답))
        셋.append(set(v[:82])); print("AI", i, "맞음", sum(정답[n] for n in v[:82]))
    셈(셋, 정답, list(정답))

def 세답():
    for 판 in ("5624d4f", "HEAD"):
        글 = []
        for x in "가나다":
            b = subprocess.run(["git", "-C", 나, "show", f"{판}:model/시험/여러-도시-묻기/답/답_{x}.csv"], capture_output=True, check=True).stdout
            c = b.removeprefix(b"\xef\xbb\xbf").replace(b"\r", b""); 글.append(c)
            print(판, x, "원래", len(b), "BOM", b[:3] == b"\xef\xbb\xbf", "CR", b.count(b"\r"), "다듬은 뒤", len(c), hashlib.sha256(c).hexdigest()[:12])
        print(" 셋이 같음:", len(set(글)) == 1, "| 줄 수(머리 빼고)", len(list(csv.reader(io.StringIO(글[0].decode())))) - 1)

# ---- C130-01: 검증원-2 가 글 101가지를 하나씩 읽고 적은 부호 ----
# 번호 = 빈 글을 뺀 글을 글자 차례로 세운 순서(1~101).
# 요일: 매주 쉬는 요일 / N주·N째: (차례들, 요일), N주 는 "주"가 있어 두 풀이, -1 은 마지막
# 공: 'O' 공휴일 닫음, 'E' 공휴일인데 일요일 제외(겹침 안 적음) / 명: '연' 연휴만, '대' 연휴+대체, '날' 설날·추석만, '당' 당일만
월, 화, 수, 목, 금, 토, 일 = range(7)
표 = {}
def 넣(번호들, 요=(), 주=None, 째=None, 공="", 명="", 신=0):
    for n in 번호들:
        assert n not in 표, n
        표[n] = [dict(요=요, 주=주, 째=째, 공=공, 명=명, 신=신)]
A, B = (1, 3), (2, 4)
넣([1, 50], 주=(A, 월), 공="O"); 넣([3, 28], 주=(B, 월), 공="O"); 넣([29], 주=((-1,), 월), 공="O"); 넣([20], 주=(B, 화), 공="O")
넣([94, 101], 주=(A, 월)); 넣([17, 24], 주=(B, 월))
넣([2], 명="연", 신=1)
넣([4, 39, 40, 41, 42, 43, 44, 46, 47, 48, 49, 58, 59, 60, 61, 62, 63, 64, 73, 75, 76, 77, 78, 79, 82], 요=(월,), 공="O")
넣([5], 공="O")
넣([6, 7, 8, 9, 10, 35, 36, 37, 54, 55, 56], 요=(금,), 공="O")
넣([11], 째=(B, 월), 공="O", 명="연", 신=1); 넣([12], 째=(B, 월), 공="E", 명="연", 신=1); 넣([89], 째=(A, 월), 공="E", 명="연", 신=1)
넣([13, 25, 27], 째=(B, 월), 공="O"); 넣([26, 33, 90], 째=(A, 월), 공="O")
넣([14, 15], 주=(B, 금), 명="연", 신=1); 넣([16, 18], 주=(B, 월), 명="연", 신=1); 넣([19], 주=(B, 월), 명="연")
넣([92], 주=(A, 금), 명="연"); 넣([93], 주=(A, 금), 명="연", 신=1)
넣([95, 96, 98], 주=(A, 월), 명="연", 신=1); 넣([97], 주=(A, 월), 명="연")
넣([22], 째=(B, 금), 명="대", 신=1); 넣([23], 째=(B, 월), 명="대", 신=1); 넣([99], 째=(A, 금), 명="대", 신=1); 넣([100], 째=(A, 월), 명="대", 신=1)
넣([30], 째=((1,), 금), 공="O"); 넣([31], 째=((1,), 목), 공="O"); 넣([32], 째=((1,), 월), 공="O")
넣([34], 요=(금,)); 넣([38, 57], 요=(월,)); 넣([65], 요=(일,))
넣([45, 80, 81], 요=(월,), 공="E"); 넣([74], 요=(월,), 공="E", 명="연", 신=1); 넣([67], 요=(화,), 공="E"); 넣([87], 공="E")
넣([51], 요=(토, 일), 공="O"); 넣([52, 53], 요=(화,), 공="O"); 넣([66, 83, 84, 86], 요=(일,), 공="O"); 넣([85], 요=(일, 월), 공="O")
넣([68], 째=((3,), 월), 명="당", 신=1); 넣([91], 째=((1,), 월), 명="당", 신=1); 넣([69], 명="날", 신=1); 넣([70], 명="당", 신=1); 넣([71])
없 = dict(요=(), 주=None, 째=None, 공="", 명="", 신=0)
# 방마다 다른 글 셋: 두 규칙을 따로 적고 답이 다르면 못 정함
표[21] = [dict(없, 주=(B, 금), 공="O"), dict(없, 요=(금,), 공="O")]
표[72] = [dict(없), dict(없, 째=((2,), 월), 명="연", 신=1)]
표[88] = [dict(없, 요=(월,), 공="O"), dict(없, 명="연", 신=1)]

D = lambda s: date(2027, *map(int, s.split("/")))
공휴 = {D(s) for s in "1/1 2/6 2/7 2/8 2/9 3/1 5/1 5/3 5/5 5/13 6/6 7/17 7/19 8/15 8/16 9/14 9/15 9/16 10/3 10/4 10/9 10/11 12/25 12/27".split()}
연휴 = {D(s) for s in "2/6 2/7 2/8 9/14 9/15 9/16".split()}; 당일 = {D("2/7"), D("9/15")}; 명대체 = {D("2/9")}
날20 = [D(s) for s in "2/6 2/7 2/9 3/1 3/9 3/20 4/5 4/18 4/21 5/5 6/6 6/14 6/17 8/16 8/22 9/20 10/9 10/25 11/12 11/20".split()]
def 째번(d): return (d.day - 1) // 7 + 1
def 줄번(d): return (d.day - 1 + date(d.year, d.month, 1).isoweekday() % 7) // 7 + 1
def 말일(d): return (date(d.year + d.month // 12, d.month % 12 + 1, 1) - timedelta(1))
def 규칙(r, d):
    """풀이마다의 답 모음과 까닭"""
    확 = d.weekday() in r["요"] or (r["신"] and (d.month, d.day) == (1, 1)) or r["공"] == "O" and d in 공휴
    if r["공"] == "E" and d in 공휴 and d.weekday() != 일: 확 = True
    if r["째"] and d.weekday() == r["째"][1] and 째번(d) in r["째"][0]: 확 = True
    if r["명"] == "당" and d in 당일 or r["명"] == "날" and d in 당일 or r["명"] in ("연", "대") and d in 연휴 or r["명"] == "대" and d in 명대체: 확 = True
    if 확: return {1}, ""
    if r["주"] and d.weekday() == r["주"][1]:
        n = r["주"][0]
        if n == (-1,): 가 = (d + timedelta(7)).month != d.month; 나2 = 줄번(d) == 줄번(말일(d))
        else: 가 = 째번(d) in n; 나2 = 줄번(d) in n
        if 가 != 나2: return {0, 1}, "ㄱ"
        if 가: return {1}, ""
    if r["공"] == "E" and d in 공휴: return {0, 1}, "ㄴ"
    if r["명"] == "연" and d in 명대체 or r["명"] == "날" and d in (연휴 | 명대체): return {0, 1}, "ㄷ"
    return {0}, ""
def 칸답(n, d):
    v = [규칙(r, d) for r in 표[n]]; 모 = set().union(*(a for a, _ in v))
    if len(모) == 1: return "닫음" if 1 in 모 else "엶", ""
    return "못 정함", "ㄹ" if len(표[n]) > 1 else v[0][1]
def 글들():
    c = Counter(r["clsrInfoExpln"].strip() for r in 줄들(집 + "gov-lib-data/data/reading-rooms/list.csv"))
    print("줄", sum(c.values()), "글 가짓수", len(c), "빈 글 관 수", c.pop("", 0)); return sorted(c)
def 달력():
    g = 글들(); assert set(표) == set(range(1, len(g) + 1))
    답 = {(n, d): 칸답(n, d) for n in 표 for d in 날20}
    print("칸", len(답), Counter(a for a, _ in 답.values()), "까닭", Counter(k for _, k in 답.values() if k))
    print("날마다 못 정함", {f"{d.month}/{d.day}": sum(답[n, d][0] == "못 정함" for n in 표) for d in 날20})
    기 = lambda: sum(칸답(n, d)[0] == "못 정함" for n in 표 for d in 날20)
    # 내가 읽다 망설인 글: 다르게 읽으면 몇 칸이 되나
    옛 = {n: 표[n] for n in (29, 44, 70)}
    for 말, 바 in (("70 '당일'이 추석에만 걸린다고 읽음", {70: [dict(없, 명="날", 신=1)]}), ("44 일요일은 연다는 말로 읽음", {44: [dict(없, 요=(월,), 공="E")]}),
                   ("29 마지막 줄에 월요일이 없으면 앞줄로", {29: [dict(없, 째=((4,), 월), 공="O")]})):
        표.update(바); print(" ", 말, "→", 기()); 표.update(옛)
    표[70] = [dict(없, 명="날", 신=1)]; 표[44] = [dict(없, 요=(월,), 공="E")]; print("  70·44 를 함께 →", 기()); 표.update(옛)
    return g, 답
def 맞댐():
    """위 셈을 마친 뒤에만 돌린다: 연구원 표시와 칸마다 견줌"""
    g, 답 = 달력(); v = 줄들(나 + "출품/시연/쉬는-날-달력/정답-한사람표시.csv"); 같 = 못같 = 0; 다 = Counter()
    assert [r["쉬는 날 글"] for r in v] == g
    for n, r in enumerate(v, 1):
        for d in 날20:
            a, k = 답[n, d]; 내 = f"{a}({k})" if k else a; 남 = r[d.isoformat()]
            같 += 내 == 남; 못같 += 내 == 남 and a == "못 정함"
            if 내 != 남: 다[n, str(d), 내, 남] += 1
    print(f"칸마다 견줌: 같음 {같}/2020, 둘 다 못 정함(까닭까지) {못같}, 다른 칸 {dict(다)}")
if __name__ == "__main__":
    for w in [a for a in sys.argv[1:] if a[:2] != "--"] or ["유찰", "강좌", "세답", "달력"]: print(f"\n== {w}"); globals()[w]()
