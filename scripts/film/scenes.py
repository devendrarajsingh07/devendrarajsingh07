"""Places each project screenshot above the sea.
Put the source images in stills/ (one per project) before running."""
import numpy as np, cv2, sys
from plate import film, noise
c=lambda *v:np.array(v,np.float32)
SC={ # name: (image, crop x0 y0 x1 y1, wide?, gain, screen height fraction)
 "subtrack":("stills/subtrack.png",(0,94,1373,758),1,1.5,.66),
 "billingpro":("stills/billingpro.png",(0,0,1536,985),0,.55,.70),
 "documind":("stills/documind.png",(0,0,1586,992),0,.42,.70),
 "traceable":("stills/traceable.png",(0,0,1280,800),0,.42,.70),
 "digital-twin":("stills/digital-twin.png",(0,0,2062,763),0,1.5,.50),
 "mghsis":("stills/mghsis.png",(0,0,2172,724),0,1.9,.46),
 "battery":("stills/battery.png",(0,0,2400,675),0,1.8,.42)}
def scene(k):
    p,(x0,y0,x1,y1),wide,gain,sh=SC[k];im=cv2.imread(p)[y0:y1,x0:x1]
    W,H=(1600,670) if wide else (1200,648);hf=.87 if wide else .75;hz=.79
    F=W*.5/np.tan(hf/2);ih,iw=im.shape[:2];ph=int(H*sh);pw=int(ph*iw/ih)
    if pw>W*.86:pw=int(W*.86);ph=int(pw*ih/iw)
    gap=int(H*.022) if sh>.6 else int(H*.05)
    X0=(W-pw)//2;Y1=int(H*hz)-gap;Y0=Y1-ph
    az,el=.95,.9;ppr=1000;w,h=int(2*az*ppr),int(el*ppr)
    A,E=np.meshgrid(np.linspace(-az,az,w,dtype=np.float32),np.linspace(el,0,h,dtype=np.float32))
    PX=np.tan(A)*F+W/2;PY=H*hz-np.tan(E)*np.sqrt(1+np.tan(A)**2)*F
    lin=cv2.resize(im,(pw//2,ph//2),interpolation=cv2.INTER_AREA).astype(np.float32)[...,::-1]/255;lin=lin**2.2*gain
    env=c(.0012,.0045,.0095)+c(.004,.021,.031)*np.exp(-E/.10)[...,None]
    n=noise(h,w,600,60,4,4);env=env*(.55+.9*n[...,None])
    r=np.random.RandomState(8);st=np.zeros((h,w),np.float32)
    for _ in range(900):st[r.randint(0,int(h*.93)),r.randint(w)]+=.04+.8*r.rand()**7
    env+=(cv2.GaussianBlur(st,(0,0),.7)*1.5)[...,None]*c(.8,.92,1)
    m=((PX>X0)&(PX<X0+pw)&(PY>Y0)&(PY<Y1)).astype(np.float32)[...,None]
    s=cv2.remap(lin,((PX-X0)/2).astype(np.float32),((PY-Y0)/2).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    emi=s*m;halo=cv2.GaussianBlur(emi,(0,0),45)*.10+cv2.GaussianBlur(emi,(0,0),130)*.13
    env=(env*(1-m)+emi+halo*(1-m))
    f=film(env.astype(np.float32),az,el,"s_"+k,W,H,hf,hz,1.7,.30)[0].copy()
    scr=cv2.resize(im,(pw,ph),interpolation=cv2.INTER_AREA)[...,::-1]
    f[Y0:Y1,X0:X0+pw]=scr
    cv2.rectangle(f,(X0-1,Y0-1),(X0+pw,Y1),(30,44,54),1,cv2.LINE_AA)
    cv2.imwrite(f"renders/scenes/{k}.jpg",f[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,88,cv2.IMWRITE_JPEG_PROGRESSIVE,1])
    return f
if __name__=="__main__":
    for k in (sys.argv[1:] or SC):scene(k)
