"""Exercise the clock, masked admission, donor averaging and endpoint extrema."""
from pathlib import Path
from runpy import run_path
import numpy as np


api = run_path(str(Path(__file__).with_name('continuation_time.py')))
Mark,Pair,Library,Result = [api[k] for k in ('Mark','Pair','Library','Result')]
SEC,LIMIT,H = [api[k] for k in ('SEC','LIMIT','H')]
issue,waits,eligible,pace = [api[k] for k in ('issue','waits','eligible','pace')]


def make(i,t,gaps,role=1):
    return Mark(i,'001a','r',role,t*SEC,'T',len(gaps)+1,
                tuple(SEC*x//1000 for x in gaps))


def check():
    if not __debug__:
        raise ValueError('Run without -O')
    b = make(2,0,[100,100,100,100])
    a = make(3,1,[200,300],2)
    u = make(5,2,[600,200,100])
    assert issue(u)==(LIMIT,False)
    assert np.allclose(waits(u)[0],[.2,.3,H])
    late = make(5,2,[700,100,100,100])
    assert issue(late)==(LIMIT,True)
    assert np.allclose(waits(late)[0],[.2,.3,.4])
    for gaps in ([],[100],[0,30],[50,-1,50]):
        c = make(5,2,gaps)
        assert waits(c)[1]==0 and np.all(waits(c)[0]==H)
    assert waits(make(5,2,[100,1500,100]))[1]==2
    assert np.all(waits(make(5,2,[100,1500,100]))[0]==H)
    why,pair = eligible([b,a],u)
    assert why=='kept' and pair==Pair(b,a,None,u)
    assert eligible([b],u)[0]=='cue'
    assert eligible([b,make(4,1,[100]*4,2)],u)[0]=='duplicate'
    assert eligible([b,make(4,1,[102,100,100,100],2)],u)[0]=='kept'
    later = make(4,1,[200,300,800],2)
    assert eligible([b,later],u)[0]=='cue'
    assert eligible([b,later.truncated(u.t)],u)[0]=='kept'
    assert np.allclose(pace(b,make(6,4,[400])),[.2,.4,.6])
    assert np.allclose(pace(a,late),[.3,H,H])
    # At .6 s a late second mark cannot be distinguished from no second.
    assert issue(make(6,3,[]))==issue(late)
    # Duplicating the same cue gives it one donor vote.
    varied = pair._replace(a=make(7,1,[50,50],2))
    lib = Library([pair,pair,varied])
    p0,p,days,forecasts = lib.forecast(pair)
    assert len(forecasts['donor'])==2 and days==1
    assert np.allclose(forecasts['donor'].mean(0),forecasts['center'])
    assert 'matched' not in forecasts
    for target in [u._replace(n=77,typ='other',gaps=(LIMIT,1)),u._replace(gaps=(LIMIT,))]:
        other = lib.forecast(pair._replace(target=target))
        assert other[:3]==(p0,p,days)
        assert all(np.array_equal(v,other[3][k]) for k,v in forecasts.items())
    # Brute-force order-constrained grid contains all endpoint splits.
    y = np.array([.25,H,H])
    case = Result(pair,p0,p,days,forecasts,y,1)
    assert np.all(case.loss('donor')[0]>=case.loss('center')[0]-1e-14)
    val = []
    for i in range(6):
        for j in range(i,6):
            row = case._replace(y=np.array([.25,.25+i/4,.25+j/4]))
            val.append((row.loss('donor')[0]-row.loss('actual')[0]).mean())
    assert np.allclose(case.bounds(),[min(val),max(val)])
    # Known mark beyond the cap can only become uncertain under relaxation.
    intact = case._replace(count=3)
    assert intact.bounds()[0]==intact.bounds()[1]
    assert np.allclose(case.bounds(),intact.bounds(True))
    # Direct optimum for monotone confidence. The two middle bins must pool.
    profile = run_path(str(Path(__file__).with_name('continuation_calibration.py')))
    ceiling = profile['ceiling']
    assert np.allclose(ceiling([(0.,1.),(1.,1.),(0.,1.),(1.,1.)],True),(1.5,2.))
    # No upper tail of the cross term is positive.
    assert np.allclose(ceiling([(1.,1.),(-2.,1.)],True),(0.,1.))
    assert ceiling([(0.,0.)],True)==(0.,0.)
    print('clock, history, masked prefix, donor, suffix and monotone checks passed')


if __name__=='__main__':
    check()
