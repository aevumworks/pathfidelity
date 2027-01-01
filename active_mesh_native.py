import argparse,json,subprocess
from active_mesh_bounds import compare

def study(path):
    data=json.loads(subprocess.check_output(['node','active_mesh_native.mjs',path]));rows=data['rows']
    for row in rows:
        plan=row['plan'];row['native_match']=compare(plan,row['native'])['matched'];row['control_match']=compare(plan,row['control'])['matched']
        assert row['control_match']
    return dict(revision=data['revision'],rows=rows,native_different=sum(not row['native_match'] for row in rows))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('module');a=p.parse_args();print(json.dumps(study(a.module),sort_keys=True,separators=(',',':')))
