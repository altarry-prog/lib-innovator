#!/usr/bin/env python3
"""P015 검증원 독립 재계산 (Opus, 2026-12-21 21시). duckdb 사용(연구원은 csv+순수 파이썬).
사용: python3 -I 검증_P015_2121.py <옛 묶음 폴더(*.csv.gz)> <새 묶음 폴더> [창 목록 "시작:끝:N,..."]
  예) ... old29 new29 "2025-01:2025-08:50,2025-01:2025-06:100,2025-04:2025-09:50,2024-07:2024-12:50"
원자료는 인자로만 받는다(저장소에 넣지 않음). 출력은 요약 숫자뿐 — 책 제목·ISBN·도서관·책별 숫자는 찍지 않는다.

정의
- 책 = ISBN(앞뒤 공백 제거, 10자 이상). 모든 관 합계.
- 첫 등록 = 옛 시점 자료 안의 등록일자 최솟값(YYYY-MM). 새 시점 자료는 신간 판정에 쓰지 않는다.
- 표본 = 첫 등록이 [시작, 끝] 이고 새 시점에도 있는 책.
- 신호 S = 옛 누적 대출 / max(1, 첫 등록 달 → 2025-11 달 수).
- 정답 T = 새 누적 − 옛 누적(1년 증가분). 비교용으로 '새 누적' 정답도 계산(함정 ①).
- 상위 N: 값 내림차순, 동점은 ISBN 오름차순. 경계 동점 수도 따로 센다.
"""
import sys, random
import duckdb

def load(con, d, name):
    con.execute(f"""
    create or replace table {name} as
    select trim(ISBN) isbn,
           sum(try_cast(replace(coalesce(대출건수,'0'),',','') as bigint)) cum,
           min(nullif(substr(등록일자,1,7),'')) reg,
           count(distinct filename) libs,
           sum(coalesce(try_cast(도서권수 as int),1)) copies,
           min(substr(coalesce(주제분류번호,''),1,1)) kdc,
           min(try_cast(substr(발행년도,1,4) as int)) pub
    from read_csv('{d}/*.csv.gz', all_varchar=true, filename=true, header=true)
    where length(trim(coalesce(ISBN,''))) >= 10
    group by 1""")

def months(a, b="2025-11"):
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])

def topset(rows, key, n):
    o = sorted(rows, key=lambda r: (-key(r), r["isbn"]))
    return set(r["isbn"] for r in o[:n]), (sum(1 for r in o if key(r) == key(o[n - 1])) if len(o) >= n else 0)

def main():
    old, new = sys.argv[1], sys.argv[2]
    wins = sys.argv[3] if len(sys.argv) > 3 else "2025-01:2025-08:50"
    con = duckdb.connect()
    load(con, old, "A"); load(con, new, "B")
    print("옛 ISBN", con.execute("select count(*) from A").fetchone()[0], "새 ISBN", con.execute("select count(*) from B").fetchone()[0])
    print("옛 자료 최신 등록월", con.execute("select max(reg) from A").fetchone()[0], "/ 새 자료 최신 등록월", con.execute("select max(reg) from B").fetchone()[0])
    for w in wins.split(","):
        s, e, N = w.split(":"); N = int(N)
        q = con.execute(f"""select A.isbn, A.cum c0, B.cum c1, A.reg, A.libs, A.copies, A.kdc, A.pub
                        from A join B using(isbn) where A.reg between '{s}' and '{e}'""").fetchall()
        lost = con.execute(f"select count(*) from A left join B using(isbn) where A.reg between '{s}' and '{e}' and B.isbn is null").fetchone()[0]
        rows = [dict(isbn=r[0], c0=r[1] or 0, c1=r[2] or 0, reg=r[3], libs=r[4], copies=r[5], kdc=r[6], pub=r[7]) for r in q]
        for r in rows:
            r["S"] = r["c0"] / max(1, months(r["reg"]))
            r["T"] = r["c1"] - r["c0"]
            pm = months(f"{r['pub']}-07") if r["pub"] and 1900 < r["pub"] <= 2025 else months(r["reg"])
            r["Spub"] = r["c0"] / max(1, min(pm, months(r["reg"])) if pm > 0 else months(r["reg"]))
            r["Spub2"] = r["c0"] / max(1, pm)
        # KDC 대분류 안 누적 백분위
        from collections import defaultdict
        g = defaultdict(list)
        for r in rows: g[r["kdc"]].append(r)
        for k, lst in g.items():
            lst.sort(key=lambda r: r["c0"])
            for i, r in enumerate(lst): r["kdcpct"] = (i + 1) / len(lst)
        n = len(rows)
        print(f"\n== 창 {s}~{e} N={N}: 표본 {n} (새 시점에 없어 빠진 책 {lost}), 누적 감소 {sum(r['T']<0 for r in rows)}, 우연 {N/n:.4f}")
        sigs = [("월평균 S", lambda r: r["S"]), ("누적", lambda r: r["c0"]), ("가진 관 수", lambda r: r["libs"]),
                ("소장 권수", lambda r: r["copies"]), ("누적/발행 뒤 달", lambda r: r["Spub2"]),
                ("KDC 안 누적 백분위", lambda r: r["kdcpct"]), ("월평균×관수", lambda r: r["S"] * r["libs"])]
        for tname, tk in [("증가분", lambda r: r["T"]), ("새 누적(함정①)", lambda r: r["c1"])]:
            tgt, ttie = topset(rows, tk, N)
            out = []
            for nm, f in sigs:
                top, tie = topset(rows, f, N)
                out.append(f"{nm} {len(top & tgt)/N:.2f}(경계동점{tie})")
            print(f" 정답={tname}(경계동점{ttie}): " + " | ".join(out))
        # N 변화
        tk = lambda r: r["T"]
        line = []
        for k in (20, 50, 100, 200):
            if k * 3 > n: continue
            tg, _ = topset(rows, tk, k)
            a, _ = topset(rows, lambda r: r["S"], k); b, _ = topset(rows, lambda r: r["c0"], k)
            line.append(f"N={k}: S {len(a&tg)/k:.2f} 누적 {len(b&tg)/k:.2f}")
        print(" N 변화(증가분): " + " / ".join(line))
        # 부트스트랩(책 다시 뽑기 500회): S 적중, 누적 적중, 차이
        rnd = random.Random(7); hs, hc, dd = [], [], []
        for _ in range(500):
            smp = [rows[rnd.randrange(n)] for _ in range(n)]
            # 중복 뽑힌 책은 다른 id 로 취급
            smp = [dict(r, isbn=r["isbn"] + "#" + str(i)) for i, r in enumerate(smp)]
            tg, _ = topset(smp, tk, N); a, _ = topset(smp, lambda r: r["S"], N); b, _ = topset(smp, lambda r: r["c0"], N)
            hs.append(len(a & tg) / N); hc.append(len(b & tg) / N); dd.append(hs[-1] - hc[-1])
        q = lambda v: (sorted(v)[int(.025 * len(v))], sorted(v)[int(.975 * len(v)) - 1])
        print(f" 부트스트랩 95%: S {q(hs)[0]:.2f}~{q(hs)[1]:.2f}, 누적 {q(hc)[0]:.2f}~{q(hc)[1]:.2f}, 차이 {q(dd)[0]:+.2f}~{q(dd)[1]:+.2f}, 차이>0 비율 {sum(d>0 for d in dd)/len(dd):.2f}")

main()
