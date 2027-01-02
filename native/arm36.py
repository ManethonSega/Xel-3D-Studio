"""E5 compliance for the fixed 80 mm straight section fixture only."""
import itertools
import re
import cadquery as cq
import numpy as np
from mechanics import require
from accelerate import enabled

# Fit on eight E4 witnesses. Pinned E5 solver and training set, 97ab7ce.
BETA=np.array([1.1328845452857155,-0.3433117151490209])
FAMILIES=("solid","I","box","twin cell","cross")
PATTERN=re.compile(r"compare 80 mm straight arms (\d+(?:\.\d+)?) x (\d+(?:\.\d+)?) mm wall (\d+(?:\.\d+)?) mm")


def parse(text):
    m=PATTERN.fullmatch(" ".join(text.lower().strip().rstrip(".").split()))
    if not m:
        return
    w,h,t=map(float,m.groups())
    require(10<=w<=22 and 10<=h<=22 and 1.2<=t<=3.2 and 3*t<w and
            all(n*5==round(n*5) for n in (w,h,t)),
            "E5 needs 10 to 22 mm sides and a 1.2 to 3.2 mm wall in 0.2 mm steps.")
    return dict(domain="arm",width=w,height=h,wall=t,span=80,pad=5,modulus=2150,
                poisson=.35,verticalN=12,lateralN=6,root="fixed")

def section(q):
    """Symmetric envelopes minus rectangular voids, closed-form area and moments."""
    k=q[:,0]; w,h,t=q[:,1:].T/5
    def rect(b,d,x=0.,y=0.):
        a=b*d
        return np.array([a,a*(d*d/12+y*y),a*(b*b/12+x*x)])
    vals=rect(w,h)
    for i,void in enumerate((
          2*rect((w-t)/2,h-2*t,(w+t)/4),
          rect(w-2*t,h-2*t),
          2*rect((w-3*t)/2,h-2*t,(w-t)/4),
          4*rect((w-2*t)/2,(h-2*t)/2,(w+2*t)/4,(h+2*t)/4)),1):
        vals[:,k==i]-=void[:,k==i]
    return vals

def grid(q,level):
    kind=int(q[0])
    w,h,t=np.array(q[1:])/5
    x,y=w/2,h/2
    # Match the wall boundaries exactly. Refine the wider uninterrupted spans twice.
    xb=[-x,x]
    yb=[-y,y]
    if kind==1:
        xb=[-x,-t/2,t/2,x]
    if kind in (2,3):
        xb=[-x,-x+t]+([-t/2,t/2] if kind==3 else [])+[x-t,x]
    if kind in (1,2,3):
        yb=[-y,-y+t,y-t,y]
    if kind==4:
        xb=[-x,-t,t,x]
        yb=[-y,-t,t,y]
    def subdivide(bounds):
        span=bounds[-1]-bounds[0]
        return np.r_[np.concatenate([np.linspace(a,b,level*max(1,int(round(3*(b-a)/span))),
                                                 endpoint=False) for a,b in zip(bounds,bounds[1:])]),bounds[-1]]
    xs,ys=subdivide(xb),subdivide(yb)
    pts={}
    cells=[]
    sizes=[]
    for i,j in itertools.product(range(len(xs)-1),range(len(ys)-1)):
        a,b=abs(xs[i:i+2].mean()),abs(ys[j:j+2].mean())
        if kind==1 and b<y-t and a>t/2:continue
        if kind==2 and b<y-t and a<x-t:continue
        if kind==3 and b<y-t and t/2<a<x-t:continue
        if kind==4 and a>t and b>t:continue
        cells.append([pts.setdefault((xs[i+s],ys[j+r]),len(pts))
                      for s,r in itertools.product(range(2),repeat=2)])
        sizes.append((xs[i+1]-xs[i],ys[j+1]-ys[j]))
    return np.array(list(pts)),np.array(cells),np.array(sizes)


# Bilinear scalar Laplacian and consistent mass on a rectangular cell.
D=np.array([[1.,-1],[-1,1]])
M=np.array([[2.,1],[1,2]])/6
X,Y,MASS=np.kron(D,M),np.kron(M,D),np.kron(M,M)

def features(q):
    """Two independent shape predictors for the 80 mm prism and 5 mm rigid pad."""
    xy,faces,sizes=grid(q,1)
    n=len(xy)
    dx,dy=sizes.T
    K=np.zeros((n,n))
    B=np.zeros((n,2))
    np.add.at(K,(faces[:,:,None],faces[:,None,:]),(dy/dx)[:,None,None]*X+(dx/dy)[:,None,None]*Y)
    np.add.at(B,faces,(dx*dy)[:,None,None]*(MASS@xy[faces]))
    # Both loads integrate to zero by symmetry. Pin one scalar value to remove the constant mode.
    require(abs(B.sum(axis=0)).max()<1.e-8 and np.min(sizes)>0,'section symmetry')
    U=np.linalg.solve(K[1:,1:],B[1:])
    energy=(U*B[1:]).sum(axis=0)[::-1]
    area,ix,iy=section(np.array([q]))[:,0]
    I=np.array([ix,iy])
    shear=(energy/I)*(2*1.35)*80*3/(85**3-5**3)
    slenderness=12*I/(area*80**2)
    return np.column_stack([shear,slenderness])

def section_profile(q):
    k=int(q[0]);w,h,t=np.array(q[1:])/5
    x=w/2;y=h/2
    wp=cq.Workplane('XY')
    if k==0:return wp.rect(w,h)
    if k==1:
        points=[(-x,-y),(x,-y),(x,-y+t),(t/2,-y+t),(t/2,y-t),(x,y-t),(x,y),(-x,y),(-x,y-t),(-t/2,y-t),(-t/2,-y+t),(-x,-y+t)]
        return wp.polyline(points).close()
    if k==2:return wp.rect(w,h).rect(w-2*t,h-2*t)
    if k==3:return wp.rect(w,h).pushPoints([(-(w-t)/4,0),((w-t)/4,0)]).rect((w-3*t)/2,h-2*t)
    if k==4:
        return wp.polyline([(-t,-y),(t,-y),(t,-t),(x,-t),(x,t),(t,t),(t,y),(-t,y),(-t,t),(-x,t),(-x,-t),(-t,-t)]).close()
    raise ValueError(k)

def predict(q):
    kind,w,h,t=q
    require(kind in range(5) and 50<=w<=110 and 50<=h<=110 and 6<=t<=16 and 3*t<w,
            "Section outside E5 calibration range.")
    area,ix,iy=section(np.array([q]))[:,0]
    beam=np.array([12.,6.])*(85**3-5**3)/(3*2150*np.array([ix,iy]))
    corrected=beam*(1+features(q)@BETA) if enabled("correction") else beam
    require(np.isfinite(corrected).all() and min(corrected)>0,"Invalid section prediction.")
    return float(area),beam,corrected


def options(g,bed,stats):
    require(g==parse(f"compare 80 mm straight arms {g['width']} x {g['height']} mm wall {g['wall']} mm"),
            "Unsupported E5 fixture.")
    require(bed[2]>=80,"80 mm vertical coupon exceeds build height.")
    pool=[]
    for kind,name in enumerate(FAMILIES):
        stats["sampled"]+=1
        q=[kind]+[round(5*g[k]) for k in ("width","height","wall")]
        area,base,corrected=predict(q)
        strain=max(3*base*np.array([g["height"],g["width"]])*85/(2*(85**3-5**3)))
        if max(corrected)>1.5 or max(base)>1.5 or strain>.004:
            continue
        stats["feasible"]+=1
        p=dict(family=name,section=q,beamMM=base.tolist(),predictedMM=corrected.tolist(),
               model="E5.1" if enabled("correction") else "beam",peakStrain=float(strain),
               expectedVolume=area*80,method="Fixed root, 5 mm rigid extension. Separate 12 N vertical and 6 N lateral loads. E = 2150 MPa, Poisson ratio 0.35. No print or fatigue qualification.")
        pool.append((float(area/400+max(corrected)),None,p))
    yield from sorted(pool,key=lambda p:p[0])


def make(option):
    p=option[2]
    part=section_profile(p["section"]).extrude(80).val()
    return {"Arm":part},p,["Print upright. Mark the 80 mm gauge length. Use an external fixed-root fixture and rigid 5 mm extension.",
                          "The numerical result assumes a homogeneous material. Measure coupons before drawing conclusions."]


def check(obj,p):
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    props=GProp_GProps()
    BRepGProp.VolumeProperties_s(obj.wrapped,props,1.e-8)
    a,ix,iy=section(np.array([p["section"]]))[:,0]
    moments=props.MatrixOfInertia()
    dims=obj.BoundingBox()
    require(np.allclose([dims.xlen,dims.ylen,dims.zlen],[p["section"][1]/5,p["section"][2]/5,80],atol=.0001)
            and abs(props.Mass()-80*a)<.0001 and
            np.allclose([moments.Value(i,i)/80-a*80**2/12 for i in [1,2]],[ix,iy],rtol=1.e-7,atol=.00001),
            "Reopened arm differs from the calculated section.")
