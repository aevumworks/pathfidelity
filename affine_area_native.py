"""Native PyMuPDF quad transformations on invented integer rectangles."""
import hashlib,itertools,json,math
import pymupdf as p
from affine_area_receipt import review

def run():
    rows=[]
    matrices=[(1,0,0,1),(2,0,0,3),(0,1,-1,0),(-1,0,0,1),(1,2,0,1),(2,1,1,2),
              (1,1,1,1),(2,-2,1,-1),(1,0,2,0),(0,1,0,2),(0,0,0,0),(1,0,0,0)]
    def exact(x):
        if not math.isfinite(x) or x!=int(x):raise ValueError('nonintegral native output')
        return int(x)
    for rect,linear,offset in itertools.product(([0,0,2,3],[-3,-2,1,4],[7,1,8,2],[-3,2,0,9]),matrices,((0,0),(7,-3))):
        matrix=list(linear+offset);q=p.Rect(*rect).quad*p.Matrix(*matrix)
        points=[[exact(v.x),exact(v.y)] for v in (q.ul,q.ur,q.ll,q.lr)]
        r=review(dict(rect=rect,matrix=matrix),dict(points=points,area=round(abs(q),9),empty=q.is_empty))
        rows.append(dict(rect=rect,matrix=matrix,report=r))
    return dict(pymupdf=p.VersionBind,cases=len(rows),by_rank={str(rank):dict(cases=sum(x['report']['rank']==rank for x in rows),area_mismatch=sum(x['report']['rank']==rank and not x['report']['fields']['area'] for x in rows),empty_mismatch=sum(x['report']['rank']==rank and not x['report']['fields']['empty'] for x in rows)) for rank in (0,1,2)},points_mismatch=sum(not x['report']['fields']['points'] for x in rows),rows_sha256=hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest())
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=2))
