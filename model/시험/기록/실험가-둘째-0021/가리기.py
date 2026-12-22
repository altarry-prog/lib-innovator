import os,re,secrets
B='/tmp/w0021/'; D=B+'M2-채점/'
assert not os.path.exists(B+'M2-정답/맞댐.txt'),'이미 가렸다. 다시 돌리지 않는다'
a={n:open(f'{B}M2-답-{n}/답.md').read() for n in '가나'}
o=['가','나']
if secrets.randbelow(2): o.reverse()
os.makedirs(D,exist_ok=True)
for x,n in zip('XY',o):
    t=a[n]; i=t.find('## Q01'); assert i>=0,'답의 꼴이 다르다: ## Q01 없음'
    open(D+x+'.md','w').write(f'# 답 {x}\n\n'+re.sub(r'M2-답-[가나]','M2-답',t[i:]))
open(B+'M2-정답/맞댐.txt','w').write(f'X={o[0]} Y={o[1]}\n')
print('X.md, Y.md 를 만들었다')
