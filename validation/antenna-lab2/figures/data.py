# Data behind Figure 4 and the mesh example: lab engine (Node.js) and NEC-2 (PyNEC). Writes data.json.
import sys,os,json,subprocess,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(os.path.join(HERE,'..'));sys.path.insert(0,'.');sys.dont_write_bytecode=True
import validate as V, tempfile
T_=tempfile.mkdtemp();IN,OUT=os.path.join(T_,'i.json'),os.path.join(T_,'o.json')
F=145;L=299.792458/F
def lab(cs):
    json.dump([dict(f=f,ground=g,feed=[0,0,0],wires=[dict(zip(("x1","y1","z1","x2","y2","z2"),[v*L for v in q['p']+q['q']]),radius=q['a']*L,nseg=q['n']) for q in ws]) for f,ws,g in cs],open(IN,'w'));subprocess.run(['node','solve.js',IN,OUT],check=True);return json.load(open(OUT))
def nec(ws,ref=3):
    z=V.nec(ws,(0,0,0),'free',ref)[0];return [z.real,z.imag]
o={}
def neca(ws,ref=3):
    z,_,_,a=V.nec(ws,(0,0,0),'free',ref);return [z.real,z.imag,a]
rad=lambda n,r,t,m:[V.w((0,0,0),(r*math.cos(t)*math.cos(2*math.pi*i/n),r*math.cos(t)*math.sin(2*math.pi*i/n),-r*math.sin(t)),m) for i in range(n)]
T=list(range(0,61,3));W=[[V.w((0,0,0),(0,0,.24),12)]+rad(4,.24,math.radians(t),12) for t in T]
R=lab([(F,w,'free') for w in W]);o['slope']=dict(t=T,lab=[[r['R'],r['X'],r['D']] for r in R],nec=[neca(w) for w in W])
o['count']=[]
for n in (2,3,4,6,8,12,16):
    w=[V.w((0,0,0),(0,0,.235),12)]+rad(n,.24,0,12);r=lab([(F,w,'free')])[0];o['count'].append([n,r['R'],r['X'],*nec(w,1)])
o['length']={}
for n in (4,16):
    a=[]
    for r_ in np.arange(.10,1.51,.05 if n==4 else .1):
        w=[V.w((0,0,0),(0,0,.235),12)]+rad(n,float(r_),0,max(4,round(24*r_)));r=lab([(F,w,'free')])[0];a.append([float(r_),r['R'],r['X'],*nec(w,1)])
    o['length'][n]=a
m=lab([(F,[V.w((0,0,0),(0,0,.235),12)],'pec'),(F,[V.w((0,0,0),(0,0,.24),12)],'pec')]);o['pec']=[[r['R'],r['X']] for r in m]
o['mesh']=[]
for n in (2,4,6,10,20,40,80,160):
    r=lab([(F,[V.z(.5,n)],'free')])[0];o['mesh'].append([n,r['R'],r['X'],r['D'],r.get('agt',r.get('AGT'))])
json.dump(o,open(os.path.join(HERE,'data.json'),'w'))
for k in('count','mesh','pec'):print(k,[[round(x,3) if x is not None else None for x in q] for q in o[k]])
s=o['slope'];[print(t,[round(x,1) for x in a],[round(x,1) for x in b]) for t,a,b in zip(T,s['lab'],s['nec'])]
print([[round(x,2) for x in q] for q in o['length'][16]])
