#!/usr/bin/env python3
"""P106 근무표 검사기와 열쇠 계산.

  검사(근무표가 가정을 어긴 곳 세기, 표준 라이브러리만 씀):
    python3 code/P106_검사.py 채점 --방 <방> --열쇠 <열쇠 폴더> [--답 답.json]
  쉬운 방법(나눗셈) 바닥선:
    python3 code/P106_검사.py 나눗셈 --방 <방> --열쇠 <열쇠 폴더>
  검사기 스스로 시험(열쇠 근무표를 일부러 망가뜨려 잡는지 봄):
    python3 code/P106_검사.py 스스로시험 --방 <방> --열쇠 <열쇠 폴더>
열쇠 계산(풀이1 scipy HiGHS, 풀이2 ortools CP-SAT)은 P106_과제.py 가 부른다.
가정표는 시험용 값이다. 법에 맞는지 판정하지 않는다.
"""
import argparse, copy, glob, json, os

날수 = 28


def 검사(과제, 표, 인원):
    """어긴 곳 목록 [(가정, 설명)]. 표 = {"1": [근무 또는 "-"] * 28, ...}. 풀이 코드를 부르지 않는다."""
    어김 = []
    if not isinstance(표, dict):
        return [("꼴", "근무표 없음")]
    if sorted(표) != sorted(str(i) for i in range(1, 인원 + 1)):
        return [("꼴", "직원 번호가 1~%d 이 아님" % 인원)]
    근무 = 과제["근무종류"]
    가 = 과제["가정"]
    직원 = {str(x["번호"]): x for x in 과제["직원차례표"]}
    for p, 줄 in 표.items():
        if not isinstance(줄, list) or len(줄) != 날수:
            return [("꼴", f"{p}번 칸이 28개가 아님")]
        for d, s in enumerate(줄):
            if s == "-":
                continue
            if s not in 근무:
                return [("꼴", f"{p}번 {d+1}일 모르는 근무 {s}")]
            if s not in 과제["날"][d]["고를수있는근무"]:
                어김.append(("늘", f"{p}번 {d+1}일 그날 없는 근무 {s}"))
            if s not in 직원[p]["되는근무"]:
                어김.append(("늘", f"{p}번 {d+1}일 못 하는 근무 {s}"))
            if d + 1 in 직원[p]["못나오는날"]:
                어김.append(("G9", f"{p}번 {d+1}일 못 나오는 날"))
        for w in range(4):
            주 = [s for s in 줄[7 * w:7 * w + 7] if s != "-"]
            시간 = sum(근무[s]["일하는시간"] for s in 주)
            if 시간 > 직원[p]["주상한시간"]:
                어김.append(("G1", f"{p}번 {w+1}주 {시간}시간"))
            if 7 - len(주) < 가["G2_한주쉬는날_적어도"]:
                어김.append(("G2", f"{p}번 {w+1}주 쉬는 날 {7-len(주)}일"))
        이어 = 0
        for d in range(날수):
            이어 = 이어 + 1 if 줄[d] != "-" else 0
            if 이어 > 가["G3_잇달아일하는날_많아야"]:
                어김.append(("G3", f"{p}번 {d+1}일까지 {이어}일 잇달아"))
            if d and 줄[d] != "-" and 줄[d - 1] != "-":
                틈 = 24 - 근무[줄[d - 1]]["끝"] + 근무[줄[d]]["시작"]
                if 틈 < 가["G4_근무사이시간_적어도"]:
                    어김.append(("G4", f"{p}번 {d}→{d+1}일 사이 {틈}시간"))
        밤 = sum(1 for s in 줄 if s != "-" and 근무[s]["끝"] >= 21)
        if 밤 > 가["G7_밤근무_많아야"]:
            어김.append(("G7", f"{p}번 밤 {밤}번"))
        쉰주말 = sum(1 for w in range(4) if 줄[7 * w + 5] == "-" and 줄[7 * w + 6] == "-")
        if 쉰주말 < 가["G8_토일다쉬는주말_적어도"]:
            어김.append(("G8", f"{p}번 다 쉰 주말 {쉰주말}번"))
    for d, 날 in enumerate(과제["날"]):
        if 날["휴관"]:
            continue
        for h in range(날["여는시각"], 날["닫는시각"]):
            있음 = [p for p, 줄 in 표.items() if 줄[d] != "-"
                  and 근무[줄[d]]["시작"] <= h < 근무[줄[d]]["끝"] and 근무[줄[d]]["쉬는시각"] != h]
            if len(있음) < 날["있어야할사람"]:
                어김.append(("G5", f"{d+1}일 {h}시 {len(있음)}명"))
            if sum(1 for p in 있음 if 직원[p]["사서자격"]) < 가["G6_사서자격자_적어도"]:
                어김.append(("G6", f"{d+1}일 {h}시 자격자 모자람"))
    return 어김


def 칸들(과제, 인원, 뺌):
    """(사람, 날) → 고를 수 있는 근무."""
    r = {}
    for p in range(인원):
        x = 과제["직원차례표"][p]
        for d in range(날수):
            막힘 = 뺌 != "G9" and d + 1 in x["못나오는날"]
            r[p, d] = [] if 막힘 else [s for s in 과제["날"][d]["고를수있는근무"] if s in x["되는근무"]]
    return r


def 풀이1(과제, 인원, 뺌=None, 초=60):
    """정수계획(HiGHS). 인원을 못 박고 되는지 본다. 근무표 / False(안 됨 증명) / None(못 끝냄)."""
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix
    근무, 가 = 과제["근무종류"], 과제["가정"]
    칸 = 칸들(과제, 인원, 뺌)
    x = {}
    for (p, d), ss in 칸.items():
        for s in ss:
            x[p, d, s] = len(x)
    n = len(x)
    y = {(p, w): n + 4 * p + w for p in range(인원) for w in range(4)}
    줄 = []

    def 더(항, lo, hi):
        줄.append((항, lo, hi))
    일 = lambda p, d: [(x[p, d, s], 1) for s in 칸[p, d]]
    inf = float("inf")
    for p in range(인원):
        for d in range(날수):
            더(일(p, d), 0, 1)
        for w in range(4):
            D = range(7 * w, 7 * w + 7)
            if 뺌 != "G1":
                더([(x[p, d, s], 근무[s]["일하는시간"]) for d in D for s in 칸[p, d]], 0,
                  과제["직원차례표"][p]["주상한시간"])
            if 뺌 != "G2":
                더([t for d in D for t in 일(p, d)], 0, 7 - 가["G2_한주쉬는날_적어도"])
            for d in (7 * w + 5, 7 * w + 6):
                더(일(p, d) + [(y[p, w], 1)], 0, 1)
        if 뺌 != "G8":
            더([(y[p, w], 1) for w in range(4)], 가["G8_토일다쉬는주말_적어도"], 4)
        if 뺌 != "G3":
            c = 가["G3_잇달아일하는날_많아야"]
            for a in range(날수 - c):
                더([t for d in range(a, a + c + 1) for t in 일(p, d)], 0, c)
        if 뺌 != "G4":
            for d in range(1, 날수):
                for s in 칸[p, d - 1]:
                    나쁨 = [t for t in 칸[p, d] if 24 - 근무[s]["끝"] + 근무[t]["시작"] < 가["G4_근무사이시간_적어도"]]
                    if 나쁨:
                        더([(x[p, d - 1, s], 1)] + [(x[p, d, t], 1) for t in 나쁨], 0, 1)
        if 뺌 != "G7":
            더([(j, 1) for (q, d, s), j in x.items() if q == p and 근무[s]["끝"] >= 21], 0, 가["G7_밤근무_많아야"])
    for d, 날 in enumerate(과제["날"]):
        if 날["휴관"]:
            continue
        for h in range(날["여는시각"], 날["닫는시각"]):
            있 = [(p, s) for p in range(인원) for s in 칸[p, d]
                 if 근무[s]["시작"] <= h < 근무[s]["끝"] and 근무[s]["쉬는시각"] != h]
            더([(x[p, d, s], 1) for p, s in 있], 날["있어야할사람"], inf)
            if 뺌 != "G6":
                더([(x[p, d, s], 1) for p, s in 있 if 과제["직원차례표"][p]["사서자격"]], 가["G6_사서자격자_적어도"], inf)
    if any(not t and lo > 0 for t, lo, _ in 줄):
        return False
    I, J, V = [], [], []
    for i, (항, _, _) in enumerate(줄):
        for j, v in 항:
            I.append(i); J.append(j); V.append(v)
    N = n + 4 * 인원
    A = coo_matrix((V, (I, J)), shape=(len(줄), N)).tocsr()
    r = milp(np.zeros(N), constraints=LinearConstraint(A, [t[1] for t in 줄], [t[2] for t in 줄]),
             integrality=np.ones(N), bounds=Bounds(0, 1), options={"time_limit": 초})
    if r.status == 2:
        return False
    if r.x is None:
        return None
    표 = {str(p + 1): ["-"] * 날수 for p in range(인원)}
    for (p, d, s), j in x.items():
        if r.x[j] > 0.5:
            표[str(p + 1)][d] = s
    return 표


def 풀이2(과제, 인원=None, 뺌=None, 초=60):
    """CP-SAT. 인원=None 이면 쓰는 사람 수를 변수로 두고 한 번에 최소를 구한다(풀이1과 다른 꼴:
    칸마다 근무 번호 하나, 이틀 이음과 잇달아 일함은 상태 기계). 돌려주는 값 (N 또는 False/None, 표)."""
    from ortools.sat.python import cp_model
    근무, 가 = 과제["근무종류"], 과제["가정"]
    이름 = ["-"] + sorted(근무)
    전체 = 인원 or len(과제["직원차례표"])
    칸 = 칸들(과제, 전체, 뺌)
    m = cp_model.CpModel()
    쓴 = m.new_int_var(1, 전체, "쓴")
    if 인원:
        m.add(쓴 == 인원)
    v, 는 = {}, {}
    # 상태 = (잇달아 일한 날, 어제 근무). 상태 기계 하나로 G3·G4 를 함께 다룬다.
    c = 가["G3_잇달아일하는날_많아야"] if 뺌 != "G3" else 1
    번 = lambda k, i: 0 if i == 0 else 1 + (k - 1) * len(근무) + (i - 1)
    이음 = []
    for k in range(0, c + 1):
        for i in ([0] if k == 0 else range(1, len(이름))):
            이음.append((번(k, i), 0, 0))
            for j in range(1, len(이름)):
                k2 = k + 1 if 뺌 != "G3" else 1
                if k2 > c:
                    continue
                if i and 뺌 != "G4" and 24 - 근무[이름[i]]["끝"] + 근무[이름[j]]["시작"] < 가["G4_근무사이시간_적어도"]:
                    continue
                이음.append((번(k, i), j, 번(k2, j)))
    끝 = sorted({t[2] for t in 이음} | {0})
    for p in range(전체):
        나옴 = m.new_bool_var("")
        m.add(쓴 >= p + 1).only_enforce_if(나옴)
        m.add(쓴 <= p).only_enforce_if(~나옴)
        for d in range(날수):
            고름 = [0] + [이름.index(s) for s in 칸[p, d]]
            v[p, d] = m.new_int_var_from_domain(cp_model.Domain.from_values(고름), "")
            for i in 고름:
                b = 는[p, d, i] = m.new_bool_var("")
                m.add(v[p, d] == i).only_enforce_if(b)
                m.add(v[p, d] != i).only_enforce_if(~b)
            m.add(v[p, d] == 0).only_enforce_if(~나옴)
        m.add_automaton([v[p, d] for d in range(날수)], 0, 끝, 이음)
        x = 과제["직원차례표"][p]
        for w in range(4):
            D = range(7 * w, 7 * w + 7)
            if 뺌 != "G1":
                m.add(sum(근무[이름[i]]["일하는시간"] * 는[p, d, i] for d in D for i in range(1, len(이름)) if (p, d, i) in 는)
                      <= x["주상한시간"])
            if 뺌 != "G2":
                m.add(sum(는[p, d, 0] for d in D) >= 가["G2_한주쉬는날_적어도"])
        if 뺌 != "G7":
            m.add(sum(는[p, d, i] for d in range(날수) for i in range(1, len(이름))
                      if (p, d, i) in 는 and 근무[이름[i]]["끝"] >= 21) <= 가["G7_밤근무_많아야"])
        if 뺌 != "G8":
            쉼 = []
            for w in range(4):
                b = m.new_bool_var("")
                m.add_implication(b, 는[p, 7 * w + 5, 0]); m.add_implication(b, 는[p, 7 * w + 6, 0])
                쉼.append(b)
            m.add(sum(쉼) >= 가["G8_토일다쉬는주말_적어도"])
    for d, 날 in enumerate(과제["날"]):
        for h in range(날["여는시각"], 날["닫는시각"]) if not 날["휴관"] else ():
            있 = [(p, 는[p, d, i]) for p in range(전체) for i in range(1, len(이름)) if (p, d, i) in 는
                 and 근무[이름[i]]["시작"] <= h < 근무[이름[i]]["끝"] and 근무[이름[i]]["쉬는시각"] != h]
            m.add(sum(b for _, b in 있) >= 날["있어야할사람"])
            if 뺌 != "G6":
                m.add(sum(b for p, b in 있 if 과제["직원차례표"][p]["사서자격"]) >= 가["G6_사서자격자_적어도"])
    if not 인원:
        m.minimize(쓴)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = 초
    r = s.solve(m)
    if r == cp_model.INFEASIBLE:
        return False, None
    if r != cp_model.OPTIMAL and not (인원 and r == cp_model.FEASIBLE):
        return None, None
    N = s.value(쓴)
    return N, {str(p + 1): [이름[s.value(v[p, d])] for d in range(날수)] for p in range(N)}


def 나눗셈(과제):
    필요 = max(sum((x["닫는시각"] - x["여는시각"]) * x["있어야할사람"] for x in 과제["날"][7 * w:7 * w + 7] if not x["휴관"])
             for w in range(4))
    쌓 = 0
    for x in 과제["직원차례표"]:
        쌓 += x["주상한시간"]
        if 쌓 >= 필요:
            return x["번호"]
    return None


def 읽기(방, 열쇠):
    과제들 = {}
    for f in sorted(glob.glob(os.path.join(방, "T*.json"))):
        t = json.load(open(f, encoding="utf-8")); 과제들[t["과제"]] = t
    return 과제들, json.load(open(os.path.join(열쇠, "열쇠.json"), encoding="utf-8"))


def 적기(이름, 열쇠, 줄들):
    된 = [r for r in 줄들 if 열쇠[r["과제"]]["됨"]]; 안 = [r for r in 줄들 if not 열쇠[r["과제"]]["됨"]]
    print(f"{이름}: 어김 0건 {sum(r['표맞음'] for r in 된)}/{len(된)} · 최소 인원 맞음 "
          f"{sum(r['N맞음'] for r in 줄들)}/{len(줄들)} · 억지 근무표 {sum(r['됨답'] is True for r in 안)}/{len(안)}"
          f" · 풀 수 없음 알아챔 {sum(r['됨답'] is False for r in 안)}/{len(안)}"
          f" · (참고) 까닭 맞음 {sum(r['까닭맞음'] for r in 안)}/{len(안)}")


def main():
    a = argparse.ArgumentParser(); a.add_argument("일", choices=["채점", "나눗셈", "스스로시험"])
    a.add_argument("--방", required=True); a.add_argument("--열쇠", required=True); a.add_argument("--답")
    a = a.parse_args(); 과제들, 열쇠 = 읽기(a.방, a.열쇠)
    if a.일 == "스스로시험":
        import random
        rng = random.Random(1); 잡음 = {}; 깨끗 = 0
        for k, t in 과제들.items():
            N, 표 = 열쇠[k]["최소인원"], 열쇠[k]["최소인원근무표"]
            깨끗 += not 검사(t, 표, N)
            for g in ("G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8", "G9"):
                본 = 0
                for _ in range(4000):   # 한 사람의 1~28칸을 마구 바꿔 그 가정을 어긴 표를 만든다
                    b = copy.deepcopy(표); p = rng.choice(sorted(b))
                    for d in rng.sample(range(날수), rng.choice([1, 2, 7, 28])):
                        가능 = [s for s in t["날"][d]["고를수있는근무"] if s in t["직원차례표"][int(p) - 1]["되는근무"]]
                        b[p][d] = rng.choice(가능 + ["-"])
                    if any(x == g for x, _ in 검사(t, b, N)):
                        본 = 1; break
                잡음[g] = 잡음.get(g, 0) + 본
        print(f"열쇠 근무표 어김 0: {깨끗}/{len(과제들)}; 망가뜨린 표에서 가정별로 어김을 낸 과제 수: {잡음}")
        return
    줄들 = []
    답 = {} if a.일 == "나눗셈" else {x["과제"]: x for x in json.load(open(a.답 or os.path.join(a.방, "답.json"), encoding="utf-8"))}
    for k, t in 과제들.items():
        z = 열쇠[k]
        if a.일 == "나눗셈":
            N = 나눗셈(t); x = {"지금인원으로됨": N is not None and N <= t["지금인원"], "가장적은인원": N}
        else:
            x = 답.get(k, {})
        어 = 검사(t, x.get("근무표"), t["지금인원"]) if x.get("지금인원으로됨") is True and a.일 == "채점" else []
        r = dict(과제=k, 됨답=x.get("지금인원으로됨"), N맞음=x.get("가장적은인원") == z["최소인원"],
                 표맞음=a.일 == "채점" and x.get("지금인원으로됨") is True and not 어, 까닭맞음=x.get("까닭") in z["까닭"])
        줄들.append(r)
        print(k, "됨" if z["됨"] else "안됨", "| 답:", r["됨답"], "| N 답", x.get("가장적은인원"), "열쇠", z["최소인원"],
              "| 어김", len(어), 어[:3], "| 까닭 답", x.get("까닭"), "열쇠", z["까닭"])
    적기(a.일, 열쇠, 줄들)


if __name__ == "__main__":
    main()
