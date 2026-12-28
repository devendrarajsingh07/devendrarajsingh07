"""Builds the README as edge-to-edge strips that join into one night sky."""
import os,random,math,cv2,numpy as np,yaml
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from titles import line,glyphs,title_card,reg,semi,b64
from tools import G
BG="#050d17";OUT="../../assets/sky/";os.makedirs(OUT,exist_ok=True)
CSS="""<style>.w{animation:w 4s ease-in-out infinite}@keyframes w{0%,100%{opacity:.95}50%{opacity:.12}}
.m{opacity:0;animation:m 12s linear infinite}@keyframes m{0%{opacity:0;transform:translateX(0)}1.5%{opacity:1}7%{opacity:.9}10%,100%{opacity:0;transform:translateX(var(--l))}}
@media(prefers-reduced-motion:reduce){.w{animation:none}.m{display:none}}</style>
<defs><linearGradient id="t"><stop offset="0" stop-color="#bfe3ff" stop-opacity="0"/><stop offset=".8" stop-color="#d9efff" stop-opacity=".75"/><stop offset="1" stop-color="#fff"/></linearGradient></defs>"""
def stars(W,H,seed,avoid=(),y0=0,dens=1.0,y1=None):
    r=random.Random(seed);o=[];y1=y1 or H
    for i in range(int(W*(y1-y0)/3000*dens)):
        x,y=r.uniform(3,W-3),r.uniform(y0+3,y1-3)
        if any(a-6<x<c+6 and b-4<y<d+4 for a,b,c,d in avoid):continue
        s=.55+1.35*r.random()**3;c=r.choice(["#fff","#fff","#cfe6ff","#ffe9cc"])
        if r.random()<.5:
            o.append(f'<circle class="w" cx="{x:.1f}" cy="{y:.1f}" r="{s*1.12:.2f}" fill="{c}" style="animation-duration:{r.uniform(2.2,6):.1f}s;animation-delay:-{r.uniform(0,6):.1f}s"/>')
            if s>1.35:o.append(f'<path class="w" d="M{x-s*4:.1f} {y:.1f}h{s*8:.1f}M{x:.1f} {y-s*4:.1f}v{s*8:.1f}" stroke="{c}" stroke-width=".5" stroke-opacity=".6" style="animation-duration:{r.uniform(3,6):.1f}s"/>')
        else:o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{s:.2f}" fill="{c}" fill-opacity="{r.uniform(.25,.75):.2f}"/>')
    return "".join(o)
def meteors(W,H,seed,n,y1=None):
    r=random.Random(seed*7+1);o=[];y1=y1 or H
    for i in range(n):
        ang=r.uniform(152,162);L=r.uniform(.38,.6)*W;fall=L*math.sin(math.radians(ang));T=r.uniform(70,130)
        L=min(L,(y1*.85)/math.sin(math.radians(ang)));x=W*r.uniform(.6,1.0);y=r.uniform(4,max(5,y1*.9-L*math.sin(math.radians(ang))))
        o.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({ang:.0f})"><rect class="m" x="{-T:.0f}" width="{T:.0f}" height="1.8" rx=".9" fill="url(#t)" style="--l:{L:.0f}px;animation-duration:{r.uniform(8,15):.1f}s;animation-delay:{(i*4.3+r.uniform(.5,6)):.1f}s"/></g>')
    return "".join(o)
def save(name,W,H,body):
    open(OUT+name+".svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{CSS}<rect x="-9" y="-9" width="{W+18}" height="{H+18}" fill="{BG}"/>{body}</svg>')
def width(f,t,s):return glyphs(f,t,s)[1]
def wrap(f,t,s,w):
    L=[];c=""
    for q in t.split():
        if c and width(f,c+" "+q,s)>w:L.append(c);c=q
        else:c=(c+" "+q).strip()
    return L+[c]
def para(f,t,s,x,y,w,fill,lh=1.5):
    L=wrap(f,t,s,w);return "".join(line(f,l,s,x,y+i*s*lh,fill) for i,l in enumerate(L)),y+(len(L)-1)*s*lh
TXT,DIM,WARM="#e9f0f6","#b3c4d1","#ffc58f"
def link(t,s,cx,y):
    w=width(semi,t,s);return line(semi,t,s,cx,y,WARM,0,.5)+f'<rect x="{cx-w/2:.1f}" y="{y+s*.32:.1f}" width="{w:.1f}" height="1.5" fill="{WARM}" fill-opacity=".55"/>'
def scene(k,x,y,w,h,i):
    """A project scene whose edges dissolve into the sky."""
    im=cv2.imread(f"renders/scenes/{k}.jpg");px=min(im.shape[1],int(w*2));im=cv2.resize(im,(px,int(px*h/w)),interpolation=cv2.INTER_AREA)
    cv2.imwrite("t.webp",im,[cv2.IMWRITE_WEBP_QUALITY,86])
    fx,fy=w*.12,h*.17
    return f'''<defs><linearGradient id="a{i}"><stop offset="0" stop-color="#000"/><stop offset=".13" stop-color="#fff"/><stop offset=".87" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<linearGradient id="b{i}" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".08" stop-color="#fff"/><stop offset=".84" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="p{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#a{i})"/></mask><mask id="q{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#b{i})"/></mask></defs>
<g mask="url(#p{i})"><image mask="url(#q{i})" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" href="data:image/webp;base64,{b64("t.webp")}"/></g>'''
def hero():
    s=title_card("renders/hero.webp","image/webp")
    extra=stars(1280,536,5,((60,70,730,295),),0,.7,170)+meteors(1280,536,3,3,240)
    s=s.replace('<g fill="#fff7ea">',CSS+extra+f'<defs><linearGradient id="f" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient></defs><rect y="400" width="1280" height="137" fill="url(#f)"/><g fill="#fff7ea">',1)
    s=s.replace(f'fill="url(#f)"/>',f'fill="url(#f)"/><rect x="-9" y="534.5" width="1300" height="12" fill="{BG}"/>',1)
    open(OUT+"hero.svg","w").write(s)
    q=s.index('href="data:image/webp')+6;e=s.index('"',q);open(OUT+"hero-still.svg","w").write(s[:q]+"data:image/jpeg;base64,"+b64("renders/hero-still.jpg")+s[e:])
CFG=yaml.safe_load(open("../../config.yml"));INTRO=CFG["intro"]
def build():
    hero();cfg=yaml.safe_load(open("../../config.yml"))["projects"]
    for sfx,W in(("",860),("-m",430)):
        M=W==430;X=24 if M else 56;S=17 if M else 19
        a,y=para(reg,INTRO,S,X,40,W-2*X,TXT);H=round(y+26)
        save("intro"+sfx,W,H,stars(W,H,1,((X,20,W-X,y+8),),dens=1.3)+meteors(W,H,1,2)+a)
        for i,t in enumerate(("Email me","LinkedIn","Portfolio")):
            w=W/2 if i==1 else W/4;save(["email","linkedin","portfolio"][i]+sfx,round(w,2),72,stars(w,72,20+i,((w/2-55,20,w/2+55,50),))+link(t,17 if M else 19,w/2,42))
        for n,p in enumerate(cfg):
            k=p["scene"]
            if n==0:
                h=round(W*670/1600);c,y=para(reg,p["desc"],S,X,h+(62 if M else 66),W-2*X,DIM);H=round(y+20)
                save(k+sfx,W,H,stars(W,H,40,((0,0,W,h),(X,h,W-X,y+8)),dens=1.4)+meteors(W,H,40,2)+scene(k,0,0,W,h,0)+line(semi,p["name"],28 if not M else 25,X,h+(30 if not M else 28),"#fff7ea")+c)
                for i,t in enumerate(("Try the live demo","Read the code")):
                    w=W/2;save(["demo","code"][i]+sfx,w,76,stars(w,76,60+i,((w/2-85,20,w/2+85,52),))+link(t,17 if M else 19,w/2,42))
            elif M:
                h=round(W*.54);c,y=para(reg,p["desc"],S,X,h+58,W-2*X,DIM);H=round(y+34)
                save(k+sfx,W,H,stars(W,H,40+n,((0,0,W,h),(X,h,W-X,y+8)),dens=1.4)+meteors(W,H,40+n,1)+scene(k,0,0,W,h,0)+line(semi,p["name"],23,X,h+28,"#fff7ea")+c)
            else:
                sw,sh=500,270;H=290;L=n%2==1;sx=0 if L else W-sw;tx=sw+14 if L else X;tw=W-sw-14-X if L else W-sw-X-14
                ls=wrap(reg,p["desc"],17,tw);nl=wrap(semi,p["name"],25,tw);th=len(nl)*31+len(ls)*25.5;y=(H-th)/2+20;t=""
                for q in nl:t+=line(semi,q,25,tx,y,"#fff7ea");y+=31
                for q in ls:t+=line(reg,q,17,tx,y,DIM);y+=25.5
                save(k+sfx,W,H,stars(W,H,40+n,((sx,8,sx+sw,sh),(tx,(H-th)/2-8,tx+tw,y)),dens=1.7)+meteors(W,H,40+n,2)+scene(k,sx,10,sw,sh,0)+t)
        stack(sfx,W,M)
def stack(sfx,W,M):
    tools=[(n,t) for row in G for n,t in row]
    rows=[[g] for g in(tools[0],tools[1],tools[2],tools[3],tools[4],tools[5])] if M else G
    CW,Z=(98,66) if M else (134,84);o=[];av=[];y=62;n=0
    for row in rows:
        chunks=[]
        for name,t in row:chunks.append((name,t))
        lines=[[(name,t[i:i+3]) if i==0 else (None,t[i:i+3]) for i in range(0,len(t),3)] for name,t in chunks][0] if M and len(chunks[0][1])in(6,) else [chunks]
        lines=[[l] if isinstance(l,tuple) else l for l in lines]
        for ln in lines:
            x=(W-sum(len(t) for _,t in ln)*CW)/2;lab=any(q for q,_ in ln)
            if not lab:y-=26
            for name,t in ln:
                if name:av.append((x+len(t)*CW/2-75,y-14,x+len(t)*CW/2+75,y+10));o.append(line(reg,name,19,x+len(t)*CW/2,y+4,"#a9bfcc",0,.5))
                for f,label in t:
                    i=cv2.imread(f"renders/icons/{f}.png",-1);a=np.argwhere(i[...,3]>8);(tp,l),(b,r)=a.min(0),a.max(0)+1;i=i[tp:b,l:r]
                    s=Z*2/max(i.shape[:2]);i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);h,w=i.shape[:2];cv2.imwrite("t.webp",i,[cv2.IMWRITE_WEBP_QUALITY,90]);cx=x+CW/2
                    o.append(f'<image x="{cx-w/4:.1f}" y="{y+22+(Z-h/2)/2:.1f}" width="{w/2}" height="{h/2}" href="data:image/webp;base64,{b64("t.webp")}"/>'+line(semi,label,16 if M else 18,cx,y+22+Z+26,"#fff7ea",0,.5));av.append((x,y+18,x+CW,y+Z+52));x+=CW;n+=1
            y+=Z+(98 if M else 108)
    assert n==22
    # closing shot: the sea and the ship, dissolving upward into the sky
    im=cv2.imread("renders/closing.jpg")[960:];ph=round(W*im.shape[0]/1290) if not M else 300
    if M:im=im[:, 645-365:645+365];ph=round(W*im.shape[0]/730)
    top=y-60;H=round(top+ph);cv2.imwrite("t.jpg",im,[1,86])
    save("stack"+sfx,W,H,f'<defs><linearGradient id="u" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".45" stop-color="#fff"/></linearGradient><mask id="v"><rect y="{top}" width="{W}" height="{ph}" fill="url(#u)"/></mask></defs><image mask="url(#v)" y="{top}" width="{W}" height="{ph}" href="data:image/jpeg;base64,{b64("t.jpg")}"/>'+stars(W,H,90,av,dens=1.2,y1=top+ph*.5)+meteors(W,H,90,4,top+ph*.35)+"".join(o))
if __name__=="__main__":
    build()
    for f in("t.webp","t.jpg"):
        if os.path.exists(f):os.remove(f)
