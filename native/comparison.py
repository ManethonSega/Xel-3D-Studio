"""Explicit comparison mode. Screening is provisional until the exact export passes."""
import math


import numpy as np
from mechanics import require
from accelerate import finite, fingerprint

COSTS = ("fit","material","time","deflection")
LABELS = {"fit":"goal error", "material":"filament (mm)", "time":"printing (seconds)",
          "deflection":"displacement (mm)"}


def band(q,goal):
    spec=q.get("fill")
    if spec is None:
        return
    require(goal["domain"]=="capacity" or (goal["domain"]=="product" and
            sum(g["domain"]=="capacity" for g in goal["targets"])==1),
            "Set a fill band on exactly one open chamber.")
    g=goal if goal["domain"]=="capacity" else next(g for g in goal["targets"] if g["domain"]=="capacity")
    require(isinstance(spec,list) and len(spec)==4 and
            all(type(n) in (float,int) and math.isfinite(n) for n in spec) and
            0<spec[0]<=g["volumeML"]<=spec[1] and min(spec[2:])>=0,
            "Give minimum and maximum mL around the target, then radial and height tolerances in mm.")
    return spec


def volume(r,z):
    return np.sum(np.diff(z,axis=-1)*(r[...,:-1]**2+r[...,:-1]*r[...,1:]+r[...,1:]**2),axis=-1)*math.pi/3000


def envelope(p,spec):
    # Uniform inner radius bias and inner depth variation. This is not a leak test.
    r,z=np.asarray(p['profile'],float).T
    z=z-z[0]
    target=float(volume(r,z))
    lo,hi,dr,dh=spec or (target,target,.1,.1)
    require(dr<r.min() and dh<z[-1],"Dimensional tolerance collapses the chamber.")
    delta=np.array([(s,t) for s in (0,-dr,dr) for t in (0,-dh,dh)])
    v=volume(r+delta[:,:1],z*(1+delta[:,1:]/z[-1]))
    finite(v)
    def bias(amount):
        area=np.pi*z[-1]/1000
        slope=np.pi*np.dot(np.diff(z),r[1:]+r[:-1])/1000
        return float(2*(amount-target)/(slope+math.sqrt(max(0,slope**2+4*area*(amount-target)))))
    result=dict(nominalML=target, minML=float(min(v)),maxML=float(max(v)),required=bool(spec),
                radialMM=dr,depthMM=dh,scenarios=9)
    if spec:
        margins=np.minimum(v-lo,hi-v)
        j=int(np.argmin(margins))
        result.update(worstMarginML=float(margins[j]),worstOffsetMM=delta[j].tolist(),
                      allowedRadiusBiasMM=[bias(lo/(1-dh/z[-1])),bias(hi/(1+dh/z[-1]))],
                      passed=bool(min(margins)>=0))
    return result


def bias_message(bounds):
    a,b=bounds
    if a>b:
        return "No radial bias can satisfy both limits at this depth variation."
    return f"Allowed radial bias {a:.5f} to {b:.5f} mm."


def scenarios(proof,spec):
    parts=[x["proof"] for x in proof.get("features",[])] or [proof]
    fills=[envelope(p,spec) for p in parts if "profile" in p]
    require(not spec or len(fills)==1,"No unique measured chamber for this tolerance.")
    for p in fills:
        if p.get("passed") is False:
            raise ValueError(f"Fill range {p['minML']:.5f} to {p['maxML']:.5f} mL misses the band. "
                             f"{bias_message(p['allowedRadiusBiasMM'])} Calibrate or revise the requirement.")
    return fills


def normalize(values):
    a=np.asarray(values,dtype=float)
    finite(a)
    low=a.min(axis=0)
    span=np.ptp(a,axis=0)
    active=span>1.e-12
    return (a-low)/np.where(active,span,1),active,low,low+span


def frontier(a):
    # Sorting by the first cost means only earlier rows can dominate. Preserve ties.
    order=np.lexsort(a.T[::-1])
    ids=[]
    for i in order:
        if ids:
            prev=a[ids]
            if ((prev<=a[i]).all(axis=1)&(prev<a[i]).any(axis=1)).any():
                continue
        ids.append(int(i))
    return ids


def shortlist(values,n):
    x,active,_,_=normalize(values)
    ids=frontier(x)
    a=x[ids][:,active]
    if len(ids)<=n or not a.shape[1]:
        return ids[:n]
    # E3 mixed preferences, chosen on one frozen frontier.
    rng=np.random.default_rng(3782)
    profiles=np.vstack([rng.dirichlet(np.full(a.shape[1],t),128) for t in (1.,.4)])
    costs=profiles@a.T
    chosen=[int(a.mean(axis=1).argmin())]
    best=costs[:,chosen[0]]
    while len(chosen)<n:
        losses=np.minimum(best[:,None],costs).sum(axis=0)
        losses[chosen]=np.inf
        take=int(losses.argmin())
        chosen.append(take)
        best=np.minimum(best,costs[:,take])
    return [ids[i] for i in chosen]


def vessels(g,bed,stats,spec):
    # E3 four generations. Fixed lip, solve the wall profile to the requested volume.
    rng=np.random.default_rng(358)
    limit=min(bed[2],g["maxHeight"])-.4
    x=np.linspace(0,1,17)
    basis=np.array([np.sin((i+1)*math.pi*x)/(i+1)**1.5 for i in range(4)]+[(1-x)**2*.6])
    lip=g["opening"]/2
    target=g["volumeML"]
    w=1-x**3
    keep=[]
    seen=set()
    closest=None
    for gen in range(4):
        genes=rng.uniform(-1,1,(1024,6))
        if keep:
            elite=np.asarray([item[1] for item in sorted(keep,key=lambda v:v[0])[:128]])
            parents=elite[rng.integers(len(elite),size=(2,819))]
            children=np.where(rng.random((819,6))<.5,*parents)
            genes[205:]=np.tanh(np.arctanh(np.clip(children,-.99999,.99999))+rng.normal(0,.27,(819,6)))
        h=21+(genes[:,:1]+1)*.5*(limit-21)
        z=3+(h-3)*x
        base=np.sqrt(target*1000/(math.pi*(h-3)))
        r=base*(1+.32*(genes[:,1:]@basis))+(lip-base)*x**2
        initial=volume(r,z)
        plus,minus=volume(r+w,z),volume(r-w,z)
        a,b=(plus+minus)/2-initial,(plus-minus)/2
        disc=b*b-4*a*(initial-target)
        r+=w*((-b+np.sqrt(np.maximum(0,disc)))/(2*a))[:,None]
        r[:,-1]=lip
        slope=np.abs(np.diff(r)/np.diff(z)).max(axis=1)
        wall=2.2*np.sqrt(1+slope**2)
        radius=r.max(axis=1)+wall
        cost=volume(r+wall[:,None],z)-target+math.pi*3*(r[:,0]+wall)**2/1000
        smooth=np.linalg.norm(np.diff(r,2),axis=1)/base[:,0]
        score=cost/target+.35*smooth+.025*h[:,0]/radius
        valid=(disc>0)&(r.min(axis=1)>=6)&(slope<=.78)&(2*radius<=min(bed[:2])-10)&(
            r[:,0]>=.52*r.max(axis=1))&(r[:,0]>=h[:,0]*.15)
        finite(score)
        stats['sampled']+=len(genes)
        for i in np.flatnonzero(valid):
            signature=(h[i,0],*r[i])
            if signature in seen:
                continue
            seen.add(signature)
            p=dict(profile=np.stack([r[i],z[i]],axis=-1).tolist(),wall=float(wall[i]),floor=3,
                   initialML=float(initial[i]),capacityML=float(volume(r[i],z[i])),
                   height=float(h[i,0]),maxSlope=float(slope[i]),expectedVolume=float(cost[i]*1000),
                   minimumWall=2.2,iterations=1)
            if spec:
                try:
                    info=envelope(p,spec)
                except ValueError:
                    continue
                if not info['passed']:
                    if closest is None or info["worstMarginML"]>closest["worstMarginML"]:
                        closest=info
                    continue
            keep.append((float(score[i]),genes[i],p))
    stats['feasible']+=len(keep)
    if not keep and closest:
        raise ValueError(f"No layout met the fill band. Closest range {closest['minML']:.5f} to "
                         f"{closest['maxML']:.5f} mL. {bias_message(closest['allowedRadiusBiasMM'])} "
                         "Calibrate the printer or explicitly change the band.")
    for score,_,p in keep:
        yield score,None,p


def identity(option,domain):
    score,shape,data=option
    if domain=="arm":
        return data["section"]
    if domain=="motion":
        goal,item,_,_=shape
        return [goal,item["parameters"],item["bars"]]
    if domain=="product":
        (items,places,skeleton,_),drive=shape
        return [places,skeleton.wkb_hex,[identity(o,g['domain']) for g,o,_ in items],
                identity(drive,"motion") if drive else None]
    if domain=="capacity":
        return data['profile']
    if domain=="fitting":
        return [shape.wkb_hex,data]
    return [shape.wkb_hex,data["depth"],data["mountPitch"]]


def screen(option,domain):
    score,shape,p=option
    if domain=="arm":
        return [p["expectedVolume"],*p["predictedMM"],p["peakStrain"]]
    if domain=="capacity":
        outside=p.get("outerRadii",[a+p["wall"] for a,_ in p["profile"]])
        return [score,p["expectedVolume"],p["height"],2*max(outside)]
    if domain=="motion":
        item=shape[1]
        return [score,item['peak'],len(item["bars"]),-item["clearance"]]
    if domain=="product":
        (_,_,skeleton,gap),drive=shape
        return [score,skeleton.area,-(gap or 0),drive[1][1]['peak'] if drive else 0]
    return [score,shape.area*p["depth"],p["peakStrain"],p["deflection"]]


def catalogue(options,g,stats,limit):
    entries={}
    for opt in options:
        key=fingerprint(identity(opt,g['domain']))[:24]
        if key in entries:
            stats['duplicates']=stats.get('duplicates',0)+1
            continue
        entries[key]=opt
    keys=sorted(entries)
    require(keys,"No feasible candidate for this geometry and bed.")
    costs=[screen(entries[k],g["domain"]) for k in keys]
    x,active,lo,hi=normalize(costs)
    front=set(frontier(x))
    picks=shortlist(costs,limit)
    reserve=sorted(set(range(len(keys)))-set(picks),key=lambda i:(x[i,active].sum(),keys[i]))
    rows=[dict(id=k,screen=costs[i],frontier=i in front,state="screened") for i,k in enumerate(keys)]
    return entries,rows,[rows[i] for i in picks+reserve],list(zip(lo.tolist(),hi.tolist()))


def measures(r):
    p=r['proof']
    goal=r['objective']
    parts=[(f['proof'],g) for f,g in zip(p.get('features',[]),goal.get('targets',[]))] or [(p,goal)]
    errors=[]
    if 'drive' in p:
        errors.append(p['drive']['maxError']/goal['drive']['tolerance'])
    travel=list(p.get("predictedMM",[]))
    for f,g in parts:
        if 'deflection' in f:
            travel.append(f['deflection'])
            errors.append(abs(f['deflection']/g['travel']-1))
        if 'measuredML' in f:
            errors.append(abs(f['measuredML']/g['volumeML']-1))
        if 'maxError' in f:
            errors.append(f['maxError']/g['tolerance'])
    times=[s.get('estimatedSeconds') for s in r['slicing']['plates']]
    return dict(fit=max(errors,default=0),material=r['slicing']['filamentMM'],
                time=sum(times) if all(times) else None,deflection=max(travel,default=None))


def ranking(rows, priority):
    names=[k for k in COSTS if all(r["metrics"][k] is not None for r in rows)]
    require(priority=="balanced" or priority in names,"Requested measurement unavailable for this study.")
    x,active,lo,hi=normalize([[r["metrics"][k] for k in names] for r in rows])
    weights=np.array([float(priority in ("balanced",k)) for k in names])*active
    weights=weights/weights.sum() if weights.sum() else active/max(1,active.sum())
    scores=x@weights
    order=sorted(range(len(rows)),key=lambda i:(scores[i],rows[i]["id"]))
    why=[]
    if len(rows)>1:
        a,b=order[:2]
        why=[dict(metric=k,unit=LABELS[k],delta=rows[a]["metrics"][k]-rows[b]["metrics"][k])
             for j,k in enumerate(names) if active[j]]
    return dict(order=order,scores=scores.tolist(),ranges=dict(zip(names,zip_to_lists(lo,hi))),
                versusRunnerUp=why,priority=priority)


def zip_to_lists(a,b):
    return [[float(x),float(y)] for x,y in zip(a,b)]
