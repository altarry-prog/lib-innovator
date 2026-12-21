#!/usr/bin/env python3
"""P041 넷째 바퀴: 표준데이터의 겹친 줄을 규칙 D 로 지운 뒤 P041 세 계산을 그대로 다시 돌린다.

쓰는 법: python3 code/P041_중복정리_D.py [자료 저장소들이 있는 폴더=이 저장소의 윗폴더] [작업 폴더=임시]
        (작업 폴더에 정리한 표준데이터와 명단이 생긴다. lab/ 아래 파일은 건드리지 않는다)

규칙 D(검증원 0521, lab/board/_안건/2026-12-22-0521-검증원.md): LBRRY_SE=공공도서관 1,452줄에만 쓴다. 차례대로, 묶음마다
REFERENCE_DATE 가 가장 늦은 줄 하나를 남긴다(같으면 파일에서 먼저 나온 줄). 시군구 = P044 sig_key.
 1) v1d: (시군구, LBRRY_NM 의 공백 지움) 같음.
 2) A  : 이름(공백 지움)이 '전라남도교육청|광주광역시교육청|전남광주통합특별시교육청' 으로 시작하는 줄끼리, 그 앞머리를 뗀 이름이 같음.
 3) C  : 이름 맨 앞 '…교육청'(뒤가 '소속'이면 아님)을 뗀 이름이 같고(남은 이름이 빈칸·'도서관'이면 떼지 않음), RDNMADR 의 '(' 앞 글자 끝 두 마디(도로명+건물번호)도 같음.
작은도서관·학교도서관 등 다른 종류의 줄은 그대로 둔다.
"""
import csv, gzip, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from P044_휴관일풀기 import sig_key  # noqa: E402

HD = re.compile(r'^(전라남도|광주광역시|전남광주통합특별시)교육청(?=.)')
ED = re.compile(r'^[가-힣]*?교육청(?!소속)')


def nm(r):
    return re.sub(r'\s', '', r['LBRRY_NM'])


def core(r):
    m = ED.sub('', nm(r))
    return nm(r) if m in ('', '도서관') else m


def tail(r):
    return ' '.join(re.sub(r'\(.*', '', r['RDNMADR']).split()[-2:])


def keep_latest(rows, f):
    best = {}
    for i, r in rows:
        k = (sig_key(r), f(r))
        if k not in best or r['REFERENCE_DATE'] > best[k][1]['REFERENCE_DATE']:
            best[k] = (i, r)
    return sorted(best.values(), key=lambda x: x[0])


def dedup_D(rows, verbose=False):
    """rows: 표준데이터 전체 줄(dict 목록). 공공도서관만 정리해 원래 차례로 돌려준다."""
    pub = [(i, r) for i, r in enumerate(rows) if r['LBRRY_SE'] == '공공도서관']
    n = [len(pub)]
    for f in (nm, lambda r: ('교', HD.sub('', nm(r))) if HD.match(nm(r)) else ('', nm(r)), lambda r: (core(r), tail(r))):
        pub = keep_latest(pub, f)
        n.append(len(pub))
    if verbose:
        print('공공도서관 줄: 원본·v1d·A·C 뒤 =', n)
    ok = {i for i, _ in pub}
    return [r for i, r in enumerate(rows) if r['LBRRY_SE'] != '공공도서관' or i in ok]


def main():
    lab = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
    work = sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp()
    os.makedirs(work, exist_ok=True)
    src = os.path.join(lab, 'culture-standard/data/lbrry/latest.csv.gz')
    rows = list(csv.DictReader(gzip.open(src, 'rt', encoding='utf-8-sig')))
    out = dedup_D(rows, True)
    std = os.path.join(work, 'lbrry_D.csv.gz')
    with gzip.open(std, 'wt', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(out)
    print('전체 줄', len(rows), '→', len(out))
    ok = {id(r) for r in out}
    with open(os.path.join(work, 'P041_중복정리_뺀줄.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['시도', '시군구', '도서관명', '평일', '기준일'])
        w.writerows([r['CTPRVN_NM'], r['SIGNGU_NM'], r['LBRRY_NM'], f"{r['WEEKDAY_OPER_OPEN_HHMM']}-{r['WEEKDAY_OPER_COLSE_HHMM']}", r['REFERENCE_DATE']]
                    for r in rows if id(r) not in ok)
    gl = os.path.join(lab, 'gov-lib-data')
    for a in (['P041_표준_열람실_맞대기.py', std, os.path.join(gl, 'data/reading-rooms/list.csv'), work],
              ['P041_조례_이용시간.py', gl, std, work], ['P041_C032-06_가르기.py', std, work]):
        print('\n=====', a[0], flush=True)
        subprocess.run([sys.executable, os.path.join(HERE, a[0])] + a[1:], check=True)


if __name__ == '__main__':
    main()
