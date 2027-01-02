"""Numerical accelerators. Final decisions still use the original dense checks."""
from functools import lru_cache
import hashlib
import json
import math
import os
import numpy as np


def enabled(key):
    return not {key,"all"}.intersection(os.environ.get("XEL_DISABLE","").split(","))


def finite(values):
    if not np.isfinite(values).all():
        raise ValueError("Non-finite engineering result.")


def beam_basis(paths, depth, modulus):
    # Condense a unit-gauge frame once. Axial terms vary as w, bending as w^3.
    a = np.asarray(paths, dtype=np.float64)
    count, nodes, _ = a.shape
    size = 3 + count*(nodes-2)*3
    maps = np.zeros((count,nodes,3,size))
    maps[:,1:-1,:,3:] = np.eye(size-3).reshape(count,nodes-2,3,size-3)
    maps[:,-1,:,:3] = np.eye(3)
    maps[:,-1,0,2] = -a[:,-1,1]
    maps[:,-1,1,2] = a[:,-1,0]-a[0,-1,0]-5
    delta = np.diff(a,axis=1).reshape(-1,2)
    length = np.hypot(*delta.T)
    if np.min(length)<1.e-9:
        raise ValueError("Collapsed beam element.")
    c,s = (delta/length[:,None]).T
    start,end = [m.reshape(-1,3,size) for m in (maps[:,:-1],maps[:,1:])]
    diff = start-end
    axial = c[:,None]*diff[:,0]+s[:,None]*diff[:,1]
    lateral = -s[:,None]*diff[:,0]+c[:,None]*diff[:,1]
    shear = lateral/length[:,None]+(start[:,2]+end[:,2])/2
    k = (modulus*depth/length)[:,None]
    return (axial.T@(k*axial), shear.T@(k*shear)+diff[:,2].T@(k*diff[:,2])/12)


def gauge(paths, depth, modulus, force, travel, left, right, reference):
    basis = beam_basis(paths,depth,modulus) if enabled("beam") else None
    if basis is not None:
        load=np.zeros(len(basis[0]))
        load[1]=force
    for i in range(11):
        width=(left+right)/2
        if basis is not None and 0<i<10:
            try:
                k=width*basis[0]+width**3*basis[1]
                sol=np.linalg.solve(k,load)
                response=sol[1]
                if (np.isfinite(sol).all() and abs(response-travel)>1e-7
                        and np.linalg.norm(k@sol-load)<1e-6):
                    if response>travel:
                        left=width
                    else:
                        right=width
                    continue
            except np.linalg.LinAlgError:
                pass
        result,strain,deformed=reference(paths,width,depth,modulus,force)
        if i==0:
            before=float(result[1])
        if result[1]>travel:
            left=width
        else:
            right=width
    return width,before,result,strain,deformed


def short_seeds(seeds, origin, tip, g, parents, angles, target, edges, indices, w, d, scalar):
    """E1 batched circle intersections. Return the original seed ordering at ties."""
    if len(seeds)<=6 or not enabled("motion"):
        return sorted(seeds,key=scalar)[:6]
    x=np.array(seeds)
    home=np.column_stack([np.full(len(x),origin),x[:,::2]+1j*x[:,1::2],np.full(len(x),tip)]).T[:,:,None]
    p=[np.broadcast_to(z,(len(x),len(angles))) for z in home[:g]]
    p.append(home[0]+(home[g]-home[0])*np.exp(1j*np.radians(angles)))
    margin=np.full(len(x),10.)
    for k,(i,j) in enumerate(parents,g+1):
        left,right=abs(home[k]-home[i]),abs(home[k]-home[j])
        vec=p[j]-p[i]
        width=np.maximum(abs(vec),1e-8)
        sign=np.where(((home[j]-home[i]).conj()*(home[k]-home[i])).imag>=0,1,-1)
        proj=(left**2-right**2+width**2)/(2*width)
        height=np.sqrt(np.maximum(0,left**2-proj**2))
        p.append(p[i]+(proj+1j*height*sign)*(vec/width))
        for test in (left+right-width,width-abs(left-right),height*width/np.maximum(left*right,1e-8)*6):
            margin=np.minimum(margin,test.min(axis=1))
    p=np.asarray(p)
    a,b,c=indices
    seg,rel=p[b]-p[a],p[c]-p[a]
    frac=np.clip((seg.conj()*rel).real/np.maximum(abs(seg)**2,1e-10),0,1)
    clear=np.concatenate([abs(rel-seg*frac),abs(p[edges[:,0]]-p[edges[:,1]])]).min(axis=(0,2))
    border=np.minimum.reduce([p.real,w-p.real,p.imag,d-p.imag]).min(axis=(0,2))
    delta=p[-1]-target
    res=np.column_stack([delta.real,delta.imag,12*np.minimum(0,margin-1.6),
                         16*np.minimum(0,clear-12),12*np.minimum(0,border-8)])
    scores=np.sum(res*res,axis=1)
    finite(scores)
    threshold=np.partition(scores,5)[5]
    shortlist=[seed for seed,cost in zip(seeds,scores) if cost<=threshold+1e-7*max(1,threshold)]
    return sorted(shortlist,key=scalar)[:6]


def fingerprint(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,allow_nan=False,
                                     separators=(',',':')).encode()).hexdigest()


@lru_cache(maxsize=12)
def cached_motion(data):
    import architect
    return architect.search(json.loads(data),batch=True)


def motion(goal):
    import architect
    if not enabled("reuse"):
        return architect.search(goal,batch=True)
    return cached_motion(json.dumps(goal,sort_keys=True,allow_nan=False))
