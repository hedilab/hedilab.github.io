#!/usr/bin/env python3
"""Deterministic SVG generation for the HEDI website. Published aggregates only; no simulated results."""
from pathlib import Path
from html import escape
D=Path(__file__).resolve().parent/'docs/assets/images/research';D.mkdir(parents=True,exist_ok=True)
N='#16384a';T='#14786f';M='#526c78';L='#dce8e7';P='#eff6f5';W='#ffffff';O='#b87836';B='#e6eef3'
def tx(x,y,t,s=22,fill=N,bold=False,anchor='start'):
 return f'<text x="{x}" y="{y}" font-size="{s}" fill="{fill}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(t)}</text>'
def multiline(x,y,lines,s=22,fill=N,bold=False,anchor='start',dy=None):
 return ''.join(tx(x,y+i*(dy or s*1.35),t,s,fill,bold,anchor) for i,t in enumerate(lines))
def rect(x,y,w,h,fill=W,stroke=L,r=15):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
def line(x1,y1,x2,y2,stroke=T,width=3,arrow=False):return f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"'+(' marker-end="url(#arrow)"' if arrow else '')+'/>'
def svg(name,w,h,title,desc,body):
 out=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc><defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10Z" fill="{T}"/></marker></defs><rect width="{w}" height="{h}" fill="white"/><g font-family="Arial, Helvetica, sans-serif">{body}</g></svg>'''
 (D/name).write_text(out,encoding='utf8')
def top(k,title,sub,w=960):return tx(34,42,k,17,T,True)+tx(34,82,title,31,N,True)+tx(34,113,sub,19,M)+line(34,134,w-34,134,L,2)
def footer(w,y,source):return line(34,y,w-34,y,L,2)+tx(34,y+26,source,15,M)
def card(x,y,w,h,n,title,lines,fill=P):
 return rect(x,y,w,h,fill)+tx(x+20,y+31,n,15,T,True)+multiline(x+20,y+69,title,24,N,True,dy=28)+multiline(x+20,y+69+28*len(title)+14,lines,19,M,dy=29)
# 6. Replot of eight reported reliability coefficients, not original artwork.
w=960;h=670
b=top('ADDITIONAL EVIDENCE / MOBILITY UX','Measuring Korean driving styles','Internal consistency of the revised 33-item, eight-factor MDSI-K')
labels=['Dissociative','Anxious','Risky','Angry','High-velocity','Distress reduction','Patient','Careful']
vals=[.773,.786,.860,.794,.743,.713,.769,.777]
x0=315;dx=520;yt=174;dy=48
for tick in [0,.25,.5,.75,1]:
 x=x0+dx*tick;b+=line(x,yt-15,x,yt+8*dy-5,L,1)+tx(x,yt+8*dy+20,f'{tick:.2f}',16,M,anchor='middle')
for i,(lab,val) in enumerate(zip(labels,vals)):
 y=yt+i*dy;b+=tx(34,y+22,lab,20,N)+rect(x0,y,dx*val,27,T if i!=2 else N,T if i!=2 else N,4)+tx(x0+dx*val+12,y+21,f'{val:.3f}',18,N,True)
b+=line(x0+dx*.7,yt-15,x0+dx*.7,yt+8*dy-5,O,2)+tx(x0+dx*.7,yt-22,'α = .70',16,O,True,'middle')
b+=tx(575,yt+8*dy+50,'Cronbach’s alpha',19,N,True,'middle')
b+=footer(w,627,'Rhiu & Kim • Heliyon 11 (2025), e42344 • Replotted values from Table 4')
svg('mdsi-reliability.svg',w,h,'Reliability of the Korean MDSI','Cronbach alpha for eight revised factors from Table 4, range 0.713 to 0.860.',b)
# v0.5: Four non-overlapping featured research themes, four selected article identities.
w=1200;h=515
b=top('HEDI LAB / RESEARCH FRAMEWORK','Understanding humans. Advancing intelligence.','Complementary measurement, design and computational research contributions.',w)
for i,(n,t,ls) in enumerate([('01',['Human–robot','interaction'],['User-state modeling','Measurement properties','Collaborative systems']),('02',['Autonomous','driving'],['Driver–AV congruence','Risk perception','Technology acceptance']),('03',['Data-driven','user experience'],['Customer feedback','UX categorization','Product design']),('04',['AI safety &','trustworthy ML'],['Subliminal learning','Distillation data','Pre-training screening'])]):
 x=34+i*294;b+=card(x,163,250,244,n,t,ls,P if i%2 else B)
b+=rect(34,422,1132,42,P)+tx(600,449,'Human-centered measurement  •  Data-driven design  •  Trustworthy AI',20,N,True,'middle')
b+=footer(w,478,'Research positioning overview • Not a single empirical study or mandatory pipeline')
svg('framework-v05.svg',w,h,'HEDI Lab four research areas','Four complementary areas: human-robot interaction, autonomous driving, data-driven user experience, AI safety and trustworthy machine learning.',b)
# v0.7: all four source-verified featured graphical abstracts.
from featured_figures import ijhci, trf, jrcs, kbs
ijhci(); trf(); jrcs(); kbs()
