"""Exact low-rank illustration, unrelated to the checkpoint parameter values."""
from pathlib import Path
import math
n=18
a=[math.cos(math.pi*(i+.5)/n) for i in range(n)]
# Use orthogonal cosine basis to form two overlapping smooth modes.
b=[math.cos(2*math.pi*(i+.5)/n) for i in range(n)]
K=[[a[i]*a[j]+b[i]*b[j] for j in range(n)] for i in range(n)]
F=[[int(i==j)-K[i][j]/10 for j in range(n)] for i in range(n)]
assert max(abs(sum((K[i][k]+(i==k))*F[k][j] for k in range(n))-(i==j)) for i in range(n) for j in range(n))<1e-12
D=[[sum(row[k]*F[k][j] for k in range(n)) for j in range(n)] for row in B]
assert all(any(abs(row[j])>1e-10 for row in D) for j in range(n))
def matrix(x,y,m,step):
 for i,row in enumerate(m):
  for j,z in enumerate(row):
   c=('sea' if z>0 else 'rust')+'!'+str(round(100*abs(z)**.5))+'!mist' if abs(z)>1e-10 else 'mist'
   print(fr'\fill[{c}] ({x+j*step:.2f},{y-i*step:.2f}) rectangle ++({step-.28:.2f},-{step-.28:.2f});')
matrix(0,30,B,7)
matrix(163,39,F,4.4)
matrix(279,30,D,7)
