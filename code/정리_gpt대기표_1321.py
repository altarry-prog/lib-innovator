#!/usr/bin/env python3
"""gpt 대기표 만들기 (2026-12-22 13:21 정리) — lab/claims 의 지금 상태로 lab/board/_안건/gpt-대기표.csv 를 새로 쓴다.

  python3 code/정리_gpt대기표_1321.py ["2026-12-22 13:40"]     # 기다린 시간을 재는 때(안 주면 지금)
규칙
 - `대체됨`·`철회` 는 뺀다.
 - 원천: '원천_공개' 칸 → 없으면 메모의 '원천 공개/비공개/섞임'. 비공개가 섞이면 비공개. 둘 다 없으면 '안 적힘'(짐작하지 않음).
 - 대기 시작: 메모의 'gpt 대기(…부터' 가운데 마지막 것(문장을 고치고 다시 기다리면 새로 센다).
 - 바깥 대조: 메모·검증원_계산 칸에서 gpt 가 값을 견준 글의 브랜치 이름(가장 늦은 것).
   '확인 못 함'·'지적'·'에 따라 다름'만 있는 것은 대조로 치지 않는다. 'gpt 0900 같음' 같은 줄임은 2026-12-22-0900 으로 편다.
   브랜치 이름 없이 'GPT 와 일치'라고만 적힌 12-21 첫날 것은 빈칸으로 두고 덧붙임에 적는다.
 - 일부만 견준 것(C032-01)은 대조로 치지 않고 덧붙임에 적는다.
 - 문제 상태: problems.md·problems-닫힘.md 의 상태 칸이 진행·후보·막힘이면 열림, 나머지는 닫힘.
"""
import csv, datetime as dt, re, sys
from pathlib import Path
import yaml

R = Path(__file__).resolve().parent.parent
지금 = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).replace(tzinfo=None)
기준 = dt.datetime.strptime(sys.argv[1], '%Y-%m-%d %H:%M') if len(sys.argv) > 1 else 지금
첫날 = {'C001-08', 'C003-03', 'C008-05', 'C010-05', 'C010-14', 'C017-09'}   # 메모를 눈으로 읽어 고름
일부만 = {'C032-01': '표준데이터 집계만 같음, 자료실 시간은 확인 못 함'}   # 이것도 눈으로 읽어 고름. 대조로 치지 않음

문제 = {}
for f in ('problems-닫힘.md', 'problems.md'):
    for z in (R / 'lab' / f).read_text(encoding='utf-8').splitlines():
        m = re.match(r'\| (P\d{3}) \|', z)
        if m:
            문제[m[1]] = '열림' if re.match(r'진행|후보|막힘', z.split('|')[6].strip()) else '닫힘'


def 원천(c, 메모):
    칸 = str(c.get('원천_공개') or '')
    m = re.search(r'원천(?:에)? ?(공개|비공개|섞임)[^|]{0,20}', 메모)
    if '비공개' in 칸 or m and ('비공개' in m[0] or m[1] == '섞임'):
        return '비공개'
    return '공개' if 칸 or m else '안 적힘'


def 대조(c):
    된것, 못함 = set(), set()
    for 칸 in ('메모', '검증원_계산'):
        for 조각 in re.split(r'\|+', str(c.get(칸) or '')):
            이름 = {x for x in re.findall(r'gpt[ /]*(?:gpt/)?(20\d\d-\d\d-\d\d-\d{4})', 조각)}
            이름 |= {'2026-12-22-' + x for x in re.findall(r'gpt (\d{4}) 같음', 조각)}
            if 'gpt 두 번(2307·2313) 모두 같음' in 조각:
                이름.add('2026-12-21-2313')
            for n in 이름:
                나쁨 = '같음' not in 조각 and re.search(r'확인 못 함|지적|에 따라 다름|탓', 조각)
                (못함 if 나쁨 or '— 확인 못 함' in 조각 else 된것).add(n)
    return 된것, 못함 - 된것


def 시작(메모):
    m = re.findall(r'gpt 대기\((?:20\d\d-)?(\d\d)-(\d\d) (\d\d)(?::(\d\d)|시)부터', 메모)
    return dt.datetime(2026, int(m[-1][0]), int(m[-1][1]), int(m[-1][2]), int(m[-1][3] or 0)) if m else None


줄 = []
for f in sorted((R / 'lab/claims').glob('P*.yaml')):
    for c in yaml.safe_load(f.read_text(encoding='utf-8')):
        if c['상태'] in ('대체됨', '철회'):
            continue
        메모 = str(c.get('메모') or ''); 된것, 못함 = 대조(c)
        if c['id'] in 일부만:
            된것, 못함 = set(), 된것 | 못함
        s = 시작(메모)
        덧 = 'gpt 글과 같음(12-21 첫날, 브랜치 이름 없음)' if c['id'] in 첫날 and not 된것 else \
            ('gpt 가 봤으나 대조 못 함: ' + ' '.join(sorted(못함)) + (f" ({일부만[c['id']]})" if c['id'] in 일부만 else '') if 못함 and not 된것 else '')
        줄.append({'주장': c['id'], '문제': f.stem, '상태': c['상태'], '원천': 원천(c, 메모),
                   '대기 시작': s.strftime('%Y-%m-%d %H:%M') if s else '', '바깥 대조': max(된것, default=''),
                   '문제 상태': 문제.get(f.stem, '목록에 없음'), '표 만든 때': 지금.strftime('%Y-%m-%d %H:%M'), '덧붙임': 덧})
with open(R / 'lab/board/_안건/gpt-대기표.csv', 'w', encoding='utf-8', newline='') as g:
    w = csv.DictWriter(g, list(줄[0])); w.writeheader(); w.writerows(줄)

확인 = [z for z in 줄 if z['상태'] == '확인']
print(f"줄 {len(줄)} · 확인 {len(확인)} · 그중 바깥 대조까지 {sum(bool(z['바깥 대조']) for z in 확인)}"
      f" (따로: 첫날 이름 없이 같음 {sum(z['덧붙임'].startswith('gpt 글과') for z in 확인)}, 대조 못 함 {sum('못 함' in z['덧붙임'] for z in 확인)})")
print('원천', {k: sum(z['원천'] == k for z in 줄) for k in ('공개', '비공개', '안 적힘')},
      '| 원천 안 적힘 가운데 바깥 대조 없음', sum(z['원천'] == '안 적힘' and not z['바깥 대조'] for z in 줄))
빈 = [z for z in 줄 if z['원천'] == '공개' and not z['바깥 대조']]
시간 = lambda z: (기준 - dt.datetime.strptime(z['대기 시작'], '%Y-%m-%d %H:%M')).total_seconds() / 3600
기 = sorted((z for z in 빈 if z['대기 시작']), key=lambda z: (z['대기 시작'], z['주장']))
print(f"공개인데 대조 없음 {len(빈)} (확인 {sum(z['상태'] == '확인' for z in 빈)}·미검증 {sum(z['상태'] == '미검증' for z in 빈)},"
      f" 열린 문제 {sum(z['문제 상태'] == '열림' for z in 빈)}, 대기 시작 안 적힘 {len(빈) - len(기)}: {' '.join(z['주장'] for z in 빈 if not z['대기 시작'])})")
if 기:
    늦 = [z for z in 기 if 시간(z) > 12]
    print(f"가장 오래: {' '.join(z['주장'] for z in 기 if z['대기 시작'] == 기[0]['대기 시작'])} {기[0]['대기 시작']}부터 {시간(기[0]):.1f}시간")
    print(f"12시간 넘음 {len(늦)} (미검증 {sum(z['상태'] == '미검증' for z in 늦)}): {' '.join(z['주장'] for z in 늦)}")
