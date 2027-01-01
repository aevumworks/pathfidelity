"""Actual ICC transforms versus relabeling, with independent clipped matrix control."""
import hashlib,io,json,subprocess,sys,tempfile
from pathlib import Path
from PIL import Image,ImageCms,__version__
from icc_color_receipt import normalized

ROOT=Path(__file__).resolve().parent
PROFILES=ROOT/"examples/icc-profiles"
P3=PROFILES/"DisplayP3-v4.icc";SRGB=PROFILES/"sRGB-v4.icc"
P3_PIN="cb51de38e482ee974c0c76b9689e16aad04bad16e226fed2f30c842d15ff3a3d"
RGB_PIN="c56e1685d888f5edb92fe07f2750f387f8fe8e91b32ff8fb0b56bfbbb9458353"
# Colorimetric matrices, D65, from CSS Color 4 sample conversion data.
P3_XYZ=((608311/1250200,189793/714400,198249/1000160),
        (35783/156275,247089/357200,198249/2500400),
        (0,32229/714400,5220557/5000800))
XYZ_RGB=((12831/3959,-329/214,-1974/3959),(-851781/878810,1648619/878810,36519/878810),(705/12673,-2585/12673,705/667))

def sha(raw):return hashlib.sha256(raw).hexdigest()
def dot(m,v):return tuple(sum(x*y for x,y in zip(row,v)) for row in m)
def linear(u):
    u=u/255
    return u/12.92 if u<=0.04045 else ((u+0.055)/1.055)**2.4
def encode(u):
    u=min(1,max(0,u))
    return round(255*(12.92*u if u<=0.0031308 else 1.055*u**(1/2.4)-0.055))
def analytic(pixel):return tuple(map(encode,dot(XYZ_RGB,dot(P3_XYZ,tuple(map(linear,pixel))))))

def save(im,profile):
    f=io.BytesIO()
    if profile is None:im.save(f,format="PNG")
    else:im.save(f,format="PNG",icc_profile=profile)
    return f.getvalue()

def grid_pixels(kind):
    pixels=[]
    for i in range(4096):
        r=(i//256)*17;g=(i//16%16)*17;bl=(i%16)*17
        if kind=="warm":r=128+r//2;bl=bl//2
        if kind=="cool":bl=128+bl//2;r=r//2
        if kind=="midtones":r=48+r*159//255;g=48+g*159//255;bl=48+bl*159//255
        if kind=="near_black":r//=4;g//=4;bl//=4
        if kind=="neutral":g=bl=r
        pixels.append((r,g,bl))
    return pixels

def trial(magick=None):
    p3=P3.read_bytes();srgb=SRGB.read_bytes();assert sha(p3)==P3_PIN and sha(srgb)==RGB_PIN
    rows=[];oracle=[];native_extra=[]
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);a=d/"approved.png";b=d/"candidate.png"
        for kind in ("cube","warm","cool","midtones","near_black","neutral"):
            pixels=grid_pixels(kind)
            im=Image.new("RGB",(64,64));im.putdata(pixels)
            original=save(im,p3);a.write_bytes(original)
            correct=ImageCms.profileToProfile(im,str(P3),str(SRGB),outputMode="RGB",renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC)
            _,native=normalized(original,srgb)
            expected=bytes(v for p in pixels for v in analytic(p))
            delta=max(abs(x-y) for x,y in zip(native,expected));assert delta<=2,(kind,delta)
            oracle.append({"kind":kind,"pixels":len(pixels),"matrix_max_delta":delta})
            for mode,data in (("same_profile",original),("converted",save(correct,srgb)),
                              ("relabel_only",save(im,srgb)),("stripped",save(im,None))):
                b.write_bytes(data)
                q=subprocess.run([sys.executable,"-B",str(ROOT/"icc_color_receipt.py"),str(a),str(b),"--target-profile",str(SRGB),
                    "--require-approved-sha256",sha(original),"--require-profile-sha256",RGB_PIN,"--max-channel-error","1"],
                    capture_output=True,timeout=20)
                r=json.loads(q.stdout)
                expected_exit=2 if mode=="stripped" else 1 if mode=="relabel_only" and kind!="neutral" else 0
                assert q.returncode==expected_exit,(kind,mode,r)
                assert a.read_bytes()==original and b.read_bytes()==data
                rows.append({"kind":kind,"mode":mode,"receipt":r,"exit":q.returncode})
            if magick:
                out=d/"magick.png"
                subprocess.run([magick,str(a),"-intent","Relative","-profile",str(SRGB),"PNG24:"+str(out)],check=True,capture_output=True,timeout=20)
                _,other=normalized(out.read_bytes(),srgb)
                difference=max(abs(x-y) for x,y in zip(other,native))
                native_extra.append({"kind":kind,"max_channel_delta":difference})
        b.write_bytes(original)
        for name,refpin,pin in (("wrong_image_pin","0"*64,RGB_PIN),("wrong_target_pin",sha(original),"0"*64)):
            q=subprocess.run([sys.executable,"-B",str(ROOT/"icc_color_receipt.py"),str(a),str(b),"--target-profile",str(SRGB),
                "--require-approved-sha256",refpin,"--require-profile-sha256",pin,"--max-channel-error","1"],
                capture_output=True,timeout=20)
            assert q.returncode==2 and json.loads(q.stdout)=={"status":"unavailable"}
            rows.append({"kind":"invalid_pin","mode":name,"receipt":json.loads(q.stdout),"exit":q.returncode})
    result={"pillow":__version__,"profiles":{"p3":P3_PIN,"srgb":RGB_PIN},"matrix":oracle,"records":rows}
    if magick:result["magick_frontend"]=native_extra
    return result

if __name__=="__main__":print(json.dumps(trial(sys.argv[1] if len(sys.argv)==2 else None),sort_keys=True,separators=(",",":")))
