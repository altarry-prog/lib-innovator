#!/usr/bin/env python3
"""P089 시험 둘째 — 계산기에 가상 관 20곳을 넣어 답 파일을 쓴다. 넣는 법은 시험 글 2절에 미리 정한 그대로.
쓰는 법: python3 code/P089_시험2_계산기답.py <가상관20.csv> <답 파일.csv>   (답은 저장소와 꾸러미에 두지 않는다)"""
import csv, hashlib, importlib.util, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); 길 = os.path.join(H, "P089_법기준계산기.py")
if hashlib.sha256(open(길, "rb").read()).hexdigest()[:8] != "b54365fb": sys.exit("계산기가 시험 글에 적은 판(b54365fb)과 다름 — 시험 무효")
sp = importlib.util.spec_from_file_location("calc", 길); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)


def 값(x, a, b):
    if x["판정"] == T.대상아님: return "해당 없음"
    if x[a] is None or x[b] is None: return "모름"
    return T.글(x[a]).replace(",", "") if x[a] == x[b] else f"{T.글(x[a])}~{T.글(x[b])}".replace(",", "")


def main(들, 날):
    t = time.time(); out = [["관", "사서_기준", "장서_기준", "모자란_사서", "모자란_장서"]]
    for r in csv.reader(list(open(들, encoding="utf-8-sig"))[1:]):
        관, 설립, _, 인구, 모두, 가, 나, _, 면적, 사서, 장서 = r
        z = T.계산({"설립": 설립, "시도인구": 인구, "시도관수_어린이뺌": int(모두) - int(가) - int(나), "도서관면적": 면적, "사서": 사서, "장서": 장서})
        out.append([관] + [값(z[k], a, b) for a, b in (("기준_아래끝", "기준_위끝"), ("모자람_아래끝", "모자람_위끝")) for k in ("사서", "장서")])
    with open(날, "w", encoding="utf-8-sig", newline="") as f: csv.writer(f).writerows(out)
    print(f"{len(out) - 1}곳 씀, {time.time() - t:.3f}초")


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(*sys.argv[1:])
