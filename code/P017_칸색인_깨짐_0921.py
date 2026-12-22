#!/usr/bin/env python3
"""P017 칸 색인 글자 깨짐 점검 (2026-12-22 09:21, 연구원)

  python3 code/P017_칸색인_깨짐_0921.py <자료 저장소들이 든 폴더>
    → lab/board/P017/칸색인_깨진줄.csv + 셈을 화면에. 칸색인.csv 는 그대로 둔다(C017-21·22 재현용).

깨진 줄: 칸 이름 가운데 하나라도 U+FFFD(�)가 든 자료.
까닭 가리기: 저장소의 파일 바이트에 이미 EF BF BD 가 들어 있으면 '수집 때 굳음'(우리가 읽는 법을 바꿔도 안 풀림),
            바이트는 멀쩡한데 utf-8 로 안 읽히면 '우리 읽기 탓'.
되살리기: 원본이 cp949 인데 utf-8 로 잘못 읽은 것으로 보고, 멀쩡한 자료의 칸 이름을 모두 cp949 로 적었다가
         utf-8(errors=replace)로 읽어 '깨진 꼴 → 이름' 사전을 만든다. 깨진 꼴에 맞는 이름을 모두 적는다(여럿이면 못 정함).
시각 낱말 검사: 시각 낱말(넣음 식의 한글 낱말)도 같은 식으로 깨뜨려, 깨진 이름 안에 그 꼴이 있는지 본다.
         안 보이면 그 칸은 시각 칸이 아니다. '����' 처럼 �만 남은 이름은 가릴 수 없으니 '가릴 수 없음'으로 센다.
"""
import collections, csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P017_칸색인 as K  # noqa: E402

L = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
낱말 = ['시각', '시간', '요일', '일시', '휴관', '휴무', '휴장', '휴업일', '쉬는날']


def 깨(s):
    try:
        return s.encode('cp949').decode('utf-8', 'replace')
    except UnicodeEncodeError:
        return None


뿌리 = sys.argv[1]
표 = K.만들기(뿌리)
앎 = [r for r in 표 if r['칸']]
T = [r for r in 앎 if r['시각']]
print('지금 저장소로 다시: 색인', len(표), '칸 앎', len(앎), '시각', len(T), '제목에 없음', sum(not r['제목'] for r in T))
옛 = {(r['저장소'], r['자료id']): r for r in csv.DictReader(open(os.path.join(L, 'lab/board/P017/칸색인.csv'), encoding='utf-8-sig'))}
새열쇠 = {(r['x']['저장소'], r['x']['폴더']) for r in 표}
print('옛 칸색인에만', sorted(set(옛) - 새열쇠), '새로', sorted(새열쇠 - set(옛)))
print('칸수가 달라진 자료', [(k, 옛[k]['칸수'], len(r['칸'])) for r in 표 if (k := (r['x']['저장소'], r['x']['폴더'])) in 옛 and int(옛[k]['칸수']) != len(r['칸'])])

사전 = collections.defaultdict(set)
for r in 앎:
    for k in r['칸']:
        if '�' not in k and re.search('[가-힣]', k) and 깨(k):
            사전[깨(k)].add(k)

줄 = []
for r in 앎:
    나쁨 = [k for k in r['칸'] if '�' in k]
    if not 나쁨:
        continue
    굳음 = 0
    for p in r['fs']:
        with (K.gzip.open(p, 'rb') if p.endswith('.gz') else open(p, 'rb')) as f:
            굳음 += b'\xef\xbf\xbd' in f.readline()
    국내 = r['x']['저장소'] == 'culture-files'
    되 = {k: sorted(사전.get(k, ())) for k in 나쁨} if 국내 else {}
    걸 = {k: [w for w in 낱말 if 깨(w) in k] for k in 나쁨} if 국내 else {}
    # 낱말 꼴이 � 로만 되어 있으면(구별 안 됨) 걸려도 뜻이 없다
    뚜렷 = {k: [w for w in v if set(깨(w)) != {'�'}] for k, v in 걸.items()}
    흐림 = {k: [w for w in v if set(깨(w)) == {'�'}] for k, v in 걸.items()}
    줄.append(dict(저장소=r['x']['저장소'], 자료id=r['x']['폴더'], 자료=r['x']['자료'], 칸수=len(r['칸']), 깨진칸수=len(나쁨),
                  까닭='수집 때 굳음' if 굳음 or not r['fs'] else '우리 읽기 탓',
                  되살린이름='|'.join((되[k][0] if len(되[k]) == 1 else f'?(후보 {len(되[k])})') for k in 나쁨) if 국내 else '(외국어 글자 일부만 깨짐)',
                  시각낱말_뚜렷='|'.join(f'{i + 1}번째:{",".join(v)}' for i, v in enumerate(뚜렷.values()) if v),
                  시각낱말_가릴수없음=sum(bool(v) for v in 흐림.values()), 옛시각칸='|'.join(r['시각'])))
    print(줄[-1]); print('   후보', {k: v[:12] for k, v in 되.items()})
print('깨진 줄', len(줄), collections.Counter(z['까닭'] for z in 줄), '낱말의 깨진 꼴', {w: 깨(w) for w in 낱말})
거꾸로 = []
for r in 앎:
    for k in r['칸']:
        try:
            if re.search('[가-힣一-鿿]', k) and k.encode('cp949').decode('utf-8'):
                거꾸로.append((r['x']['폴더'], k))
        except UnicodeError:
            pass
print('거꾸로 깨짐(utf-8 을 cp949 로 읽음)', 거꾸로[:5], len(거꾸로))
with open(os.path.join(L, 'lab/board/P017/칸색인_깨진줄.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(줄[0]), lineterminator='\n'); w.writeheader(); w.writerows(줄)
