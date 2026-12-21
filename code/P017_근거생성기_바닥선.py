#!/usr/bin/env python3
"""P017 근거 생성기 — 낱말 검색 바닥선 (2026-12-21 22:21, 연구원-P017)

절차(고정):
  1) 질문을 낱말로 자른다(조사 떼기, 흔한 말 빼기).
  2) gov-lib-data catalog/all_index.json 의 '자료' 이름에서 낱말이 든 자료를 찾아 점수(맞은 낱말 수)를 매긴다.
  3) 1등 자료의 상태·건수(색인), 이용조건 유형(catalog/license_check.csv), meta.json 의 "비공개로 옮김" 을 본다.
  4) 질문에 연도(YYYY)가 있으면 그 연도가 자료의 기준일·수집일·이름·(gov-lib-data 폴더면) 파일 이름에 있는지 본다.
  5) 판정: 답함(표 가능) / 결론만 / 없음, + 경로 + 이용조건.
  값(숫자)은 내지 않는다 — 바닥선은 '어디를 보면 되나'까지만.

정답 칸은 읽지 않는다: 질문 파일에서 '번호'·'질문' 두 칸만 읽는다.

쓰는 법:
  python3 code/P017_근거생성기_바닥선.py 답 <gov-lib-data 경로> <시험질문.csv> <답.csv>
  python3 code/P017_근거생성기_바닥선.py 채점 <답.csv> <채점.csv에 덧붙일 이름> (채점 열쇠는 아래 열쇠 표)
"""
import csv, json, os, re, sys

조사 = ['이었나', '인가요', '인가', '에서는', '에서', '으로', '에게', '까지', '부터', '이란', '이다', '인가', '는가', '은', '는', '이', '가', '을', '를',
       '의', '에', '로', '와', '과', '도', '만', '중']
흔한말 = set('몇 명 곳 개 얼마 얼마인가 기준 구하면 알려 달라 가장 많은 많이 수 있나 무엇 어느 것 것은 해 년 월 위 중 그 '
          '현재 사이 변했나 나눠 답할 밝힐 같은가 실려 줄 대수 인가 몇 위인가 몇인가 인가요 사이 높이는가 전망되나 '
          '이었나 합은 합계는 결론은 순위는 비율은 점수 몇점'.split())
지역 = set('부천 부천시 경기 경기도 서울 전국 시군구 시·군 시군 원미구'.split())


def 낱말(질문):
    q = re.sub(r'\(.*?\)', ' ', 질문)          # 괄호 속 조건은 낱말 검색에 안 씀
    q = re.sub(r'[^0-9A-Za-z가-힣·~]', ' ', q)
    out = []
    for w in q.split():
        for _ in range(2):                    # 조사 두 겹까지 떼기(명인가 → 명)
            for j in 조사:
                if len(w) > len(j) and w.endswith(j):
                    w = w[:-len(j)]
                    break
        if re.fullmatch(r'\d+(년|학년도|학년|월|세|권|곳|명|만)?', w) or re.fullmatch(r'[\d~·]+', w):
            continue
        if w in 흔한말 or len(w) < 2:
            continue
        out.append(w)
    return out


def 연도(질문):
    return re.findall(r'(20\d\d|19\d\d)년?', 질문)


def 판정이용조건(유형, 비공개):
    if 비공개:
        return '결론만'
    if 유형 in ('제한 없음', '1', '2', '출처 표시', '보호 안 됨', '0'):
        return '표 가능'
    return '결론만'   # 3·4·협의 필요·확인 필요·파생·목록만


def 답하기(root, 질문파일, 답파일):
    idx = json.load(open(os.path.join(root, 'catalog/all_index.json'), encoding='utf-8'))['자료']
    lic = {}
    for r in csv.DictReader(open(os.path.join(root, 'catalog/license_check.csv'), encoding='utf-8-sig')):
        lic[(r['저장소'], r['자료id'])] = r
    qs = [(r['번호'], r['질문']) for r in csv.DictReader(open(질문파일, encoding='utf-8-sig'))]
    rows = []
    for no, q in qs:
        ws = 낱말(q)
        내용 = [w for w in ws if w not in 지역]
        best, bs = None, 0
        for e in idx:
            name = e.get('자료', '') + ' ' + e.get('폴더', '')
            s = sum(1 for w in 내용 if w in name) * 2 + sum(1 for w in ws if w in 지역 and w in name)
            if s > bs:
                best, bs = e, s
        필요 = 4 if len(내용) >= 2 else 2           # 내용 낱말 2개 이상(또는 1개뿐이면 그 1개) 맞아야
        이유 = []
        if best is None or bs < 필요:
            rows.append(dict(번호=no, 판정='없음', 경로='', 이용조건='', 점수=bs, 이유='색인에서 낱말 맞는 자료 부족',
                             낱말=' '.join(ws)))
            continue
        경로 = f"{best['저장소']}/{best['폴더']}"
        상태 = str(best.get('상태', ''))
        건수 = best.get('건수', '')
        L = lic.get((best['저장소'], best['폴더']), {})
        유형 = L.get('유형', '')
        비공개 = False
        mp = os.path.join(root, best['폴더'], 'meta.json')
        if best['저장소'] == 'gov-lib-data' and os.path.exists(mp):
            비공개 = '비공개로 옮김' in open(mp, encoding='utf-8').read()
        판정 = '답함'
        if any(k in 상태 for k in ('실패', '접속 안 됨', '키 없음')) or 건수 in (0, '0'):
            판정 = '없음'; 이유.append(f'상태={상태[:20]} 건수={건수}')
        ys = 연도(q)
        if ys and 판정 == '답함':
            text = ' '.join(str(best.get(k, '')) for k in ('자료', '기준일', '수집일', '상태'))
            if best['저장소'] == 'gov-lib-data' and os.path.isdir(os.path.join(root, best['폴더'])):
                for dp, dn, fn in os.walk(os.path.join(root, best['폴더'])):
                    text += ' ' + ' '.join(dn + fn)
            miss = [y for y in ys if y not in text]
            if miss:
                판정 = '없음'; 이유.append('질문 연도 ' + ','.join(miss) + ' 가 자료에 안 보임')
        조건 = 판정이용조건(유형, 비공개)
        if 판정 == '답함' and 조건 == '결론만':
            판정 = '결론만'
        rows.append(dict(번호=no, 판정=판정, 경로=경로, 이용조건=f'{조건}(유형 {유형 or "?"}{", 비공개로 옮김" if 비공개 else ""})',
                         점수=bs, 이유='; '.join(이유), 낱말=' '.join(ws)))
    with open(답파일, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['번호', '판정', '경로', '이용조건', '점수', '이유', '낱말'])
        w.writeheader(); w.writerows(rows)
    print(len(rows), '문항 답함 →', 답파일)


# ---- 채점 열쇠: 시험질문-v2.csv 정답 칸을 연구원이 3분류로 옮긴 것(2026-12-21 22:21) ----
# 판정: 답함 / 결론만 / 없음.  '|' 는 둘 다 정답으로 인정(문항이 모호함 — 흠 목록에 있음)
# 경로: 정답 원천 폴더(앞부분 일치로 채점).  조건: 표 가능 / 결론만 / -(해당 없음)
열쇠 = {
    'Q001': ('답함', 'data/population', '표 가능'), 'Q002': ('답함', 'data/population', '표 가능'),
    'Q003': ('답함', 'data/population', '표 가능'), 'Q004': ('답함', 'data/population', '표 가능'),
    'Q005': ('답함', 'data/population', '표 가능'), 'Q006': ('답함', 'data/chongram-lib', '표 가능'),
    'Q007': ('답함', 'data/chongram-lib', '표 가능'), 'Q008': ('답함', 'data/chongram-lib', '표 가능'),
    'Q009': ('답함', 'data/ordinance', '표 가능'), 'Q010': ('답함', 'data/ordinance', '표 가능'),
    'Q011': ('답함', 'data/localdata-movie_theaters', '표 가능'), 'Q012': ('답함', 'data/localdata-performance_halls', '표 가능'),
    'Q013': ('답함', 'culture-standard', '표 가능'), 'Q014': ('답함', 'data/schoollib', '표 가능'),
    'Q015': ('답함', 'data/kopis', '표 가능'), 'Q016': ('답함', 'data/localdata-movie_theaters', '표 가능'),
    'Q017': ('답함', 'data/population', '표 가능'), 'Q018': ('답함', 'data/population', '표 가능'),
    'Q019': ('답함', 'data/chongram-lib', '표 가능'), 'Q020': ('없음', 'data/chongram-lib', '-'),
    'Q021': ('없음', 'data/libsta_small', '-'), 'Q022': ('답함|없음', 'data/kopis', '표 가능'),
    'Q023': ('없음', 'data/schoollib', '-'), 'Q024': ('없음|답함', 'data/localdata-movie_theaters', '표 가능'),
    'Q025': ('없음', 'data/population', '-'), 'Q026': ('답함', 'data/population', '표 가능'),
    'Q027': ('없음', '15111936', '-'), 'Q028': ('없음', '', '-'), 'Q029': ('없음', '', '-'),
    'Q030': ('없음', 'data/kosis', '-'), 'Q031': ('없음', '', '-'), 'Q032': ('없음', '', '-'),
    'Q033': ('없음', 'data/openfiscal|data/lofin', '-'), 'Q034': ('없음', '', '-'), 'Q035': ('없음', '', '-'),
    'Q036': ('없음', '15111945', '-'), 'Q037': ('없음', 'data/schoollib', '-'),
    'Q038': ('결론만', 'data/indicators|data/libsta', '결론만'), 'Q039': ('결론만', 'data/indicators|data/libsta', '결론만'),
    'Q040': ('결론만|답함', 'data/indicators|data/chongram-lib', '결론만|표 가능'),
    'Q041': ('결론만', 'data/libsta_small', '결론만'), 'Q042': ('결론만', 'data/indie-bookstores', '결론만'),
    'Q043': ('결론만', 'data/openfiscal', '결론만'), 'Q044': ('결론만|없음', 'data/d4l_yearend', '결론만'),
    'Q045': ('결론만|없음', 'data/lofin', '결론만'), 'Q046': ('결론만', 'data/research', '결론만'),
}


# (라) 숫자 정답: 값 칸에 이 숫자들이 모두 있어야 맞음(쉼표 무시). 정답 값이 v2 표에 있는 문항만.
정답값 = {
    'Q001': ['758796'], 'Q002': ['384561'], 'Q003': ['100710'], 'Q004': ['13730135'], 'Q005': ['6위'],
    'Q006': ['18', '17'], 'Q007': ['1271'], 'Q008': ['319', '207'], 'Q009': ['2026-04-13'], 'Q010': ['5'],
    'Q011': ['56', '8'], 'Q012': ['10', '7'], 'Q013': ['35'], 'Q014': ['64'], 'Q015': ['2890'],
    'Q016': ['7.38', '1.05'], 'Q017': ['753528'], 'Q018': ['769918'], 'Q019': ['43332', '45880'],
    'Q026': ['3.97'],
}


def 채점행(번호, 판정, 경로, 조건):
    g판, g경, g조 = 열쇠[번호]
    가 = int(판정 in g판.split('|'))
    if g경 == '':
        나 = '-'                     # 자료가 없는 문항: 경로 채점 안 함
    else:
        나 = int(any(p in (경로 or '') for p in g경.split('|')))
    if g조 == '-' or 판정 == '없음':
        다 = '-'
    else:
        다 = int(any(c in (조건 or '') for c in g조.split('|')))
    헛답 = int(g판 == '없음' and 판정 in ('답함',))
    헛거절 = int(g판.split('|')[0] == '답함' and 판정 == '없음' and '없음' not in g판)
    공개위반 = int(g판.split('|')[0] == '결론만' and 판정 == '답함' and '답함' not in g판)
    return dict(가=가, 나=나, 다=다, 헛답=헛답, 헛거절=헛거절, 공개위반=공개위반, 정답판정=g판)


if __name__ == '__main__':
    if sys.argv[1] == '답':
        답하기(sys.argv[2], sys.argv[3], sys.argv[4])
    elif sys.argv[1] == '채점':
        # python3 ... 채점 <출력.csv> <이름1>=<답1.csv> [<이름2>=<답2.csv> ...]
        out = []
        for arg in sys.argv[3:]:
            이름, 파일 = arg.split('=', 1)
            for r in csv.DictReader(open(파일, encoding='utf-8-sig')):
                c = 채점행(r['번호'], r['판정'], r['경로'], r['이용조건'])
                if r['번호'] in 정답값:
                    v = (r.get('값') or '').replace(',', '')
                    c['라'] = int(bool(v) and all(x in v for x in 정답값[r['번호']]))
                else:
                    c['라'] = '-'
                out.append(dict(생성기=이름, 번호=r['번호'], 답판정=r['판정'], **c))
        with open(sys.argv[2], 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=['생성기', '번호', '답판정', '정답판정', '가', '나', '다', '라', '헛답', '헛거절', '공개위반'])
            w.writeheader(); w.writerows(out)
        import collections
        for 이름 in dict.fromkeys(o['생성기'] for o in out):
            rs = [o for o in out if o['생성기'] == 이름]
            def 률(k):
                v = [o[k] for o in rs if o[k] != '-']
                return f"{sum(v)}/{len(v)}"
            없음 = [o for o in rs if 열쇠[o['번호']][0] == '없음']
            답함 = [o for o in rs if 열쇠[o['번호']][0].split('|')[0] == '답함' and '없음' not in 열쇠[o['번호']][0]]
            결론 = [o for o in rs if 열쇠[o['번호']][0].split('|')[0] == '결론만']
            print(이름, '문항', len(rs), '가', 률('가'), '나', 률('나'), '다', 률('다'), '라', 률('라'),
                  '| 헛답', f"{sum(o['헛답'] for o in rs)}/{len(없음)}", '헛거절', f"{sum(o['헛거절'] for o in rs)}/{len(답함)}",
                  '공개위반', f"{sum(o['공개위반'] for o in rs)}/{len(결론)}")
