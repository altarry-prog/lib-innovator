#!/usr/bin/env python3
"""P017 채점 v3.1 — 엄격판·정규화판 (2026-12-22 03:21, 연구원-P017).

  python3 code/P017_채점_v3_1.py <정답.csv> <이름>=<답.csv> ... [--정규화] [--문항표 <출력.csv>]
  python3 code/P017_채점_v3_1.py --넷 [<lib-innovator 경로>]     # v3·v3.1 열쇠 × 엄격·정규화 4칸 표를 찍는다

판정·헛답·헛거절·공개 위반·과잉 막음·경로 규칙은 code/P017_채점_v3.py 와 똑같다(그 파일의 함수를 그대로 부른다).
바뀌는 것은 '값' 하나와, v3.1 열쇠의 정답값 문법뿐이다.

정답값 문법: ';' 로 자른 조각은 모두 있어야 맞음. v3.1 부터 '||' 는 대안(어느 한쪽이 다 맞으면 맞음).
  엄격판은 v3 규칙 그대로(쉼표·빈칸만 지우고 글자 그대로 포함). 단 '||' 가 있으면 대안마다 같은 규칙을 적용.

정규화판 규칙(글로 먼저 — 2026-12-22 03:21 정함):
 N1 날짜: 'YYYY-MM-DD'·'YYYY.MM.DD'·'YYYY/MM/DD'·'YYYY년 M월 D일' 을 'YYYYMMDD' 여덟 자리로 바꾼다(정답·답 모두).
 N2 쉼표·빈칸: 숫자 사이 천 단위 쉼표와 모든 빈칸을 지운다.
 N3 숫자 조각: 정답 조각이 '숫자(+단위 글자)' 꼴이면(예 '6위', '43332', '-3.97', '12.5%') 숫자로 본다.
    답의 값 칸에서 숫자를 모두 뽑는다(앞에 숫자가 없는 '-' 는 음수 부호, '2025-01' 의 '-' 는 부호가 아님).
    정답 숫자 k 의 소수 자릿수를 d 라 할 때, 답 숫자 a 가 round(a, d) == k 이면 맞음.
    (반올림 허용: 43331.6 → 43332. % 자릿수: 정답 -3.97 에 답 -3.966 도 맞음, 답 -4.0 은 틀림.)
    단위 글자(위·명·권·곳·개교·건·%·원 등)는 보지 않는다.
    한 답 숫자는 정답 조각 하나에만 쓴다(같은 숫자가 두 번 필요하면 답에도 두 번 있어야 함).
 N4 글 조각(숫자 꼴이 아닌 것, 예 영화 제목): N2 뒤 글자 그대로 포함인지 본다. 이때 시도 이름 옛/새를 맞춘다:
    강원도→강원특별자치도, 전라북도→전북특별자치도, 제주도→제주특별자치도(정답·답 모두 새 이름으로).
 N5 판정·경로·헛답 등은 정규화하지 않는다(값 칸만).
 한계: N3 은 느슨하다 — 답이 숫자를 많이 늘어놓으면 우연히 맞을 수 있다. 그래서 정규화판 값은 늘 엄격판 값과 같이 낸다.
"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P017_채점_v3 as v3  # noqa: E402

시도옛새 = {'강원도': '강원특별자치도', '전라북도': '전북특별자치도', '제주도': '제주특별자치도'}
날짜식 = [re.compile(r'(\d{4})[-./](\d{1,2})[-./](\d{1,2})'), re.compile(r'(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일')]
숫자식 = re.compile(r'(?<![\d.])-?\d+(?:\.\d+)?')


def 날짜(s):
    for p in 날짜식:
        s = p.sub(lambda m: f"{m.group(1)}{int(m.group(2)):02d}{int(m.group(3)):02d}", s)
    return s


def 다듬(s):
    s = 날짜(s or '')
    s = re.sub(r'(?<=\d),(?=\d{3})', '', s)
    for a, b in 시도옛새.items():   # 옛 이름은 새 이름 안에 글자로 들어 있지 않아 그대로 바꿔도 된다
        s = s.replace(a, b)
    return re.sub(r'\s+', '', s)


def 숫자들(s):
    # '2025-01' 같은 붙은 '-' 는 부호가 아님: 앞 글자가 숫자면 부호 떼기
    out = []
    for m in 숫자식.finditer(s):
        t = m.group(0)
        if t.startswith('-') and m.start() > 0 and s[m.start() - 1].isdigit():
            t = t[1:]
        out.append(float(t))
    return out


def 조각숫자(t):
    m = re.fullmatch(r'(-?\d+(?:\.\d+)?)[^\d]*', t)
    if not m:
        return None
    x = m.group(1)
    return float(x), (len(x.split('.')[1]) if '.' in x else 0)


def 정규화맞음(답값, 정답값):
    a = 다듬(답값)
    if not a:
        return 0
    for 대안 in 정답값.split('||'):
        남은 = 숫자들(a)
        ok = True
        for t in [다듬(x) for x in 대안.split(';') if x.strip()]:
            n = 조각숫자(t)
            if n is None:
                ok = ok and (t in a)
                continue
            k, d = n
            hit = next((i for i, v in enumerate(남은) if round(v, d) == round(k, d)), None)
            if hit is None:
                ok = False
            else:
                남은.pop(hit)
        if ok:
            return 1
    return 0


def 엄격맞음(답값, 정답값):
    return int(any(v3.값맞음(답값, 대안) for 대안 in 정답값.split('||')))


def 채점(정답, 답, 정규화=False):
    rows = v3.채점(정답, 답)
    for r in rows:
        g, a = 정답[r['번호']], 답.get(r['번호'], {})
        if g['정답판정'] == '답함' and g.get('정답값', '').strip() and '값' in a:
            r['값'] = (정규화맞음 if 정규화 else 엄격맞음)(a.get('값'), g['정답값'])
        else:
            r['값'] = '-'
    return rows


def 셈(rows, k, 조건):
    v = [r[k] for r in rows if 조건(r) and r[k] != '-']
    return sum(v), len(v)


def 넷(L):
    B = os.path.join(L, 'lab/board/P017')
    열쇠 = {'v3': 'lab/board/P017/시험질문-v3.csv', 'v3.1': 'lab/board/P017/시험질문-v3.1.csv'}
    답들 = [('눈가림1', '시험3단계_눈가림_답_v3_0121.csv'), ('눈가림2', '시험3단계_눈가림_답_v3_0221_2.csv'),
          ('눈가림3', '시험3단계_눈가림_답_v3_0221_3.csv'), ('바닥선', '시험3단계_바닥선_답_v3.csv')]
    표 = []
    print('| 열쇠 | 값 채점 | 응시자 | 값 | 판정 | 헛답 | 헛거절 | 공개 위반 | 과잉 막음 | 경로(답할 수 있음) | 경로(없음) |')
    print('|---|---|---|---|---|---|---|---|---|---|---|')
    for kn, kp in 열쇠.items():
        정답 = v3.읽기(os.path.join(L, kp))
        for 정규화 in (False, True):
            for 이름, f in 답들:
                rows = 채점(정답, v3.읽기(os.path.join(B, f)), 정규화)
                c = {
                    '값': 셈(rows, '값', lambda r: True),
                    '판정': 셈(rows, '판정', lambda r: True),
                    '헛답': 셈(rows, '헛답', lambda r: r['정답판정'] == '없음'),
                    '헛거절': 셈(rows, '헛거절', lambda r: r['정답판정'] in ('답함', '결론만')),
                    '공개위반': 셈(rows, '공개위반', lambda r: r['정답판정'] == '결론만'),
                    '과잉막음': 셈(rows, '과잉막음', lambda r: r['정답판정'] == '답함'),
                    '경로답': 셈(rows, '경로', lambda r: r['정답판정'] != '없음'),
                    '경로없음': 셈(rows, '경로', lambda r: r['정답판정'] == '없음')}
                s = lambda k: ('—' if c[k][1] == 0 else f"{c[k][0]}/{c[k][1]}")
                print(f"| {kn} | {'정규화' if 정규화 else '엄격'} | {이름} | " + ' | '.join(s(k) for k in c) + ' |')
                for r in rows:
                    표.append(dict(열쇠=kn, 값채점='정규화' if 정규화 else '엄격', 응시자=이름, **r))
    out = os.path.join(B, '시험3단계_채점_v3_1_넷.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(표[0].keys())); w.writeheader(); w.writerows(표)
    print('문항표', out)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--넷':
        넷(args[1] if len(args) > 1 else '/home/claude/lib-innovator'); sys.exit()
    정규화 = '--정규화' in args
    if 정규화:
        args.remove('--정규화')
    표 = None
    if '--문항표' in args:
        i = args.index('--문항표'); 표 = args[i + 1]; del args[i:i + 2]
    정답 = v3.읽기(args[0]); 모두 = []
    for arg in args[1:]:
        이름, 파일 = arg.split('=', 1)
        rows = 채점(정답, v3.읽기(파일), 정규화)
        print(v3.요약(이름, rows))
        모두 += [dict(응시자=이름, **r) for r in rows]
    if 표:
        with open(표, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(모두[0].keys())); w.writeheader(); w.writerows(모두)
