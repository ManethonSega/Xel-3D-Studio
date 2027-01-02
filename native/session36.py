"""One private host session. CAD artifacts never cross job directories."""
import copy
import hashlib
import json
import os
import shutil
import sys
import time
from collections import OrderedDict
from pathlib import Path
import numpy as np
from accelerate import enabled, fingerprint

class Memo:
    def __init__(self, size):
        self.data=OrderedDict()
        self.size=size
    def take(self,key,build):
        if not enabled("reuse"):
            return build()
        if key in self.data:
            value=self.data.pop(key)
        else:
            value=build()
        self.data[key]=value
        if len(self.data)>self.size:
            self.data.popitem(last=False)
        return copy.deepcopy(value)

searches=Memo(6)
slices=Memo(24)
solids=Memo(24)
executor=None
serial=False


def part(key,build):
    # Store immutable BREP bytes. Never reuse a mutated OCCT topology object.
    import cadquery as cq
    from io import BytesIO
    if not enabled('reuse'):
        return build()
    def make():
        obj=build()
        stream=BytesIO()
        obj.exportBrep(stream)
        data=stream.getvalue()
        return data,hashlib.sha256(data).digest()
    data,check=solids.take(key,make)
    if hashlib.sha256(data).digest()==check:
        try:
            value=cq.Shape.importBrep(BytesIO(data))
            if value.isValid() and len(value.Solids())==1:
                return value
        except Exception:
            pass
    solids.data.pop(key,None)
    return build()


def trial(path,settings,slice_plate):
    from pathlib import Path
    tool=Path(sys.argv[2]).resolve()
    # Immutable packaged engine. New process on executable or engine changes.
    key=fingerprint([hashlib.sha256(path.read_bytes()).hexdigest(),settings,
                     str(tool),tool.stat().st_mtime_ns,tool.stat().st_size,"2.8.1-v1"])
    def fresh():
        report=slice_plate(str(path),settings)
        return report,fingerprint(report)
    report,digest=slices.take(key,fresh)
    if fingerprint(report)!=digest or report['sha256']!=hashlib.sha256(path.read_bytes()).hexdigest():
        slices.data.pop(key,None)
        return fresh()[0]
    return report


def one(folder,opt,goal,bed,index,slicer,disable):
    import invent
    old=Path.cwd()
    sys.argv[2]=slicer
    if disable:
        os.environ['XEL_DISABLE']=disable
    dest=Path(folder)
    dest.mkdir()
    try:
        os.chdir(dest)
        Path('Plates').mkdir()
        Path('STL').mkdir()
        return invent.manufacture(copy.deepcopy(opt),goal,bed,index)
    finally:
        os.chdir(old)


def close():
    global executor
    if executor:
        executor.shutdown(wait=True,cancel_futures=True)
        executor=None


def manufacture(pairs,goal,bed,parallel):
    global executor
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor
    from concurrent.futures.process import BrokenProcessPool
    # Worker zero is the already loaded host process. Worker one receives only
    # independently generated geometry and has no access to the project API.
    root=Path.cwd()
    if parallel and not serial and enabled('parallel') and executor is None:
        # A spawned process inherits the first study's temporary directory.
        # Return to the session module directory between jobs so the host can
        # remove each study on Windows and getcwd() stays valid on Linux.
        executor=ProcessPoolExecutor(1,mp_context=mp.get_context('spawn'),
            initializer=os.chdir,initargs=(str(Path(__file__).resolve().parent),))
    futures=[]
    for i,(ident,opt) in reversed(list(enumerate(pairs))):
        args=(str(root/f"job{i}"),opt,goal,bed,i,sys.argv[2],os.getenv("XEL_DISABLE",""))
        fut=executor.submit(one,*args) if i and parallel and executor else None
        futures.append((ident,args,fut))
    for ident,args,fut in reversed(futures):
        try:
            try:
                result=fut.result() if fut else one(*args)
            except BrokenProcessPool:
                close()
                shutil.rmtree(args[0],ignore_errors=True)
                result=one(*args)
            yield ident,result,None
        except (ValueError,RuntimeError) as err:
            yield ident,None,str(err)
        finally:
            shutil.rmtree(args[0],ignore_errors=True)


def serve(run):
    global serial
    root=Path.cwd()
    print("XEL36 READY",flush=True)
    try:
        for line in sys.stdin:
            job=json.loads(line)
            if job is None:
                break
            os.chdir(job["dir"])
            try:
                request=json.loads(Path("request.json").read_bytes())
                # Unrelated jobs have separate output paths and no mutable project state.
                answer=run(request)
                Path("reply.json").write_text(json.dumps(answer,allow_nan=False),encoding="utf-8")
            finally:
                os.chdir(root)
            print("XEL36 DONE",flush=True)
    finally:
        close()
