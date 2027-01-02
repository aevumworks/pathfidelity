"""Build a deterministic standalone zipapp and its portable actual demo kit."""
import argparse
import hashlib
import io
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_STORED

ROOT=Path(__file__).resolve().parent
MODULES=("class_title_receipt.py","diagram_gate.py","gantt_date_preflight.py")
DEMO=("class-title-demo/approved.json","class-title-demo/correct.svg","class-title-demo/wrong.svg","class-title-demo/correct.mmd","class-title-demo/wrong.mmd","diagram-gate-demo/valid.mmd","diagram-gate-demo/invalid.mmd","diagram-gate-demo/manifest.json","LICENSE")
MANIFEST="ec545f93c4c4c525b751c5e7d7a5824148a61ba7f2384d06850194f2a18ce749"

def archive(entries):
    output=io.BytesIO()
    with ZipFile(output,"w",compression=ZIP_STORED) as z:
        for name,data in sorted(entries.items()):
            info=ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            info.compress_type=ZIP_STORED
            z.writestr(info,data)
    return output.getvalue()

def build(root=ROOT):
    app=archive({**{p:(root/p).read_bytes() for p in MODULES},"__main__.py":b"from diagram_gate import main\nraise SystemExit(main())\n"})
    entries={p:(root/p).read_bytes() for p in DEMO}
    if hashlib.sha256(entries["diagram-gate-demo/manifest.json"]).hexdigest()!=MANIFEST:
        raise ValueError("fixed demo manifest changed")
    entries["diagram-gate.pyz"]=app
    entries["TRY.txt"]=(f"Run from the extracted directory:\npython -S -B diagram-gate.pyz . diagram-gate-demo/manifest.json --manifest-sha256 {MANIFEST}\nExpected status 1: valid, invalid, correct, wrong = 0, 1, 0, 1.\n").encode()
    return archive(entries)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("output",type=Path);a=p.parse_args()
    data=build()
    with a.output.open("xb") as f:f.write(data)
    print(hashlib.sha256(data).hexdigest())
if __name__=="__main__":main()
