"""P028 0921 — 전남 시군 조례가 '전라남도'/'전남광주통합특별시' 두 이름으로 갈린 것이 P045·P050 값을 바꾸는지 본다.

쓰는 법: python3 code/P028_전남묶기_0921.py <임시 폴더(저장소 밖)>   (자료 저장소는 /home/claude, 또는 LAB_DATA)
하는 일: ① index.csv 에서 갈린 시군과 겹친 조례(자치법규ID, 이름)를 센다.
 ② 임시 폴더에 두 벌을 만든다 — '그대로'와, 광역 '전남광주통합특별시'를 동·서·남·북·광산구·본청·교육청이 아니면 '전라남도'로 바꾼 '묶음'.
 ③ 두 벌에 code/P050_휴관요일_층.py·P045_사용료_가르기.py 를 고치지 않고 돌려 표를 맞댄다(저장소 파일은 건드리지 않는다).
"""
import collections, csv, os, shutil, subprocess, sys
LAB = os.environ.get("LAB_DATA", "/home/claude"); HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(sys.argv[1])
GJ, JN, KJ = "전남광주통합특별시", "전라남도", "광주광역시"
rows = list(csv.DictReader(open(f"{LAB}/gov-lib-data/data/ordinance/index.csv", encoding="utf-8-sig")))
g = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    if r["광역"] in (GJ, JN, KJ): g[r["기초"]][r["광역"]].append(r)
split = {k: v for k, v in g.items() if len(v) > 1 and not k.startswith("_")}
print("세 이름으로 적힌 시군구", sum(not k.startswith("_") for k in g), "· 갈린 시군", len(split), sorted(split))
for k, v in g.items():
    if len(v) < 2: continue
    x = [r for w in v.values() for r in w]
    nm = lambda r: "".join(r["자치법규명"].split()).replace(GJ, "").replace(KJ, "").replace(JN, "")
    dup = [n for n, c in collections.Counter((r["종류"], nm(r)) for r in x).items() if c > 1]
    ids = [n for n, c in collections.Counter(r["자치법규ID"] for r in x).items() if c > 1]
    if dup or ids: print("겹친 이름/ID:", k, dup, ids)
print("시군구 안 겹침 점검 끝")
for nm in ("그대로", "묶음"):
    b = f"{T}/{nm}"; shutil.rmtree(b, ignore_errors=True); os.makedirs(f"{b}/gov-lib-data/data/ordinance")
    for d in os.listdir(f"{LAB}/gov-lib-data"):
        if d not in ("data", ".git"): os.symlink(f"{LAB}/gov-lib-data/{d}", f"{b}/gov-lib-data/{d}")
    for d in os.listdir(f"{LAB}/gov-lib-data/data"):
        if d != "ordinance": os.symlink(f"{LAB}/gov-lib-data/data/{d}", f"{b}/gov-lib-data/data/{d}")
    os.symlink(f"{LAB}/gov-lib-data/data/ordinance/text", f"{b}/gov-lib-data/data/ordinance/text")
    os.symlink(f"{LAB}/culture-standard", f"{b}/culture-standard")
    with open(f"{b}/gov-lib-data/data/ordinance/index.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader()
        for r in rows:
            r = dict(r)
            if nm == "묶음" and r["광역"] == GJ and r["기초"] not in ("동구", "서구", "남구", "북구", "광산구", "_본청", "_교육청"): r["광역"] = JN
            w.writerow(r)
    shutil.copytree(HERE, f"{b}/lab/code"); shutil.copytree(f"{HERE}/../lab/board", f"{b}/lab/lab/board")
    e = dict(os.environ, LAB_DATA=b, PYTHONDONTWRITEBYTECODE="1")
    for s, a in (("P050_휴관요일_층.py", []), ("P045_사용료_가르기.py", [b])):
        p = subprocess.run([sys.executable, f"{b}/lab/code/{s}"] + a, env=e, capture_output=True, text=True)
        open(f"{b}/{s}.txt", "w").write(p.stdout + p.stderr); print(nm, s, "끝", p.returncode, p.stderr[-300:])
rd = lambda nm, p: {(r["광역"], r["기초"]) if r["광역"] != GJ or r["기초"] in ("동구", "서구", "남구", "북구", "광산구") else (JN, r["기초"]): r
                    for r in csv.DictReader(open(f"{T}/{nm}/lab/lab/board/{p}", encoding="utf-8-sig"))}
for p, cols in (("P050/P050_지자체별_층.csv", ["규칙있음", "층_엄격", "층_넓은", "요일_조례_넓은", "요일_규칙_넓은"]), ("P045/P045_사용료_가르기.csv", ["판정", "사용료조", "표준데이터에_도서관공간_오름"])):
    a, b = rd("그대로", p), rd("묶음", p)
    print("\n", p, len(a), "→", len(b), "명단 차이", set(a) ^ set(b))
    for c in cols:
        if c not in ("사용료조",): print("  ", c, dict(collections.Counter(x[c] for x in a.values())), "→", dict(collections.Counter(x[c] for x in b.values())) if any(a[k][c] != b[k][c] for k in a) else "같음")
        for k in a:
            if a[k][c] != b[k][c]: print("     ", k[1], c, a[k][c], "→", b[k][c])
