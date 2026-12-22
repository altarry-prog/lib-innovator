"""P089 시험 셋째 — 가상 관 24곳 만들기(씨앗 20261223, 정답은 계산하지 않음). 시험 글: 출품/시연/법기준-계산기/시험.md
쓰는 법: python3 code/P089_시험3_가상관.py <만들 폴더> <gov-lib-data 폴더>
<폴더>/갈래.csv 는 답하는 에이전트에게 주지 않는다. 꾸러미.md 와 법 제4조 글은 시험자료/ 와 법령에서 따로 넣는다."""
import csv,os,random,sys
from fractions import Fraction as F
R=random.Random(20261223); O=sys.argv[1].rstrip("/")+"/"; os.makedirs(O+"검증꾸러미/조문",exist_ok=True)
H=["관","설립","종류","시군구_인구","시도_총인구","시도_공공도서관_전체수(아래 네 칸의 관을 모두 포함)","그중_작은도서관(법 제4조제2항제1호가목)","그중_어린이도서관등(같은 호 나목)","그중_운영하지_않는_공공도서관(가목·나목 아닌 관)","그중_사립_공공도서관(운영 중, 가목·나목 아닌 관)","건물_연면적_㎡","도서관_면적_㎡(연면적 중 도서관서비스에 쓰는 부분)","장관이_고시한_도서관서비스_운영_수(이동도서관·스마트도서관 등)","지금_사서_수"]
def nq(): return 20000*(R.randint(1,3)+R.uniform(.2,.35))
def na(): return round(330*(R.randint(3,10)+R.uniform(.2,.35)),1)
def g(k,q=None,a=None,less=0,s=0,c=0,o=0,n=None,own=None,typ="공공도서관",svc=0):
    n=n or R.randint(40,280); q=q or nq(); p=round(n*q)-less; a=a or na()
    own=own or R.choice(["지자체","지자체","교육청"])
    return k,[own,typ,round(p*R.uniform(.02,.2)),p,n+s+c+o,s,c,o,R.randint(1,6),round(a*R.uniform(1.2,1.7),1),a,svc,R.randint(3,16)]
def cross(T,s,c,o):
    # 다 빼야 문턱을 넘음
    n=R.randint(60,200); q=T*R.uniform(1.003,1.008); p=round(n*q)
    assert F(p,n)>=T
    for miss in (s,c,o):
        if miss: assert F(p,n+miss)<T
    return g("다",q=q,n=n,s=s,c=c,o=o)
L=[g("가",q=T,less=m) for T in (20000,50000) for m in (0,1)]
k1,k2,k3,k4=R.sample(range(2,12),4)
L+=[g("나",a=330*k1),g("나",a=330*k2),g("나",a=round(330*k3-.1,1)),g("나",a=round(330*k4-.1,1))]
L+=[cross(20000,R.randint(20,60),R.randint(3,9),0),cross(40000,0,R.randint(3,9),0),cross(50000,R.randint(20,60),0,R.randint(2,4)),cross(60000,R.randint(20,60),R.randint(3,9),R.randint(2,4)),cross(50000,0,0,R.randint(2,4))]
L+=[g("라",q=20000*(R.randint(1,3)+.7),a=round(330*(R.randint(3,9)+.6),1),s=R.randint(5,60),c=R.randint(1,9),o=R.randint(0,2)) for _ in range(3)]
L+=[g("마",s=R.randint(5,60),c=R.randint(1,9),svc=R.randint(1,3)) for _ in range(2)]+[g("마",s=R.randint(5,60),c=R.randint(2,9),svc=R.randint(1,3),typ="어린이도서관",own="지자체")]
def small():
    k,r=g("바",s=R.randint(20,90),c=R.randint(1,9),a=round(R.uniform(60,420),1),typ="작은도서관",own="지자체"); r[-1]=R.randint(0,1); return k,r
L+=[small(),small()]
L+=[g("사",own="사립",s=R.randint(5,60),c=R.randint(0,5)) for _ in range(2)]
L+=[g("아",s=R.randint(5,60),c=R.randint(1,9),o=1)]
R.shuffle(L); assert len(L)==24
def w(p,rows):
    with open(p,"w",encoding="utf-8-sig",newline="") as f: csv.writer(f).writerows(rows)
w(O+"검증꾸러미/가상관24.csv",[H]+[[f"관{i:02d}"]+r for i,(k,r) in enumerate(L,1)])
w(O+"검증꾸러미/답-틀.csv",[["관","사서_기준","장서_기준","갈리는_면적"]]+[[f"관{i:02d}","","",""] for i in range(1,25)])
w(O+"갈래.csv",[["관","갈래"]]+[[f"관{i:02d}",k] for i,(k,r) in enumerate(L,1)])
t=open(sys.argv[2].rstrip("/")+"/data/law/도서관법 시행령/20261203_292191.md",encoding="utf-8").read()
for n in (5,6): open(O+f"검증꾸러미/조문/별표{n}.md","w").write(t[t.index(f"\n## 별표 {n} ")+1:t.index(f"\n## 별표 {n+1} ")].strip()+"\n")
i=t.index("④ 법 제36조제3항에서"); open(O+"검증꾸러미/조문/제28조제4항.md","w").write(t[i:t.index("\n",i)]+"\n")
