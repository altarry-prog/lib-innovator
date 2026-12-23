"""P111 검증(검증원-3, 2026-12-23 13:21) — C111-10·C111-11 을 주장 문장과 원천만 보고 새로 짠 셈.
표본·정답·짚기·쉬운 방법은 여기서 새로 짰다. 재는 대상(code/P111_해법.py, 그냥AI-1121/나-*-풀이.py)은 고치지 않고 따로 돌린다.
칸 이름 짝은 code/P111_방.py 의 '칸' 을 글자로만 읽는다(그 코드는 돌리지 않음).
쓰는 법: python3 code/검증_1223_1321_3.py <10|10폭|11> <gov-lib-data 폴더> <저장소 밖 일 폴더> [11 이면 볼 해들]
result 의 opengCorpInfo(업체)는 읽지 않는다."""
import ast, glob, hashlib, math, os, subprocess, sys
import numpy as np, pandas as pd
뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
시연 = 뿌리 + '/출품/시연/유찰-미리-알림/그냥AI-1121'
sha = lambda s: hashlib.sha256(s.encode()).hexdigest()

def 모음(자료, 갈래, 칸=None):
    길들 = sorted(glob.glob(f'{자료}/data/g2b_culture/{갈래}*.csv'))
    거름 = (lambda c: c in 칸) if 칸 else (lambda c: c != 'opengCorpInfo')
    return pd.concat([pd.read_csv(p, dtype=str, keep_default_na=False, encoding='utf-8-sig', usecols=거름) for p in 길들], ignore_index=True)

def 표본(자료):
    b = 모음(자료, 'bid'); b['차'] = b['_id'].str.rsplit('-', n=1).str[1].astype(int)
    b['때'] = pd.to_datetime(b['bidNtceDt'], errors='coerce')
    b['이름'] = b['bidNtceNm'].map(lambda s: ''.join(filter(str.isalnum, s)))
    print('공고 줄', len(b), '_id 겹침', b['_id'].duplicated().sum())
    첫 = b.sort_values('차', kind='stable').drop_duplicates('bidNtceNo')
    영 = b[b['_id'].str.endswith('-000')].drop_duplicates('bidNtceNo', keep='last')
    q = 영[(영.ntceKindNm == '등록공고') & (영.reNtceYn == 'N') & (영.befBidBbancNo.str.strip() == '')
          & ~영.bidNtceNm.str.contains('재공고|재입찰|재공모')
          & ~영.bidMethdNm.str.startswith('전자시담') & ~영.sucsfbidMthdNm.str.startswith('수의시담')]
    # 같은 기관·같은 이름의 앞선 공고: 짝을 지어 하나라도 있으면 뺀다
    짝 = q[['bidNtceNo', 'dminsttCd', '이름', '때']].merge(첫[['bidNtceNo', 'dminsttCd', '이름', '때']], on=['dminsttCd', '이름'], suffixes=('', '_앞'))
    앞 = 짝[(짝.bidNtceNo != 짝.bidNtceNo_앞) & (짝.때_앞 < 짝.때) & ((짝.때.dt.normalize() - 짝.때_앞.dt.normalize()).dt.days <= 180)]
    q = q[~q.bidNtceNo.isin(앞.bidNtceNo)]
    r = 모음(자료, 'result', {'bidNtceNo', 'progrsDivCdNm', 'opengDt'})
    r = r[r.progrsDivCdNm.isin(['유찰', '개찰완료'])]
    갈림 = r.groupby('bidNtceNo').progrsDivCdNm.nunique()
    print('결과 줄', len(r), '번호 겹침', r.bidNtceNo.duplicated().sum(), '유찰·완료 둘 다인 번호', (갈림 > 1).sum())
    r = r.drop_duplicates('bidNtceNo', keep='last').rename(columns={'opengDt': '정말개찰'})
    s = q.merge(r, on='bidNtceNo')
    s['정답'] = (s.progrsDivCdNm == '유찰').astype(int); s['해'] = s.bidNtceDt.str[:4]; s['개찰해'] = s.정말개찰.str[:4]
    s['섞'] = s.bidNtceNo.map(lambda n: sha('P111|섞기' + n)); s['동'] = s.bidNtceNo.map(lambda n: sha('P111|' + n))
    s = s.sort_values('섞').reset_index(drop=True); print('표본', len(s), '유찰', s.정답.sum()); return s

def 짚기(t, 점):
    k = math.ceil(len(t) / 10)
    i = np.lexsort((t.동.to_numpy(str), -np.asarray(점, float)))[:k]
    return int(t.정답.to_numpy()[i].sum()), k
def 말(이, x, k): print(f'{이}: {x}/{k} {100*x/k:.1f}%', flush=True)
def 칸짝():
    for n in ast.parse(open(뿌리 + '/code/P111_방.py', encoding='utf-8').read()).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == '칸': return ast.literal_eval(n.value)
def 방쓰기(t, 길, 정답, 비움=()):
    d = pd.DataFrame({이: ([''] * len(t) if 원 in 비움 else t[원].map(lambda v: ' '.join(v.split()))) for 원, 이 in 칸짝().items()})
    d.insert(0, '줄번호', range(1, len(d) + 1))
    if 정답: d['유찰'] = t.정답.to_numpy()
    d.to_csv(길, index=False, encoding='utf-8')
def 답읽기(길, n):
    d = pd.read_csv(길, encoding='utf-8-sig'); assert sorted(d.줄번호) == list(range(1, n + 1)), 길
    return d.sort_values('줄번호').점수.to_numpy()
def 배울것(s, Y): return s[(s.해 < Y) & (s.개찰해 != '') & (s.개찰해 < Y)].reset_index(drop=True)

def 열(s, 밖):
    a, t = 배울것(s, '2023'), s[s.해 >= '2023'].reset_index(drop=True)
    print('익힘', len(a), a.정답.sum(), '시험', len(t), t.정답.sum())
    for i in '123': 말(f'나-{i}-답', *짚기(t, 답읽기(f'{시연}/나-{i}-답.csv', len(t))))
    전 = a.정답.mean(); g = a.groupby('dminsttCd').정답.agg(['sum', 'count'])
    말('수요기관 지난 유찰률', *짚기(t, t.dminsttCd.map((g['sum'] + 10 * 전) / (g['count'] + 10)).fillna(전)))
    방쓰기(a, 밖 + '/익히는몫.csv', True); 방쓰기(t, 밖 + '/시험몫.csv', False)
    subprocess.run([sys.executable, '-I', 뿌리 + '/code/P111_해법.py', '답', 밖, 밖 + '/해법-답.csv'], check=True)
    말('해법', *짚기(t, 답읽기(밖 + '/해법-답.csv', len(t))))
def 폭(s, 밖):
    # 메모의 95% 폭: 시험 몫의 수요기관을 묶음째 1,000번 다시 뽑기(여기 씨앗 1321, 짚은 것은 고정)
    t = s[s.해 >= '2023'].reset_index(drop=True); 기, _ = pd.factorize(t.dminsttCd); G = 기.max() + 1
    def 셈(길):
        i = np.lexsort((t.동.to_numpy(str), -답읽기(길, len(t))))[:math.ceil(len(t) / 10)]
        return np.bincount(기[i], minlength=G), np.bincount(기[i], t.정답.to_numpy()[i], G)
    해 = 셈(밖 + '/해법-답.csv'); R = np.random.default_rng(1321); w = R.multinomial(G, [1 / G] * G, size=1000)
    for k in '123':
        n, y = 셈(f'{시연}/나-{k}-답.csv'); 차 = w @ y / (w @ n) - w @ 해[1] / (w @ 해[0])
        print(f'나-{k} − 해법 95% 폭(%포인트)', np.round(100 * np.percentile(차, [2.5, 97.5]), 1))
def 열하나(s, 밖, 해들):
    for Y in 해들:
        a, t = 배울것(s, Y), s[s.해 == Y].reset_index(drop=True)
        새 = ('techAbltEvlRt', 'bidPrceEvlRt'); p = [f'{밖}/{Y}-{x}.csv' for x in ('익힘', '시험', '답')]
        방쓰기(a, p[0], True, 새); 방쓰기(t, p[1], False, 새)
        subprocess.run([sys.executable, '-I', 시연 + '/나-3-풀이.py', *p], check=True)
        말(f'{Y} 배움 {len(a)} 나-3', *짚기(t, 답읽기(p[2], len(t))))

if __name__ == '__main__':
    일, 자료, 밖, *해들 = sys.argv[1:]; os.makedirs(밖, exist_ok=True); S = 표본(자료)
    열(S, 밖) if 일 == '10' else 폭(S, 밖) if 일 == '10폭' else 열하나(S, 밖, 해들 or ['2019', '2020', '2021', '2022'])
