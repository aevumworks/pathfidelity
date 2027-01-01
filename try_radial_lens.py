"""Verify one actual planar image-grid capture without OpenCV or NumPy."""
import hashlib
import json
from pathlib import Path
from radial_lens_receipt import review
PIN="84f89976b9455fd5d24bf6454e070eb9b351e2ade67a6cd61ba35297ff989d72"

def trial():
    raw=Path(__file__).with_name("radial-lens-demo.json").read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError("capture pin mismatch")
    d=json.loads(raw);p=d["plan"]
    original=review(p,d["actual"])
    unchanged=review(p,{"points":p["points"]})
    return {"demo_ok":original["matched"] and len(unchanged["different"])==24,
            "capture_sha256":PIN,"native":original,"identity_control":unchanged}
if __name__=="__main__":
    r=trial();print(json.dumps(r,sort_keys=True));raise SystemExit(int(not r["demo_ok"]))
