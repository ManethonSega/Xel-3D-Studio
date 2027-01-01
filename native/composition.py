"""Combine functional goals into one fabricable body and an optional moving drive."""
from copy import deepcopy
from itertools import islice
import math
import random
import re

import cadquery as cq
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

import explore
from mechanics import require


def interpret(text, single):
    # Split only on complete clauses. Unknown requirements always fail closed.
    lines = re.split(r"\s*(?:[;\n]+|,?\s+and\s+(?=move |shift |slide |drive |travel |"
                     r"flex |deflect |press |bend |clamp |grip |hold |contain |store |"
                     r"fit |locate ))\s*",text.strip(),flags=re.I)
    if len(lines)==1:
        return single(text)
    targets,drive,limit = [],None,None
    for line in lines:
        words = " ".join(line.lower().rstrip(".").split())
        match = re.fullmatch(r"fit within (\d{1,3}) *[x×] *(\d{1,3}) *[x×] *(\d{1,3}) mm",words)
        if match:
            require(limit is None,"Give only one maximum work envelope.")
            limit = list(map(int,match.groups()))
            continue
        if explore.RULE.fullmatch(words):
            need = explore.parse(words,minimum=1)[0]
            require(need["mode"] in ("hold","locate"),
                    "A shared base supports pockets and locators. Through holes require a separate access check.")
            goal = dict(domain="fitting",need=need)
        else:
            goal = single(words)
        goal["clause"] = line
        if goal["domain"]=="motion":
            require(drive is None,"A shared moving body takes one planar trajectory.")
            drive = goal
        else:
            targets.append(goal)
    require(targets and (len(targets)>1 or drive or limit),
            "Combine a carrier function with a second goal.")
    return dict(domain="product",targets=targets,drive=drive,limit=limit)


def fitting(g):
    need = g["need"]
    step = need["pitch"] or need["width"]+7
    centers = [(i-(need["count"]-1)/2)*step for i in range(need["count"])]
    half = (centers[-1]+need["width"]/2+3.1,need["depth"]/2+3.1)
    outline = box(-half[0],-half[1],*half)
    return 0.,outline,dict(centers=centers,depth=need["depth"],height=need["height"]+3.2,
                           method="Top access. 0.35 mm clearance per mating face.")


def region(g,option):
    _,shape,p = option
    if g["domain"]=="capacity":
        radius = max(r for r,z in p["profile"])+p["wall"]
        return box(-radius,-radius,radius,radius)
    if g["domain"]=="fitting":
        return shape
    # Cover all intermediate linear displacements, including pad rotation.
    pad = math.hypot(p["mountPitch"]/2+4.5,5)
    delta = max([math.dist(a,b) for u,v in zip(p["paths"],p["loaded"]) for a,b in zip(u,v)]
                + [math.hypot(p["drift"],p["deflection"])+abs(p["padRadians"])*pad])
    return box(*shape.bounds).buffer(delta,join_style=2)


def transform(area,x,y,angle):
    return affinity.translate(affinity.rotate(area,angle,origin=(0,0)),x,y)


def arrange(items,bed,limit,rng,stats):
    # Every active beam points outwards. A variable-width skeleton can cross
    # rigid floors but never a compliant branch or a free pad.
    order = list(range(len(items)))
    rng.shuffle(order)
    w = rng.uniform(4.5,6.8)
    pad = Point(0,0).buffer(w+2,quad_segs=8)
    occupied,links,places = [],[],{}
    for i in order:
        g,opt,area = items[i]
        flex = g["domain"] in ("elastic","grip")
        choices = []
        dirs = list(range(0,360,45))
        rng.shuffle(dirs)
        for angle in dirs:
            rot = angle if flex else (rng.choice([0,90]) if g["domain"]=="fitting" else 0)
            a = math.radians(angle)
            direction = np.array([math.cos(a),math.sin(a)])
            # Separate projections of protected footprints on each trial axis.
            footprint = transform(area,0,0,rot)
            low = min(np.array(footprint.exterior.coords)@direction)
            high = max((max(np.array(k.exterior.coords)@direction) for k in occupied),default=0.)
            dist = max(11 if flex else 0,high-low+rng.uniform(3,8)) if occupied or flex else 0.
            x,y = direction*dist
            placed = affinity.translate(footprint,x,y)
            root = direction*(dist-7 if flex else dist)
            link = LineString([(0,0),root]).buffer(w,quad_segs=6) if dist else pad
            if flex and (dist<w+3 or any(placed.intersects(k) for k in links)):
                continue
            if any(link.intersects(k) for k,j in zip(occupied,places)
                   if items[j][0]["domain"] in ("grip","elastic")):
                continue
            # Include the swept space, so a good unloaded fit alone cannot win.
            bounds = np.array([p.bounds for p in [pad,*occupied,placed]])
            width,depth = bounds[:,2:].max(axis=0)-bounds[:,:2].min(axis=0)
            if width>bed[0]-10 or depth>bed[1]-10:
                continue
            if limit and (width>limit[0] or depth>limit[1]):
                continue
            merit = (width*depth)**.5 + .18*(width+depth)+.15*dist
            choices.append((merit*rng.uniform(.85,1.15),placed,link,(float(x),float(y),rot),merit))
            if not dist:
                break
        if not choices:
            return
        _,placed,link,where,merit = min(choices,key=lambda t:t[0])
        occupied.append(placed)
        links.append(link)
        places[i]=where
    skeleton = unary_union([pad,*links]).buffer(2,quad_segs=3).buffer(-2,quad_segs=3).simplify(.12)
    if skeleton.geom_type!="Polygon":
        return
    for i,(g,opt,area) in enumerate(items):
        if g["domain"] in ("grip","elastic"):
            x,y,angle = places[i]
            free = transform(box(0,-500,500,500),x,y,angle)
            if skeleton.intersects(free.intersection(transform(area,x,y,angle))):
                return
    gap = min((k.distance(v) for i,k in enumerate(occupied) for v in occupied[:i]),default=None)
    if gap is not None and gap<2.99:
        return
    stats["layoutsFeasible"]+=1
    score = merit/150+skeleton.area/12000+sum(opt[0] for _,opt,_ in items)/len(items)
    return score, (items,places,skeleton,gap), {}


def plans(g,bed,stats,api):
    pools = []
    rng = random.Random(351)
    stats.update(layoutsTried=0,layoutsFeasible=0)
    for goal in g["targets"]:
        if goal["domain"]=="fitting":
            options = [fitting(goal)]
        else:
            generator = api.shells if goal["domain"]=="capacity" else api.flexures
            options = list(islice(api.choose(generator(goal,bed,stats)),9))
        require(options,"No feasible component for "+goal["clause"])
        pools.append([(goal,o,region(goal,o)) for o in options])
    available = []
    for trial in range(64):
        items = [p[trial%len(p)] if trial<3 else rng.choice(p) for p in pools]
        stats["layoutsTried"]+=1
        plan = arrange(items,bed,g["limit"],rng,stats)
        if plan:
            available.append(plan)
    require(available,"No common layout fits all swept regions and printer dimensions.")
    unique,seen = [],set()
    for score,plan,_ in sorted(available,key=lambda a:a[0]):
        signature = tuple((round(x/4),round(y/4),angle,round(plan[0][i][1][0],5))
                          for i,(x,y,angle) in sorted(plan[1].items()))
        if signature not in seen:
            unique.append((score,plan))
            seen.add(signature)
    if g["drive"]:
        for i,drive in enumerate(api.mechanisms(g["drive"],bed,stats)):
            score,plan = unique[i%len(unique)]
            yield score+drive[0],(plan,drive),{}
    else:
        for score,plan in unique:
            yield score,(plan,None),{}


def prism(face,height):
    return cq.Workplane("XY").polyline(list(face.exterior.coords)[:-1]).close().extrude(height).val()


def socket(opt,g):
    body = prism(opt[1],3.2)
    need = g["need"]
    for x in opt[2]["centers"]:
        if need["mode"]=="locate":
            body = body.fuse(explore.profile(need,x,0,3,-.35,need["height"]+.2))
        else:
            body = body.fuse(explore.profile(need,x,0,3,2.75,need["height"]+.2))
            body = body.cut(explore.profile(need,x,0,3.2,.35,need["height"]+1))
    return body.clean()


def make(option,goal,api):
    (items,places,skeleton,gap),drive = option[1]
    core = prism(skeleton,3)
    records,notes = [],[]
    extents = [skeleton.bounds]
    for i,(g,opt,area) in enumerate(items):
        x,y,angle = places[i]
        p = deepcopy(opt[2])
        extents.append(transform(area,x,y,angle).bounds)
        if g["domain"]=="capacity":
            part = api.shell_body(opt)[0]["Shell"]
            notes.append(f"Goal {i+1}. Volume is measured to the rim. Check leakage and stability separately.")
        elif g["domain"]=="fitting":
            part = socket(opt,g)
            notes.append(f"Goal {i+1}. Insert from above. Test mating clearance before use.")
        else:
            part = prism_with_slots(opt[1],p["depth"])
            p.pop("mountPitch")
            notes.append(f"Goal {i+1}. Restrain the common root. "+
                         ("Spread both pads equally. The force is per side at mid-pad." if g["domain"]=="grip"
                          else f"Load the end pad in local +Y. The spring axis is {angle} degrees from X."))
        part = part.rotate((0,0,0),(0,0,1),angle).translate((x,y,0))
        require(core.intersect(part).Volume()>1,"The connection has no load path.")
        core = core.fuse(part).clean()
        require(len(core.Solids())==1 and core.isValid(),"Disconnected or invalid shared body.")
        records.append(dict(origin=[x,y],rotation=angle,proof=p))
    parts = {}
    home = [0.,0.,0.]
    instructions = ["Print the common body flat. All goals share the same rigid root. Test one function at a time."]
    proof = dict(features=records,clearance=gap,method="Shared body. Each spring assumes a fixed root. "
                 "Verify loads, access, fatigue, leaks and material behaviour on a prototype.")
    corners = np.array(extents)
    lo,hi = corners[:,:2].min(axis=0),corners[:,2:].max(axis=0)
    footprint = np.array([[x,y] for x in (lo[0],hi[0]) for y in (lo[1],hi[1])])
    world = footprint
    if drive:
        parts,motion,sequence = api.linkage(drive)
        instructions = sequence+instructions
        frames = np.asarray(motion["frames"])
        zero = int(np.argmin(np.abs(motion["angles"])))
        end = frames.shape[1]-1
        collar = f"Collar{end+1:02}"
        # Meshed bounds include tessellation deflection. Only the exact
        # vertices of the planar bearing faces define the joint heights.
        level = max(v.Z for v in parts[collar].Vertices())
        require(max(v.Z for p in parts.values() for v in p.Vertices())<=level+.001,
                "The output joint is below another link.")
        first,last = next(bar for bar in motion["bars"] if end in bar)
        vector = frames[:,last]-frames[:,first]
        phase = np.unwrap(np.arctan2(vector[:,1],vector[:,0]))
        phase -= float(phase[zero])
        # Every link stays below the carrier. Only the bonded foot reaches
        # the collar plane. Its radius is smaller than the collar's flat top.
        distances = np.linalg.norm(frames[:,:-1]-frames[:,end:end+1],axis=2)
        require(distances.min()>9.4,"Another pivot approaches the bonded foot.")
        home = [*frames[zero,end].tolist(),level+5]
        parts["Foot"] = cq.Solid.makeCylinder(4.25,5,(*home[:2],level))
        # Conservative XY sweep includes rotation of the attached body,
        # all compliant deflections and a disk about every link endpoint.
        points = footprint[:,0]+1j*footprint[:,1]
        z = frames[:,end,0]+1j*frames[:,end,1]
        path = z[:,None]+np.exp(1j*phase[:,None])*points
        xy = np.column_stack((path.real.ravel(),path.imag.ravel()))
        ground = parts["Base"].BoundingBox()
        world = np.vstack([xy,frames.reshape(-1,2)-6,frames.reshape(-1,2)+6,
                           [ground.xmin,ground.ymin],[ground.xmax,ground.ymax]])
        motion.update(turnDegrees=np.degrees(phase).tolist(),footClearance=float(distances.min()-8.9),
                      verticalClearance=5,outputCollar=collar)
        proof.update(drive=motion)
        proof["method"]+=" Travel refers to the output axis. The carrier rotates. No payload rating."
        instructions.extend([f"Bond Foot to {collar} concentrically on its flat top after assembly.",
                             f"Bond the underside of Carrier at assembled XY ({home[0]:.2f}, {home[1]:.2f}) mm to Foot. "
                             "Align as shown in the assembled STEP. Keep bearings free. Move unloaded by hand."])
    parts["Carrier"] = core.Solids()[0].translate(tuple(home))
    height = parts["Carrier"].BoundingBox().zmax
    sweep = [*np.ptp(world,axis=0).tolist(),height]
    require(not goal["limit"] or all(x<=limit for x,limit in zip(sweep,goal["limit"])),
            "The complete swept product exceeds the requested space.")
    bounds = parts["Carrier"].BoundingBox()
    proof.update(home=home,sweptSize=sweep,footprint=footprint.tolist(),
                 printOrigin=[home[0]-(bounds.xmax+bounds.xmin)/2,home[1]-(bounds.ymax+bounds.ymin)/2])
    if drive:
        u,v = proof["printOrigin"]
        instructions.append(f"Foot center in the centered Carrier STL is X {u:.2f} mm, Y {v:.2f} mm on the bottom face.")
    return parts,proof,instructions+notes


def prism_with_slots(shape,height):
    def wire(ring):
        return cq.Wire.makePolygon([cq.Vector(x,y,0) for x,y in list(ring.coords)[:-1]],close=True)
    return cq.Solid.extrudeLinear(wire(shape.exterior),[wire(r) for r in shape.interiors],
                                  cq.Vector(0,0,height))


def check_feature(body,record,g):
    p = record["proof"]
    x,y = record["origin"]
    local = body.translate((-x,-y,0)).rotate((0,0,0),(0,0,1),-record["rotation"])
    if g["domain"]=="capacity":
        r = max(a for a,b in p["profile"])+p["wall"]+.2
        tool = cq.Solid.makeCylinder(r,p["height"])
        voids = [v for v in tool.cut(local).Solids() if v.isInside((0,0,p["height"]-.5))]
        require(len(voids)==1,"No distinct open volume after integration.")
        p["measuredML"] = voids[0].Volume()/1000
        require(abs(p["measuredML"]-g["volumeML"])<.01,"Integrated cavity changed.")
    elif g["domain"]=="fitting":
        n = g["need"]
        for cx in p["centers"]:
            pin = n["mode"]=="locate"
            probe = explore.profile(n,cx,0,3.21,-.36 if pin else .34,n["height"]-.02)
            volume = local.intersect(probe).Volume()
            require(abs(volume-(probe.Volume() if pin else 0))<.001,"Integrated mating feature changed.")
            require(local.isInside((cx,0,3.15)),"Missing socket floor.")
            for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                delta = -.35 if pin else .35
                def material(offset):
                    return local.isInside((cx+dx*(n["width"]/2+delta+offset),
                                           dy*(n["depth"]/2+delta+offset),3.2+n["height"]*.5))
                require(material(-.05)==pin and material(.05)!=pin,"Mating wall position changed.")
    else:
        require(local.isInside((p["span"]+5,p.get("offset",0),1)),"Missing end pad.")
        for path in p["paths"]:
            for a,b in zip(path,path[1:]):
                u,v = np.mean([a,b],axis=0)
                for sign in ([1,-1] if g["domain"]=="grip" else [1]):
                    require(local.isInside((u,sign*(v+p.get("offset",0)),1)),"Missing spring path.")
        if g["domain"]=="grip":
            gap = p["freeGap"]
            probe = cq.Solid.makeBox(8,gap-.02,p["depth"],(p["span"]+1,.01-gap/2,0))
            require(local.intersect(probe).Volume()<.001,"Grip obstructed after integration.")
    record["verified"]=True


def verify_attachment(parts,proof):
    """Check both bond interfaces on reimport, including a flat annular land."""
    x,y,z = proof["home"]
    collar = parts[proof["drive"]["outputCollar"]]
    foot,carrier = parts["Foot"],parts["Carrier"]
    for lower,upper,level in [(collar,foot,z-5),(foot,carrier,z)]:
        require(abs(max(v.Z for v in lower.Vertices())-level)<.001 and
                abs(min(v.Z for v in upper.Vertices())-level)<.001,"The drive attachment separated.")
        for a in range(0,360,30):
            for r in (3.1,4.1):
                u,v = x+r*math.cos(math.radians(a)),y+r*math.sin(math.radians(a))
                require(lower.isInside((u,v,level-.02)) and upper.isInside((u,v,level+.02)),
                        "Insufficient alignment at the drive attachment.")
    proof["drive"]["bondInterfaces"]=2
