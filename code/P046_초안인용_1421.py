#!/usr/bin/env python3
"""결과물 초안이 인용한 주장 번호가 지금 모두 `확인`인지 훑는다.
쓰는 법: python3 code/P046_초안인용_1421.py [초안 경로]   본문 = '# 여기부터는 연구실 메모' 앞까지."""
import glob, os, re, sys, yaml
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = sys.argv[1] if len(sys.argv) > 1 else f'{R}/lab/board/P046/결과물_초안_1421.md'
st = {}
for f in glob.glob(f'{R}/lab/claims/*.yaml'):
    for c in yaml.safe_load(open(f, encoding='utf-8')) or []: st[c['id']] = c['상태']
body = open(p, encoding='utf-8').read().split('# 여기부터는 연구실 메모')[0]
ids = sorted(set(re.findall(r'C\d{3}-\d{2}', body)) | {f'{a}-{b}' for a, b in re.findall(r'(C\d{3})-\d{2}·(\d{2})', body)})
bad = [i for i in ids if st.get(i) != '확인']
for i in ids: print(i, st.get(i, '없음'))
print(f'본문이 인용한 번호 {len(ids)}개 · 확인이 아닌 것 {len(bad)}개', bad)
# 숫자가 있는데 번호가 없는 본문 줄(눈으로 볼 것)
for l in body.split('## 출처')[0].splitlines():
    if re.search(r'\d+(\.\d+)?(%|관|명)', l) and not re.search(r'C\d{3}-\d{2}', l): print('번호 없음:', l[:90])
sys.exit(bool(bad))
