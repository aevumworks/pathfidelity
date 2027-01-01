"""Native Shapely dimensional readback for invented POINT/LINESTRING geometries."""
import json
import math
import shapely as s
from wkt_dimension_receipt import add_missing_z,review

def replay():
    rows=[]
    for kind in ('POINT','LINESTRING'):
      for dim in ('','Z','M','ZM'):
       for z in ('5','0','-7.25'):
        values={
          '':['0 1','2 4','-1 3'],
          'Z':['0 1 10','2 4 20','-1 3 -3'],
          'M':['0 1 30','2 4 40','-1 3 -8'],
          'ZM':['0 1 10 30','2 4 20 40','-1 3 -3 -8'],
        }[dim]
        wkt=kind+(' '+dim if dim else '')+' ('+', '.join(values[:1] if kind=='POINT' else values)+')'
        a=s.from_wkt(wkt);native=s.force_3d(a,z=float(z));control=s.from_wkt(add_missing_z(wkt,z))
        def evidence(g):
          return {'wkt':s.to_wkt(g,rounding_precision=-1),'has_z':bool(s.has_z(g)),'has_m':bool(s.has_m(g)),
                  'coordinates':[[None if math.isnan(x) else x for x in row] for row in s.get_coordinates(g,include_z=True,include_m=True).tolist()]}
        n,c=evidence(native),evidence(control)
        assert review(wkt,c['wkt'],z)['matches']
        original=evidence(a)
        expected=[]
        for x,y,zz,m in original['coordinates']:expected.append([x,y,float(z) if zz is None else zz,m])
        assert c['coordinates']==expected
        rows.append({'source':wkt,'z':z,'native':n,'control':c,'native_matches':review(wkt,n['wkt'],z)['matches']})
    return {'shapely':s.__version__,'geos':s.geos_version_string,'rows':rows}

if __name__=='__main__':print(json.dumps(replay(),indent=2))
