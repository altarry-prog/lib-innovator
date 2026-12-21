"""P035 나라장터 도서관 공사 계약 거르기 — gov-lib-data data/g2b_culture/works.csv
쓰는 법: python3 code/P035_공사계약.py <works.csv 경로> [<출력 폴더>]
(works.csv 는 gov-lib-data 에 있고, blob 없는 clone 이면 `git show HEAD:data/g2b_culture/works.csv > works.csv`)
업체 칸(corpList)은 읽지 않는다.

규칙(문장)
1. 줄 → 계약: cntrctDtlInfoUrl 의 ctrtNo(계약번호)와 ctrtChgOrd(변경차수)를 뽑는다.
   같은 (ctrtNo, 변경차수) 가 두 번 나오면(2025 나라장터 이관 때 다시 실린 줄, untyCntrctNo 가 R..TE 로 시작) 하나만.
   한 ctrtNo 안에서는 변경차수가 가장 큰 줄(같으면 계약체결일 늦은 줄)을 '최종 계약'으로 남긴다.
   계약 연도 = 최종 줄이 아니라 변경차수 가장 작은 줄의 계약체결일(cntrctCnclsDate) 연도(처음 맺은 해).
   계약 금액 = 최종 줄의 thtmCntrctAmt(이번 계약액). 장기계속계약은 차수마다 다른 ctrtNo 라 차수별 금액을 더하면 총공사에 가깝다.
2. 계약 → 사업: 장기계속(lngtrmCtnuDivNm='장기')·계속비 계약은 (계약기관 이름, 공사명) 이 같으면 한 사업.
   신규 계약은 계약 하나 = 사업 하나(같은 리모델링을 건축·전기·소방으로 나눈 것은 묶지 않음 → 사업 수는 상한).
   사업 규모 = 사업 안 최종 줄 totCntrctAmt(총계약액)의 최댓값. 사업 연도 = 가장 이른 계약 연도.
3. 학교·대학 빼기: 공사명·계약기관 이름·수요기관 이름(dminsttList 셋째 칸) 중 하나라도
   '학교|대학|교대|캠퍼스|유치원|교육대' 가 들면 뺀다. 교육청 소속 공공도서관(예: OO교육청 OO도서관)은 남긴다.
   줄임말 학교: 공사명에 '<글자>(초|중|고|여중|여고)' 다음에 도서관·체육관·급식·'및'·쉼표·빈칸이 오면 학교로 본다.
   계약기관이 '교육지원청'이고 수요기관 이름에 '도서관'이 없으면 학교로 본다.
   작은도서관: 공사명에 '작은도서관' 이 들면 따로 센다(공공도서관 판에서는 뺌).
4. 공사 종류(공사명 낱말):
   엄격(고쳐 짓기): 리모델링|증축|대수선|개보수|개축|재건축|리뉴얼|환경개선
   넓은(고쳐 짓기+손보기): 엄격 + 보수|개선|교체|정비|새단장|공간조성|확장|방수|도장
   새로 짓기(따로): 건립|신축 — 고쳐 짓기 판에서는 뺀다(증축이 함께 든 이름은 고쳐 짓기).
5. 큰 공사: 사업 규모 >= 5억 원(넓은 문턱), >= 10억 원(좁은 문턱).
"""
import sys, os, re
import pandas as pd

SCHOOL = r'학교|대학|교대|캠퍼스|유치원|교육대'
STRICT = r'리모델링|증축|대수선|개보수|개축|재건축|리뉴얼|환경개선'
WIDE = STRICT + r'|보수|개선|교체|정비|새단장|공간조성|확장|방수|도장'
NEW = r'건립|신축'
SCHOOL_ABBR = r'[가-힣](?:초|중|고|여중|여고)\s*(?:도서관|체육관|급식|및|,|\s)'


def load(path):
    w = pd.read_csv(path, encoding='utf-8-sig', dtype=str, usecols=lambda c: c != 'corpList')
    for c in ['thtmCntrctAmt', 'totCntrctAmt']:
        w[c] = pd.to_numeric(w[c], errors='coerce')
    u = w['cntrctDtlInfoUrl'].fillna('')
    w['ctrtNo'] = u.str.extract(r'ctrtNo=([^&]+)')[0]
    w['chg'] = pd.to_numeric(u.str.extract(r'ctrtChgOrd=([^&]+)')[0], errors='coerce')
    w['수요기관'] = w['dminsttList'].fillna('').str.extract(r'^\[\d+\^[^\^]*\^([^\^]*)')[0].fillna('')
    return w


def contracts(w):
    w = w.drop_duplicates(['ctrtNo', 'chg'])
    first = w.sort_values(['ctrtNo', 'chg', 'cntrctCnclsDate']).groupby('ctrtNo').head(1)
    last = w.sort_values(['ctrtNo', 'chg', 'cntrctCnclsDate']).groupby('ctrtNo').tail(1).copy()
    last = last.merge(first[['ctrtNo', 'cntrctCnclsDate']].rename(columns={'cntrctCnclsDate': '처음일'}), on='ctrtNo')
    last['연도'] = last['처음일'].str[:4].astype(int)
    return last


def classify(c):
    txt = c['cnstwkNm'].fillna('') + '|' + c['cntrctInsttNm'].fillna('') + '|' + c['수요기관']
    c['학교'] = (txt.str.contains(SCHOOL) | c['cnstwkNm'].fillna('').str.contains(SCHOOL_ABBR)
               | (c['cntrctInsttNm'].fillna('').str.contains('교육지원청') & ~c['수요기관'].str.contains('도서관')))
    c['작은'] = c['cnstwkNm'].str.contains('작은도서관', na=False)
    n = c['cnstwkNm'].fillna('')
    c['엄격'] = n.str.contains(STRICT)
    c['넓은'] = n.str.contains(WIDE)
    c['새로'] = n.str.contains(NEW) & ~c['엄격']
    c['공공'] = ~c['학교'] & ~c['작은']
    return c


def projects(c):
    c = c.copy()
    lt = c['lngtrmCtnuDivNm'].isin(['장기', '계속비'])
    c['사업키'] = c['ctrtNo']
    c.loc[lt, '사업키'] = 'L|' + c.loc[lt, 'cntrctInsttNm'].fillna('') + '|' + c.loc[lt, 'cnstwkNm'].fillna('')
    g = c.groupby('사업키').agg(연도=('연도', 'min'), 규모=('totCntrctAmt', 'max'), 금액합=('thtmCntrctAmt', 'sum'),
                              계약수=('ctrtNo', 'size'), 공사명=('cnstwkNm', 'first'), 계약기관=('cntrctInsttNm', 'first'),
                              수요기관=('수요기관', 'first'))
    return g


def main():
    w = load(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else None
    print('줄', len(w), '| (계약번호,변경차수) 겹침 뺀 줄', len(w.drop_duplicates(["ctrtNo", "chg"])), '| 계약(ctrtNo)', w.ctrtNo.nunique())
    c = classify(contracts(w))
    print('계약', len(c), '학교·대학', int(c.학교.sum()), '작은도서관', int((c.작은 & ~c.학교).sum()), '공공 판', int(c.공공.sum()))
    rows = []
    for 판 in ['엄격', '넓은']:
        s = c[c.공공 & c[판] & ~c.새로]
        p = projects(s)
        for y in range(2016, 2027):
            cy, py = s[s.연도 == y], p[p.연도 == y]
            rows.append(dict(판=판, 연도=y, 계약수=len(cy), 계약금액합_억=round(cy.thtmCntrctAmt.sum() / 1e8, 1),
                             사업수=len(py), 사업_5억이상=int((py.규모 >= 5e8).sum()), 사업_10억이상=int((py.규모 >= 1e9).sum())))
        t = pd.DataFrame([r for r in rows if r['판'] == 판])
        print(f'== {판} 고쳐 짓기(공공, 새로 짓기 뺌)'); print(t.to_string(index=False))
        print('  합: 계약', t.계약수.sum(), '사업', t.사업수.sum(), '5억+', t.사업_5억이상.sum(), '10억+', t.사업_10억이상.sum(),
              '금액 억', round(t.계약금액합_억.sum(), 1))
        if out:
            p.to_csv(os.path.join(out, f'P035_사업_{판}.csv'), encoding='utf-8-sig')
    if out:
        pd.DataFrame(rows).to_csv(os.path.join(out, 'P035_연도별.csv'), index=False, encoding='utf-8-sig')
    # 부천
    bc = c[c.공공 & (c.cntrctInsttNm.str.contains('부천', na=False) | c.수요기관.str.contains('부천'))]
    for 판 in ['엄격', '넓은']:
        s = bc[bc[판] & ~bc.새로]; p = projects(s)
        print(f'부천 {판}: 계약 {len(s)}, 사업 {len(p)}, 5억+ {(p.규모>=5e8).sum()}, 10억+ {(p.규모>=1e9).sum()}')
        if 판 == '엄격' or True:
            print(p[p.규모 >= 5e8][['연도', '규모', '공사명']].sort_values('연도').to_string())


if __name__ == '__main__':
    main()
