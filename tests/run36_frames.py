"""Use the shipped direct element assembler as oracle without importing OCCT."""
import ast
import json
import math
import sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'native'))
import accelerate
def require(p,why):
    if not p:raise ValueError(why)
tree=ast.parse((root/'native/invent.py').read_text(encoding="utf-8"))
tree.body=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="beam_frame"]
exec(compile(tree,'invent.py','exec'))
rng=np.random.default_rng(36256)
rows=[]
for i in range(256):
    n=i%3+1
    x=np.linspace(0,rng.uniform(30,150),9)
    paths=[np.stack([x,np.sin(np.pi*x/x[-1])*rng.uniform(-4,4)+10*(j-(n-1)/2)],axis=1).tolist() for j in range(n)]
    depth,modulus,force,w=rng.uniform([4,1200,.3,1.3],[12,3400,6,4.7])
    a,b=accelerate.beam_basis(paths,depth,modulus)
    load=np.zeros(len(a))
    load[1]=force
    answer=np.linalg.solve(w*a+w**3*b,load)[:3]
    target,strain,_=beam_frame(paths,w,depth,modulus,force)
    np.testing.assert_allclose(answer,target,rtol=1.e-7,atol=1.e-8)
    rows.append(dict(paths=paths,width=w,depth=depth,E=modulus,force=force,reference=target.tolist(),response=answer.tolist()))
out=root/'build/Run36'
out.mkdir(parents=True,exist_ok=True)
(out/'frames.json').write_text(json.dumps(rows,allow_nan=False))
print("PASS",len(rows),"independent solves, peak absolute difference",max(np.max(abs(np.subtract(r["reference"],r["response"]))) for r in rows))
