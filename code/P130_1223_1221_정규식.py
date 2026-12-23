"""P130 쉬운 방법: 시험.md 에 적은 정규식 다섯 단계. 못 정함을 내지 않는다."""
import re, datetime as D
요일 = '월화수목금토일'
공휴 = [(1,1),(2,6),(2,7),(2,8),(2,9),(3,1),(5,1),(5,3),(5,5),(5,13),(6,6),(7,17),(7,19),(8,15),(8,16),
      (9,14),(9,15),(9,16),(10,3),(10,4),(10,9),(10,11),(12,25),(12,27)]
차 = {'첫':1,'두':2,'둘':2,'세':3,'셋':3,'네':4,'넷':4,'1':1,'2':2,'3':3,'4':4}

def 닫나(글, d):
    md = (d.month, d.day); 째 = (d.day-1)//7+1; 요 = 요일[d.weekday()]
    t = re.sub(r'일요일\s*(을)?\s*제외(한)?', '', 글)
    몇 = {차[m] for m in re.findall(r'(첫|두|둘|세|셋|네|넷)\s*(?:번째|째)', t)}
    몇 |= {차[c] for m in re.findall(r'((?:[1-4]·)*[1-4])\s*주', t) for c in m.split('·')}
    낱 = set(re.findall(r'([월화수목금토일])요일', t)) | set(re.findall(r'(?:^|[+\s,(])([월화수목금토일])(?=\s*(?:\+|,|$))', t))
    if 요 in 낱 and (not 몇 or 째 in 몇): return True
    if '공휴일' in 글 and md in 공휴 and not (re.search(r'일요일\s*(을)?\s*제외', 글) and 요 == '일'): return True
    if re.search(r'신정|1월\s*1일', 글) and md == (1,1): return True
    if re.search(r'설|명절', 글) and md in [(2,6),(2,7),(2,8)]: return True
    if re.search(r'추석|명절', 글) and md in [(9,14),(9,15),(9,16)]: return True
    if re.search(r'12\.31|12월\s*31일', 글) and md == (12,31): return True
    return False
