"""Renders the closing shot: the ship sailing off."""
import numpy as np,cv2
from plate import film,ship,noise
c=lambda *v:np.array(v,np.float32)
W,H,hf,hz=1290,1470,.60,.885
F=W*.5/np.tan(hf/2);az,el=.95,.9;ppr=1500;w,h=int(2*az*ppr),int(el*ppr)
A,E=np.meshgrid(np.linspace(-az,az,w,dtype=np.float32),np.linspace(el,0,h,dtype=np.float32))
env=c(.0010,.0038,.0082)+c(.004,.022,.034)*np.exp(-E/.09)[...,None]+c(.42,.13,.03)*(np.exp(-E/.012)*np.exp(-(A/.16)**2))[...,None]
env=env*(.6+.8*noise(h,w,700,50,4,4)[...,None])
r=np.random.RandomState(8);st=np.zeros((h,w),np.float32)
for _ in range(1300):st[r.randint(0,int(h*.93)),r.randint(w)]+=.04+.8*r.rand()**7
env+=(cv2.GaussianBlur(st,(0,0),.7)*1.2)[...,None]*c(.8,.92,1)
a,b=ship(w,h,ppr*.00062,w//2)
env=env*(1-a[...,None])+c(.002,.004,.006)*a[...,None]+b[...,None]*c(5,2.6,.9)+cv2.GaussianBlur(b,(0,0),3)[...,None]*c(2.5,1.1,.3)
f=film(env.astype(np.float32),az,el,"c",W,H,hf,hz,1.7,.32)[0]
cv2.imwrite("renders/closing.jpg",f[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,86])
