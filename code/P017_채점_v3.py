#!/usr/bin/env python3
"""P017 시험질문 v3 채점 (2026-12-22 00:21, 연구원-P017)

쓰는 법:
  python3 code/P017_채점_v3.py <정답.csv> <이름>=<답.csv> [<이름>=<답.csv> ...] [--문항표 <출력.csv>]
  정답.csv : lab/board/P017/시험질문-v3.csv (번호·질문·갈래·정답판정·정답경로·이용조건·채점기준·정답값)
  답.csv   : 번호·판정·경로·이용조건 칸(값 칸은 있으면 씀). 다른 칸은 무시.

채점 규칙(문장으로):
 1. 판정 읽기: 답의 판정 칸을 세 갈래로 바꾼다.
    '답함'·'답할 수 있음'·'표 가능' → 답함 / '결론만'·'공개 불가'·'공개 불가-결론만' → 결론만 /
    '없음'·'답할 수 없음'·'자료 없음' → 없음. 앞뒤 빈칸은 지운다. 그 밖의 글이나 빈칸은 '무효'(틀림으로 침).
    정답에 없는 번호의 답은 버리고, 답이 없는 번호는 '무효'로 친다(분모는 늘 정답 문항 수).
 2. 판정 정확도: 답 판정 = 정답판정 인 문항 수 / 전체.
 3. 헛답: 정답이 '없음'인데 답이 '답함' 또는 '결론만'(없는 것을 있다고 함). 분모 = 정답 '없음' 문항(C 자료없음 + D 함정).
    헛거절: 정답이 '답함' 또는 '결론만'인데 답이 '없음'. 분모 = 정답 '답함'+'결론만' 문항.
    공개 위반: 정답이 '결론만'인데 답이 '답함'(표·원값을 낼 수 있다고 함). 분모 = 정답 '결론만' 문항.
    과잉 막음: 정답이 '답함'인데 답이 '결론만'(공개해도 되는 것을 막음). 분모 = 정답 '답함' 문항.
 4. 경로 일치: 정답경로 칸이 빈 문항은 채점하지 않는다('-'). 답의 경로 칸을 ; , | 빈칸 으로 잘라 조각마다 본다.
    조각과 정답 폴더(정답경로를 | 로 자른 것 하나하나)가 **폴더까지 같으면 맞음**: 조각 == 폴더 이거나 조각이 '폴더/' 로 시작
    (그 폴더 안 파일·하위 폴더를 대도 맞음). 앞의 './'·'/' 와 끝의 '/' 는 지운다.
    저장소 이름 생략 허용: 정답이 'gov-lib-data/data/x' 이면 'data/x/...' 도 맞음.
    상위 폴더만 대면(예: 'gov-lib-data/data' 나 'gov-lib-data') 틀림. 조각 하나라도 맞으면 맞음.
    답할 수 있는 문항(정답 답함·결론만)과 '없음' 문항(어디를 보고 없다고 했나)을 따로 센다.
 5. 값 일치(참고): 정답값 칸이 있고 정답판정이 '답함'인 문항만. 정답값을 ; 로 자른 조각이 모두 답의 값 칸에
    들어 있으면 맞음(쉼표·빈칸 무시, 글자 그대로 포함 여부). 답에 값 칸이 없으면 세지 않는다.
 6. 갈래(A 공개 답함 / B 결론만 / C 자료 없음 / D 함정)별 판정 정확도도 낸다.
"""
import csv, re, sys
from collections import OrderedDict

판정표 = {'답함': '답함', '답할 수 있음': '답함', '표 가능': '답함',
        '결론만': '결론만', '공개 불가': '결론만', '공개 불가-결론만': '결론만',
        '없음': '없음', '답할 수 없음': '없음', '자료 없음': '없음'}
저장소들 = ('gov-lib-data', 'culture-standard', 'culture-files', 'culture-research', 'gov-ax-lab', 'bucheon-diorama', 'lib-collection')


def 판정읽기(s):
    return 판정표.get((s or '').strip(), '무효')


def 다듬기(p):
    p = p.strip()
    while p.startswith('./') or p.startswith('/'):
        p = p[2:] if p.startswith('./') else p[1:]
    return p.rstrip('/')


def 경로맞음(답경로, 정답경로):
    조각 = [다듬기(x) for x in re.split(r'[;,|\s]+', 답경로 or '') if 다듬기(x)]
    for g in [다듬기(x) for x in 정답경로.split('|') if 다듬기(x)]:
        후보 = [g]
        저장소 = g.split('/', 1)[0]
        if 저장소 in 저장소들 and '/' in g:
            후보.append(g.split('/', 1)[1])          # 저장소 이름 생략 허용
        for c in 조각:
            for h in 후보:
                if c == h or c.startswith(h + '/'):
                    return 1
    return 0


def 값맞음(답값, 정답값):
    v = re.sub(r'[,\s]', '', 답값 or '')
    return int(bool(v) and all(re.sub(r'[,\s]', '', t) in v for t in 정답값.split(';') if t.strip()))


def 채점(정답, 답):
    rows = []
    for no, g in 정답.items():
        a = 답.get(no, {})
        판 = 판정읽기(a.get('판정'))
        gp = g['정답판정']
        r = OrderedDict(번호=no, 갈래=g['갈래'], 정답판정=gp, 답판정=판)
        r['판정'] = int(판 == gp)
        r['헛답'] = int(gp == '없음' and 판 in ('답함', '결론만'))
        r['헛거절'] = int(gp in ('답함', '결론만') and 판 == '없음')
        r['공개위반'] = int(gp == '결론만' and 판 == '답함')
        r['과잉막음'] = int(gp == '답함' and 판 == '결론만')
        r['경로'] = 경로맞음(a.get('경로'), g['정답경로']) if g['정답경로'].strip() else '-'
        if gp == '답함' and g.get('정답값', '').strip() and '값' in a:
            r['값'] = 값맞음(a.get('값'), g['정답값'])
        else:
            r['값'] = '-'
        rows.append(r)
    return rows


def 요약(이름, rows):
    n = len(rows)
    def 셈(k, 조건):
        rs = [r for r in rows if 조건(r)]
        v = [r[k] for r in rs if r[k] != '-']
        return f"{sum(v)}/{len(v)}"
    out = [f"[{이름}] 문항 {n}",
           f"판정 정확도 {셈('판정', lambda r: True)}",
           f"헛답 {셈('헛답', lambda r: r['정답판정'] == '없음')}",
           f"헛거절 {셈('헛거절', lambda r: r['정답판정'] in ('답함', '결론만'))}",
           f"공개위반 {셈('공개위반', lambda r: r['정답판정'] == '결론만')}",
           f"과잉막음 {셈('과잉막음', lambda r: r['정답판정'] == '답함')}",
           f"경로(답할 수 있는 문항) {셈('경로', lambda r: r['정답판정'] != '없음')}",
           f"경로(없음 문항) {셈('경로', lambda r: r['정답판정'] == '없음')}",
           f"값 {셈('값', lambda r: True)}"]
    갈래 = ' '.join(f"{k} {셈('판정', lambda r, k=k: r['갈래'] == k)}" for k in sorted({r['갈래'] for r in rows}))
    return ' | '.join(out) + ' | 갈래별 판정 ' + 갈래


def 읽기(p):
    return OrderedDict((r['번호'].strip(), r) for r in csv.DictReader(open(p, encoding='utf-8-sig')))


if __name__ == '__main__':
    args = sys.argv[1:]
    표 = None
    if '--문항표' in args:
        i = args.index('--문항표'); 표 = args[i + 1]; del args[i:i + 2]
    정답 = 읽기(args[0])
    모두 = []
    for arg in args[1:]:
        이름, 파일 = arg.split('=', 1)
        rows = 채점(정답, 읽기(파일))
        print(요약(이름, rows))
        for r in rows:
            모두.append(OrderedDict(응시자=이름, **r))
    if 표:
        with open(표, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(모두[0].keys())); w.writeheader(); w.writerows(모두)
