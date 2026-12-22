# P083 덧점검(본 계산을 본 뒤 더함, 주장 아님): 작은 쪽 끝 몫을 로그정규로 덜어 본다. 원천은 본 코드와 같음(공개).
import csv, re, math
D='/home/claude/gov-lib-data/data/chongram-'
J=re.compile('식물원|수목원|동물원|수족관|아쿠아|문화의집')
V=[]
for k,g,n in(('museum','msmGradSprtnNm','msmNm'),('gallery','arglGradSprtnNm','arglNm')):
    for r in csv.DictReader(open(D+k+'/list.csv',encoding='utf-8-sig')):
        s=float(r['clctnDataScr'])
        if r[g]=='1종' and s>0 and not J.search(re.sub(r'\s','',r[n])): V.append(s)
P=lambda x,m,s:.5*(1+math.erf((math.log(x)-m)/s/2**.5))
for a,b in((150,100000),(200,100000),(150,30000)):
    X=[math.log(v) for v in V if a<=v<b]; best=None
    for i in range(500,1000):
        m=i/100
        for j in range(80,350):
            s=j/100; q=P(b,m,s)-P(a,m,s)
            L=-sum((x-m)**2 for x in X)/2/s/s-len(X)*math.log(s*q) if q>1e-12 else -1e18
            if best is None or L>best[0]: best=(L,m,s,q)
    _,m,s,q=best; N=len(X)/q
    print('맞춤',a,b,len(X),'m',m,'s',s,end=' ')
    for lo,hi in((80,100),(100,120),(50,100),(100,150)): print((lo,hi),'기대 %.1f 실제 %d'%(N*(P(hi,m,s)-P(lo,m,s)),sum(lo<=v<hi for v in V)),end='; ')
    print()
