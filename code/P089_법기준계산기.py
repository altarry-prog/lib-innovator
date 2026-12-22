#!/usr/bin/env python3
"""법 기준 계산기 — 도서관법 시행령 별표 5(사서)·별표 6(자료) 기준과 우리 관 값의 차이.
정의·통과 조건: lab/board/P089/2026-12-22-2221-정의와-시험.md   시험: code/P089_시험.py

한 관:   python3 code/P089_법기준계산기.py --시도인구 13000000 --시도관수 320 --연면적 2500 --사서 6 --장서 90000
도움말:  python3 code/P089_법기준계산기.py --help
전국 표: python3 code/P089_법기준계산기.py --전국 <gov-lib-data 폴더> [--인구 202412] [--관별 내컴퓨터파일.csv]
        (화면에는 합계만. --관별 파일은 관마다의 값이라 공개 저장소에 올리지 않는다)
모르는 값은 비운다. 비우거나 이상한 값이면 지어내지 않고 "계산 못 함"과 까닭을 낸다. 표준 라이브러리만 쓴다.
"""
import argparse, csv, json, os, re, sys
from collections import Counter, defaultdict
from fractions import Fraction as F

알림 = ("식에 수를 대어 본 결과이고 법 위반 판정이 아닙니다. 지자체는 공립 도서관의 사서 배치기준을 조례로 달리 정할 수 있고"
        "(별표 5 비고 4), 이동·스마트도서관 등 서비스마다 1명을 더 두는 조항(별표 5 제1호나목)은 셈에 넣지 않았습니다.")
조문 = {"사서": "도서관법 시행령 별표 5 제1호가목", "장서": "도서관법 시행령 별표 6 제2호가목·다목", "새자료": "도서관법 시행령 별표 6 제2호가목·다목"}
이상, 미달, 갈림, 모름, 못함, 대상아님 = "기준 이상", "기준에 못 미침", "갈림", "모름", "계산 못 함", "대상 아님"
칸 = ["설립", "시도인구", "시도관수", "시도관수_어린이뺌", "1관당인구", "도서관면적", "연면적", "사서", "장서", "새자료", "순증"]


def 읽기(v, 이름, 영=True, 음=False, 정수=False):
    """(값, 까닭). 값이 없거나 이상하면 값은 None."""
    s = "" if v is None else str(v).strip()
    if s == "": return None, f"{이름} 값이 비어 있음"
    if not re.fullmatch(r"[+-]?(\d+|\d{1,3}(,\d{3})+)(\.\d+)?", s): return None, f"{이름} 값 '{s[:20]}' 을 숫자로 읽을 수 없음"
    x = F(s.replace(",", ""))
    if x < 0 and not 음: return None, f"{이름} 값이 0보다 작음"
    if x == 0 and not 영: return None, f"{이름} 값이 0 (안 적은 것일 수 있음)"
    if 정수 and x.denominator != 1: return None, f"{이름} 값이 정수가 아님"
    return x, None


def 있음(d, k): return str(d.get(k) if d.get(k) is not None else "").strip() != ""
def 몫(x, 단위): return max(0, (x - 단위) // 단위)            # 별표 5 가목의 두 식(소수점 이하 버림)
def 문턱(q): return (10000, 1000) if q < 20000 else (15000, 1500) if q < 50000 else (30000, 3000)


def 관당인구(d):
    """([1관당 인구 하나 또는 둘], 까닭)"""
    if 있음(d, "1관당인구"):
        q, e = 읽기(d["1관당인구"], "1관당 인구", 영=False)
        return ([q] if e is None else []), e
    p, e = 읽기(d.get("시도인구"), "시도 인구", 영=False)
    if e: return [], e
    ks = [k for k in ("시도관수", "시도관수_어린이뺌") if 있음(d, k)]
    if not ks: return [], "시도 공공도서관 수 값이 비어 있음"
    qs = []
    for k in ks:
        n, e = 읽기(d[k], "시도 공공도서관 수", 영=False, 정수=True)
        if e: return [], e
        qs.append(p / n)
    return qs, None


def 견줌(지금, 까닭, 아래, 위, 위까닭=None):
    r = {"기준_아래끝": 아래, "기준_위끝": 위, "지금": 지금, "모자람_아래끝": None, "모자람_위끝": None, "까닭": []}
    if 지금 is None: return {**r, "판정": 못함, "까닭": [까닭]}
    r["모자람_아래끝"] = max(F(0), 아래 - 지금)
    if 위 is not None: r["모자람_위끝"] = max(F(0), 위 - 지금)
    if 지금 < 아래:
        r["판정"] = 미달
        if 위 is None: r["까닭"] = [f"{위까닭} — 그래도 가장 낮은 기준보다 적음"]
    elif 위 is None: r.update(판정=못함, 까닭=[위까닭])
    else: r["판정"] = 이상 if 지금 >= 위 else 갈림
    return r


def 못(까닭, 지금=None, 또=None):
    return {"기준_아래끝": None, "기준_위끝": None, "지금": 지금, "모자람_아래끝": None, "모자람_위끝": None, "판정": 못함, "까닭": [까닭] + ([또] if 또 else [])}


def 계산(관, 영그대로=False):
    """관: 칸 이름 → 값(글 또는 수). 영그대로=True 는 면적 0·장서 0 을 값으로 대는 설정(확인된 주장과 맞출 때만)."""
    d, 말 = dict(관), []
    모르는칸 = set(d) - set(칸)
    if 모르는칸: raise ValueError(f"모르는 칸: {sorted(모르는칸)}")
    설립 = str(d.get("설립") or "").strip()
    결과 = {"알림": 알림, "말": 말}
    if 설립 and 설립 not in ("지자체", "교육청", "국립", "국공립"):
        까닭 = f"설립 '{설립}' 은 이 도구의 대상(국공립 공공도서관)이 아님"
        for k in 조문: 결과[k] = {**못(까닭), "판정": 대상아님, "조문": 조문[k]}
        return 결과
    if not 설립: 말.append("설립을 비워 국공립 공공도서관으로 보고 셈함")
    qs, qe = 관당인구(d)
    결과["1관당인구"] = qs
    if qs and not all(5000 <= q <= 200000 for q in qs): 말.append("1관당 인구가 흔한 크기를 벗어남 — 시·군·구가 아니라 시·도의 인구와 관 수인지 보세요")

    # 사서
    사서, se = 읽기(d.get("사서"), "사서 수")
    기본 = 견줌(사서, se, F(4), F(4))
    if qe: r = 못(qe, 사서, se)
    else:
        As = [몫(q, 20000) for q in qs]
        k = "도서관면적" if 있음(d, "도서관면적") else "연면적"
        면적, ae = 읽기(d.get(k), "도서관 면적" if k == "도서관면적" else "면적(도서관 면적·연면적)", 영=영그대로)
        B = None if ae else 몫(면적, 330)
        r = 견줌(사서, se, F(4 + min(As) + (B if B is not None and k == "도서관면적" else 0)), None if B is None else F(4 + max(As) + B), ae)
        if B is not None and k == "연면적" and B > 0: r["까닭"].append("도서관 면적(서비스에 쓰는 면적)을 몰라 면적 몫을 0명과 연면적 값의 두 끝으로 봄")
        if len(set(As)) > 1: r["까닭"].append("어린이도서관을 관 수에 넣느냐에 따라 인구 몫이 다름")
        if 사서 is not None:
            남음 = 사서 - 4 - max(As)
            r["갈리는면적"] = 330 * (남음 // 1 + 2) if 남음 >= 0 else None
            r["갈리는면적_말"] = f"도서관 면적이 {글(r['갈리는면적'])}㎡ 미만이면 지금 사서 수로 식을 채움" if 남음 >= 0 else "면적을 어떻게 재도 못 채움(기본 4명 + 인구 몫보다 적음)" if 사서 < 4 + min(As) else "어린이도서관을 뺀 관 수로 보면 면적을 어떻게 재도 못 채움"
    결과["사서"] = {**r, "기본4명": {"판정": 기본["판정"], "모자람": 기본["모자람_위끝"]}, "조문": 조문["사서"]}

    # 장서·새 자료
    장서, be = 읽기(d.get("장서"), "장서 수", 영=영그대로)
    if qe: b = 못(qe, 장서, be); n = 못(qe)
    else:
        가, 새 = zip(*map(문턱, qs))
        b = 견줌(장서, be, F(min(가)), F(max(가)))
        if 있음(d, "새자료") or not 있음(d, "순증"):
            v, ne = 읽기(d.get("새자료"), "한 해 새 자료 수")
            n = 견줌(v, ne, F(min(새)), F(max(새)))
        else:
            v, ne = 읽기(d["순증"], "한 해 순증", 음=True)
            n = 견줌(v, ne, F(min(새)), F(max(새)))
            if n["판정"] in (미달, 갈림):
                n.update(판정=모름, 모자람_아래끝=None, 모자람_위끝=None, 까닭=["순증은 들어온 책에서 나간 책을 뺀 값이라, 문턱보다 작아도 새 책은 문턱을 넘었을 수 있음"])
        if len(set(가)) > 1:
            for x in (b, n):
                if x["판정"] in (갈림, 미달): x["까닭"].append("어린이도서관을 관 수에 넣느냐에 따라 문턱이 다름")
    결과["장서"], 결과["새자료"] = {**b, "조문": 조문["장서"]}, {**n, "조문": 조문["새자료"]}
    return 결과


def 글(x):
    if x is None: return "모름"
    s = f"{float(x):,.2f}"
    return s.rstrip("0").rstrip(".")


def 보이기(r):
    폭 = lambda a, b, 단위: "모름" if a is None else f"{글(a)}{단위} 이상(위 끝 모름)" if b is None else f"{글(a)}{단위}" if a == b else f"{글(a)}~{글(b)}{단위}"
    if r.get("1관당인구"): print("1관당 인구(시·도):", " / ".join(글(q) + "명" for q in r["1관당인구"]))
    for k, 이름, 단위 in (("사서", "사서", "명"), ("장서", "장서", "점"), ("새자료", "한 해 새 자료", "점")):
        x = r[k]
        print(f"\n[{이름}] {x['판정']}   ({x['조문']})")
        if x["기준_아래끝"] is not None: print(f"  기준 {폭(x['기준_아래끝'], x['기준_위끝'], 단위)} · 지금 {글(x['지금'])}{단위 if x['지금'] is not None else ''}")
        if x["모자람_아래끝"] is not None and x["판정"] != 이상: print(f"  모자란 수 {폭(x['모자람_아래끝'], x['모자람_위끝'], 단위)}")
        if "기본4명" in x and x["판정"] != 대상아님 and x["기본4명"]["모자람"] is not None: print(f"  기본 4명과 견주면: {x['기본4명']['판정']}" + (f" ({글(x['기본4명']['모자람'])}명 모자람)" if x["기본4명"]["모자람"] else ""))
        if x.get("갈리는면적_말"): print("  " + x["갈리는면적_말"])
        for c in x["까닭"]: print("  까닭: " + c)
    for m in r["말"]: print("\n※ " + m)
    print("\n※ " + r["알림"])


# ── 전국 표 ─────────────────────────────────────────
def csv읽기(p):
    with open(p, encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f))


def 시도인구(p):
    합 = defaultdict(int)
    for x in csv읽기(p):
        if " " in x["시군구"].strip(): continue                     # 일반시의 구 줄은 시 줄과 겹침
        c = x["행정기관코드"][:2]; 합[{"42": "51", "45": "52"}.get(c, c)] += int(x["총인구"])
    return dict(합)


def 전국관(총람, 인구, 관수="전체"):
    """총람 줄 → 계산기에 넣을 국공립 관 목록. 관수: 전체 / 어린이뺌 / 둘다. [(총람 줄, 넣을 값)]"""
    L, P = csv읽기(총람), 시도인구(인구)
    전 = Counter(x["sggCd"][:2] for x in L); 뺌 = Counter(x["sggCd"][:2] for x in L if "어린이" not in x["lbrryNm"])
    if set(P) != set(전): raise ValueError("총람과 인구의 시도 코드가 다름")
    out = []
    for x in L:
        if x["lbrryFndnMnbdNm"] not in ("지자체", "교육청"): continue
        s = x["sggCd"][:2]
        d = {"설립": x["lbrryFndnMnbdNm"], "시도인구": P[s], "연면적": x["fcar"], "사서": x["lbrjCnnmCnt"], "장서": x["clctnBkDataCnt"]}
        if 관수 != "어린이뺌": d["시도관수"] = 전[s]
        if 관수 != "전체": d["시도관수_어린이뺌"] = 뺌[s]
        out.append((x, d))
    return out


def 전국(a):
    관들 = 전국관(os.path.join(a.전국, "data/chongram-lib/list.csv"), os.path.join(a.전국, f"data/population/by_sigungu_{a.인구}.csv"), "둘다")
    R = [(x, 계산(d)) for x, d in 관들]
    print(f"국공립 공공도서관 {len(R):,}관 (총람 정규직 사서 현원·인쇄 도서 수·연면적, 인구 {a.인구}, 시도 관 수는 어린이도서관 넣은 수·뺀 수 둘 다)")
    for k in ("사서", "장서"):
        c = Counter(r[k]["판정"] for _, r in R)
        print(f"[{k}] " + " · ".join(f"{w} {c[w]:,}관({100*c[w]/len(R):.1f}%)" for w in (미달, 갈림, 이상, 못함)) + f"   {조문[k]}")
    비 = sorted(r["사서"]["갈리는면적"] / F(x["fcar"]) for x, r in R if r["사서"]["판정"] == 갈림 and r["사서"]["갈리는면적"])
    if 비:
        m = len(비); 가운데 = (비[(m-1)//2] + 비[m//2]) / 2
        print(f"[갈리는 면적 ÷ 연면적] 값이 있는 갈림 관 {m} · 가운데 값 {float(가운데):.4f} · 0.5 이하 {sum(v <= F(1,2) for v in 비)} · 0.7 이하 {sum(v <= F(7,10) for v in 비)}")
    print("※ " + 알림 + " 관마다의 값은 도서관이 스스로 적어 낸 것이고, 장서는 인쇄 도서만이라 비도서·전자자료를 더하면 늘 수 있습니다.")
    if a.관별:
        with open(a.관별, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f); w.writerow(["관번호", "관이름", "사서_기준_아래끝", "사서_기준_위끝", "사서_지금", "사서_판정", "갈리는면적", "장서_기준_아래끝", "장서_기준_위끝", "장서_지금", "장서_판정", "까닭", "알림"])
            for x, r in R:
                s, b = r["사서"], r["장서"]
                w.writerow([x["instId"], x["lbrryNm"], *(글(s[k]) for k in ("기준_아래끝", "기준_위끝", "지금")), s["판정"], 글(s.get("갈리는면적")), *(글(b[k]) for k in ("기준_아래끝", "기준_위끝", "지금")), b["판정"], " / ".join(s["까닭"] + b["까닭"]), "법 위반 판정 아님"])
        print("관별 표:", a.관별)


def main():
    p = argparse.ArgumentParser(description="법 기준 계산기: 도서관법 시행령의 사서·장서 기준과 우리 관 값의 차이", epilog=알림)
    도움 = {"설립": "지자체/교육청/국립", "시도인구": "시·도 전체 인구(시·군·구 아님)", "시도관수": "시·도의 공공도서관 수", "시도관수_어린이뺌": "어린이도서관 등을 뺀 수(알 때만)",
          "1관당인구": "위 셋 대신 바로 넣기", "도서관면적": "연면적 중 도서관 서비스에 쓰는 면적(㎡)", "연면적": "도서관 면적을 모를 때(㎡)", "사서": "지금 사서 수", "장서": "지금 자료 수",
          "새자료": "한 해 새로 들인 자료 수", "순증": "새 자료 수를 모를 때: 올해 장서 − 지난해 장서"}
    for k in 칸: p.add_argument("--" + k, dest=k, help=도움[k])
    p.add_argument("--json", action="store_true", help="표 대신 JSON 으로"); p.add_argument("--전국", metavar="폴더"); p.add_argument("--인구", default="202412"); p.add_argument("--관별", metavar="파일")
    a = p.parse_args()
    if a.전국: return 전국(a)
    d = {k: getattr(a, k) for k in 칸 if getattr(a, k) is not None}
    if not d: p.print_help(); return
    r = 계산(d)
    if a.json: print(json.dumps(r, ensure_ascii=False, indent=1, default=float))
    else: 보이기(r)


if __name__ == "__main__": main()
