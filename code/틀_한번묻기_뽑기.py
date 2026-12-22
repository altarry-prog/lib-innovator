#!/usr/bin/env python3
"""P104 한 번 묻기: 물을 주장 뽑기. 규칙은 model/시험/한번-묻기/시험.md 2절.
쓰기: python3 code/틀_한번묻기_뽑기.py  → 열쇠/뽑힌번호.csv (이미 있으면 덮지 않고 견주기만 함)"""
import csv, glob, os, random, sys, yaml
씨앗, 수 = 104, 40
뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def 저장소들(x):
    return [str(s.get('저장소', '')) if isinstance(s, dict) else str(s) for s in (x.get('원천') or [])]
def 후보():
    확인 = gpt = 0; 남음 = []
    for f in sorted(glob.glob(os.path.join(뿌리, 'lab/claims/*.yaml'))):
        for x in yaml.safe_load(open(f, encoding='utf-8')) or []:
            if str(x.get('상태')).strip() != '확인': continue
            확인 += 1
            if 'gpt' not in str(x.get('검증원_계산')).lower(): continue
            gpt += 1
            저 = [r.replace('(공개)', '').strip() for r in 저장소들(x)]
            if not 저 or any(r != 'gov-lib-data' for r in 저): continue
            if str(x.get('원천_공개', '')).strip().startswith('비공개'): continue
            남음.append((x['id'], os.path.basename(f), x))
    return 확인, gpt, sorted(남음, key=lambda t: t[0])
def 뽑기():
    확인, gpt, 남음 = 후보()
    return 확인, gpt, 남음, random.Random(씨앗).sample(남음, min(수, len(남음)))
if __name__ == '__main__':
    확인, gpt, 남음, 뽑힘 = 뽑기()
    print(f'확인 {확인} → gpt 든 것 {gpt} → 원천이 모두 gov-lib-data {len(남음)} → 씨앗 {씨앗} 으로 {len(뽑힘)}개')
    곳 = os.path.join(뿌리, 'model/시험/한번-묻기/열쇠/뽑힌번호.csv')
    if os.path.exists(곳) and '--다시' not in sys.argv:
        print('이미 뽑은 목록이 있어 덮어쓰지 않음:', 곳)
        옛 = [r['주장번호'] for r in csv.DictReader(open(곳, encoding='utf-8'))]
        print('지금 장부로 뽑은 것과', '같음' if 옛 == [t[0] for t in 뽑힘] else '다름(장부가 바뀜)')
    else:
        with open(곳, 'w', encoding='utf-8', newline='') as g:
            w = csv.writer(g); w.writerow(['차례', '주장번호', '장부파일'])
            for i, t in enumerate(뽑힘, 1): w.writerow([i, t[0], t[1]])
