import sys; sys.path.insert(0,'.')
from model import *
def e1(a,b):
    s=F(0)
    for x,y in zip(a,b): s=rne32(s+rne32(x*y))
    return s
def run(A,B,label):
    a=[bf16_val(*x) for x in A]; b=[bf16_val(*x) for x in B]
    St,eam,ebm=fixed48(A,B); S=sum(x*y for x,y in zip(a,b)); y=rne32(St); z=e1(a,b)
    As=max(map(abs,a)); Bs=max(map(abs,b))
    dAs=[eam-fields(*t)[1] for t,x in zip(A,a) if x]; dBs=[ebm-fields(*t)[1] for t,x in zip(B,b) if x]
    print(label,'exact' if St==S else 'trunc','maxdA',max(dAs),'maxdB',max(dBs),'|y-E1|/(2^-16A*B*)=',float(abs(y-z)/(F(1,2**16)*As*Bs)))
# 64 products ~1.99*1.99 -> sum ~ 253 ; then 64 products just under half-ulp
big=[(0,127,127)]*64
# partial sum ~ 253.5 in [128,256): ulp 2^-16, half 2^-17
# small product: a=1.99*2^-15 (dA=15), b=2^-3*1.0 (dB=3) -> 1.99*2^-18 < 2^-17 -> lost each time
A=big+[(0,127-15,127)]*64; B=[(0,127,127)]*64+[(0,127-3,0)]*64
run(A,B,'construction1')
A=big+[(0,127-15,127)]*64; B=[(0,127,127)]*64+[(0,127-2,0)]*64
run(A,B,'construction2')
