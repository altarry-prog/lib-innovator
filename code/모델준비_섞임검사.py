#!/usr/bin/env python3
"""모델준비 섞임 검사 (심화 2026-12-23 15:25 가 만듦).

시험(모델준비/시험/*.jsonl)과 학습(모델준비/학습/*.jsonl), 대기(모델준비/대기/**/*.jsonl)를 읽어 센다.
 1) 시험과 학습이 같은 (법령·조례 이름, 조)를 함께 쓰는가  -> 있으면 실패
 2) 같은 물음(띄어쓰기·문장부호를 지운 뒤)이 두 번 나오는가 -> 있으면 실패
 3) 시험: 정답 자리 고르기, '홀로 가장 긴 보기 = 정답' 비율(길이 단서), 빠진 칸
 4) 갈래별 수
쓰기: python3 code/모델준비_섞임검사.py            (요약, 어긋나면 종료값 1)
      python3 code/모델준비_섞임검사.py --시험쪽조문  (시험이 쓴 조문 목록 = 학습에서 뺄 것)
"""
import json, re, sys, glob, collections, os

뿌리 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '모델준비')
시험칸 = ['번호', '물음', '보기', '정답', '근거', '갈래', '난이도', '원천', '이용조건', '기준일', '만든이', '검증']

def 읽기(패턴):
    out = []
    for p in sorted(glob.glob(os.path.join(뿌리, 패턴), recursive=True)):
        for i, l in enumerate(open(p, encoding='utf-8'), 1):
            l = l.strip()
            if not l:
                continue
            try:
                x = json.loads(l)
            except Exception:
                print(f'꼴 어긋남(JSON 아님): {os.path.relpath(p, 뿌리)}:{i}')
                continue
            x['_파일'] = os.path.relpath(p, 뿌리); x['_줄'] = i
            out.append(x)
    return out

def 근거글(x):
    g = x.get('근거', '')
    if isinstance(g, list):
        # 부칙의 조 번호는 본조 번호가 아니다 — 홀짝 가름에서 뺀다(12-26 05:17 바퀴)
        return [f"{d.get('출처','')} {d.get('위치','')}" for d in g if not str(d.get('위치','')).startswith('부칙')]
    return [g]

def 조열쇠(글):
    """'도서관법(시행 ...) 제12조제1항' -> ('도서관법', '12'). 가지 조(제12조의2)는 본조로 친다."""
    이름 = re.sub(r'\([^)]*\)', '', 글)
    m = re.search(r'제\s*(\d+)\s*조', 이름)
    if not m:
        return None
    법 = re.sub(r'\s+', '', 이름[:m.start()]).replace('ㆍ', '·')
    return (법, m.group(1))

def 물음열쇠(s):
    return re.sub(r'[\s\W_]+', '', s or '')

def main():
    시험 = 읽기('시험/*.jsonl'); 학습 = 읽기('학습/*.jsonl')
    # 대기/검증/ 은 검증원이 받은 물음 사본·내답·판정 기록이라 문항이 아니다(같은 물음으로 세지 않는다. 심화 12-24 09:25)
    대기 = [x for x in 읽기('대기/**/*.jsonl') if not x.get('_파일', '').replace(os.sep, '/').startswith('대기/검증/')]
    실패 = 0
    시험조 = collections.defaultdict(list); 학습조 = collections.defaultdict(list)
    for x in 시험:
        for g in 근거글(x):
            k = 조열쇠(g)
            if k: 시험조[k].append(x)
    for x in 학습:
        for g in 근거글(x):
            k = 조열쇠(g)
            if k: 학습조[k].append(x)
    if '--시험쪽조문' in sys.argv:
        for 법, 조 in sorted(시험조, key=lambda k: (k[0], int(k[1]))):
            print(f'{법}\t제{조}조\t{len(시험조[(법, 조)])}문항')
        return 0
    print(f'시험 {len(시험)} · 학습 {len(학습)} · 대기 {len(대기)}')
    겹침 = sorted(set(시험조) & set(학습조))
    print(f'1) 시험과 학습이 함께 쓴 조: {len(겹침)}')
    for k in 겹침[:30]:
        print('   ', k, '시험', [f"{x["_파일"]}:{x["_줄"]}" for x in 시험조[k]][:3], '학습', [f"{x["_파일"]}:{x["_줄"]}" for x in 학습조[k]][:3])
    실패 += bool(겹침)
    # 나라 법령 홀짝 규칙(홀수 조 학습·짝수 조 시험). 본보기 1판이 쓴 조는 예외로 시험 쪽.
    본보기조 = {k for k, xs in 시험조.items() if any(x['_파일'].endswith('법령-1판.jsonl') for x in xs)}
    어긋 = [(k, x) for k, xs in 학습조.items() for x in xs if x.get('갈래') == '법령' and (int(k[1]) % 2 == 0 or k in 본보기조)]
    print(f'   학습 법령 문항 가운데 짝수 조·본보기 조를 쓴 것: {len(어긋)}')
    실패 += bool(어긋)
    seen = collections.defaultdict(list)
    for x in 시험 + 학습 + 대기:
        seen[물음열쇠(x.get('물음') or x.get('질문'))].append(f"{x['_파일']}:{x['_줄']}")
    dup = {k: v for k, v in seen.items() if k and len(v) > 1}
    print(f'2) 같은 물음: {len(dup)}')
    for k, v in list(dup.items())[:20]:
        print('   ', v)
    실패 += bool(dup)
    # 시험 번호와 학습 id 가 같은 글자면 두 묶음을 합칠 때 서로 덮어쓴다(gpt 12-25 09:00, 심화 12-25 09:25). 수만 든 번호(1, 2, …)는 뺀다
    시험번호 = {str(x.get('번호')) for x in 시험 if not str(x.get('번호')).isdigit()}
    겹번호 = sorted(시험번호 & {str(x.get('id')) for x in 학습})
    print(f'2-1) 시험 번호와 학습 id 가 같은 것: {len(겹번호)}', 겹번호[:5] if 겹번호 else '')
    실패 += bool(겹번호)
    if 시험:
        자리 = collections.Counter(x.get('정답') for x in 시험)
        print('3) 정답 자리', dict(sorted(자리.items(), key=lambda t: str(t[0]))))
        홀로 = [x for x in 시험 if isinstance(x.get('보기'), list) and len(x['보기']) == 4
               and sorted(map(len, x['보기']))[-1] > sorted(map(len, x['보기']))[-2]]
        맞 = [x for x in 홀로 if isinstance(x.get('정답'), int) and len(x['보기'][x['정답'] - 1]) == max(map(len, x['보기']))]
        if 홀로:
            print(f'   홀로 가장 긴 보기가 있는 문항 {len(홀로)} 가운데 그것이 정답 {len(맞)} ({len(맞)/len(홀로):.0%}, 우연이면 25%)')
        빠짐 = collections.Counter(c for x in 시험 for c in 시험칸 if c not in x)
        print('   빠진 칸', dict(빠짐))
        미확인 = sum(1 for x in 시험 if '검증' in x and not str(x.get('검증')).startswith('확인'))  # '확인(검증원, 날짜)' 꼴도 확인. 칸이 없는 본보기 1판 40은 '빠진 칸'에서 센다
        print(f"   시험 자리에 있으면서 검증이 '확인'이 아닌 문항: {미확인}")
    print('4) 갈래', '시험', dict(collections.Counter(x.get('갈래', '(없음)') for x in 시험)), '학습', dict(collections.Counter(x.get('갈래', '(없음)') for x in 학습)))
    if 학습:
        없음 = sum(1 for x in 학습 if '근거 자료에 없음' in (x.get('답') or ''))
        print(f'   학습에서 "근거 자료에 없음"이 답인 문항 {없음} ({없음/len(학습):.0%}, 목표 10% 안팎)')
    return 1 if 실패 else 0

if __name__ == '__main__':
    sys.exit(main())
