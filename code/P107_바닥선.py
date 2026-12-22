#!/usr/bin/env python3
"""P107 서가에 둘 책 — 쉬운 방법 바닥선. 정의: 출품/시연/서가에-둘-책/시험.md
값은 화면에만 찍는다(원천 비공개). 저장소 파일로 저장하지 않는다.
  python3 -I code/P107_바닥선.py <앞 시점 tar> <뒤 시점 tar> [--방 <저장소 밖 폴더> --열쇠 <저장소 밖 폴더>]
"""
import argparse, collections, csv, gzip, hashlib, io, math, tarfile
from datetime import date
from pathlib import Path

sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
num = lambda v: int(float((v or "0").replace(",", "") or 0))


def read(t, n):
    text = gzip.decompress(t.extractfile(n).read()).decode("utf-8-sig")
    d = collections.defaultdict(list)
    for r in csv.DictReader(io.StringIO(text)):
        d[(r["ISBN"].strip(), (r["권"] or "").strip(), (r["등록일자"] or "")[:10])].append(r)
    return d


def load(p1, p2):
    a, b = tarfile.open(p1), tarfile.open(p2)
    rows, cnt = [], collections.Counter()
    for n in sorted(set(a.getnames()) & set(b.getnames())):
        A, B, one = read(a, n), read(b, n), []
        for k, v in A.items():
            if len(v) != 1 or not k[0] or not ("1900" < k[2] <= "2024-11-30"):
                continue
            r = v[0]
            if num(r["도서권수"]) != 1 or num(r["대출건수"]) < 1:
                continue
            cnt["앞 시점 조건 맞음"] += 1
            w = B.get(k, [])
            if len(w) != 1 or num(w[0]["도서권수"]) != 1:
                cnt["뒤 시점에 이어지지 않음"] += 1
                continue
            d = num(w[0]["대출건수"]) - num(r["대출건수"])
            if d < 0:
                cnt["누적이 줄어 뺌"] += 1
                continue
            try:
                yrs = (date(2025, 11, 30) - date.fromisoformat(k[2])).days / 365.25
            except ValueError:
                cnt["등록일 못 읽음"] += 1
                continue
            one.append(dict(lib=n.split(".")[0], isbn=k[0], reg=k[2], cum=num(r["대출건수"]), yrs=yrs,
                            pub=r["발행년도"], kdc=r["주제분류번호"], add=r["부가기호"], y=int(d == 0),
                            h=sha("P107|" + n.split(".")[0] + "|" + "|".join(k))))
        if one and all(r["y"] for r in one):
            cnt["늘어난 횟수가 모두 0이라 뺀 관"] += 1
            continue
        rows += one
    cnt["후보"] = len(rows)
    return sorted(rows, key=lambda r: r["h"])[:20000], cnt


def 점수(rows, key, 아래=False):
    g = collections.defaultdict(list)
    for r in rows:
        g[r["lib"]].append(r)
    hit = n = best = rnd = low = 0
    for v in g.values():
        k = math.ceil(len(v) * .2)
        s = sorted(v, key=lambda r: (key(r), r["h"]))
        c = sum(r["y"] for r in v)
        n += k; hit += sum(r["y"] for r in s[:k]); low += sum(1 - r["y"] for r in s[-k:])
        best += min(c, k); rnd += k * c / len(v)
    return dict(맞은몫=hit / n, 둘책=low / n, 가장좋을때=best / n, 무작위=rnd / n, 짚은수=n)


방법 = {"1 등록 오래된": lambda r: r["reg"], "2 누적 적은": lambda r: r["cum"],
      "곁들임 한 해 평균 적은": lambda r: r["cum"] / r["yrs"]}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("앞"); p.add_argument("뒤"); p.add_argument("--방"); p.add_argument("--열쇠")
    o = p.parse_args()
    rows, cnt = load(o.앞, o.뒤)
    print(dict(cnt))
    몫 = lambda r: int(sha("P107몫|" + r["isbn"])[:8], 16) % 2
    시험, 배움 = [r for r in rows if not 몫(r)], [r for r in rows if 몫(r)]
    for 이름, R in (("시험 몫", 시험), ("2만 줄 전체", rows)):
        print(이름, len(R), "관", len({r["lib"] for r in R}))
        for m, f in 방법.items():
            print("  ", m, {k: round(v, 4) for k, v in 점수(R, f).items()})
    v = {m: 점수(시험, f) for m, f in 방법.items()}
    나은 = max(x["맞은몫"] for x in v.values()); 위틈 = v["2 누적 적은"]["가장좋을때"] - 나은
    사이 = abs(v["1 등록 오래된"]["맞은몫"] - v["2 누적 적은"]["맞은몫"])
    print("문지기", dict(ㄱ_90이상=나은 >= .9, ㄴ_위틈5안=위틈 <= .05, ㄷ_사이5안=사이 <= .05, 위틈10안=위틈 < .10))
    if o.방:
        assert o.열쇠, "--열쇠 도 있어야 한다"
        for d in (o.방, o.열쇠):
            Path(d).mkdir(parents=True, exist_ok=True)
        libs = {l: f"관{i + 1:02d}" for i, l in enumerate(sorted({r["lib"] for r in rows}, key=lambda x: sha("P107관|" + x)))}
        칸 = ["줄번호", "관", "등록일", "누적대출", "발행년도", "주제분류번호", "부가기호"]
        def 쓰기(path, R, pre, 답):
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f); w.writerow(칸 + (["안빌림"] if 답 else []))
                for i, r in enumerate(R):
                    w.writerow([f"{pre}{i + 1:05d}", libs[r["lib"]], r["reg"], r["cum"], r["pub"], r["kdc"], r["add"]] + ([r["y"]] if 답 else []))
        쓰기(Path(o.방) / "배우는몫.csv", 배움, "L", True)
        쓰기(Path(o.방) / "시험몫.csv", 시험, "T", False)
        쓰기(Path(o.열쇠) / "시험몫_정답.csv", 시험, "T", True)
