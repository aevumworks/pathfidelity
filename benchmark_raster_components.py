"""Run old and new modes in separate processes on invented 4K alpha arrays."""
import importlib.util,sys,pathlib,resource,time,json,hashlib
sys.path.insert(0,str(pathlib.Path.cwd()))
import numpy as np
mode=sys.argv[1]
if mode not in ("old","new"):raise ValueError("choose old or new")
if mode=='old':
 spec=importlib.util.spec_from_file_location('old',sys.argv[2]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
else:import replay_raster as m
rng=np.random.default_rng(55)
a=np.zeros((4096,4096),dtype=np.uint8)
a[::64,:]=255;a[:,::64]=255;a[17::64,17::64]=230
# Include seams crossing in multiple directions and a region of noise.
a[1000:2100,1000:2100]=rng.integers(0,256,(1100,1100),dtype=np.uint8)
b=a.copy();b[::127,::127]=128
t=time.perf_counter();r=m.alpha_metrics(a,b);elapsed=time.perf_counter()-t
print(json.dumps(dict(mode=mode,seconds=elapsed,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,report=r,sha256=hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest())),flush=True)
