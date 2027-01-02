"""Batch independent source-date and rendered-class-title checks."""
import argparse,hashlib,json,stat,sys
from pathlib import Path
from xml.etree.ElementTree import ParseError
from gantt_date_preflight import review as dates
from class_title_receipt import review as titles,unique

LIMIT=4*1024*1024
def pinned(root,name,digest):
    if not isinstance(name,str) or not name or "\\" in name or ":" in name or any(x in ("",".","..") for x in name.split("/")):
        raise ValueError("explicit relative path required")
    path=root
    for part in name.split("/")[:-1]:
        path=path/part
        if not stat.S_ISDIR(path.lstat().st_mode):raise ValueError("non-directory component")
    path=path/name.split("/")[-1]
    if not stat.S_ISREG(path.lstat().st_mode):raise ValueError("regular file required")
    with path.open("rb") as f:data=f.read(LIMIT+1)
    if len(data)>LIMIT or hashlib.sha256(data).hexdigest()!=digest:raise ValueError("file size or pin")
    return data
def run(root,manifest):
    if not isinstance(manifest,list) or not 1<=len(manifest)<=64:raise ValueError("manifest roster")
    if not stat.S_ISDIR(root.lstat().st_mode):raise ValueError("real directory required")
    reports=[];seen=set()
    for row in manifest:
        if not isinstance(row,dict) or not isinstance(row.get("id"),str) or not row["id"] or row["id"] in seen:raise ValueError("unique check ID required")
        seen.add(row["id"])
        try:
            kind=row["kind"]
            if kind=="gantt" and set(row)=={"id","kind","file","sha256"}:
                report=dates(pinned(root,row["file"],row["sha256"]))
            elif kind=="class" and set(row)=={"id","kind","file","sha256","plan","plan_sha256"}:
                plan=json.loads(pinned(root,row["plan"],row["plan_sha256"]),object_pairs_hook=unique)
                report=titles(pinned(root,row["file"],row["sha256"]),plan)
            else:raise ValueError("unsupported check")
            reports.append({"id":row["id"],"status":0 if report["matched"] else 1,"report":report})
        except (ValueError,KeyError,TypeError,OSError,ParseError,RecursionError) as exc:
            reports.append({"id":row["id"],"status":2,"error":str(exc)})
    return max(r["status"] for r in reports),reports
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);p.add_argument("manifest");p.add_argument("--manifest-sha256",required=True);a=p.parse_args()
    try:
        if not stat.S_ISDIR(a.root.lstat().st_mode):raise ValueError("real directory required")
        status,rows=run(a.root,json.loads(pinned(a.root,a.manifest,a.manifest_sha256),object_pairs_hook=unique))
        print(json.dumps({"checks":rows,"status":status},ensure_ascii=True));return status
    except (ValueError,TypeError,OSError,RecursionError) as exc:
        print(json.dumps({"error":str(exc)}));return 2
if __name__=="__main__":sys.exit(main())
