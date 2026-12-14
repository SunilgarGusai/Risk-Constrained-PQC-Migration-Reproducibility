from pathlib import Path
import json,time,heapq,random
from itertools import combinations
r=Path(__file__).resolve().parent
# Import the definitions only: independent earlier benchmark must not execute.
source=(r/"boundary_checks.py").read_text()
exec(source[:source.index("rng=random.Random")])
def fast(R,C,tau,optional=True):
 n=len(R);order=sorted(range(n),key=lambda i:R[i])
 if optional and edd(order,R):return True
 inc=[[] for _ in R];lists=[[] for _ in C]
 for z,c in enumerate(C):
  for i in c:inc[i].append(z)
 for i in order:
  for z in inc[i]:lists[z].append(R[i])
 mins=[]
 for l in lists:
  v=[float("inf")]*(len(l)+1)
  for j in reversed(range(len(l))):v[j]=min(v[j+1],l[j]-j-1)
  mins.append(v)
 u=[0]*len(C);heap=[(v[0],z,0) for z,v in enumerate(mins)];heapq.heapify(heap)
 # Mandatory assessment version explicitly excludes p=n.
 for p in range(n+1 if optional else n):
  while heap and heap[0][2]!=u[heap[0][1]]:heapq.heappop(heap)
  if not heap or p+tau<=heap[0][0]:return True
  if p==n or R[order[p]]<p+1:return False
  for z in inc[order[p]]:
   u[z]+=1;a=u[z];heapq.heappush(heap,(mins[z][a]+a,z,a))
 return False
rng=random.Random(1513);count=0;mandatory=0;diff=0
for rep in range(1600):
 n=rng.randint(1,10);R=[rng.randrange(0,n+4) for _ in range(n)];tau=rng.randrange(4)
 C=[{i for i in range(n) if rng.random()<.4} for _ in range(rng.randint(1,8))]+[{i} for i in range(n)]
 a=fast(R,C,tau);b=fast(R,C,tau,False)
 assert a==brute(R,C,tau)
 assert b==any(brute(R,C,tau,p) for p in range(n))
 count+=1;mandatory+=int(b);diff+=int(a and not b)
scale=[]
for n in (128,512,2048,8192,32768,131072):
 R=list(range(1,n//2+1))+[n//2+2]*(n-n//2);C=[{i} for i in range(n)]
 t=time.perf_counter();v=fast(R,C,1,False);dt=time.perf_counter()-t;assert v
 scale.append(dict(n=n,cells=n,incidences=n,seconds=dt))
out=dict(optional_checks=count,mandatory_before_completion_checks=count,mandatory_feasible=mandatory,optional_only=diff,scale=scale)
(r/"data/heap_sweep.json").write_text(json.dumps(out,indent=2));print("PASS",out,flush=True)
