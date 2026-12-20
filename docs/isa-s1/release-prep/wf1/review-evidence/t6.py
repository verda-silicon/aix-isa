import sys, random; sys.path.insert(0,'.')
from model import *
BND=F(1,2**15)+F(1,2**18); random.seed(11); fails=0; n=0; inexact_at={}
for dA in (0,15,16,22,23,24):
  for dB in (0,9,10,18,19,26,27):
    for fa in range(0,128,9):
      for fb in range(0,128,13):
        for EA,EB in ((30,30),(200,240),(254,254),(23,27)):
          for K in (2,128):
            if EA-dA<0 or EB-dB<0: continue
            A=[(0,EA,0)]+[(random.randint(0,1),EA-dA,fa)]*(K-1)
            B=[(0,EB,0)]+[(random.randint(0,1),EB-dB,fb)]*(K-1)
            a=[bf16_val(*x) for x in A]; b=[bf16_val(*x) for x in B]
            St,eam,ebm=fixed48(A,B); S=sum(x*y for x,y in zip(a,b)); n+=1
            As=max(map(abs,a)); Bs=max(map(abs,b))
            if dA<=15 and dB<=18 and St!=S: fails+=1
            if St!=S: inexact_at[(dA,dB)]=1
            if abs(St-S)>BND*As*Bs: fails+=1
            y=rne32(St)
            if not isinstance(y,float) and abs(y-S)>BND*As*Bs+max(F(1,2**24)*abs(St),F(1,2**150)): fails+=1
print(n,'fails',fails,'inexact (dA,dB) seen:',sorted(inexact_at))
