#!/usr/bin/env python3
"""P123 앞 절반: 갈아 끼우거나 거둔 주장(대체됨·철회·불일치)을 '누가 잡았나·무엇이 틀렸나'로 센다.
기계가 하는 일: 뽑기, 세기, 규칙 가르기, git 이력에서 '확인'을 거쳤는지 보기.
사람(연구원 M2, 한 사람)이 적은 일: 눈_새줄(7줄)·눈_갈래(표본 30줄). 나머지 108줄의 잡은 이는 M1 표를 고친 표에서 읽는다.
돌리기: python3 code/P123_1223_1221_거른기록.py [커밋]   (기본 35e5155. 장부는 그 커밋의 lab/claims 를 읽는다)
"""
import csv, hashlib, re, subprocess, sys
from collections import Counter
import yaml

커밋 = sys.argv[1] if len(sys.argv) > 1 else '35e515599d896f8f1401bb7e462fb910506e0d70'
옛표 = 'model/시험/처음-문장-다시-묻기/표.csv'
새표 = 'model/시험/처음-문장-다시-묻기/표_1223_1221.csv'
낸표 = 'model/시험/거른-기록/표_1223_1221.csv'


def git(*a):
    return subprocess.run(['git', '-c', 'core.quotepath=off', *a], capture_output=True, text=True, check=True).stdout


def 읽기(글):
    d = yaml.safe_load(글)
    return d if isinstance(d, list) else next((v for v in (d or {}).values() if isinstance(v, list)), [])


def 상태(c): return str(c['상태']).split()[0]


# ── ① 옛 표의 세 줄을 고친 새 표 (옛 표는 그대로 둔다)
고침 = {
    'C010-12': ({'잡은_이': '검증원'}, '검증원 글(12-21 22:39)이 gpt 글(23:14)보다 먼저 저장소에 들어옴'),
    'C023-33': ({'값': '바뀜', '문지기': '셋 다', '물음_묶음': '한도를 넘기는 예외의 까닭별 곳 수', '경계': '경계'}, "'46곳 모두'가 45곳과 1곳으로 바뀜. 풀이 속 수도 숫자로 침"),
    'C039-05': ({'값': '바뀜', '문지기': '셋 다', '물음_묶음': '위원회 조번호 맞음 수', '경계': '경계'}, "'맞음 3, 판단 못 함 1'이 '네 개 모두 맞음'으로 바뀜(곁값)"),
}
with open(옛표, encoding='utf-8-sig') as f:
    표 = list(csv.DictReader(f))
for r in 표:
    칸, 왜 = 고침.get(r['번호'], ({}, ''))
    r['고친_칸'] = ' · '.join(f'{k}: {r[k] or "빈칸"} → {v}' for k, v in 칸.items())
    r['고친_까닭'] = 왜
    r.update(칸)
with open(새표, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(표[0])); w.writeheader(); w.writerows(표)
print('새 표', len(표), '값', dict(Counter(r['값'] for r in 표)), '잡은 이', dict(Counter(r['잡은_이'] for r in 표)),
      '셋 다', sum(r['문지기'] == '셋 다' for r in 표))

# ── ② 장부
모두 = {}
for 길 in git('ls-tree', '--name-only', 커밋, 'lab/claims/').splitlines():
    if 길.endswith('.yaml'):
        for c in 읽기(git('show', f'{커밋}:{길}')):
            모두[c['id']] = c
대상 = [i for i, c in 모두.items() if 상태(c) in ('대체됨', '철회', '불일치')]
print('장부', len(모두), dict(Counter(상태(c) for c in 모두.values())), '대상', len(대상))

# 규칙이 읽는 글: 그 줄의 아래 칸들. '||' 와 '|' 로 토막을 낸다(파일 글에 '|' 가 있으면 거기서도 잘림).
글칸 = ('검증원_계산', '메모', '검증원_메모', '검증_메모', '닫음_메모', '대체')
짚음 = re.compile(r'다름|다른 것|불일치|확인 못 함|정의 부족|정의 모자람|정의 차이|재현 안 ?됨|재현 못|안 나옴|틀림|반론|고칠|고쳐|넣을 것|결함')
빼기 = re.compile(r'gpt (?:대기|기다림 끝)[^|/]*|GPT 검증 불가|심화 감사 후보|불일치였던|불일치인 채|불일치 유지|(?:→|->) ?검증원이 가림')
이꼴 = {'gpt': re.compile(r'gpt|GPT|아스트라'), '심화 감사': re.compile(r'심화 감사|팀장 직접'), '검증원': re.compile(r'검증원|Opus')}


def 때(s):
    """토막에 적힌 첫 때(일, 시). 없으면 None"""
    m = re.search(r'(?:2026-)?12-(2[1-3])(?:[ (]*밤)?[-\s]*(?:UTC )?(\d\d)(?::?\d\d|시)?', s)
    if m: return int(m[1]), int(m[2])
    m = re.search(r'(?:2026-)?12-(2[1-3])', s)
    return (int(m[1]), 99) if m else None


def 규칙_이(c):
    """토막마다 (이, 때). 한 토막에 이름이 둘이면 먼저 적힌 이름. 한 이뿐이면 그 이, 여럿이면 때가 모두 있고 가장 이른 이가 하나일 때만 그 이."""
    나 = []
    for k in 글칸:
        for s in str(c.get(k) or '').split('|'):
            s = 빼기.sub('', s)
            if not 짚음.search(s): continue
            자리 = [(m.start(), 이) for 이, p in 이꼴.items() if (m := p.search(s))]
            if 자리: 나.append((min(자리)[1], 때(s)))
    이들 = {a for a, _ in 나}
    if not 이들: return '모름'
    if len(이들) == 1: return 이들.pop()
    이름 = {a: min((t for b, t in 나 if b == a and t), default=None) for a in 이들}
    if None in 이름.values(): return '모름'
    첫 = min(이름.values()); 후 = [a for a, t in 이름.items() if t == 첫]
    return 후[0] if len(후) == 1 else '모름'


def 규칙_갈래(c):
    글 = 빼기.sub('', ' | '.join(str(c.get(k) or '') for k in 글칸))
    정의 = re.search(r'정의 부족|정의 모자람|정의 보강|정의를 다 적음|기준이 주장에 없|정의에 빠진|규칙을 문장에|법을 문장에|읽기를 문장에', 글)
    if re.search(r'맞댈 값이 문장에 없음', 글): return '이용조건'
    if re.search(r'값은? (?:그대로|같[고음])|숫자는? (?:같고|모두 같음)|값은 같으나', 글): return '정의 모자람' if 정의 else '그 밖(문장만)'
    if re.search(r'겹친 줄|중복 줄|반올림 ?탓|두 번 반올림|틀림|결함|쪽이 맞|주장값? ?\d|매핑|같은 이름·주소', 글): return '값 틀림'
    if 정의: return '정의 모자람'
    return '모름'


눈_이 = {r['번호']: r['잡은_이'] for r in 표}
# M1 표 뒤에 새로 생긴 7줄 — M2 가 읽고 적음(먼저 저장소에 들어온 글이 임자)
눈_새줄 = {'C088-25': 'gpt', 'C088-26': 'gpt', 'C093-04': 'gpt', 'C100-01': '검증원', 'C100-02': '검증원', 'C110-02': '검증원', 'C114-04': '검증원'}
눈_이.update(눈_새줄)
assert set(눈_이) == set(대상), set(눈_이) ^ set(대상)
# 갈래 표본: sha256(번호) 오름차순 앞 30 — M2 한 사람 표시
값, 정, 밖, 용 = '값 틀림', '정의 모자람', '그 밖(문장만)', '이용조건'
눈_갈래 = {'C028-05': 값, 'C050-02': 정, 'C023-31': 밖, 'C044-05': 값, 'C069-08': 밖, 'C038-10': 정, 'C035-07': 값, 'C041-07': 값,
        'C051-05': 정, 'C044-06': 값, 'C035-14': 정, 'C028-03': 값, 'C039-05': 정, 'C058-02': 정, 'C050-01': 값, 'C010-12': 정,
        'C023-02': 정, 'C028-07': 밖, 'C051-06': 정, 'C041-10': 값, 'C100-01': 용, 'C050-03': 값, 'C073-20': 값, 'C023-04': 값,
        'C028-10': 값, 'C034-02': 정, 'C038-12': 값, 'C017-13': 정, 'C067-03': 값, 'C110-02': 용}
assert set(눈_갈래) == set(sorted(대상, key=lambda i: hashlib.sha256(i.encode()).hexdigest())[:30])

# ── ③ 이력: 거두기 앞에 '확인'이었던 적이 있나
이력, 본것 = {}, {}
for 줄 in git('log', '--reverse', '--first-parent', '--format=%h|%ad', '--date=format:%m-%d %H:%M', 커밋, '--', 'lab/claims').splitlines():
    h, t = 줄.split('|')
    for l in git('ls-tree', h, 'lab/claims/').splitlines():
        앞, 길 = l.split('\t'); b = 앞.split()[2]
        if not 길.endswith('.yaml') or 본것.get(길) == b: continue
        본것[길] = b
        for c in 읽기(git('cat-file', '-p', b)):
            x = 이력.setdefault(c['id'], [])
            if not x or x[-1][1] != 상태(c): x.append((t, 상태(c)))
확인적 = {i for i in 대상 if any(s == '확인' for _, s in 이력[i])}
print('한 번이라도 확인', sum(any(s == '확인' for _, s in v) for v in 이력.values()), '그 가운데 대상', len(확인적))

나감 = []
for i in 대상:
    c = 모두[i]
    나감.append(dict(번호=i, 상태=상태(c), 잡은_이_규칙=규칙_이(c), 잡은_이_눈=눈_이[i], 눈_읽은_사람='M2' if i in 눈_새줄 else 'M1(고친 표)',
                  갈래_규칙=규칙_갈래(c), 갈래_눈=눈_갈래.get(i, ''), 확인이었던_적='예' if i in 확인적 else '',
                  상태_이력=' > '.join(f'{t} {s}' for t, s in 이력[i])))
with open(낸표, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(나감[0])); w.writeheader(); w.writerows(나감)

print('잡은 이 규칙', Counter(r['잡은_이_규칙'] for r in 나감).most_common())
print('잡은 이 눈', Counter(r['잡은_이_눈'] for r in 나감).most_common())
print('규칙×눈', sorted(Counter((r['잡은_이_규칙'], r['잡은_이_눈']) for r in 나감).items()))
갈 = [r for r in 나감 if r['잡은_이_규칙'] != '모름']
print('규칙이 가른', len(갈), '눈과 같음', sum(r['잡은_이_규칙'] == r['잡은_이_눈'] for r in 갈),
      '다름', [(r['번호'], r['잡은_이_규칙'], r['잡은_이_눈']) for r in 갈 if r['잡은_이_규칙'] != r['잡은_이_눈']])
print('갈래 규칙', Counter(r['갈래_규칙'] for r in 나감).most_common())
본 = [r for r in 나감 if r['갈래_눈']]
print('갈래 눈 30', Counter(r['갈래_눈'] for r in 본).most_common())
print('표본 규칙×눈', sorted(Counter((r['갈래_규칙'], r['갈래_눈']) for r in 본).items()))
print('확인이었던 적 × 잡은 이(눈)', Counter(r['잡은_이_눈'] for r in 나감 if r['확인이었던_적']).most_common())
print([(r['번호'], r['잡은_이_눈']) for r in 나감 if r['확인이었던_적']])
