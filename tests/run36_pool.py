"""Submit fresh jobs to the same worker after removing its first study."""
import os
from pathlib import Path
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"native"))
import session36

def dummy(option, goal, bed, index):
    return os.getpid(), Path.cwd().name

def run():
    # Keep this a worker lifetime test, independent of geometry.
    sys.argv = ['test', 'engine', 'slicer']
    original = Path.cwd()
    seen = []
    try:
        for i in range(3):
            with tempfile.TemporaryDirectory() as work:
                os.chdir(work)
                try:
                    jobs = list(session36.manufacture([(0,{}),(1,{})],{},[],True))
                    assert all(error is None for _,_,error in jobs)
                    assert jobs[0][1] == (os.getpid(),"job0")
                    assert jobs[1][1][1] == "job1"
                    seen.append(jobs[1][1][0])
                finally:
                    os.chdir(original)
            assert not Path(work).exists()
        assert len(set(seen)) == 1 and seen[0] != os.getpid()
        print("PASS one persistent worker, three isolated and removed study directories")
    finally:
        session36.close()

# No CAD modules are needed for this test on a fresh runner.
if __name__ in ("__main__","__mp_main__"):
    import types
    sys.modules["invent"] = types.SimpleNamespace(manufacture=dummy)
if __name__=="__main__":
    run()
