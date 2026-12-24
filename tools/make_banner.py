import json, math, sys
root=sys.argv[1]
d=json.load(open(root+"/results/curry_ratio_v0.56.json"))
W,H=1600,520; cx,cy=1130,260
def lerp(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
GOLD,(MID),(LOW)=(246,200,95),(120,190,200),(232,84,110)
def col(c):
    t=min(max((c-0.15)/0.7,0),1)
    r=lerp(LOW,MID,t*2) if t<.5 else lerp(MID,GOLD,(t-.5)*2)
    return "#%02x%02x%02x"%tuple(int(x) for x in r)
GA=math.pi*(3-5**.5)
def pos(i,c,n,rmax,sx=1.75,sy=0.92):
    a=i*GA*1.0+0.6
    r=38+(1-c)*rmax
    return cx+math.cos(a)*r*sx, cy+math.sin(a)*r*sy
o=[]
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
o.append('''<defs>
<radialGradient id="bg" cx="70%" cy="50%" r="80%"><stop offset="0" stop-color="#16203a"/><stop offset="0.55" stop-color="#0c1224"/><stop offset="1" stop-color="#070b16"/></radialGradient>
<radialGradient id="sun" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff6d8"/><stop offset="0.25" stop-color="#f6c85f"/><stop offset="0.6" stop-color="#f6c85f" stop-opacity="0.25"/><stop offset="1" stop-color="#f6c85f" stop-opacity="0"/></radialGradient>
<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#070b16"/><stop offset="0.32" stop-color="#070b16" stop-opacity="0.92"/><stop offset="0.6" stop-color="#070b16" stop-opacity="0"/></linearGradient>
</defs>''')
o.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
# orbit rings at ratio 0.8, 0.6, 0.4, 0.2
for c in (0.8,0.6,0.4,0.2):
    r=38+(1-c)*250
    o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{r*1.75:.1f}" ry="{r*0.92:.1f}" fill="none" stroke="#8fa3c8" stroke-opacity="0.10" stroke-width="1"/>')
det=sorted(d["detail"],key=lambda s:s["id"])
for i,s in enumerate(det):
    x,y=pos(i*7+3,s["curry"],len(det),250)
    r=0.7+math.sqrt(max(s["claim"],0))*0.11
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{col(s["curry"])}" fill-opacity="0.55"/>')
sec=sorted(d["sectors"],key=lambda s:s["id"])
pts=[]
for i,s in enumerate(sec):
    x,y=pos(i,s["curry"],len(sec),250); pts.append((x,y,s))
for x,y,s in pts:
    ret=s["claim"]-s["not_returned"]
    w=0.4+math.sqrt(max(ret,0))*0.05
    mx,my=(x+cx)/2+(y-cy)*0.18,(y+cy)/2-(x-cx)*0.10
    o.append(f'<path d="M{x:.1f},{y:.1f} Q{mx:.1f},{my:.1f} {cx},{cy}" fill="none" stroke="{col(s["curry"])}" stroke-opacity="0.22" stroke-width="{w:.2f}"/>')
o.append(f'<circle cx="{cx}" cy="{cy}" r="120" fill="url(#sun)"/>')
for x,y,s in pts:
    r=2.2+math.sqrt(s["claim"])*0.26
    c=col(s["curry"])
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*2.2:.1f}" fill="{c}" fill-opacity="0.10"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c}" fill-opacity="0.95"/>')
o.append(f'<circle cx="{cx}" cy="{cy}" r="15" fill="#fff6d8"/>')
o.append(f'<rect width="{W}" height="{H}" fill="url(#fade)"/>')
F='font-family="Inter Display, Inter, Helvetica, Arial, sans-serif"'
o.append(f'<text x="80" y="232" {F} font-size="84" font-weight="700" fill="#f4f1e8" letter-spacing="-2">Curry Economics</text>')
o.append(f'<text x="84" y="290" {F} font-size="31" font-weight="500" fill="#f6c85f">Human-first economics</text>')
o.append(f'<text x="84" y="338" {F} font-size="21" font-weight="400" fill="#aab6d0">A map of the US economy by how much value</text>')
o.append(f'<text x="84" y="368" {F} font-size="21" font-weight="400" fill="#aab6d0">each sector returns to people</text>')
o.append('</svg>')
open(root+"/assets/curry-economics-banner.svg","w").write("\n".join(o))
# logo mark: a C-shaped return arc ending in an arrow that points back to the centre (people)
def logo(bg):
    s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256">']
    if bg: s.append('<rect width="256" height="256" rx="56" fill="#0c1224"/>')
    # arc from 45deg (upper right) counter-clockwise round to lower right, radius 78
    R=78; a0,a1=math.radians(-50),math.radians(50)
    x0,y0=128+R*math.cos(a0),128+R*math.sin(a0); x1,y1=128+R*math.cos(a1),128+R*math.sin(a1)
    s.append(f'<path d="M{x0:.1f},{y0:.1f} A{R},{R} 0 1 0 {x1:.1f},{y1:.1f}" fill="none" stroke="#f6c85f" stroke-width="24" stroke-linecap="round"/>')
    s.append('<circle cx="128" cy="128" r="26" fill="#fff6d8"/>')
    s.append('</svg>'); return "\n".join(s)
open(root+"/assets/curry-economics-logo.svg","w").write(logo(True))
import cairosvg
cairosvg.svg2png(url=root+"/assets/curry-economics-banner.svg",write_to=root+"/assets/curry-economics-banner.png",output_width=1600)
cairosvg.svg2png(url=root+"/assets/curry-economics-logo.svg",write_to=root+"/assets/curry-economics-logo.png",output_width=512)
