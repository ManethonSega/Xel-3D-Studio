"""Packaged tool guard tests. Use only a temporary Xel profile."""
import copy,json
from guard30 import profile,setup,invoke,Server

def test(s):
    setup(s)
    def run(p,ok):
        r=invoke(s,action="study",outside=json.dumps(p))['structuredContent']
        assert bool(r.get('passed'))==ok, str(r)[:500]
        if not ok:
            assert not r.get('envelope')
            print("REJECT",r.get('reason'),flush=True)
        return r
    p=profile('Contour')
    p['direction']['design']['brief']['reshape']=[]
    p['sculpt']=dict(effect='Open the centre',source='user',evidence='Plan and section',uncertainty='Unknown surface finish',section=15,
      edits=[dict(name='Contour',mode='cut',zone=[-7,-7,-2,7,7,52],tool=dict(type='profile31',origin=[0,0,-1],x=[1,0,0],normal=[0,0,1],height=52,start=[-4,-4],edges=[
        ['line',[4,-4]],['arc',[5,0],[4,4]],['bezier',[2,5],[-2,5],[-4,4]],['spline',[-5,0],[-4,-4]]]))])
    r=run(p,True)
    assert r['features'][0]['deltaMM3'] < -1000
    for patch in ('stale','cross','open','zone','lock','missing'):
        q=copy.deepcopy(p)
        e=q['sculpt']['edits'][0]
        if patch=='stale':e.update(id='unrelated')
        if patch=='cross':e['tool']['edges'][0][1]=[-6,4.2]
        if patch=='open':e['tool']['edges'].pop()
        if patch=='zone':e['zone'][3]=2
        if patch=='lock':q['sculpt']['locks']=[[-2,-2,1,2,2,8]]
        if patch=='missing':e['name']='Deleted'
        run(q,False)
    assert run(p,True)['concept']==r['concept']
    print('PASS replay and rejected edits')
if __name__=='__main__':
    s=Server()
    try:test(s)
    finally:s.close()
