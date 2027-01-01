"""Actual imageio constant image conversion and independent grayscale PNG readback."""
import io,itertools,json,logging
from constant_intensity_receipt import review,expected_level,saturate_constant

def run():
    import numpy as np
    import imageio
    from imageio.core import image_as_uint
    from PIL import Image
    logging.disable(logging.WARNING)
    rows=[]
    def png(a):
        out=io.BytesIO();Image.fromarray(a).save(out,format='PNG');return out.getvalue()
    for bitdepth,dtype,level in itertools.product((8,16),('int32','int64','float32','float64'),(-1025,-5,-1,2,127,255,256,300,65535,65536,70000)):
        a=np.full((3,5),level,dtype=dtype);before=a.tobytes()
        native=image_as_uint(a,bitdepth=bitdepth);fixed=saturate_constant(a,bitdepth)
        p=review(png(native),5,3,bitdepth,level);q=review(png(fixed),5,3,bitdepth,level)
        if a.tobytes()!=before or not q['accepted']:raise ValueError('source or control changed')
        p.pop('output_sha256');q.pop('output_sha256')
        rows.append(dict(bitdepth=bitdepth,dtype=dtype,level=level,native=p,control=q))
    return dict(imageio=imageio.__version__,rows=rows)
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,separators=(',',':')))
