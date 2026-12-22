# 검증원 4 독립 재계산: C023-26 (조례 읽기는 같은 검증원의 검증_P050 파일을 씀)
import re,sys,csv
sys.path.insert(0,'/home/claude/lib-innovator/code')
from 검증_P050_1121_검증원4 import load,DEN
O=load()[0]['조례']; K=[k for k in O if any(re.search(DEN,t) for t,_ in O[k])]
def show(n,f):
    s={k for k in K if any(f(t,t+' '+b) for t,b in O[k])}
    print(n,len(s),f'{len(s)/len(K):.1%}','경기',sum(k[0]=='경기도' for k in s),'부천',('경기도','부천시') in s); return s
ns=lambda x:re.sub(r'\s','',x)
print(len(K))
show('①',lambda t,x:re.search('장애|취약계층|소외',t) and not re.search('감면|사용료|수수료|면제',t))
P='장애인.{0,15}(열람|자료|서비스|편의|대체|독서)'
show('②',lambda t,x:re.search(P,x)); show('②S',lambda t,x:re.search(P,x,re.S)); show('②공백지움',lambda t,x:re.search(P,ns(x)))
Q=r'독서동아리(?!실|방)'
show('③공백지움',lambda t,x:re.search(Q,ns(x))); show('③원문',lambda t,x:re.search(Q,x))
show('④',lambda t,x:re.search('어린이|청소년|유아|아동',t))
show('⑤',lambda t,x:re.search(r'참여|이용자\s*위원|주민\s*도서|도서\s*선정|희망\s*도서|의견|모니터|만족도|서포터즈',t))
show('⑥',lambda t,x:re.search('전자|디지털|정보화|온라인|멀티미디어',t) and not re.search('복사|인쇄',t))
W='전자책|전자도서|디지털자료|디지털도서관|디지털콘텐츠|온라인회원|온라인서비스|온라인대출|온라인열람'
EN=re.compile(r'(?<![A-Za-z])e-?books?(?![A-Za-z])',re.I)
show('⑦공백지움',lambda t,x:re.search(W,ns(x)) or EN.search(x)); show('⑦원문',lambda t,x:re.search(W,x) or EN.search(x)); show('영문',lambda t,x:EN.search(x))
def give(x,t):
    b=re.sub(r'\s+',' ',x[len(t)+1:])
    f=re.split(r'다\.|②',b,maxsplit=1)[0]
    m=re.search(r'다\.|②',b)
    f=b[:m.end()] if m and m[0]=='다.' else f   # '다.' 는 넣어 읽음
    return bool((re.search(r'(개인|기관|단체|주민|신청자).{0,40}기증할\s*수\s*있다',f) or re.search(r'무상으로\s*기증할\s*수\s*있다',f)) and not re.search(r'누구나|하고자|하려는|도서관에\s*(자료를\s*)?기증',f))
don=lambda t:re.search('기증|기부',t)
r=show('⑧받는',lambda t,x:don(t) and not give(x,t)); g=show('⑧주는',lambda t,x:don(t) and give(x,t))
print('둘 다',len(r&g),'주는 조만',len(g-r))
