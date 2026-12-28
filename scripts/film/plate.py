"""Paints the skies the ocean reflects, then calls ./sea to film them."""
import subprocess, sys, os, numpy as np, cv2, cairocffi as cairo
SIG=[0,.012,.03,.07,.15,.32]
def noise(h,w,sx,sy,seed,oct=5):
    r=np.random.RandomState(seed);o=np.zeros((h,w),np.float32);a=1;t=0
    for i in range(oct):
        g=r.rand(max(3,int(h/sy)+3),max(3,int(w/sx)+3)).astype(np.float32)
        o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);t+=a;a*=.52;sx/=2;sy/=2
    return o/t
def ship(w,h,scale,cx):
    """Frigate silhouette. Units: 100 long, waterline at y=0. Returns alpha, lights."""
    def surf():
        s=cairo.ImageSurface(cairo.FORMAT_A8,w,h);c=cairo.Context(s)
        c.translate(cx,h);c.scale(scale,-scale);return s,c
    s,c=surf()
    def poly(p):
        c.move_to(*p[0]);[c.line_to(*q) for q in p[1:]];c.close_path();c.fill()
    poly([(-48,-1),(-49,4.6),(-30,4.8),(-29,5.4),(14,5.6),(30,6.4),(51,8.4),(45,3),(42.5,-1)])
    poly([(-31,4.5),(-30,10.2),(-14,10.4),(-13,4.5)])            # hangar
    poly([(-15,4),(-13,8),(12,8),(14,4)])
    poly([(-9,7),(-8,13.6),(-1.5,13.6),(0,7)])                   # funnel
    poly([(4,6),(5.5,14.4),(17,14.4),(20,11),(24,6)])            # bridge
    poly([(7,14),(9.4,25),(11.6,25),(14,14)])                    # main mast
    poly([(-23,10),(-21.6,15.5),(-20.2,15.5),(-18.6,10)])        # aft mast
    poly([(30,6),(30.6,8.7),(33.6,8.7),(34.6,6.3)])              # gun house
    c.set_line_width(.5)
    for a in [((33,8),(39.5,9.3)),((10.5,25),(10.5,31)),((7.6,21),(13.6,21)),((8,18),(13.4,18)),((-20.9,15),(-20.9,19)),
              ((50,8),(50.4,11.4)),((-48,4.5),(-48.2,8)),((-3,13),(-3,17)),((-6.6,13),(-6.6,16))]:
        c.set_line_width(.42);c.move_to(*a[0]);c.line_to(*a[1]);c.stroke()
    c.arc(10.5,26,1.5,0,7);c.fill();c.arc(-20.9,16.4,1.1,0,7);c.fill()
    c.set_line_width(.13)
    for x in np.arange(-47,-31,2):c.move_to(x,4.6);c.line_to(x,6);c.stroke()
    c.move_to(-47,6);c.line_to(-31,6);c.stroke()
    for x in np.arange(36,50,2):c.move_to(x,7);c.line_to(x,9.2+(x-36)*.09);c.stroke()
    c.move_to(36,9.2);c.line_to(50,10.4);c.stroke()
    c.set_line_width(.09);c.move_to(10.5,30);c.line_to(50.3,11.2);c.stroke();c.move_to(10.5,30);c.line_to(-20.9,18.6);c.stroke()
    s.flush();A=np.frombuffer(s.get_data(),np.uint8).reshape(h,s.get_stride())[:,:w].astype(np.float32)/255
    s,c=surf()
    for x in np.arange(7.5,19,1.5):c.rectangle(x,12.3,.95,.7);c.fill()
    for x in (-27,-23.5,-17,-11,-4,2):c.arc(x,6.8,.27,0,7);c.fill()
    c.arc(10.5,31,.55,0,7);c.fill();c.arc(-20.9,19,.4,0,7);c.fill()
    s.flush();B=np.frombuffer(s.get_data(),np.uint8).reshape(h,s.get_stride())[:,:w].astype(np.float32)/255
    return A,B
def film(env,az,el,out,W,H,hfov,hz,cam=2.6,amp=1.,T=8.,N=1,f0=0,f1=1):
    h,w=env.shape[:2];ppr=w/(2*az)
    lv=[env]
    full=np.concatenate([env,env[::-1]],0)                       # mirror below the horizon
    small=cv2.resize(full,(w//4,h//2),interpolation=cv2.INTER_AREA)
    for s in SIG[1:]:
        b=cv2.GaussianBlur(small,(0,0),sigmaX=max(.8,s*ppr/4*.38),sigmaY=s*ppr/4)
        lv.append(cv2.resize(b,(w,2*h),interpolation=cv2.INTER_LINEAR)[:h])
    p=out+".env";np.stack(lv).astype(np.float32).tofile(p)
    mid=(f0+f1)//2;js=[(f0,mid),(mid,f1)] if f1-f0>1 else [(f0,f1)]
    ps=[subprocess.Popen(["./sea",p,*map(str,(w,h,len(lv),az,el,W,H,hfov,hz,cam,amp,T,N,a,b)),f"{out}.{i}"]) for i,(a,b) in enumerate(js)]
    assert not any(q.wait() for q in ps)
    d=b"".join(open(f"{out}.{i}","rb").read() for i in range(len(js)))
    for i in range(len(js)):os.remove(f"{out}.{i}")
    os.remove(p);return np.frombuffer(d,np.uint8).reshape(-1,H,W,3)
def dawn(W=1280,hfov=.87,az=.95,el=.9,ship_az=.2):
    ppr=W*.5/np.tan(hfov/2);w,h=int(2*az*ppr),int(el*ppr)
    A,E=np.meshgrid(np.linspace(-az,az,w,dtype=np.float32),np.linspace(el,0,h,dtype=np.float32))
    c=lambda *v:np.array(v,np.float32)
    d=(A-ship_az+.03)
    env=c(.0022,.0085,.019)[None,None]+c(.012,.062,.095)*np.exp(-E/.17)[...,None]
    env=env+c(.16,.17,.15)*(np.exp(-E/.055)*np.exp(-(d/.62)**2))[...,None]
    env+=c(1.0,.36,.085)*1.25*(np.exp(-E/.026)*np.exp(-(d/.36)**2))[...,None]
    env+=c(1.0,.55,.2)*2.6*np.exp(-(d/.085)**2-(E/.03)**2)[...,None]
    n=noise(h,w,820,64,5,4);n2=noise(h,w,300,26,9,3)
    cl=np.clip((n*.7+n2*.3-.47)*5.5,0,1)*np.clip(E/.02,0,1)*np.exp(-(E/.3)**2)
    lit=c(.95,.30,.09)*(np.exp(-E/.05)*np.exp(-(d/.34)**2))[...,None]*.75+c(.007,.021,.033)
    env=env*(1-cl[...,None]*.8)+lit*cl[...,None]*.8
    r=np.random.RandomState(3);st=np.zeros((h,w),np.float32)
    for _ in range(1500):
        y=int(h*(1-r.rand()**.75));x=r.randint(w-1);y=min(max(y,0),h-2);st[y,x]+=.05+.9*r.rand()**7
    st=cv2.GaussianBlur(st,(0,0),.65)*2.0*np.clip((E-.07)/.16,0,1)*(1-cl)
    env+=st[...,None]*c(.8,.92,1)
    a,b=ship(w,h,ppr*.00172,int((ship_az/az*.5+.5)*w))
    haze=env[-6:].mean(0)[None]*.05+c(.0035,.008,.012)
    env=env*(1-a[...,None])+haze*a[...,None]
    env+=b[...,None]*c(3.2,1.7,.6)+cv2.GaussianBlur(b,(0,0),5)[...,None]*c(1.6,.7,.2)
    return env.astype(np.float32),az,el
