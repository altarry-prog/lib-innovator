#!/usr/bin/env python3
"""초안 맨 끝의 '인용 주장 표'를 claims 파일에서 뽑아 다시 쓴다. 상태는 읽기만 한다.
쓰는 법: python3 code/P023_인용표_1521.py <글 경로>   — `확인` 아닌 번호를 단 줄에 ⏳ 가 없거나, 모두 `확인`인 줄에 ⏳ 가 있으면 알린다."""
import glob, re, sys, yaml
from pathlib import Path
R = Path(__file__).resolve().parent.parent; HEAD = '\n## 인용 주장 표\n'
st = {c['id']: c['상태'] for f in glob.glob(f'{R}/lab/claims/*.yaml') for c in yaml.safe_load(open(f, encoding='utf-8')) or []}
p = Path(sys.argv[1]); t = p.read_text(encoding='utf-8').split(HEAD)[0].rstrip() + '\n'
where, sec = {}, '머리'
for ln in t.splitlines():
    if ln.startswith('## '): sec = ln[3:].split('.')[0] + '절' if re.match(r'## \d\.', ln) else ln[3:]
    ids = re.findall(r'C\d{3}-\d\d', ln)
    if re.search(r'C\d{3}-\d\d\s?[·~]', ln): sys.exit('묶어 적은 번호가 있다: ' + ln)
    for i in ids: where.setdefault(i, []); sec in where[i] or where[i].append(sec)
    bad = [i for i in ids if st.get(i) != '확인']
    if ids and bool(bad) != ('⏳' in ln): print('⏳ 표시가 상태와 다른 줄:', bad, ln[:80])
n = sum(st.get(i) == '확인' for i in where); wait = [i for i in sorted(where) if st.get(i) != '확인']
out = HEAD + f'\n이 글이 부른 번호 {len(where)}개 가운데 {n}개가 `확인`(따로 한 계산 두 번이 맞음)이다. ' + (f'`확인`이 아닌 것은 {", ".join(wait)} 이고, 그 문장에 ⏳ 를 달았다. ' if wait else '') + '상태는 `lab/claims/` 에서 기계로 뽑았다(2026-12-22 15:21 바퀴).\n\n| 주장 번호 | 지금 상태 | 쓴 곳 |\n|---|---|---|\n'
out += ''.join(f'| {i} | {"" if st.get(i) == "확인" else "⏳ "}{st.get(i, "없는 번호")} | {", ".join(where[i])} |\n' for i in sorted(where))
p.write_text(t + out, encoding='utf-8'); print(len(where), n, wait)
