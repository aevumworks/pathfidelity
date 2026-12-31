"""Native FontTools contour observations on invented closed paths."""
import json
from svg_group_matrix_receipt import review

PATHS=('M1 1 L3 1 L3 3 L1 3 Z','M0 0 L4 0 L0 2 Z')
MATRICES=('matrix(1,0,0,1,20,30)','matrix(2,0,0,3,0,0)',
          'matrix(1,0,1,1,2,3)','matrix(0,1,-1,0,4,5)',
          'matrix(-1,0,0,1,7,0)','matrix(0.5,0,0,0.5,1,2)')


def svg(inner):
    return ('<svg xmlns="http://www.w3.org/2000/svg">'+inner+'</svg>').encode()


def replay():
    import fontTools
    cases=[]
    for path_index,d in enumerate(PATHS):
        for transform_index,m in enumerate(MATRICES):
            for form in ("direct","group","nested","nested_baked"):
                if form=="direct":
                    inner=f'<path transform="{m}" d="{d}"/>'
                elif form=="group":
                    inner=f'<g transform="{m}"><path d="{d}"/></g>'
                elif form=="nested":
                    inner=f'<g transform="{m}"><g transform="matrix(1,0,0,1,3,4)"><path d="{d}"/></g></g>'
                else:
                    from affine_path import flatten
                    flat=flatten(d,[m,"matrix(1,0,0,1,3,4)"])["path"]
                    inner=f'<path d="{flat}"/>'
                r=review(svg(inner))
                cases.append({"path":path_index,"matrix":transform_index,"form":form,**r})
    return {"fonttools":fontTools.__version__,"cases":cases}


if __name__=="__main__":
    print(json.dumps(replay(),sort_keys=True,indent=2))
