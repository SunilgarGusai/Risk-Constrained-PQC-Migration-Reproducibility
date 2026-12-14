from pathlib import Path
from itertools import combinations
import random,json,time
from functools import lru_cache
r=Path(__file__).resolve().parent
def edd(P,R,start=0):
 return all(start+j<=v for j,v in enumerate(sorted(R[i] for i in P),1))
def brute(R,C,tau,p=None):
 n=len(R)
 if p is None and edd(range(n),R):return True
 for k in range(n+1) if p is None else [p]:
  for a in combinations(range(n),k):
   P=set(a)
   if edd(P,R) and all(edd(c-P,R,k+tau) for c in C):return True
 return False
def sweep(R,C,tau,optional=True):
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
 u=[0]*len(C)
 for p in range(n+1):
  if all(p+tau<=v[a]+a for v,a in zip(mins,u)):return True
  if p==n or R[order[p]]<p+1:return False
  for z in inc[order[p]]:u[z]+=1
 return False
def pair_graph(R,C,tau,p):
 U={i for i,d in enumerate(R) if d<=p+tau}
 if len(U)>p or not edd(U,R):return None
 E={tuple(sorted(c)) for c in C if len(c)==2 and all(R[i]==p+tau+1 for i in c)}
 return p-len(U),E
def cover(E,k):
 if not E:return True
 if k==0:return False
 a,b=next(iter(E))
 return any(cover({e for e in E if u not in e},k-1) for u in (a,b))
def matching(E,L):
 adj={u:[] for u in L}
 for a,b in E:
  if a not in L:a,b=b,a
  assert a in L and b not in L
  adj[a].append(b)
 match={}
 def aug(u,seen):
  for v in adj[u]:
   if v in seen:continue
   seen.add(v)
   if v not in match or aug(match[v],seen):
    match[v]=u;return True
  return False
 for u in L:aug(u,set())
 return len(match)
def branch(R,C,tau,p):
 n=len(R);U=frozenset(i for i,d in enumerate(R) if d<=p+tau)
 if len(U)>p or not edd(U,R):return False
 @lru_cache(None)
 def go(P):
  if len(P)>p:return False
  for c in C:
   z=sorted(c-P,key=lambda i:R[i])
   for j,i in enumerate(z,1):
    if R[i]<p+tau+j:
     return any(go(P|{a}) for a in z[:j]) if len(P)<p else False
  return True
 return go(U)
rng=random.Random(1512);checks={k:0 for k in ("flex","mandatory_flex","pair","bipartite","bounded_cell","nested")};yes=dict(checks)
def record(k,a,b):
 assert a==b,(k,a,b)
 checks[k]+=1;yes[k]+=int(a)
for rep in range(1200):
 n=rng.randint(1,10);R=[rng.randrange(0,n+4) for _ in range(n)];tau=rng.randrange(4);p=rng.randrange(n+1)
 C=[{i for i in range(n) if rng.random()<.4} for j in range(rng.randint(1,8))]+[{i} for i in range(n)]
 record("flex",sweep(R,C,tau),brute(R,C,tau))
 record("mandatory_flex",sweep(R,C,tau,False),any(brute(R,C,tau,j) for j in range(n+1)))
 C=[{i} for i in range(n)]+[set(e) for e in combinations(range(n),2) if rng.random()<.3]
 g=pair_graph(R,C,tau,p);record("pair",g is not None and cover(g[1],g[0]),brute(R,C,tau,p))
 L=set(range(n//2));C=[c for c in C if len(c)==1 or len(c&L)==1]
 g=pair_graph(R,C,tau,p);record("bipartite",g is not None and matching(g[1],L)<=g[0],brute(R,C,tau,p))
 C=[{i} for i in range(n)]+[set(rng.sample(range(n),rng.randint(1,min(4,n)))) for j in range(8)]
 record("bounded_cell",branch(R,C,tau,p),brute(R,C,tau,p))
 C=[set(range(n//2)),set(range(n//2,n))]+[{i} for i in range(n)]
 maximal=[c for c in C if not any(c<d for d in C)]
 record("nested",brute(R,maximal,tau,p),brute(R,C,tau,p))
# controlled large flexible case: force late scan, no optional bypass
scale=[]
for n in (128,512,2048,8192):
 R=list(range(1,n//2+1))+[n//2+2]*(n-n//2)
 C=[{i} for i in range(n)];tau=1
 t=time.perf_counter();v=sweep(R,C,tau,False);dt=time.perf_counter()-t
 assert v
 scale.append(dict(n=n,cells=n,incidences=n,seconds=dt))
# sharp boundary: even cycle vs triangle, deadlines p+2 and pause one
examples=[]
for n,E,p in [(3,[(0,1),(1,2),(0,2)],1),(4,[(0,1),(1,2),(2,3),(0,3)],2)]:
 C=[set(e) for e in E];R=[p+2]*n
 examples.append(dict(n=n,edges=E,p=p,mandatory=brute(R,C,1,p),flexible=sweep(R,C,1)))
out=dict(checks=checks,feasible=yes,scale=scale,examples=examples)
(r/"data/structured_checks.json").write_text(json.dumps(out,indent=2))
print("PASS",out,flush=True)
