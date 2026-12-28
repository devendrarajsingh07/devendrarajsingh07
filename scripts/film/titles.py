"""Outlined type, and the opening title card set over the footage."""
import base64
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
P="fonts/archivo-latin-standard-normal.woff2"
def font(wg,wd):return inst(TTFont(P),{"wght":wg,"wdth":wd})
def glyphs(f,t,size,track=0):
    gs,cm,s=f.getGlyphSet(),f.getBestCmap(),size/f["head"].unitsPerEm;x=0;o=[]
    for ch in t:
        g=cm[ord(ch)];p=SVGPathPen(gs,ntos=lambda v:f"{v:.1f}".rstrip("0").rstrip("."));gs[g].draw(TransformPen(p,(s,0,0,-s,0,0)))
        o.append((x,p.getCommands()));x+=gs[g].width*s+track
    return o,x-track
def line(f,t,size,x,y,fill,track=0,anchor=0):
    g,w=glyphs(f,t,size,track);x-=w*anchor
    return f'<g fill="{fill}">'+"".join(f'<path transform="translate({x+a:.1f} {y})" d="{d}"/>' for a,d in g if d)+"</g>"
b64=lambda p:base64.b64encode(open(p,"rb").read()).decode()
big,mid,reg,semi=font(640,125),font(480,112),font(400,105),font(620,105)
ROLE,TAGLINE="AI/ML & Full-Stack Developer","I build AI systems that show their sources"
def title_card(src,mime,still=False):
    W,H=1280,536;L=[];i=0
    for t,y in (("DEVENDRA",146),("RAJ SINGH",232)):
        g,w=glyphs(big,t,84,5)
        for k,(x,d) in enumerate(g):
            if d:
                L.append(f'<g transform="translate({70+x:.1f} {y})"><path class="l" style="animation-delay:{1.5+i*.055:.2f}s;--d:{(k-3.5)*13:.0f}px" d="{d}"/></g>');i+=1
    sub=line(font(600,115),ROLE,30,72,284,"#ffd3a6",.2)+line(mid,TAGLINE,22,72,320,"#f3dcc2",.2)
    css="" if still else """<style>
.l{animation:in 1.7s cubic-bezier(.16,.8,.24,1) backwards}
.s{animation:fade 1.6s ease-out 3.1s backwards}
.t{animation:up 2.6s cubic-bezier(.7,0,.2,1) .2s both}.b{animation:down 2.6s cubic-bezier(.7,0,.2,1) .2s both}
@keyframes in{from{opacity:0;transform:translateX(var(--d))}}
@keyframes fade{from{opacity:0}}
@keyframes up{from{transform:none}to{transform:translateY(-271px)}}
@keyframes down{from{transform:none}to{transform:translateY(271px)}}
@media(prefers-reduced-motion:reduce){.l,.s{animation:none}.t,.b{display:none}}
</style>"""
    bars="" if still else f'<rect class="t" width="{W}" height="269"/><rect class="b" y="267" width="{W}" height="269"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Devendra Raj Singh, AI/ML and Full-Stack Developer. I build AI systems that show their sources.">{css}<rect width="{W}" height="{H}" fill="#0b1c2c"/><image width="{W}" height="{H}" href="data:{mime};base64,{b64(src)}"/><g fill="#fff7ea">{"".join(L)}</g><g class="s">{sub}</g>{bars}</svg>')
