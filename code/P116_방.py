#!/usr/bin/env python3
"""P116 그냥 AI 에게 줄 방(저장소 밖)과 열쇠를 만든다. 쓰는 법: python3 code/P116_방.py <저장소 밖 폴더>
가/ = 시험 몫(정답 없음), 나/ = 가 + 익히는 몫(정답 있음), 앞/ = 아직 결과가 빈 법안(앞으로 맞히기). 열쇠/ 는 AI 에게 주지 않는다."""
import contextlib, csv, hashlib, io, pathlib, sys
out = pathlib.Path(sys.argv[1]).resolve()
if pathlib.Path(__file__).resolve().parents[1] in [out, *out.parents]:
    sys.exit('저장소 밖 폴더를 주세요')
sys.argv = sys.argv[:1]
G = {'__name__': 'gate'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(pathlib.Path(__file__).with_name('P116_문지기.py').read_text(encoding='utf-8'), G)
summ = {x['BILL_NO']: ' '.join(x['SUMMARY'].split()) for x in csv.DictReader(open(G['ROOT'] + '/data/assembly/summaries.csv', encoding='utf-8-sig'))}
pend = [r for r in G['rows'] if r['AGE'] == '22' and not r['PROC_RESULT'] and r['PROPOSE_DT'] > '2025-06-30']
F = ['줄번호', '법률안 이름', '위원회', '발의일', '앞선 1년 같은 법 법안 수', '제안이유·주요내용']


def write(path, pool, answer=False, key=None):
    pool = sorted(pool, key=lambda r: hashlib.sha256(('방|' + r['BILL_NO']).encode()).hexdigest())
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(F + ['반영'] * answer)
        for i, r in enumerate(pool, 1):
            w.writerow([i, r['BILL_NAME'], r['COMMITTEE'], r['PROPOSE_DT'], G['crowd'](r), summ.get(r['BILL_NO'], '')] + [r['y']] * answer)
    if key:
        key.parent.mkdir(parents=True, exist_ok=True)
        with open(key, 'w', newline='', encoding='utf-8') as f:
            csv.writer(f).writerows([['줄번호', 'BILL_NO']] + [[i, r['BILL_NO']] for i, r in enumerate(pool, 1)])
    print(path.relative_to(out), len(pool), '글 있음', sum(r['BILL_NO'] in summ for r in pool))


write(out / '가/시험.csv', G['test'], key=out / '열쇠/시험.csv')
write(out / '나/시험.csv', G['test'])
write(out / '나/익힘.csv', G['train'], answer=True)
write(out / '앞/법안.csv', pend, key=out / '열쇠/앞.csv')
