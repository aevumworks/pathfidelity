"""Check only guarded interior/exterior alpha witnesses on synthetic rasters."""
from io import BytesIO
import json
import sys
import cairosvg
from PIL import Image

rows=[]
for p in json.load(sys.stdin):
    def check(source):
        with Image.open(BytesIO(cairosvg.svg2png(bytestring=source.encode("utf8")))) as im:
            assert im.size==(p["w"],p["h"])
            alpha=im.convert("RGBA").getchannel("A").tobytes()
        return {"wrong_opaque":sum(alpha[i]!=255 for i in p["opaque"]),
                "wrong_transparent":sum(alpha[i]!=0 for i in p["transparent"])}
    implicit=check(p["implicit"]);explicit=check(p["explicit"])
    assert not any(explicit.values()), (p["name"],explicit)
    if p["name"].endswith("-control"):assert not any(implicit.values()),(p["name"],implicit)
    rows.append({"case":p["name"],"opaque":len(p["opaque"]),"transparent":len(p["transparent"]),
        "boundary":p["w"]*p["h"]-len(p["opaque"])-len(p["transparent"]),
        "implicit":implicit,"explicit":explicit})
print(json.dumps({"cairosvg":cairosvg.__version__,"rows":rows},sort_keys=True))
