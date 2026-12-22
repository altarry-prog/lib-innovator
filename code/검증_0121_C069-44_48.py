import csv,random
B='/home/claude/lib-innovator/출품/시연/장서통계-양식/검증꾸러미/'
rd=lambda f:list(csv.DictReader(open(B+f,encoding='utf-8-sig')))
num=lambda s:None if s.strip()=='' else int(s)
L=[dict(id=r['번호'],g=r['갈래'],j=num(r['제적']),i=num(r['이관']),c=num(r['정정'])) for r in rd('가상장부_원행.csv')]
ST=['미입력','없음','값있음','추정','산출불가']
def right(g): return g if g in('미입력','추정','산출불가') else '값있음' if g in('제적있음','제적과이관') else '없음'
z=lambda x:x or 0
def nums(j,i,c): 
    j,i,c=z(j),z(i),z(c)
    return '제적과이관' if j>0 and i>0 else '제적있음' if j>0 else '이관만' if i>0 else '정정만' if c else '제적없음'
def readR(s,j,i,c): return s if s in('미입력','추정','산출불가') else nums(j,i,c)
def readM(s,j,i,c):
    if s in('미입력','추정','산출불가'): return s
    j,i,c=z(j),z(i),z(c)
    return '제적과이관' if i>0 and j>i else '이관만' if i>0 else '제적있음' if j>0 else '정정만' if c else '제적없음'
NOTE=[('제적과 이관','제적과이관'),('산출 불가','산출불가'),('추정','추정'),('정정','정정만'),('이관','이관만')]
def note(n):
    for w,g in NOTE:
        if w in n: return g
def readD(j,i,c,n=''):
    if note(n): return note(n)
    if j is None: return '미입력' if i is None else '산출불가'
    return nums(j,i,c)
if 1: # 44
    T={r['번호']:r for r in rd('첫시험_실수번호.csv')}
    a_,b_,c_=(random.Random('20261223-'+x) for x in('넘어감','잘못고름','비고'))
    bad=0; n0=n1=m1=k1=ra=da=0
    NT={'이관만':'이관','정정만':'앞 해 통계 정정','제적과이관':'제적과 이관','추정':'제적 권수 추정','산출불가':'제적 권수 산출 불가'}
    for r in L:
        a=a_.random();b=b_.random();c=c_.random();d=b_.random()
        s=right(r['g']); skip=a<.2; wr=(not skip) and b<.2
        s2=[x for x in ST if x!=s][int(d*4)] if wr else s
        nt=NT.get(r['g'],'') if c<.1 and not skip else ''
        t=T[r['번호'] if '번호' in r else r['id']]
        exp=(t['넘어감20']=='예',t['잘못고름20']=='예',t['라_바른상태'],t['라_잘못고른상태'],t['비고_다'])
        if exp!=(skip,wr,s,s2 if wr else '',nt): bad+=1
        if r['g']!='제적없음':
            g0='미입력' if skip else readR(s,r['j'],r['i'],r['c'])
            n0+=g0=='제적없음'
            init=skip or r['g']=='미입력'
            g1=readR('값있음',0,0,0) if init else readR(s,r['j'],r['i'],r['c'])
            if g1=='제적없음': n1+=1; m1+=r['g']=='미입력'; k1+=r['g']!='미입력'
        ra+=('미입력' if skip else readR(s2,r['j'],r['i'],r['c']))==r['g']
        da+=(readD(None,None,None) if skip else readD(r['j'],r['i'],r['c'],nt))==r['g']
    print('44: 표와 난수 어긋난 줄',bad,'| 미입력 처음값',n0,'| 값있음0',n1,'(원래미입력',m1,'넘어감',k1,') | 라',ra,ra/240,'다',da,da/240)
ga=[z(r['j'])+z(r['i']) for r in L]; NN=[r for r in L if r['g']!='제적없음']
print('45: 가',sum(z(r['j'])+z(r['i'])==0 for r in NN),'라',sum(z(r['j'])==0 for r in NN),'갈래',sorted({r['g'] for r in NN if z(r['j'])+z(r['i'])==0}),sorted({r['g'] for r in NN if z(r['j'])==0}),'합계',sum(ga),sum(z(r['j']) for r in L),'이관',sum(z(r['i']) for r in L))
# 둘째 시험. BLANK0: '없음'인데 제적 빈칸이면 경고? (정의가 뚜렷하지 않음)
ZERO=True # 미입력·산출불가인데 제적이 0 이면 '권수가 있음'으로 치나
def chk(f,s,j,i,B0):
    if s in('미입력','산출불가') and (j is not None if ZERO else z(j)>0): return True
    if s=='없음' and ((j is None and B0) or (j is not None and j!=0)): return True
    if s in('값있음','추정') and not j: return True
    return f=='마' and z(i)>z(j)
def cases(f,r,p,q,q0,rr,w,B0):
    """(확률, 읽은 갈래, 옛 프로그램이 읽은 제적 또는 None=보류)"""
    g,j,i,c=r['g'],r['j'],r['i'],r['c']; out=[]
    S=f in'라마바'; has=z(i)>0
    if f=='가': out.append((p,'제적없음',0))
    else: out.append((p,'미입력',None if f=='바' else 0))
    def clean(conf):
        if S:
            s=right(g)
            if f=='마':
                J=None if j is None else j+z(i)
                if has: s='값있음'
                if conf: J-=i; s='값있음' if J>0 else '없음'
            else:
                J=j
                if conf: J=j+i; s='값있음'
            return s,J,i,c
        if f=='다': return None,(j+i if conf else j),i,c
        J=j if conf or j is None else j+z(i)
        return None,(z(J) if f=='가' else J),None,None
    ok=clean(False)
    for pc,conf in((1-(rr if has else 0),False),(rr if has else 0,True)):
        if not pc: continue
        s,J,I,C=clean(conf); P=(1-p)*pc
        if S:
            rd_=readM if f=='마' else readR
            for ps,s2 in [(1-q,s)]+[(q/4,x) for x in ST if x!=s]:
                fl=chk(f,s2,J,I,B0)
                def emit(P,v,fl):
                    gg=rd_(*v); o=z(v[1])
                    if f=='바' and (fl or gg not in('제적있음','제적없음')): o=None
                    out.append((P,gg,o))
                if fl: emit(P*ps*w,(s2,J,I,C),True); emit(P*ps*(1-w),ok,False)
                else: emit(P*ps,(s2,J,I,C),False)
        else:
            V=[(1.,J,I,C)]
            if f!='가' and not J:
                if J is None: v=(0,0,0) if f=='다' else (0,None,None)
                elif f=='다': v=(None,None,None) if not z(I) and not z(C) else (None,I,C)
                else: v=(None,None,None)
                V=[(1-q0,J,I,C),(q0,)+v]
            pn=.1 if g in('이관만','정정만','제적과이관','추정','산출불가') else 0
            for pv,J2,I2,C2 in V:
                if f=='다': gg=readD(J2,I2,C2)
                else: gg='미입력' if J2 is None else '제적있음' if J2>0 else '제적없음'
                out.append((P*pv*(1-pn),gg,z(J2)))
                if pn: out.append((P*pv*pn,g,z(J2)))
    assert abs(sum(x[0] for x in out)-1)<1e-9
    return out
G=['제적있음','제적없음','미입력','추정','이관만','정정만','제적과이관','산출불가']
EV=dict.fromkeys(G,.125); SK=dict(zip(G,[.64,.12,.12,.04,.02,.02,.02,.02]))
def per(f,B0,p=.1,q=.0657,q0=.0657,r=.0657,w=.5):
    R={}
    for g in G:
        a=[0]*5
        for x in(y for y in L if y['g']==g):
            tr=None if g in('미입력','산출불가') else z(x['j'])+z(x['i'])
            for P,gg,o in cases(f,x,p,q,q0,r,w,B0):
                a[0]+=P*(gg==g)
                if o is None: a[2]+=P
                else: a[1]+=P*(tr is None or o!=tr); a[3]+=P*o
            a[4]+=tr or 0
        R[g]=[v/30 for v in a]
    return R
mix=lambda R,W,k:sum(W[g]*R[g][k] for g in G)
for ZERO,B0 in((True,False),(True,True),(False,False),(False,True)):
    print('\n== 미입력·산출불가+제적0 경고:',ZERO,'/ 없음+제적빈칸 경고:',B0)
    for nm,W in(('고른',EV),('치우친',SK)):
        for f in'가나다라마바':
            R=per(f,B0); print('46/48',nm,f,'되살림 %.3f 잘못믿음 %.3f 보류 %.3f 합계 %.3f'%(100*mix(R,W,0),100*mix(R,W,1),100*mix(R,W,2),100*(mix(R,W,3)/mix(R,W,4)-1)))
        for w in(.5,1.):
            d=mix(per('다',B0),W,0)
            for f in'라마':
                for n in range(0,1000):
                    v=mix(per(f,B0,q=n/1000,w=w),W,0)
                    if v<d-1e-12: print('47',nm,f,'w',w,'첫 q %.1f%%'%(n/10)); break
    for e in(.015,.02):
        W=dict(SK); W['추정']=e; W['제적있음']=.68-e
        print('47 추정',e,'라-다 %.3f%%p'%(100*(mix(per('라',B0),W,0)-mix(per('다',B0),W,0))))
