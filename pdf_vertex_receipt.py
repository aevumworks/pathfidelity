"""Read-only verification of named PDF polygon/polyline annotation geometry."""
import argparse
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path

KINDS={"/Polygon","/PolyLine"}


def roster(rows):
    result={}
    for row in rows:
        page, name, kind, vertices, rect = (row[k] for k in ("page","id","kind","vertices","rect"))
        if type(page) is not int or page<0 or not isinstance(name,str) or not name or kind not in KINDS:
            raise ValueError("invalid annotation identity")
        if len(vertices)%2 or len(vertices)<(6 if kind=="/Polygon" else 4) or len(rect)!=4:
            raise ValueError("invalid coordinate roster")
        def values(items):
            if any(not isinstance(x,str) for x in items):
                raise ValueError("decimal strings required")
            result=tuple(Decimal(x) for x in items)
            if any(not x.is_finite() for x in result):
                raise ValueError("finite coordinates required")
            return result
        key=(page,name)
        if key in result:raise ValueError("duplicate annotation identity")
        result[key]=(kind,values(vertices),values(rect))
    return result


def review(plan, actual):
    truth=roster(plan);observed=roster(actual)
    issues=[]
    for key in sorted(truth.keys()-observed.keys()):
        issues.append({"page":key[0],"id":key[1],"issue":"missing"})
    for key in sorted(observed.keys()-truth.keys()):
        issues.append({"page":key[0],"id":key[1],"issue":"unexpected"})
    for key in sorted(truth.keys()&observed.keys()):
        for field, left, right in zip(("kind","vertices","rect"),truth[key],observed[key]):
            if left!=right:
                issues.append({"page":key[0],"id":key[1],"issue":field})
    return {"matched":not issues,"expected_count":len(truth),"observed_count":len(observed),"issues":issues}


def read_pdf(path):
    from pypdf import PdfReader
    from pypdf.errors import PdfReadError
    from pypdf.generic import ArrayObject, FloatObject, NumberObject, TextStringObject
    rows=[]
    try:
        with Path(path).open("rb") as f:
            pdf=PdfReader(f)
            for page_index,page in enumerate(pdf.pages):
                for ref in page.get("/Annots",[]):
                    a=ref.get_object()
                    kind=str(a.get("/Subtype",""))
                    if kind not in KINDS:continue
                    if "/NM" not in a or "/Vertices" not in a or "/Rect" not in a:
                        raise ValueError("named annotation with vertices and rect required")
                    if not isinstance(a["/NM"],TextStringObject):
                        raise ValueError("annotation name must be text")
                    for key in ("/Vertices","/Rect"):
                        if not isinstance(a[key],ArrayObject) or any(
                            not isinstance(x,(FloatObject,NumberObject)) for x in a[key]):
                            raise ValueError("PDF numeric coordinate arrays required")
                    rows.append({"page":page_index,"id":str(a["/NM"]),"kind":kind,
                                 "vertices":[str(x) for x in a["/Vertices"]],
                                 "rect":[str(x) for x in a["/Rect"]]})
    except PdfReadError as exc:
        raise ValueError("invalid PDF") from exc
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan")
    p.add_argument("sha256")
    p.add_argument("pdf")
    a=p.parse_args()
    try:
        data=Path(a.plan).read_bytes()
        if hashlib.sha256(data).hexdigest()!=a.sha256:raise ValueError("approved plan mismatch")
        r=review(json.loads(data)["annotations"],read_pdf(a.pdf))
    except (ValueError,KeyError,TypeError,InvalidOperation,OSError,ImportError) as exc:
        p.exit(2,f"Invalid geometry evidence: {exc}\n")
    print(json.dumps(r,sort_keys=True))
    return int(not r["matched"])


if __name__=="__main__":raise SystemExit(main())
