#!/usr/bin/env python3
"""모델준비 문항 전체를 원문 파일과 기계로 맞댄다 (심화 2026-12-25 03:25 가 만듦).

검증 자리(하위 에이전트)가 뜨지 않는 바퀴에도 돌 수 있는 기계 점검이다.
검증을 대신하지 않는다 — '확인'으로 올리는 근거가 아니라, 검증에 넘기기 전·올린 뒤에 흠을 거르는 그물이다.

보는 것 (법령·자치법규를 근거로 든 문항만. 통계 문항은 갈래별 코드가 따로 센다)
 가) 근거의 원문 파일을 찾을 수 있는가 (조례: ordinSeq → data/ordinance/index.csv, 법령: 법 이름 → data/law/<법 이름>/)
 나) 옛 판인가 — 조례: 같은 자치법규ID 에 시행일이 더 늦고 오늘보다 이르거나 같은 판이 색인에 있는가
               법령: 근거의 lsiSeq 가 오늘 시행 중인 가장 새 파일의 MST 와 같은가
 다) 지문이 있는 문항: 지문이 원문에 글자 그대로 있는가 (띄어쓰기만 지우고 견줌. 통째로 없으면 줄마다 본다 — 여러 조·항을 추린 지문)
 라) 학습 쌍: 답 속의 수(숫자가 든 낱말)가 근거로 든 조의 글에 있는가. "근거 자료에 없음" 꼴 답은 건너뛴다
     - 계산 갈래는 답이 셈한 값이라 건너뛴다(값은 code/모델준비_계산*.py 가 다시 센다)
     - 걸린 것은 '틀림'이 아니라 '사람이 볼 것'이다(한글로 쓴 수, 셈한 값, 다른 조에서 온 값일 수 있다)
 마) 같은 이름의 조례·규칙이 시험과 학습 양쪽에 쓰였는가 (두 시군구가 함께 만든 쌍둥이 조례 — 나눔.md)

쓰기: python3 code/모델준비_원문맞대기_전체.py <gov-lib-data 경로> [--오늘 2026-12-25] [--자세히]
 바) 아직 시행 전인 판을 근거로 든 문항 (일부러 만든 '새 판' 문항인지 사람이 본다)
종료값: 가)·나)·다)·마) 가운데 하나라도 걸리면 1. 라)·바)는 수만 알리고 종료값에 넣지 않는다.
화면에는 문항 번호와 걸린 까닭만 찍는다(문항 글·원문 글은 찍지 않는다).
"""
import csv, glob, json, os, re, sys, datetime, collections

뿌리 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '모델준비')
붙임 = lambda s: re.sub(r'\s+', '', s or '')
이름줄임 = lambda s: re.sub(r'[\s·ㆍ‧]', '', s or '')


def 읽기(패턴):
    out = []
    for p in sorted(glob.glob(os.path.join(뿌리, 패턴))):
        for i, l in enumerate(open(p, encoding='utf-8'), 1):
            if l.strip():
                x = json.loads(l)
                x['_파일'] = os.path.relpath(p, 뿌리)
                out.append(x)
    return out


def 근거들(x):
    """[(출처 글, 위치 글, 주소)]"""
    g = x.get('근거', '')
    if isinstance(g, list):
        return [(d.get('출처', ''), d.get('위치', ''), d.get('주소', '')) for d in g]
    out = []
    for 쪽 in g.split(' / '):  # 조례와 규칙을 함께 든 근거는 ' / ' 로 나뉘어 있다
        m = re.search(r'\)\s*((?:제\s*\d+\s*조|별표).*)$', 쪽)
        out.append((쪽, m.group(1) if m else '', 쪽))
    return out


def 조글(원문, 조번호들):
    """원문에서 '제N조' 로 시작하는 덩어리를 모은다(가지 조 포함). 못 찾으면 빈 글."""
    덩어리 = re.split(r'\n(?=#* *제\d+조(?:의\d+)?\s*[ (（])', '\n' + 원문)
    out = []
    for d in 덩어리:
        m = re.match(r'#* *제(\d+)조', d.strip())
        if m and m.group(1) in 조번호들:
            out.append(d)
    return '\n'.join(out)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    G = os.path.join(sys.argv[1], 'data')
    오늘 = datetime.date.today().isoformat()
    if '--오늘' in sys.argv:
        오늘 = sys.argv[sys.argv.index('--오늘') + 1]
    자세히 = '--자세히' in sys.argv
    오늘8 = 오늘.replace('-', '')
    색인 = {r['자치법규일련번호']: r for r in csv.DictReader(open(G + '/ordinance/index.csv', encoding='utf-8-sig'))}
    판 = collections.defaultdict(list)
    for r in 색인.values():
        판[r['자치법규ID']].append(r)
    글집 = {}

    def 글(길):
        if 길 not in 글집:
            글집[길] = open(길, encoding='utf-8').read() if os.path.exists(길) else None
        return 글집[길]

    걸림 = collections.defaultdict(list)
    센 = collections.Counter()
    이름쪽 = collections.defaultdict(lambda: collections.defaultdict(set))
    for 쪽, 패턴 in [('시험', '시험/*.jsonl'), ('학습', '학습/*.jsonl'), ('대기', '대기/*.jsonl')]:
        for x in 읽기(패턴):
            번호 = f"{x['_파일']}:{x.get('번호', x.get('id'))}"
            원문들 = []
            조들 = set()
            for 출처, 위치, 주소 in 근거들(x):
                길 = None
                m = re.search(r'ordinSeq=(\d+)', 주소)
                m2 = re.search(r'lsiSeq=(\d+)', 주소)
                if m:
                    센[쪽 + ' 조례 근거'] += 1
                    r = 색인.get(m.group(1))
                    if not r:
                        걸림['가) 색인에 없는 일련번호'].append(번호)
                        continue
                    길 = f"{G}/ordinance/text/{r['경로']}.md"
                    if 쪽 != '대기':
                        이름쪽[이름줄임(r['자치법규명'])][쪽].add(번호)
                    새 = [q['시행일자'] for q in 판[r['자치법규ID']] if r['시행일자'] < q['시행일자'] <= 오늘]
                    if 새:
                        걸림['나) 더 새 판이 시행 중'].append(f'{번호} ({r["시행일자"]} → {max(새)})')
                elif m2:
                    센[쪽 + ' 법령 근거'] += 1
                    이름 = 출처.split('(')[0].strip()
                    파일 = sorted(f for f in glob.glob(f'{G}/law/{이름}/*.md') if os.path.basename(f)[:8] <= 오늘8)
                    if not 파일:
                        걸림['가) 법령 파일 못 찾음'].append(번호)
                        continue
                    길 = 파일[-1]
                    if m2.group(1) not in os.path.basename(길):
                        앞날 = [f for f in glob.glob(f'{G}/law/{이름}/*_{m2.group(1)}.md') if os.path.basename(f)[:8] > 오늘8]
                        if 앞날:  # 아직 시행 전인 판을 근거로 든 문항 — 물음에 시행일을 밝혔는지 사람이 본다
                            길 = 앞날[0]
                            걸림['바) 시행 전 판이 근거(물음에 날짜를 밝혔는지 볼 것)'].append(f'{번호} ({os.path.basename(길)[:8]} 시행)')
                        else:
                            걸림['나) 근거의 lsiSeq 가 시행 중인 판과 다름'].append(f'{번호} (지금 {os.path.basename(길)[:-3]})')
                else:
                    continue
                t = 글(길)
                if t is None:
                    걸림['가) 원문 파일 없음'].append(번호)
                    continue
                원문들.append(t)
                조들 |= set(re.findall(r'제\s*(\d+)\s*조', 위치))
            if not 원문들:
                continue
            센[쪽 + ' 맞댄 문항'] += 1
            if x.get('지문'):
                센[쪽 + ' 지문'] += 1
                j = 붙임(x['지문'])
                if not any(j in 붙임(t) for t in 원문들):
                    # '[○○ 조례]', '(줄임)' 같은 엮은이 줄과 별표의 셈식 줄(─)은 견주지 않는다
                    줄 = [붙임(l) for l in x['지문'].split('\n') if l.strip() and not re.fullmatch(r'\s*(\[[^\]]*\]|\(줄임\)|[─\-]+)\s*', l)]
                    안맞 = sum(1 for l in 줄 if not any(l in 붙임(t) for t in 원문들))
                    if 안맞:  # 줄이 모두 원문에 있으면 여러 조·항을 추린 지문으로 보고 넘긴다
                        걸림['다) 지문이 원문과 다름'].append(f'{번호} (줄 {len(줄)} 가운데 {안맞})')
                    else:
                        센[쪽 + ' 지문(추린 것 — 줄마다 원문에 있음)'] += 1
            if '답' in x and '질문' in x and x.get('갈래') != '계산' and not re.search(r'근거 자료에 없|정해져 있지 않|나와 있지 않|규정이 없|없습니다', x['답'][:80]):
                센[쪽 + ' 답 속 수를 본 쌍'] += 1
                별표 = any('별표' in 위치 for _, 위치, _ in 근거들(x))
                조 = 붙임(' '.join(조글(t, 조들) for t in 원문들)) if 조들 and not 별표 else 붙임(' '.join(원문들))
                # 물음에 이미 나온 수(사례의 수)는 답에 다시 나와도 근거 밖 보탬이 아니다
                조 += 붙임(x['질문'])
                온글 = 붙임(' '.join(원문들))
                수 = set(re.findall(r'\d[\d,.]*\d|\d', re.sub(r'제\s*\d+\s*조(의\s*\d+)?(제\s*\d+\s*항)?(제\s*\d+\s*호)?', '', x['답'])))
                없 = [s for s in 수 if s not in 조 and s.replace(',', '') not in 조.replace(',', '')]
                if 없:
                    아예 = [s for s in 없 if s not in 온글 and s.replace(',', '') not in 온글.replace(',', '')]
                    (걸림['라-1) 답 속 수가 그 법규 어디에도 없음(사람이 볼 것)'] if 아예 else 걸림['라-2) 답 속 수가 근거로 든 조 밖에 있음(사람이 볼 것)']).append(f'{번호} {sorted(아예 or 없)}')
    for 이름, 쪽들 in 이름쪽.items():
        if len(쪽들) == 2:
            걸림['마) 같은 이름의 조례·규칙이 시험과 학습 양쪽에'].append(f'{이름}: 시험 {len(쪽들["시험"])}·학습 {len(쪽들["학습"])}')
    print(f'기준일 {오늘} · ' + ' · '.join(f'{k} {v}' for k, v in sorted(센.items())))
    실패 = 0
    for k in sorted(걸림):
        v = list(dict.fromkeys(걸림[k]))
        print(f'{k}: {len(v)}')
        for s in (v if 자세히 else v[:8]):
            print('   ', s)
        if not k.startswith(('라', '바')):
            실패 = 1
    if not 걸림:
        print('걸린 것 없음')
    sys.exit(실패)


if __name__ == '__main__':
    main()
