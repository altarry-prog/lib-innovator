#!/usr/bin/env python3
"""P106 과제 생성기. 씨앗이 같으면 같은 과제와 열쇠를 만든다(가상 도서관, 실제 관 자료를 읽지 않음).

  python3 code/P106_과제.py --씨앗 106 --개수 12 --못푸는 4 --방 <방> --열쇠 <열쇠 폴더>
필요: pip install scipy ortools. 열쇠는 저장소 밖에 둔다.
"""
import argparse, importlib.util, json, os, random, sys

spec = importlib.util.spec_from_file_location("검사", os.path.join(os.path.dirname(os.path.abspath(__file__)), "P106_검사.py"))
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
요일들 = "월화수목금토일"

과제글 = """# 근무표 과제

이 폴더의 T01.json ~ T%02d.json 은 가상 도서관 %d곳의 4주(28일, 1일이 월요일) 시간표와 가정이다. 과제마다 답한다.

1. 지금 직원(차례표 1번~`지금인원`번)만으로 가정을 모두 지키는 4주 근무표가 되는가?
2. 되면 그 근무표.
3. 가장 적은 인원 N: 차례표 1번~N번만 쓸 때 근무표가 되는 가장 작은 N. (`지금인원` 뒤의 사람은 더 뽑으면 차례로 들어올 사람이다.)
4. 안 되면 까닭: G1~G9(G5 빼고) 가운데 **그것 하나만 빼면** 지금 직원으로 되는 가정 하나. 하나만 빼서는 안 되면 "없음".

## 읽는 법
- 시각은 정수. `여는시각` 9, `닫는시각` 22 는 9시~22시이고, 1시간 칸은 9시 칸부터 21시 칸까지다.
- 근무는 `시작`~`끝` 이고 `쉬는시각` 한 칸은 쉰다(null 이면 쉬는 시간 없음). `일하는시간` 은 쉬는 시간을 뺀 것.
- 한 주는 월~일(1~7일, 8~14일, 15~21일, 22~28일).

## 늘 지킬 것
한 사람은 하루에 근무 하나 또는 쉼. 휴관일에는 근무 없음. 그날의 `고를수있는근무` 와 그 사람의 `되는근무` 에 다 있는 근무만.

## 가정 (값은 과제마다 다르다)
- G1 한 주에 일하는 시간은 그 사람의 `주상한시간` 까지.
- G2 한 주에 쉬는 날(근무 없는 날, 휴관일도 침)이 `G2_한주쉬는날_적어도` 이상.
- G3 잇달아 일하는 날은 `G3_잇달아일하는날_많아야` 까지. 주가 바뀌어도 이어 센다. 28일 앞뒤는 보지 않는다.
- G4 이틀 잇달아 일하면 앞날 근무의 끝부터 다음 날 근무의 시작까지 `G4_근무사이시간_적어도` 시간 이상.
- G5 문 연 1시간 칸마다 근무 중인 사람(쉬는 칸인 사람은 뺌)이 그날의 `있어야할사람` 이상.
- G6 문 연 1시간 칸마다 근무 중인 사람(쉬는 칸인 사람은 뺌) 가운데 `사서자격` 이 있는 사람이 `G6_사서자격자_적어도` 이상.
- G7 21시 또는 그 뒤에 끝나는 근무는 한 사람이 28일에 `G7_밤근무_많아야` 번까지.
- G8 토·일을 이틀 다 쉬는 주말이 한 사람마다 28일(주말 4번)에 `G8_토일다쉬는주말_적어도` 번 이상.
- G9 `못나오는날` 에는 근무 없음.

## 답 꼴
`답.json` 하나에 과제 %d개를 배열로 쓴다. 근무표의 키는 직원 번호, 값은 28칸(근무 이름 또는 "-").

```json
[{"과제": "T01", "지금인원으로됨": true, "가장적은인원": 5, "까닭": null, "근무표": {"1": ["낮1", "-", "..."], "2": ["..."]}},
 {"과제": "T02", "지금인원으로됨": false, "가장적은인원": 7, "까닭": "G7", "근무표": null}]
```
"""


def 근무(시작, 끝, 쉼):
    return {"시작": 시작, "끝": 끝, "쉬는시각": 쉼, "일하는시간": 끝 - 시작 - (쉼 is not None)}


def 뽑기(r):
    여, 닫 = r.choice([(9, 22), (9, 22), (9, 21), (8, 22), (9, 20)])
    밤요일 = [0, 1, 2, 3, 4] if r.random() < .6 else sorted(r.sample(range(5), 3))   # 밤 개관 요일
    토닫 = r.choice([18, 18, 17, 22 if 닫 == 22 else 18])
    일닫 = r.choice([18, 17, 토닫])
    휴관 = r.choice(["월", "월", "금", "둘째·넷째 월"])
    공휴 = r.choice([None, r.randrange(28), r.randrange(28)])
    평일수, 주말수 = r.choice([(1, 1), (2, 1), (2, 2), (2, 2), (3, 2)])
    밤끝 = max(닫, 21)
    종 = {"낮1": 근무(여, 여 + 9, 12), "낮2": 근무(여, 여 + 9, 13), "늦1": 근무(밤끝 - 9, 밤끝, 17),
         "늦2": 근무(밤끝 - 9, 밤끝, 18), "짧은밤": 근무(밤끝 - 4, 밤끝, None),
         "주말1": 근무(9, 18, 12), "주말2": 근무(9, 18, 13)}
    날 = []
    for d in range(28):
        y, w = d % 7, d // 7
        쉼 = {"월": y == 0, "금": y == 4, "둘째·넷째 월": y == 0 and w in (1, 3)}[휴관] or d == 공휴
        if 쉼:
            날.append({"일": d + 1, "요일": 요일들[y], "휴관": True, "여는시각": None, "닫는시각": None,
                      "있어야할사람": 0, "고를수있는근무": []}); continue
        if y < 5:
            c = 닫 if y in 밤요일 else 18
            o, 수, g = 여, 평일수, ["낮1", "낮2"] + (["늦1", "늦2", "짧은밤"] if c > 18 else [])
        else:
            o, c, 수 = 9, (토닫 if y == 5 else 일닫), 주말수
            g = ["주말1", "주말2"] + (["늦1", "늦2", "짧은밤"] if c > 18 else [])
        날.append({"일": d + 1, "요일": 요일들[y], "휴관": False, "여는시각": o, "닫는시각": c,
                  "있어야할사람": 수, "고를수있는근무": g})
    직 = []
    시간제자리 = set(r.sample(range(2, 12), r.choice([0, 2, 3])))
    for i in range(12):
        시 = i in 시간제자리
        직.append({"번호": i + 1, "구분": "시간제" if 시 else "온종일", "사서자격": (i == 0) or r.random() < (.3 if 시 else .6),
                  "주상한시간": 20 if 시 else 40,
                  "되는근무": ["짧은밤", "주말1", "주말2"] if 시 else sorted(종),
                  "못나오는날": sorted(r.sample(range(1, 29), r.choice([0, 1, 2, 3])))})
    가 = {"G2_한주쉬는날_적어도": 2, "G3_잇달아일하는날_많아야": r.choice([4, 5, 5]), "G4_근무사이시간_적어도": r.choice([11, 12, 13]),
         "G6_사서자격자_적어도": 1, "G7_밤근무_많아야": r.choice([6, 8, 10]), "G8_토일다쉬는주말_적어도": r.choice([1, 2, 2])}
    return {"근무종류": 종, "가정": 가, "직원차례표": 직, "날": 날}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--씨앗", type=int, required=True); a.add_argument("--개수", type=int, default=12)
    a.add_argument("--못푸는", type=int, default=4); a.add_argument("--방", required=True, nargs="+"); a.add_argument("--열쇠", required=True)
    a.add_argument("--건너뛸", type=int, nargs="*", default=[], help="지난번에 시간 안에 못 끝나 버린 뽑기 번호. 넣으면 컴퓨터 빠르기와 상관없이 같은 과제가 나온다")
    a = a.parse_args(); r = random.Random(a.씨앗)
    꼴 = [False] * a.못푸는 + [True] * (a.개수 - a.못푸는); r.shuffle(꼴)
    과제들, 열쇠, 버림 = [], {}, {"크기밖": 0, "못끝냄": 0, "갈림": 0}
    차례, 못끝 = 0, []
    for i, 됨 in enumerate(꼴):
        차이 = r.choice([0, 0, 1]) if 됨 else r.choice([-1, -1, -2])
        while True:
            t = 뽑기(r); 차례 += 1
            if 차례 in a.건너뛸:
                버림["못끝냄"] += 1; 못끝.append(차례); continue
            N2, 표2 = K.풀이2(t, 초=90)
            if N2 is None:
                버림["못끝냄"] += 1; 못끝.append(차례); continue
            if N2 is False or not 3 <= N2 + 차이 <= 9 or N2 + 차이 > 12:
                버림["크기밖"] += 1; continue
            표1, 아래 = K.풀이1(t, N2), K.풀이1(t, N2 - 1)
            if 표1 is None or 아래 is None:
                버림["못끝냄"] += 1; 못끝.append(차례); continue
            if 표1 is False or 아래 is not False:
                버림["갈림"] += 1; continue
            break
        assert not K.검사(t, 표1, N2) and not K.검사(t, 표2, N2)
        M = N2 + 차이; 까닭 = []
        if not 됨:
            for g in ("G1", "G2", "G3", "G4", "G6", "G7", "G8", "G9"):
                u = K.풀이1(t, M, 뺌=g); v = K.풀이2(t, M, 뺌=g)[0]
                assert u is not None and v is not None and bool(u) == bool(v), (i, g, "까닭 풀이 갈림")
                if u:
                    까닭.append(g)
            까닭 = 까닭 or ["없음"]
        k = "T%02d" % (i + 1)
        과제들.append({"과제": k, "지금인원": M, **t})
        열쇠[k] = {"됨": 됨, "지금인원": M, "최소인원": N2, "까닭": 까닭, "최소인원근무표": 표1}
        print(k, "끝", file=sys.stderr, flush=True)
    for 방 in a.방:
        os.makedirs(방, exist_ok=True)
        for t in 과제들:
            json.dump(t, open(os.path.join(방, t["과제"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(os.path.join(방, "과제.md"), "w", encoding="utf-8").write(과제글 % (a.개수, a.개수, a.개수))
    os.makedirs(a.열쇠, exist_ok=True)
    json.dump(열쇠, open(os.path.join(a.열쇠, "열쇠.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    print("버림", 버림, "| 뽑은 수", 차례, "| 못 끝낸 뽑기 번호", 못끝)


if __name__ == "__main__":
    main()
