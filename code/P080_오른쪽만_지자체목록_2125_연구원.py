#!/usr/bin/env python3
"""P080 심화 되풀이: 지자체 작은도서관 목록 12개를 합쳐 '오른쪽 넘침 E' 를 잰다.
정의: lab/board/P080/정의_2125_팀장-심화.md 2·3·5절.
쓰는 법: python3 code/P080_오른쪽만_지자체목록_2125_연구원.py <culture-files/data> [<culture-standard/data/lbrry/latest.csv.gz>]
두 번째 인자는 겹침 재기에만 쓴다(시도·시군구·이름·구분 칸만 읽고 면적·장서는 읽지 않는다).
도서관 이름은 찍지 않는다."""
import csv, gzip, io, json, re, sys
from fractions import Fraction as F

BASE = sys.argv[1]
STD = sys.argv[2] if len(sys.argv) > 2 else None
# 번호: (표준데이터의 시도, 시군구) — 겹침 재기용
LISTS = {
    "15116763": ("부산광역시", "동래구"), "15090273": ("부산광역시", "영도구"),
    "15138303": ("경상남도", "통영시"), "15129731": ("경기도", "가평군"),
    "15137513": ("경기도", "용인시"), "15062405": ("대전광역시", ""),
    "15142656": ("광주광역시", "남구"), "15119894": ("경기도", "화성시"),
    "3044643": ("경기도", "파주시"), "15074091": ("경상남도", "양산시"),
    "15093866": ("충청남도", "계룡시"), "15095054": ("충청남도", ""),
}
FAKE_A = [49, 66, 82, 99, 132, 165, 50, 60, 70, 80, 90, 100, 120, 150]
FAKE_B = [1500, 2000, 2500, 3000, 4000, 5000, 6000, 7000, 8000, 10000]


def read(path):
    with gzip.open(path) as f:
        return list(csv.DictReader(io.TextIOWrapper(f, "utf-8-sig")))


def num(s):
    s = (s or "").replace(",", "").strip()
    if not s:
        return "빈칸"
    if not re.fullmatch(r"\d+(\.\d+)?", s):
        return "못읽음"
    return F(s) if F(s) > 0 else "0"


def cnt(v, a, b):
    return sum(a <= x < b for x in v)


def E(v, T, w):
    first, right = cnt(v, T, T + w), cnt(v, T + w, T + 4 * w)
    exact = sum(x == T for x in v)
    return dict(first=first, right=right, exact=exact,
                E=first * 3 / right if right else None,
                E2=(first - exact) * 3 / right if right else None)


def f(x):
    return "나눌 수 없음" if x is None else f"{x:.2f}"


def show(name, v, T, w, fakes, detail=True):
    t = E(v, T, w)
    r3 = [cnt(v, T + i * w, T + (i + 1) * w) for i in (1, 2, 3)]
    fk = [(k, E(v, k, w)) for k in fakes]
    print(f"\n[{name}] 값 있는 곳 {len(v)} | 아래 칸 {cnt(v, T - w, T)} | 첫 칸 {t['first']} | 오른쪽 세 칸 {r3}"
          f" | E {f(t['E'])} | 딱 {t['exact']} | 딱 뺀 E {f(t['E2'])}")
    ok = [(k, e) for k, e in fk if e["E"] is not None]
    top = max(ok, key=lambda p: p[1]["E"])
    print(f"  거짓 최대 E {f(top[1]['E'])} (T={top[0]}) | 진짜 E 이상인 거짓 "
          f"{sum(e['E'] >= t['E'] for _, e in ok)}/{len(ok)} | 딱 뺀 진짜 E 이상인 거짓(거짓은 그대로) "
          f"{sum(e['E'] >= t['E2'] for _, e in ok)}/{len(ok)} | 양쪽 다 딱 뺐을 때 진짜 이상인 거짓 "
          f"{sum(e['E2'] >= t['E2'] for _, e in ok)}/{len(ok)}")
    if detail:
        for k, e in fk:
            print(f"  거짓 {k}: 첫 칸 {e['first']} 오른쪽 합 {e['right']} E {f(e['E'])} 딱 {e['exact']} 딱 뺀 E {f(e['E2'])}")


area, book, book_loose, rows_all = {}, {}, {}, {}
for n in LISTS:
    try:
        meta = json.load(open(f"{BASE}/{n}/meta.json", encoding="utf-8"))
        rows = read(f"{BASE}/{n}/latest.csv.gz")
    except OSError as e:
        print(n, "못 엶:", e)
        continue
    if meta.get("이용조건") != "제한 없음":
        print(n, "이용조건 때문에 뺌:", meta.get("이용조건"))
        continue
    cols = list(rows[0])
    ca = next((c for c in cols if "면적" in c and "부지" not in c), None)
    cb = next((c for c in cols if re.search("장서|도서수|자료수|보유", c)), None)
    cl = cb or next((c for c in cols if re.fullmatch(r"도서(\(권\))?", c)), None)  # 덧점검용
    rows_all[n] = rows
    info = []
    for c, dst in ((ca, area), (cb, book), (cl, book_loose)):
        if c:
            v = [num(r[c]) for r in rows]
            dst[n] = [x for x in v if isinstance(x, F)]
            info.append(f"{c}={len(dst[n])}곳(뺀 것 {[x for x in v if isinstance(x, str)]})")
        else:
            info.append("칸 없음")
    print(n, meta["자료"], "|", meta["기준일"], "|", meta["이용조건"], "| 줄", len(rows),
          "| 면적", info[0], "| 장서", info[1], "| 덧점검 장서", info[2],
          "| [33,38)", cnt(area.get(n, []), 33, 38), "| [1000,1500)", cnt(book.get(n, []), 1000, 1500))


def join(d, skip=()):
    return [x for n in d if n not in skip for x in d[n]]


show("면적 본", join(area), 33, 5, FAKE_A)
show("장서 본", join(book), 1000, 500, FAKE_B)
print("\n== 덧점검")
show("면적, 계룡시 목록 뺌(충남 목록과 겹침)", join(area, ["15093866"]), 33, 5, FAKE_A, False)
show("장서, '도서' 칸 두 목록(양산·계룡) 더함", join(book_loose), 1000, 500, FAKE_B, False)
for name, d, T, w, fk in (("면적", area, 33, 5, FAKE_A), ("장서", book, 1000, 500, FAKE_B)):
    out = []
    for n in d:
        v = join(d, [n])
        t = E(v, T, w)
        es = [E(v, k, w)["E"] for k in fk]
        out.append((t["E"], t["E2"], sum(e is not None and e >= t["E"] for e in es), n))
    print(f"\n{name} 목록 하나씩 뺀 판: E {f(min(o[0] for o in out))}~{f(max(o[0] for o in out))}, "
          f"딱 뺀 E {f(min(o[1] for o in out))}~{f(max(o[1] for o in out))}")
    for o in out:
        print(f"  뺀 목록 {o[3]}: E {f(o[0])} 딱 뺀 E {f(o[1])} 진짜 이상인 거짓 {o[2]}")

if STD:
    def key(s):
        s = re.sub(r"\(.*?\)|\s", "", s or "")
        return re.sub(r"(작은)?도서관$", "", s)
    std = [(r["CTPRVN_NM"], r["SIGNGU_NM"], key(r["LBRRY_NM"])) for r in read(STD)
           if r["LBRRY_SE"] == "작은도서관"]
    print("\n== 표준데이터와 이름 겹침(괄호·공백·끝의 '(작은)도서관' 떼고 같은 지자체 안에서)")
    tot = hit = 0
    for n, rows in rows_all.items():
        c = next((c for c in rows[0] if re.sub(r"\s", "", c) in ("도서관명", "작은도서관명", "명칭")), None)
        sd, sg = LISTS[n]
        names = {k for a, b, k in std if a == sd and b.startswith(sg) and k}
        if not c:
            print(n, "이름 칸 없음 — 못 잼, 줄", len(rows), "| 표준에 실린 그 지자체 이름 수", len(names))
            continue
        h = sum(key(r[c]) in names for r in rows)
        tot += len(rows); hit += h
        print(n, f"{h}/{len(rows)} | 표준에 실린 그 지자체 이름 수 {len(names)}")
    print("이름 칸 있는 목록 합:", hit, "/", tot)
