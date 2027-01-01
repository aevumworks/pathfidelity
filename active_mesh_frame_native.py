import argparse,json,subprocess
from pathlib import Path
from active_mesh_frame import fit


def study(module):
    root=Path(__file__).resolve().parent
    plans=json.loads((root/'active-mesh-187-observed.json').read_text())['rows']
    rows=[]
    for row in plans:
        p=row['plan']
        for aspect in (.5,1,2):rows.append(dict(plan=p,frame=fit(p,aspect)))
    data=json.loads(subprocess.check_output(['node',str(root/'active_mesh_frame_native.mjs'),module],input=json.dumps(rows).encode()))
    return data
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('module');a=p.parse_args();print(json.dumps(study(a.module),sort_keys=True,separators=(',',':')))
