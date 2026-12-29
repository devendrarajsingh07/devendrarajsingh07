"""Builds the README as edge-to-edge strips that join into one night sky."""
import os,random,math,cv2,numpy as np,yaml
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from titles import ROLE,TAGLINE,line,glyphs,title_card,big,mid as mid_,reg,semi,b64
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
    # Fit the dashboard to the available width without stretching the original scene.
    wide=k in ("battery","mghsis","digital-twin")
    zoom=1.14 if wide else (1.36 if w==430 else 1)
    image_w=w*zoom
    image_h=image_w*(670/1600 if k=="subtrack" else .54)
    image_x=x+(w-image_w)/2
    image_y=y+(h-image_h)/2
    effect='style="filter:brightness(1.65) saturate(1.25)"' if k=="battery" else ""
    edge=.055 if zoom>1 else .13
    return f'''<defs><linearGradient id="a{i}"><stop offset="0" stop-color="#000"/><stop offset="{edge}" stop-color="#fff"/><stop offset="{1-edge}" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<linearGradient id="b{i}" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".08" stop-color="#fff"/><stop offset=".84" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="p{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#a{i})"/></mask><mask id="q{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#b{i})"/></mask></defs>
<g mask="url(#p{i})"><image {effect} mask="url(#q{i})" x="{image_x}" y="{image_y}" width="{image_w}" height="{image_h}" preserveAspectRatio="none" href="data:image/webp;base64,{b64("t.webp")}"/></g>'''
def hero():
    s=title_card("renders/hero.webp","image/webp")
    extra=stars(1280,536,5,((60,70,730,295),),0,.7,170)+meteors(1280,536,3,3,240)
    s=s.replace('<g fill="#fff7ea">',CSS+extra+f'<defs><linearGradient id="f" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient></defs><rect y="400" width="1280" height="137" fill="url(#f)"/><g fill="#fff7ea">',1)
    s=s.replace(f'fill="url(#f)"/>',f'fill="url(#f)"/><rect x="-9" y="534.5" width="1300" height="12" fill="{BG}"/>',1)
    open(OUT+"hero.svg","w").write(s)
    q=s.index('href="data:image/webp')+6;e=s.index('"',q);open(OUT+"hero-still.svg","w").write(s[:q]+"data:image/jpeg;base64,"+b64("renders/hero-still.jpg")+s[e:])
def mobile_hero():
    # Keep the full horizon in frame, with the subtitle on opaque sky.
    W,H=430,330
    for still in (False,True):
        src,mime=("hero-still.jpg","jpeg") if still else ("hero.webp","webp")
        art=f'<image width="430" height="180" y="36" href="data:image/{mime};base64,{b64("renders/"+src)}"/>'
        art+='<defs><linearGradient id="fade" x2="0" y2="1"><stop stop-color="#050d17"/><stop offset=".32" stop-color="#050d17" stop-opacity="0"/><stop offset=".73" stop-color="#050d17" stop-opacity="0"/><stop offset="1" stop-color="#050d17"/></linearGradient></defs><rect y="35" width="430" height="182" fill="url(#fade)"/>'
        art+=stars(W,H,5,((12,10,300,115),(12,207,412,322)),y1=135)
        if not still:
            art+=meteors(W,H,3,2,110)
        for y,t in ((52,"DEVENDRA"),(98,"RAJ SINGH")):
            art+=line(big,t,39,18,y,"#fff7ea",2)
        art+=line(semi,ROLE,25,18,230,WARM)
        art+=para(reg,TAGLINE,24,18,272,294,TXT,1.32)[0]
        save("hero-still-m" if still else "hero-m",W,H,art)

CFG=yaml.safe_load(open("../../config.yml"));INTRO=CFG["intro"]
def build():
    hero();mobile_hero();cfg=CFG["projects"]
    for sfx,W in(("",860),("-m",430)):
        M=W==430;X=18 if M else 56;S=24 if M else 19
        a,y=para(reg,CFG.get("mobile_intro",INTRO) if M else INTRO,S,X,40,W-2*X,TXT);H=round(y+26)
        save("intro"+sfx,W,H,stars(W,H,1,((X,20,W-X,y+8),),dens=1.3)+meteors(W,H,1,2)+a)
        for i,t in enumerate(("Email" if M else "Email me","LinkedIn","Portfolio")):
            w=W/2 if i==1 else W/4;save(["email","linkedin","portfolio"][i]+sfx,round(w,2),72,stars(w,72,20+i,((w/2-55,20,w/2+55,50),))+link(t,22 if M else 19,w/2,42))
        for n,p in enumerate(cfg):
            k=p["scene"]
            desc=p.get("mobile_desc",p["desc"]) if M else p["desc"]
            if n==0:
                h=round(W*670/1600);c,y=para(reg,desc,S,X,h+(72 if M else 66),W-2*X,TXT if M else DIM);H=round(y+20)
                save(k+sfx,W,H,stars(W,H,40,((0,0,W,h),(X,h,W-X,y+8)),dens=1.4)+meteors(W,H,40,2)+scene(k,0,0,W,h,0)+line(semi,p["name"],28 if not M else 31,X,h+(30 if not M else 28),"#fff7ea")+c)
                for i,t in enumerate(("Live demo" if M else "Try the live demo","Read the code")):
                    w=W/2;save(["demo","code"][i]+sfx,w,76,stars(w,76,60+i,((w/2-85,20,w/2+85,52),))+link(t,22 if M else 19,w/2,42))
            elif M:
                h=round(W*(.42 if k in ("battery","digital-twin","mghsis") else .54));c,y=para(reg,desc,S,X,h+70,W-2*X,TXT if M else DIM);H=round(y+22)
                save(k+sfx,W,H,stars(W,H,40+n,((0,0,W,h),(X,h,W-X,y+8)),dens=1.4)+meteors(W,H,40+n,1)+scene(k,0,0,W,h,0)+line(semi,p["name"],29,X,h+30,"#fff7ea")+c)
            else:
                sw,sh=500,270;H=290;L=n%2==1;sx=0 if L else W-sw;tx=sw+14 if L else X;tw=W-sw-14-X if L else W-sw-X-14
                ls=wrap(reg,p["desc"],17,tw);nl=wrap(semi,p["name"],25,tw);th=len(nl)*31+len(ls)*25.5;y=(H-th)/2+20;t=""
                for q in nl:t+=line(semi,q,25,tx,y,"#fff7ea");y+=31
                for q in ls:t+=line(reg,q,17,tx,y,DIM);y+=25.5
                save(k+sfx,W,H,stars(W,H,40+n,((sx,8,sx+sw,sh),(tx,(H-th)/2-8,tx+tw,y)),dens=1.7)+meteors(W,H,40+n,2)+scene(k,sx,10,sw,sh,0)+t)
        stack(sfx,W,M);exploring(sfx,W,M,X);heading("graph","Contribution graph",sfx,W,M);quotes(sfx,W,M,X);heading("connect","Connect with me",sfx,W,M);connect(sfx,W,M);closing(sfx,W,M)
    languages()
    save("month-m",430,62,head("Last 30 days",430,True))
def stack(sfx,W,M):
    tools=[(n,t) for row in G for n,t in row]
    rows=[[g] for g in(tools[0],tools[1],tools[2],tools[3],tools[4],tools[5])] if M else G
    CW,Z=(140,52) if M else (124,50);o=[];av=[];y=46;n=0
    for row in rows:
        chunks=[]
        for name,t in row:chunks.append((name,t))
        if M:
            name,items=chunks[0]
            cols=2 if len(items)==4 else 3
            CW=W/cols
            lines=[[(name if i==0 else None,items[i:i+cols])] for i in range(0,len(items),cols)]
        else:
            lines=[chunks]
        for ln in lines:
            x=(W-sum(len(t) for _,t in ln)*CW)/2;lab=any(q for q,_ in ln)
            if not lab:y-=15
            for name,t in ln:
                if name:av.append((x+len(t)*CW/2-75,y-14,x+len(t)*CW/2+75,y+10));o.append(line(reg,name,22 if M else 17,x+len(t)*CW/2,y+4,"#a9bfcc",0,.5))
                for f,label in t:
                    i=cv2.imread(f"renders/icons/{f}.png",-1);a=np.argwhere(i[...,3]>8);(tp,l),(b,r)=a.min(0),a.max(0)+1;i=i[tp:b,l:r]
                    s=Z*2/max(i.shape[:2]);i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);h,w=i.shape[:2];cv2.imwrite("t.webp",i,[cv2.IMWRITE_WEBP_QUALITY,90]);cx=x+CW/2
                    o.append(f'<image x="{cx-w/4:.1f}" y="{y+22+(Z-h/2)/2:.1f}" width="{w/2}" height="{h/2}" href="data:image/webp;base64,{b64("t.webp")}"/>'+line(semi,label,20 if M else 15.5,cx,y+20+Z+(30 if M else 22),"#fff7ea",0,.5));av.append((x,y+18,x+CW,y+Z+52));x+=CW;n+=1
            y+=Z+(83 if M else 90)
    assert n==22
    H=round(y-18);save("stack"+sfx,W,H,stars(W,H,90,av,dens=1.3)+meteors(W,H,90,3)+"".join(o))
def head(t,W,M,x=None):return line(semi,t,30 if M else 26,x if x is not None else W/2,44,"#fff7ea",0,0 if x is not None else .5)
def exploring(sfx,W,M,X):
    S,y,o=(24,88,[]) if M else (18,90,[])
    for t in CFG["exploring"]:
        ls=wrap(reg,t,S,W-2*X-22);o.append(f'<circle cx="{X+5}" cy="{y-S*.33:.1f}" r="3.2" fill="{WARM}"/>')
        for l in ls:o.append(line(reg,l,S,X+22,y,TXT if M else DIM));y+=S*1.45
        y+=S*.4
    H=round(y+16);save("exploring"+sfx,W,H,stars(W,H,120,((X-4,16,W-X,y),),dens=1.4)+meteors(W,H,120,2)+head("Currently exploring",W,M,X)+"".join(o))
def heading(name,t,sfx,W,M):
    if M and name=="graph":
        body=link("Open contribution graph",23,W/2,42)
        save(name+sfx,W,76,stars(W,76,131,((72,6,358,62),))+body)
        return
    w=width(semi,t,26)/2+10;save(name+sfx,W,74,stars(W,74,sum(map(ord,name)),((W/2-w,16,W/2+w,56),),dens=1.5)+head(t,W,M))
def languages():
    # One shared scale, with enough room for labels even on small phones.
    langs=CFG["languages"]
    total=sum(item["repos"] for item in langs)
    for suffix,W in (("",860),("-m",430)):
        mobile=bool(suffix)
        left=18 if mobile else 56
        size=23 if mobile else 19
        step=47 if mobile else 37
        H=128+len(langs)*step
        body=head("GitHub activity",W,mobile,left)
        body+=line(reg,"Primary language by repository",size,left,87,DIM)
        start=left+(138 if mobile else 152)
        end=W-left-48
        for i,item in enumerate(langs):
            y=136+i*step
            body+=line(semi,item["name"],size,left,y,TXT)
            for fraction,color in ((1,"#1c3042"),(item["repos"]/total,item["color"])):
                body+=f'<rect x="{start}" y="{y-14}" width="{(end-start)*fraction:.2f}" height="12" rx="6" fill="{color}"/>'
            body+=line(semi,str(item["repos"]),size,W-left,y,WARM,0,1)
        save("repo-bars"+suffix,W,H,stars(W,H,130,((left-6,10,W-left+6,H-12),))+body)
        save("details"+suffix,W,76,link("View detailed stats",size,W/2,42))
def quotes(sfx,W,M,X):
    S=25 if M else 26;Q=CFG["quotes"];D=10*len(Q);p=100/len(Q);o=[];mx=0
    for i,q in enumerate(Q):
        ls=wrap(mid_,"\u201c"+q["text"]+"\u201d",S,W-2*X);y=100;t=""
        for l in ls:t+=line(mid_,l,S,W/2,y,"#fff7ea",0,.5);y+=S*1.4
        t+=line(reg,q["by"],21 if M else 16,W/2,y+4,WARM,0,.5);mx=max(mx,y+4);o.append(f'<g class="q{" f" if i==0 else ""}" style="animation-delay:{i*10-1}s">{t}</g>')
    H=round(mx+34);css=f'<style>.q{{opacity:0;animation:q {D}s linear infinite}}@keyframes q{{0%{{opacity:0}}{p*.07:.2f}%{{opacity:1}}{p*.93:.2f}%{{opacity:1}}{p:.2f}%,100%{{opacity:0}}}}@media(prefers-reduced-motion:reduce){{.q{{animation:none}}.f{{opacity:1}}}}</style>'
    save("quote"+sfx,W,H,css+stars(W,H,140,((X,14,W-X,H-20),),dens=1.5)+meteors(W,H,140,2)+head("Thought of the day",W,M)+"".join(o))
ICON=dict(mail='<rect x="-11" y="-8" width="22" height="16" rx="2.5"/><path d="M-10.5-6.5 0 2l10.5-8.5"/>',
 web='<circle r="11"/><ellipse rx="4.8" ry="11"/><path d="M-11 0h22"/>',code='<path d="M-5-7l-7 7 7 7M5-7l7 7-7 7"/>')
def connect(sfx,W,M):
    w=W/4
    for i,(n,t,k) in enumerate((("c-email","Email","mail"),("c-linkedin","LinkedIn",None),("c-portfolio","Portfolio","web"),("c-github","GitHub","code"))):
        c=w/2;g=f'<g transform="translate({c} 34)" fill="none" stroke="{WARM}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICON[k]}</g>' if k else line(big,"in",19,c,41,WARM,0,.5)
        save(n+sfx,w,102,stars(w,102,150+i,((c-46,2,c+46,94),),dens=1.4)+f'<circle cx="{c}" cy="34" r="24" fill="#0c1c2b" stroke="{WARM}" stroke-opacity=".45"/>'+g+line(semi,t,20 if M else 15.5,c,82,"#fff7ea",0,.5))
def closing(sfx,W,M):
    """The ship sails off, dissolving upward into the sky."""
    im=cv2.imread("renders/closing.jpg")[960:];sc=1290
    if M:im=im[:,280:1010];sc=730
    H=round(W*im.shape[0]/sc);cv2.imwrite("t.jpg",im,[1,86])
    save("closing"+sfx,W,H,f'<defs><linearGradient id="u" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".45" stop-color="#fff"/></linearGradient><mask id="v"><rect width="{W}" height="{H}" fill="url(#u)"/></mask></defs><image mask="url(#v)" width="{W}" height="{H}" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64("t.jpg")}"/>'+stars(W,H,160,(),dens=1.4,y1=H*.5)+meteors(W,H,160,3,H*.45))
if __name__=="__main__":
    build()
    for f in("t.webp","t.jpg"):
        if os.path.exists(f):os.remove(f)
