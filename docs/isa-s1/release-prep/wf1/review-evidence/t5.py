import sys, struct, random; sys.path.insert(0,'.')
from model import *
thr=F(2)**128-F(2)**103
print('thr ->',rne32(thr),' thr-2^-1000 ->',rne32(thr-F(1,2**60))==MAXF, ' -thr ->', rne32(-thr))
# sanity of rne32 vs struct for double-exact values
random.seed(3); bad=0
for _ in range(20000):
    m=random.randint(1,2**52); e=random.randint(-200,140); x=F(m)*F(2)**e
    try: ref=struct.unpack('f',struct.pack('f',float(x)))[0]
    except OverflowError: ref=float('inf')
    r=rne32(x); r=float(r) if not isinstance(r,float) else r
    if r!=ref: bad+=1
print('rne32 vs struct mismatches',bad)
# subnormal-range S~ from fixed48 with tiny operands
BND=F(1,2**15)+F(1,2**18); nsub=0; fails=0; maxsub=F(0)
for it in range(20000):
    K=random.randint(1,128)
    A=[(random.randint(0,1),random.choice([0,1,2,3,5,8,17,20]),random.randint(0,127)) for _ in range(K)]
    B=[(random.randint(0,1),random.choice([0,1,2,10,19,30,60,100,120]),random.randint(0,127)) for _ in range(K)]
    a=[bf16_val(*x) for x in A]; b=[bf16_val(*x) for x in B]
    St,_,_=fixed48(A,B); S=sum(x*y for x,y in zip(a,b)); y=rne32(St)
    As=max(map(abs,a)); Bs=max(map(abs,b))
    if 0<abs(St)<F(2)**-126:
        nsub+=1; e=abs(y-St); maxsub=max(maxsub,e)
        if e>F(1,2**150): fails+=1
    if abs(St-S)>BND*As*Bs: fails+=1
    if abs(y-S)>BND*As*Bs+max(F(1,2**24)*abs(St),F(1,2**150)): fails+=1
print('subnormal S~ cases',nsub,'max err/2^-150',float(maxsub*2**150),'fails',fails)
