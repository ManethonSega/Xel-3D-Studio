"""E6 shape comparison for the exterior of a standalone revolved vessel."""
import copy
from pathlib import Path
import math
import numpy as np
from PIL import Image,ImageDraw,ImageOps,ImageChops
from mechanics import require
from accelerate import fingerprint
from comparison import volume

NAMES=("lower","waist","shoulder","neck")


def score(a,b):
    # Same overlap and worst 45 x 45 tile penalty as E6.
    overlap=round(float((a&b).sum()/(a|b).sum()),5)
    regions=np.round((a^b).reshape(4,45,4,45).mean(axis=(1,3)),5)
    return round(overlap-.25*float(regions.max()),6)


def search(initial,observe,permitted,allowed,upper=(10,10,10,10),lower=-10):
    require(len(initial)==4 and permitted(initial),"Invalid initial geometry.")
    log=[]
    cache={}
    def evaluate(q):
        if q not in cache:
            cache[q]=observe(q)
        change=sum(abs(a-b) for a,b in zip(initial,q))
        return cache[q],-sum(a!=b for a,b in zip(initial,q)),-change
    current=initial
    for step in (7,5,3,2,1):
        pool=[current]
        move=list(current)
        for i in range(4):
            options=[current]
            for sign in (-1,1):
                q=list(current)
                q[i]=max(lower,min(upper[i],q[i]+sign*step))
                q=tuple(q)
                if i not in allowed or not permitted(q):
                    log.append(dict(step=step,q=q,rejected="locked" if i not in allowed else "geometry"))
                    continue
                options.append(q)
                pool.append(q)
                log.append(dict(step=step,q=q,score=evaluate(q)[0]))
            move[i]=max(options,key=evaluate)[i]
        move=tuple(move)
        if permitted(move):
            pool.append(move)
            log.append(dict(step=step,q=move,score=evaluate(move)[0]))
        else:
            log.append(dict(step=step,q=move,rejected="geometry"))
        choice=max(pool,key=evaluate)
        if evaluate(choice)>evaluate(current):
            current=choice
    return current,log


def revise(opt,objective,bed):
    data=opt[2]
    allowed=objective.get("allowed",list(NAMES))
    locked=objective.get("locked",[])
    require(all(isinstance(v,list) and all(t in NAMES for t in v) for v in (allowed,locked)),
            "Only lower, waist, shoulder and neck exterior bands are editable.")
    ids=[i for i,n in enumerate(NAMES) if n in allowed and n not in locked]
    radii,z=np.asarray(data['profile']).T
    original=radii+data['wall']
    h=data["height"]
    scale=min(176/h,88/(max(original)+2))
    basis=np.maximum(0,1-np.abs(np.arange(17)[:,None]-np.array([3,6,10,13]))/3)
    def outer(q):
        return original+basis@np.asarray(q)*.16
    def allowed_shape(q):
        x=outer(q)
        return bool(np.min(x-original)>=-1.e-10 and
                    max(x)*2<=min(bed[:2])-10 and np.max(np.abs(np.diff(x)/np.diff(z)))<=.78+1e-10
                    and x[0]>=.52*max(x) and x[0]==original[0] and x[-1]==original[-1])
    def mask(q):
        x=outer(q)
        xx=np.r_[x[0],x]
        yy=np.r_[0,z]
        return abs(np.arange(180)[None,:]-89.5)<=scale*np.interp(
            (89.5-np.arange(180)[:,None])/scale+h/2,yy,xx,left=0,right=0)
    target=None
    if objective.get("axis")=="mid-height":
        require(not objective.get("reference"),"Choose a reference or a symmetry axis.")
    else:
        require(objective.get("reference") and "axis" not in objective,"Supply a side silhouette or mid-height symmetry.")
        try:
            with Image.open("reference.png") as im:
                require(im.format=="PNG" and im.width*im.height<=16000000,"Use a PNG under 16 megapixels.")
                rgba=im.convert("RGBA")
                image=Image.new("L",im.size,255)
                image.paste(rgba.convert("L"),mask=rgba.getchannel("A"))
                image=ImageOps.invert(image).point(lambda v:255 if v>127 else 0)
                box=image.getbbox()
                require(box and box!=(0,0,im.width,im.height),"Supply a dark silhouette on white with margins.")
                thumb=ImageOps.contain(image.crop(box),(178,178),Image.Resampling.BOX)
                ref=Image.new("L",(180,180))
                ref.paste(thumb,((180-thumb.width)//2,(180-thumb.height)//2))
                target=np.asarray(ref)>127
        except (OSError,Image.DecompressionBombError) as err:
            raise ValueError("Unreadable silhouette PNG.") from err
    def observe(q):
        b=mask(q)
        return score(target if target is not None else np.flipud(b),b)
    start=(0,0,0,0)
    q,log=search(start,observe,allowed_shape,ids,lower=0)
    best=observe(q)
    before=observe(start)
    audit=dict(initial=before,proposed=best,allowed=allowed,locked=locked,
               target=objective,method="E6 overlap with worst tile penalty. Matched camera. No preference inferred.",
               edits={name:round(.16*t,3) for name,t in zip(NAMES,q) if t},
               rejected=sum('rejected' in row for row in log))
    if best<=before:
        return None,audit,log
    p=copy.deepcopy(data)
    x=outer(q)
    p['outerRadii']=x.tolist()
    p['expectedVolume']=float(1000*(volume(x,z)-volume(radii,z))+math.pi*z[0]*x[0]**2)
    p['maxSlope']=float(max(abs(np.diff(x)/np.diff(z))))
    return (opt[0],None,p),audit,log


def sheet(accepted,render):
    # Lock the framing for each view to the union of both checked meshes.
    canvas=Image.new("RGB",(1080,770),"white")
    pen=ImageDraw.Draw(canvas)
    for i,name in enumerate(["Original","Proposed","Changed pixels"]):
        pen.text((i*360+12,9),name,fill="#0b5149")
    for j,(az,el) in enumerate(((0,0),(34,22),(0,90))):
        tri=[t for _,t in accepted]
        frame=np.concatenate([np.stack([t.min(axis=(0,1)),t.max(axis=(0,1))]) for t in tri])
        dummy=np.repeat(frame[:,None,:],3,axis=1)
        images=[render(np.concatenate([t,dummy]),356,242,az,el) for t in tri]
        diff=ImageChops.difference(*images)
        for i,pic in enumerate(images+[diff]):
            canvas.paste(pic,(360*i,32+245*j))
    canvas.save("Changes.png")
