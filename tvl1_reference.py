"""Bounded CPU primal-dual reference for grayscale multi-observation TV-L1.

The objective on [0,1] pixels is isotropic forward-difference TV plus
lambda times the sum of L1 distances to each observed frame.
"""
import math


def gradient(x):
    import numpy as np
    g=np.zeros((2,*x.shape),dtype=np.float64)
    g[0,:,:-1]=x[:,1:]-x[:,:-1]
    g[1,:-1,:]=x[1:,:]-x[:-1,:]
    return g


def adjoint(p):
    import numpy as np
    a=np.zeros(p.shape[1:],dtype=np.float64)
    a[:,:-1]-=p[0,:,:-1];a[:,1:]+=p[0,:,:-1]
    a[:-1,:]-=p[1,:-1,:];a[1:,:]+=p[1,:-1,:]
    return a


def objective(x,frames,weight):
    import numpy as np
    g=gradient(x)
    return float(np.sqrt((g*g).sum(axis=0)).sum()+weight*np.abs(x-frames).sum())


def solve(observations,weight=1.0,iterations=500,*,return_dual=False):
    import numpy as np
    raw=np.asarray(observations)
    if (raw.ndim!=3 or raw.dtype!=np.uint8 or not 1<=raw.shape[0]<=64
            or min(raw.shape[1:])<1 or raw.size>1000000):
        raise ValueError("bounded nonempty uint8 grayscale frame stack required")
    if (type(iterations)is not int or not 1<=iterations<=2000
            or type(weight) not in (float,int) or not .001<=weight<=1000
            or not math.isfinite(weight)):
        raise ValueError("bounded positive weight and iteration count")
    f=raw.astype(np.float64)/255.0
    x=f[0].copy();bar=x.copy()
    p=np.zeros((2,*x.shape),dtype=np.float64);q=np.zeros_like(f)
    # ||K||^2 <= 8 + M for forward differences and M identity copies.
    # Keep the extrapolated primal separate and use the exact adjoint.
    step=.99/math.sqrt(8+len(f))
    initial=objective(x,f,weight)
    for _ in range(iterations):
        p+=step*gradient(bar)
        p/=np.maximum(1,np.sqrt((p*p).sum(axis=0)))[None,:,:]
        q=np.clip(q+step*(bar-f),-weight,weight)
        a=adjoint(p)+q.sum(axis=0)
        next_x=np.clip(x-step*a,0,1)
        bar=2*next_x-x
        x=next_x
    # Fenchel dual lower bound for the box-constrained primal.
    # A second projection keeps floating-point feasibility within tolerance.
    p/=np.maximum(1,np.sqrt((p*p).sum(axis=0)))[None,:,:]
    q=np.clip(q,-weight,weight)
    a=adjoint(p)+q.sum(axis=0)
    upper=objective(x,f,weight)
    lower=float(-(q*f).sum()+np.minimum(a,0).sum())
    report={"initial_objective":initial,"primal":upper,"dual_lower_bound":lower,
            "gap":upper-lower,"step_product_bound":step*step*(8+len(f)),
            "iterations":iterations}
    return (x,report,p,q) if return_dual else (x,report)
