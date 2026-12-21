#!/usr/bin/env python3
"""P017 낱말 바닥선에 칸 색인을 준 판 (2026-12-22 08:21, 연구원)

  python3 code/P017_바닥선_칸색인.py <gov-lib-data 경로> <응시용 질문.csv> <답.csv> [칸점수=1]
  python3 code/P017_바닥선_칸색인.py --열쇠 <정답.csv>     # 정답 자료의 칸을 열어야 문턱을 넘는 문항 세기

code/P017_근거생성기_바닥선.py 의 '답하기'에서 바뀌는 것은 점수 하나뿐이다(돌리기 전에 정함, 한 번만 잼):
  질문의 내용 낱말이 '자료 이름+폴더'에 없고 그 자료의 칸 이름(lab/board/P017/칸색인.csv '칸이름')에 들어 있으면 +1점.
  이름에 있으면 지금처럼 2점(칸에도 있어도 더하지 않음). 지역 낱말은 칸에서 찾지 않는다. 문턱·동점·연도·이용조건 판정은 그대로.
칸점수=0 으로 돌리면 옛 바닥선 답과 똑같아야 한다(재현 확인).
"""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P017_근거생성기_바닥선 as B  # noqa: E402

L = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
칸 = {(r['저장소'], r['자료id']): r['칸이름'] for r in
     csv.DictReader(open(os.path.join(L, 'lab/board/P017/칸색인.csv'), encoding='utf-8-sig'))}




def 점수(ws, 자료명, 칸글, 칸점):
    내용 = [w for w in ws if w not in B.지역]
    s = sum(2 for w in 내용 if w in 자료명) + sum(1 for w in ws if w in B.지역 and w in 자료명)
    return s, s + 칸점 * sum(1 for w in 내용 if w not in 자료명 and w in 칸글), (4 if len(내용) >= 2 else 2)


def 답하기(root, 질문, 답, 칸점):
    """1등 자료를 칸 점수로 고른 뒤, 나머지 판정은 옛 '답하기'에 그 자료 하나만 든 색인을 주어 그대로 시킨다."""
    import tempfile, shutil
    idx = json.load(open(os.path.join(root, 'catalog/all_index.json'), encoding='utf-8'))['자료']
    칸이름 = ['번호', '판정', '경로', '이용조건', '점수', '이유', '낱말']
    out = []
    본 = json.load
    qs = list(csv.DictReader(open(질문, encoding='utf-8-sig')))
    t = tempfile.mkdtemp()
    for q in qs:
        ws = B.낱말(q['질문'])
        best, bs, 필요 = None, 0, 0
        for e in idx:
            _, s, 필요 = 점수(ws, e.get('자료', '') + ' ' + e.get('폴더', ''), 칸.get((e['저장소'], e['폴더']), ''), 칸점)
            if s > bs:
                best, bs = e, s
        if best is None or bs < 필요:
            out.append(dict(번호=q['번호'], 판정='없음', 경로='', 이용조건='', 점수=bs, 이유='색인에서 낱말 맞는 자료 부족', 낱말=' '.join(ws)))
            continue
        # 고른 자료 하나만 든 색인으로 옛 코드를 부른다. 이름에 질문 낱말을 붙여 문턱만 넘기고, 연도 판정에 안 섞이게 숫자는 붙이지 않는다.
        하나 = dict(best); 하나['자료'] = best['자료'] + ' ' + ' '.join(w for w in ws if not any(c.isdigit() for c in w))
        qf, af = os.path.join(t, 'q.csv'), os.path.join(t, 'a.csv')
        with open(qf, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f); w.writerow(['번호', '질문']); w.writerow([q['번호'], q['질문']])
        json.load = lambda f, *a, **k: {'자료': [하나]}
        try:
            sys.stdout, 화면 = open(os.devnull, 'w'), sys.stdout
            B.답하기(root, qf, af)
        finally:
            sys.stdout = 화면; json.load = 본
        r = next(csv.DictReader(open(af, encoding='utf-8-sig')))
        r['점수'] = bs
        out.append(r)
    shutil.rmtree(t)
    with open(답, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=칸이름); w.writeheader(); w.writerows(out)


def 열쇠보기(정답):
    이름들 = {}
    for r in csv.DictReader(open(os.path.join(L, 'lab/board/P017/칸색인.csv'), encoding='utf-8-sig')):
        이름들[f"{r['저장소']}/{r['자료id']}"] = r['자료'] + ' ' + r['자료id']
    n = 0; 이미 = 0; 칸으로 = []; 그래도 = 0; 칸없음 = 0
    for g in csv.DictReader(open(정답, encoding='utf-8-sig')):
        if g['정답판정'] == '없음':
            continue
        n += 1
        ws = B.낱말(g['질문'])
        후보 = [k for p in g['정답경로'].split('|') for k in 이름들 if k == p or k.startswith(p + '/')]
        점 = [점수(ws, 이름들[k], 칸.get(tuple(k.split('/', 1)), ''), 1) for k in 후보]
        if not 점: 칸없음 += 1; print('색인에 정답 폴더 없음', g['번호'], g['정답경로']); continue
        if any(a >= z for a, _, z in 점): 이미 += 1
        elif any(b >= z for _, b, z in 점): 칸으로.append(g['번호'])
        else: 그래도 += 1
    print(f'답할 수 있는 문항 {n}: 제목만으로 문턱 넘음 {이미}, 칸을 더해야 넘음 {len(칸으로)} {칸으로}, 칸을 더해도 못 넘음 {그래도}, 색인에 폴더 없음 {칸없음}')


if __name__ == '__main__':
    if sys.argv[1] == '--열쇠':
        열쇠보기(sys.argv[2])
    else:
        답하기(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1)
