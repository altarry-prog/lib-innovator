# P034 — 부천 공공도서관 시간대별 대출 비중(정보나루 usageTrend type=H) 합산
# 원천(비공개, 읽기만): gov-ax-lab data/clean/d4l-local/<날짜>[-h34-<관>]/trend-H.json
#   - 2026-12-08/ (기준관 1곳) + 2026-12-15-h34-*/ (17곳) = 부천 공공 18관
# 공개 규칙: 관별 값은 화면에도 찍지 않는다. 합산 비율·관 수만 찍는다. 파일로 저장하지 않는다.
# 쓰는 법: python3 code/P034_시간대대출.py [gov-ax-lab 경로]
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import glob, json, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else _os.path.join(LAB_DATA, "gov-ax-lab")
BASE = os.path.join(ROOT, "data/clean/d4l-local")

# P032(2026-12-21 2221) 의 자료실 시간 판정(누리집 이용시간표 사본 기준) — 관 이름은 폴더 이름과 맞추는 데만 쓴다
LATE_ROOM = {"상동", "원미", "한울빛", "송내", "오정", "별빛마루", "수주", "꿈여울"}   # 자료실 평일 21~22시까지 (8관)
READ_ONLY_LATE = {"역곡", "북부", "꿈빛"}                                            # 열람실만 22시까지 (3관)


def load():
    libs = {}
    for f in sorted(glob.glob(os.path.join(BASE, "*", "trend-H.json"))):
        folder = os.path.basename(os.path.dirname(f))
        if folder == "2026-12-08":
            name = "상동"
        elif "-h34-" in folder:
            name = folder.split("-h34-")[1]
            if name == "시립역곡도서관":   # 같은 관을 다른 이름으로 한 번 더 받은 것인지 확인용
                name = "시립역곡도서관"
        else:
            continue  # 11-24·11-25 는 상동 이전 사본, guro 는 부천 아님
        rows = json.load(open(f)).get("rows", [])
        if rows:
            libs[name] = {r["hour"]: r["loan"] for r in rows}
    return libs


def share(h, hours):
    tot = sum(h.values())
    return sum(h.get(x, 0) for x in hours) / tot if tot else 0


def summarize(label, group):
    n = len(group)
    if not n:
        print(label, "0관"); return
    after18 = sum(share(h, ["18", "19", "20"]) for h in group) / n
    after20 = sum(share(h, ["20"]) for h in group) / n
    zero = sum(share(h, ["00"]) for h in group) / n
    pos20 = sum(1 for h in group if h.get("20", 0) > 0)
    print(f"{label}: {n}관 | 18시대 이후(18·19·20칸) 단순평균 {after18:.1%} | 20시대 {after20:.1%} | "
          f"'00'칸 {zero:.1%} | 20시대 값>0 관 {pos20}/{n}")


libs = load()
print("읽은 관 수:", len(libs))
hours = sorted({k for h in libs.values() for k in h})
print("시간 칸:", hours)
print("관별 합(반올림 % 합) 범위:", min(sum(h.values()) for h in libs.values()), "~", max(sum(h.values()) for h in libs.values()))
# 같은 관 두 번 받았는지(역곡 / 시립역곡도서관): 값이 같으면 하나만 센다
if "역곡" in libs and "시립역곡도서관" in libs:
    same = libs["역곡"] == libs["시립역곡도서관"]
    print("역곡 vs 시립역곡도서관 값 같음:", same)
    if same:
        libs.pop("시립역곡도서관")
all_ = list(libs.values())
summarize("부천 전체", all_)
summarize("자료실 21~22시 관", [h for k, h in libs.items() if k in LATE_ROOM])
summarize("열람실만 늦게 여는 관", [h for k, h in libs.items() if k in READ_ONLY_LATE])
summarize("열람실판 20시 넘어 여는 관 전체", [h for k, h in libs.items() if k in LATE_ROOM | READ_ONLY_LATE])
summarize("나머지 시립(자료실 18~19시)", [h for k, h in libs.items() if k not in LATE_ROOM | READ_ONLY_LATE | {"해밀"}])
summarize("해밀 제외 시립 16관", [h for k, h in libs.items() if k != "해밀"])
unmatched = [k for k in libs if k not in LATE_ROOM | READ_ONLY_LATE]
print("나머지 관 수:", len(unmatched))


# 요일(type=D): 같은 폴더의 trend-D.json. 요일별 대출 % (반올림). 대출 0 인 요일 = 그 요일 대출 없음(정기휴관으로 추정)
def load_d():
    out = {}
    for f in sorted(glob.glob(os.path.join(BASE, "*", "trend-D.json"))):
        folder = os.path.basename(os.path.dirname(f))
        if folder == "2026-12-08":
            name = "상동"
        elif "-h34-" in folder:
            name = folder.split("-h34-")[1]
        else:
            continue
        rows = json.load(open(f)).get("rows", [])
        if rows:
            out[name] = {r["dayOfWeek"]: r["loan"] for r in rows}
    return out

D = {k: v for k, v in load_d().items() if k != "해밀"}
print("요일 자료 관 수(해밀 제외):", len(D))
for day in ["Monday", "Friday", "Saturday", "Sunday"]:
    vals = [v.get(day, 0) for v in D.values()]
    print(f"{day}: 대출 0 인 관 {sum(1 for x in vals if x == 0)}/{len(vals)} | 단순평균 {sum(vals)/len(vals):.1f}%")
for day in ["Monday", "Friday"]:
    open_ = [v[day] for v in D.values() if v.get(day, 0) > 0]
    wk = [sum(v.get(d, 0) for d in ["Tuesday", "Wednesday", "Thursday"]) / 3 for v in D.values() if v.get(day, 0) > 0]
    if open_:
        print(f"{day} 여는 관 {len(open_)}곳: 그 요일 단순평균 {sum(open_)/len(open_):.1f}% (같은 관 화~목 평균 {sum(wk)/len(wk):.1f}%)")
