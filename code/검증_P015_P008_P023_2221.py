"""검증원 12-21 22:21 — P015(C015-04~07) 독립 재계산.
연구원 코드·앞선 검증원 코드를 보지 않고 claims 의 주장 문장·정의만으로 새로 짰다.
쓰는 법:
  python3 -I code/검증_P015_P008_P023_2221.py p015 <옛 시도 폴더> <새 시도 폴더> [boot]
    (lib-collection Release 2025-11 / 2026-11 의 <시도>_1.tar 를 푼 폴더. 저장소에 넣지 않는다)
  python3 -I code/검증_P015_P008_P023_2221.py p008 <prism.csv> <culture-research index.csv>
  python3 -I code/검증_P015_P008_P023_2221.py p023pick <판정표 csv> <seed> <n>
출력은 적중률 같은 집계값만(책 제목·ISBN·도서관별 숫자를 찍지 않는다).
"""
import sys, csv, random

def p015(old, new, boot=0):
    import duckdb, numpy as np, pandas as pd
    c = duckdb.connect()
    def agg(d):
        return c.sql(f"""
          select trim(ISBN) isbn, sum(try_cast(대출건수 as bigint)) loans,
                 sum(try_cast(도서권수 as bigint)) vols,
                 count(distinct filename) libs, min(등록일자) first_reg,
                 mode(substr(trim(주제분류번호),1,1)) kdc, max(try_cast(발행년도 as int)) pub
          from read_csv('{d}/*.csv.gz', all_varchar=true, header=true, filename=true)
          where ISBN is not null and trim(ISBN)<>''
          group by 1""").df()
    o, n = agg(old), agg(new)
    n = n[["isbn", "loans"]].rename(columns={"loans": "loans_new"})
    o["y"] = o.first_reg.str[:4].astype(int); o["m"] = o.first_reg.str[5:7].astype(int)
    o["ym"] = o.y * 100 + o.m
    def run(lo, hi, N, answer="gain", months_plus=0, extra=False, boot=0, pub="max", kdc="mode"):
        s = o[(o.ym >= lo) & (o.ym <= hi)].copy()
        before = len(s)
        s = s.merge(n, on="isbn", how="inner")
        s = s.sort_values("isbn").reset_index(drop=True)
        s["age"] = (2025 - s.y) * 12 + (11 - s.m) + months_plus
        s["age"] = s.age.clip(lower=1)
        s["monthly"] = s.loans / s.age
        s["gain"] = s.loans_new - s.loans
        tgt = s["gain"] if answer == "gain" else s["loans_new"]
        def top(v):  # 큰 값 먼저, 동점은 ISBN 순(표가 ISBN 순으로 정렬돼 있음)
            return set(pd.Series(v.values).sort_values(ascending=False, kind="mergesort").index[:N])
        T = top(tgt)
        sig = {"monthly": s.monthly, "cum": s.loans, "libs": s.libs}
        if extra:
            pa = ((2025 - s.pub.fillna(2025)) * 12 + (11 - 7)).clip(lower=1)
            sig.update({"vols": s.vols, "cum_per_pubage": s.loans / pa,
                        "kdc_pct": s.groupby("kdc")["loans"].rank(pct=True, method="average"),
                        "monthly_x_libs": s.monthly * s.libs})
        res = {k: len(top(v) & T) / N for k, v in sig.items()}
        out = dict(sample=len(s), dropped=before - len(s), neg=int((s.gain < 0).sum()), **res)
        if boot:
            rng = np.random.default_rng(2221); diffs = []
            for _ in range(boot):
                b = s.iloc[rng.integers(0, len(s), len(s))].reset_index(drop=True)
                tb = b["gain"] if answer == "gain" else b["loans_new"]
                Tb = set(pd.Series(tb.values).sort_values(ascending=False, kind="mergesort").index[:N])
                h = lambda v: len(set(pd.Series(v.values).sort_values(ascending=False, kind="mergesort").index[:N]) & Tb) / N
                diffs.append(h(b.monthly) - h(b.loans))
            out["boot95"] = (round(float(np.percentile(diffs, 2.5)), 3), round(float(np.percentile(diffs, 97.5)), 3))
        return out
    return run

def p008(prism, index):
    def rows(p):
        with open(p, encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    P, I = rows(prism), rows(index)
    pick = lambda r: " ".join(str(v) for v in r.values())
    hitP = [r for r in P if "자원봉사" in pick(r) and "도서관" in pick(r)]
    print("공개 목록 줄 수", len(P), "| 자원봉사+도서관 줄", len(hitP))
    for r in hitP:
        print("  공개:", {k: r[k] for k in list(r)[:6]})
    hitI = [r for r in I if "자원봉사" in pick(r)]
    print("비공개 목록 줄 수", len(I), "| '자원봉사' 든 줄 수", len(hitI))
    return P, I

def p023pick(table, seed, n):
    with open(table, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    keys = sorted(f"{r['광역']} {r['기초']}" for r in rows)
    random.seed(int(seed))
    print(len(keys), "곳 중", n, "곳:", random.sample(keys, int(n)))

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "p015":
        run = p015(sys.argv[2], sys.argv[3])
        boot = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        for plus in (0, 1):
            print("달 수 +", plus, run(202501, 202508, 50, months_plus=plus))
        print("정답=2026-11 누적", run(202501, 202508, 50, answer="cum"))
        print("더 센 바닥선", run(202501, 202508, 50, extra=True))
        for N in (20, 50, 100, 200):
            print("N", N, run(202501, 202508, N))
        print("창 2025-04~09 N=20", run(202504, 202509, 20))
        print("창 2025-01~08 N=50 붓스트랩", run(202501, 202508, 50, boot=boot))
        print("창 2024-07~12 N=50 붓스트랩", run(202407, 202412, 50, boot=boot))
    elif cmd == "p008":
        p008(sys.argv[2], sys.argv[3])
    elif cmd == "p023pick":
        p023pick(sys.argv[2], sys.argv[3], sys.argv[4])
