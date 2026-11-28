#!/usr/bin/env python3
"""Deterministic, original web graphical abstracts. No publisher art or fabricated observations.
Original publisher figures are kept in a separate, permission-gated review pack.
"""
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'docs/assets/images/research'
W,H=1200,720
INK='#163345'; MUT='#4d6571'; TEAL='#087c77'; BLUE='#2b608c'; AMBER='#a56429'; PURPLE='#655a91'; LINE='#d6e1e3'; WHITE='#ffffff'; WASH='#f4f8f8'; MINT='#e8f5f1'; PALE='#edf3f8'

def text(x,y,s,size=24,color=INK,weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'
def lines(x,y,ss,size=24,color=INK,weight=400,anchor='start',dy=None):
    return ''.join(text(x,y+i*(dy or size*1.33),s,size,color,weight,anchor) for i,s in enumerate(ss))
def rect(x,y,w,h,fill=WHITE,stroke=LINE,r=14,sw=1.5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def circle(x,y,r,fill=WHITE,stroke=LINE,sw=2):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def path(d,color=TEAL,sw=3,fill='none',dash='',arrow=False):
    return f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'+(f' stroke-dasharray="{dash}"' if dash else '')+(' marker-end="url(#arr)"' if arrow else '')+'/>'
def ln(x,y,x2,y2,color=TEAL,sw=3,arrow=False):return path(f'M{x} {y} L{x2} {y2}',color,sw,arrow=arrow)
def icon(name,x,y,scale=1,color=TEAL):
    # Hand-authored vector symbols; icons represent concepts, not research apparatus.
    d={
      'robot':'M12 88 H88 M24 88 V75 H49 V88 M37 75 L37 53 L59 30 M59 30 L81 45 M81 45 L87 34 M81 45 L90 54 M59 30 L50 22',
      'person':'M50 34 A12 12 0 1 0 49.9 34 M27 84 V67 Q27 52 50 52 Q73 52 73 67 V84 M40 66 V86 M60 66 V86',
      'car':'M11 65 V47 L22 44 L33 25 H70 L82 44 L90 47 V65 H11 M22 44 H82 M29 65 V77 M72 65 V77 M20 54 H34 M66 54 H80 M39 25 L34 44 M63 25 L69 44',
      'headphones':'M20 50 V42 A30 30 0 0 1 80 42 V50 M20 48 H31 V75 H20 Z M69 48 H80 V75 H69 Z M28 78 Q50 89 72 78',
      'review':'M15 18 H85 V71 H42 L26 85 V71 H15 Z M29 34 H70 M29 46 H65 M29 58 H54',
      'shield':'M50 10 L85 25 V51 Q83 77 50 90 Q17 77 15 51 V25 Z M33 48 L46 61 L69 36',
      'dataset':'M15 25 Q50 8 85 25 V70 Q50 88 15 70 Z M15 25 Q50 43 85 25 M15 47 Q50 65 85 47',
      'model':'M22 25 H42 V45 H22 Z M58 55 H78 V75 H58 Z M58 25 H78 V45 H58 Z M42 35 H58 M32 45 V65 H58 M68 45 V55',
      'signal':'M8 52 H23 L31 30 L44 72 L55 17 L67 64 L76 52 H92',
      'clipboard':'M26 20 H74 V90 H26 Z M41 13 H59 V29 H41 Z M35 45 H65 M35 59 H65 M35 73 H58',
    }[name]
    body=path(d,color,4)
    if name=='robot': body+=circle(37,53,7,WHITE,color,4)+circle(59,30,7,WHITE,color,4)+circle(81,45,5,WHITE,color,3)
    return f'<g transform="translate({x} {y}) scale({scale})">{body}</g>'
def header(code,title,sub,accent=TEAL):
    return rect(0,0,W,H,WHITE,WHITE,0,0)+rect(0,0,13,H,accent,accent,0,0)+text(42,46,code,20,accent,700)+text(1158,46,'HEDI LAB  /  FEATURED RESEARCH',16,MUT,700,'end')+text(42,98,title,39,INK,700)+text(42,136,sub,23,MUT)+ln(42,155,1158,155,LINE,2)
def footer(source,scope):
    return ln(42,654,1158,654,LINE,2)+text(42,679,source,17,MUT,700)+text(42,702,scope,16,MUT)
def panel(x,y,w,h,label,accent=TEAL,fill=WASH):
    return rect(x,y,w,h,fill,LINE)+text(x+21,y+31,label,17,accent,700)
def banner(y,label,desc,accent=TEAL,fill=MINT):
    return rect(42,y,1116,65,fill,LINE,10)+text(61,y+26,label,19,accent,700)+text(61,y+50,desc,20,INK)
def save(name,title,desc,body,out=OUT):
    out.mkdir(parents=True,exist_ok=True)
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc><defs><marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto" viewBox="0 0 8 8"><path d="M0 0 L8 4 L0 8Z" fill="{TEAL}"/></marker></defs><g font-family="Arial, Helvetica, sans-serif">{body}</g></svg>'''
    (out/name).write_text(svg,encoding='utf-8')


# Source-of-truth values are transcribed from the supplied article tables, not digitized
# from raster artwork. The generator is deterministic and requires only Python stdlib.
HRC = [
    # Label, task, person, person × task, error, task-only, physiology-only, combined
    ('Mental demand',62.9,10.1,17.0,10.1,.662,.290,.707),
    ('NASA composite',52.6,17.2,20.5,9.7,.457,.250,.614),
    ('Temporal demand',49.5,11.7,28.4,10.4,.471,.250,.527),
    ('Effort',40.6,20.9,21.7,16.9,.399,.237,.576),
    ('Physical demand',36.3,17.1,30.6,16.0,.448,.255,.497),
    ('Frustration',29.8,18.8,31.5,19.9,.392,.143,.449),
    ('Arousal',23.7,21.1,21.7,33.4,.356,.146,.394),
    ('STAI',13.8,41.0,35.6,9.7,.103,.073,.224),
    ('Valence',10.1,21.0,27.5,41.4,.112,.053,.203),
    ('Dominance',9.8,28.0,30.8,31.4,.182,-.015,.212),
    ('Performance',9.7,15.6,46.7,28.0,.127,.054,.201),
]
TRF_PROFILE = [
    ('Dissociative',1.91,1.88),('Anxious',2.37,2.32),('Risky',1.64,2.01),
    ('Angry',1.75,1.81),('High-velocity',1.92,1.87),('Distress reduction',3.56,3.82),
    ('Patient',3.98,4.18),('Careful',4.39,4.50)
]

def ijhci():
    b=header('01  /  IJHCI · 2026','When ground truth is the bottleneck','52 participants  ·  10 task conditions  ·  11 self-report labels',TEAL)
    b+=panel(42,176,550,397,'A  /  WHERE DOES LABEL VARIANCE COME FROM?',TEAL,WHITE)
    b+=panel(609,176,549,397,'B  /  WHAT CAN CROSS-SUBJECT MODELS RECOVER?',TEAL,WHITE)
    colors=[TEAL,'#d7a044',BLUE,'#d6dee1']
    for x,lab,col in zip([61,151,251,402],['Task','Person','Person × task','Error'],colors):
        b+=rect(x,221,13,13,col,col,2,0)+text(x+19,233,lab,15,MUT,600)
    # Four representative profiles, deliberately selected to demonstrate distinct variance sources.
    selected=[HRC[i] for i in [0,7,8,10]]
    for i,row in enumerate(selected):
        name,*vals=row;y=262+i*69
        b+=text(62,y,name,20,INK,700)
        xx=62;total=sum(vals[:4]); widths=[510*v/total for v in vals[:4]]
        for j,(v,w,col) in enumerate(zip(vals[:4],widths,colors)):
            b+=rect(xx,y+10,w,27,col,col,0,0)+text(xx+w/2,y+30,f'{v:.1f}',15,WHITE if j in [0,2] else INK,700,'middle');xx+=w
    b+=text(62,554,'Four illustrative labels · % of estimated variance',16,MUT)
    # All eleven published Table 6 values. Lines connect models for the same label.
    x0,x1=790,1128;y0=268;step=23.2
    conv=lambda v:x0+(x1-x0)*v/.8
    for x,lab,col,solid in [(630,'Task only','#81949e',False),(830,'Task + physiology',TEAL,True)]:
        b+=circle(x+7,229,6,col if solid else WHITE,col,2)+text(x+18,235,lab,17,MUT,600)
    for v in [0,.2,.4,.6,.8]:
        x=conv(v);b+=ln(x,y0-13,x,y0+10*step+11,LINE,1)+text(x,532,f'{v:.1f}',15,MUT,400,'middle')
    for i,row in enumerate(HRC):
        name,*vals=row;y=y0+i*step
        b+=text(630,y+5,name,16,INK)+ln(conv(vals[4]),y,conv(vals[6]),y,'#b4c8c8',3)+circle(conv(vals[4]),y,5,WHITE,'#81949e',2)+circle(conv(vals[6]),y,5.5,TEAL,TEAL,1)
    b+=text(959,554,'LOSO Spearman ρ',16,MUT,600,'middle')
    b+=banner(585,'MEASUREMENT-AND-CONSTRUCT FIT','Label ordering ρₛ = .900 (physiology only), .982 (combined); mean Δρ = +.081.')
    b+=footer('Kim (2026) · IJHCI · DOI: 10.1080/10447318.2026.2732427','Replotted from Tables 3 & 6; Figures 4–5. Across-label ordering is not individual prediction accuracy.')
    save('ga-ijhci.svg','Self-report measurement and cross-subject prediction','Four selected variance profiles and all eleven task-only and task-plus-physiology prediction correlations from Tables 3 and 6. Task variance ranges 9.7 to 62.9 percent; the design-level constraint is not a formal prediction bound.',b)

def trf():
    b=header('02  /  TRF · 2027','Does your AV drive like you?','600 Korean drivers  ·  Eight MDSI dimensions  ·  RSA and structural modeling',BLUE)
    b+=panel(42,176,492,398,'A  /  SELF VS. DESIRED AV PROFILE',BLUE,WHITE)
    b+=circle(65,229,6,BLUE,BLUE)+text(79,235,'Self',18,MUT,600)+rect(166,222,14,14,'#bd7037','#bd7037',1,0)+text(187,235,'Desired AV',18,MUT,600)
    x0,x1=239,509; y0=271; dy=31
    conv=lambda v:x0+(x1-x0)*(v-1)/5
    for v in range(1,7):
        x=conv(v);b+=ln(x,252,x,508,LINE,1)+text(x,531,v,16,MUT,400,'middle')
    for i,(name,a,d) in enumerate(TRF_PROFILE):
        y=y0+i*dy;b+=text(62,y+5,name,17,INK,600)+ln(conv(a),y-4,conv(d),y+4,'#aabdc5',2)+circle(conv(a),y-4,5.5,BLUE,BLUE,1)+rect(conv(d)-5.5,y-1,11,11,'#bd7037','#bd7037',1,0)
    b+=text(374,555,'Mean rating (1–6)',16,MUT,600,'middle')
    b+=panel(551,176,607,398,'B  /  DISTINCT RISK AND TRUST PATHS',BLUE,WHITE)
    def node(x,y,w,h,ss,fill,col):
        return rect(x,y,w,h,fill,col,9,1.5)+lines(x+w/2,y+h/2-((len(ss)-1)*11)+6,ss,18,col,700,'middle',22)
    def ar(x,y,x2,y2,col,sw=2.8,dash=''):
        # Explicit arrowhead with the same color for both SVG and PNG rendering.
        import math
        ang=math.atan2(y2-y,x2-x); a=10;w=4.5
        p1=(x2-a*math.cos(ang)+w*math.sin(ang),y2-a*math.sin(ang)-w*math.cos(ang))
        p2=(x2-a*math.cos(ang)-w*math.sin(ang),y2-a*math.sin(ang)+w*math.cos(ang))
        return path(f'M{x} {y} L{x2} {y2}',col,sw,dash=dash)+f'<polygon points="{x2},{y2} {p1[0]},{p1[1]} {p2[0]},{p2[1]}" fill="{col}"/>'
    risk='#a34d39';trust=TEAL
    b+=node(573,254,174,62,['Style','discrepancy'],PALE,BLUE)
    b+=node(830,239,139,52,['Perceived risk'],'#fff2ed',risk)
    b+=node(830,382,139,52,['Trust'],MINT,trust)
    b+=node(1013,305,123,70,['Behavioral','intention'],PALE,BLUE)
    b+=ar(747,272,830,265,risk)+text(786,253,'+.147',17,risk,700,'middle')
    b+=ar(747,310,830,396,'#8d9aa2',2,'6 5')+text(780,347,'+.025',16,MUT,700,'middle')
    b+=ar(969,265,1013,319,risk)+text(1013,269,'−.040',16,risk,700,'middle')
    b+=ar(969,403,1013,361,trust)+text(1028,422,'+.227',16,trust,700,'middle')
    b+=node(573,413,174,61,['Usefulness /','ease of use'],WASH,BLUE)+ar(747,439,830,416,trust)+text(788,453,'+ / +',15,trust,700,'middle')
    b+=text(573,497,'Discrepancy → trust: equivalent within ±.10',18,MUT,600)+text(573,521,'Risk-related indirect effect: small, model-dependent.',18,INK)+text(573,548,'Selected standardized paths; covariates omitted.',16,MUT)
    b+=banner(585,'DESIGN IMPLICATION','Elicit desired AV styles; evaluate personalization within validated safety limits.',BLUE,PALE)
    b+=footer('Rhiu & Kim (2027) · TRF 124, 103873 · DOI: 10.1016/j.trf.2026.103873','Replotted Table 6 and selected Table 8 paths (Fig. 5). Survey associations, not causal effects.')
    save('ga-trf.svg','Driving-style discrepancy and AV acceptance','Observed mean ratings on all eight MDSI dimensions and selected standardized path coefficients from the published composite model. The discrepancy-risk coefficient is .147 and the discrepancy-trust coefficient .025 is equivalent within ±.10. Cross-sectional survey, not causal effects.',b)

def jrcs():
    b=header('03  /  JRCS · 2023','Mapping user experience in reviews','Wireless earbuds  ·  Online customer feedback  ·  Unsupervised UX categorization',TEAL)
    b+=panel(42,176,359,398,'A  /  FROM TEXT TO UX MAPS',TEAL,WHITE)
    b+=icon('headphones',64,226,.82,BLUE)+icon('review',166,226,.82,TEAL)+text(64,350,'10,482',49,TEAL,700)+text(64,381,'Reviews analyzed',23,INK,700)
    b+=text(64,409,'Best Buy · 10,913 collected',18,MUT)+ln(64,428,377,428,LINE,2)
    b+=text(64,460,'Text preprocessing + TF–IDF',19,INK,700)+text(64,488,'SOM: 27 × 37 grid',20,TEAL,700)+text(64,516,'Interpret clusters by context',19,INK)+text(64,544,'Rating groups analyzed separately',16,MUT)
    b+=panel(418,176,740,398,'B  /  POSITIVE AND NEGATIVE EXPERIENCE',TEAL,WHITE)
    pos=6748;neg=3734;total=pos+neg;xx=440;ww=696;yy=229;pw=ww*pos/total
    b+=rect(xx,yy,pw,32,TEAL,TEAL,0,0)+rect(xx+pw,yy,ww-pw,32,BLUE,BLUE,0,0)
    b+=text(xx+pw/2,yy+22,'64.4%',19,WHITE,700,'middle')+text(xx+pw+(ww-pw)/2,yy+22,'35.6%',19,WHITE,700,'middle')
    for x,lab,rev,n,cluster,count,tags_,col,fill in [
        (440,'POSITIVE · 4–5 STARS','6,748','21','C10','452',['Sound · function','Price · control'],TEAL,MINT),
        (797,'NEGATIVE · 1–3 STARS','3,734','17','C9','334',['Sound · function','Button'],BLUE,PALE)]:
        b+=rect(x,277,339,241,fill,LINE,12)+text(x+17,306,lab,17,col,700)+text(x+17,348,rev,39,col,700)+text(x+17,375,'reviews',18,MUT)+text(x+190,348,n,39,col,700)+text(x+190,375,'UX types',18,MUT)
        b+=ln(x+17,391,x+322,391,LINE,2)+text(x+17,422,f'Largest cluster: {cluster}',20,INK,700)+text(x+322,422,count+' reviews',18,col,700,'end')+lines(x+17,451,tags_,19,INK,dy=25)
    b+=text(440,550,'Observed SOM group counts and selected cluster keywords (Table 2).',17,MUT)
    b+=banner(585,'DESIGN INSIGHT','Sound, connectivity, control and context of use provide actionable UX evidence.')
    b+=footer('Son & Kim (2023) · JRCS 71, 103210 · DOI: 10.1016/j.jretconser.2022.103210','Replot of review totals (Fig. 2) and selected cluster summaries (Table 2); not a reconstructed SOM.')
    save('ga-jrcs.svg','Positive and negative experience maps','10,482 reviews divided into 6,748 positive and 3,734 negative reviews; 21 and 17 reported UX types; largest clusters C10 with 452 and C9 with 334 reviews. Original replot of published totals; no simulated SOM.',b)

def kbs():
    b=header('04  /  KBS · ACCEPTED','Screen distillation data before training','Detect inconsistency with a claimed generation recipe, without the teacher',PURPLE)
    b+=panel(42,176,515,398,'A  /  CORPUS-LEVEL SCREEN',PURPLE,WHITE)
    for i,(a,sub) in enumerate([('Candidate + null corpus','Use claimed base model and prompts'),('Zero-probe gradients','Reader model; no student training'),('Remove benign directions','Compare split-half gradient directions'),('Recipe-consistency decision','Flag for further investigation')]):
        y=217+i*80;b+=rect(63,y,473,60,MINT if i==3 else WASH,LINE,8)+circle(89,y+30,14,PURPLE,PURPLE,0)+text(89,y+36,i+1,16,WHITE,700,'middle')+text(113,y+25,a,22,INK,700)+text(113,y+47,sub,17,MUT)
        if i<3:b+=ln(300,y+60,300,y+79,PURPLE,2)
    b+=text(64,554,'Separation margin (15 corpora): .013 → .577',18,PURPLE,700)
    b+=panel(574,176,584,398,'B  /  FIXED-PROCEDURE VALIDATION',PURPLE,WHITE)
    b+=text(596,241,'33',45,PURPLE,700)+text(674,226,'Newly generated corpora',22,INK,700)+text(674,249,'18 conformant · 15 violating',18,MUT)
    x0,x1=600,1132;conv=lambda v:x0+(x1-x0)*(v+.1)/1.1
    for v in [0,.25,.5,.75,1]:
        x=conv(v);b+=ln(x,290,x,462,LINE,1)+text(x,484,f'{v:g}',16,MUT,400,'middle')
    xx=conv(.5);b+=path(f'M{xx} 290 V462','#a56429',2,dash='5 5')+text(xx,284,'Threshold .5',15,AMBER,700,'middle')
    for y,label,low,high,col in [(326,'Conformant (18)',-.027,.292,TEAL),(410,'Violating (15)',.743,.971,PURPLE)]:
        b+=text(596,y-17,label,19,INK,700)+ln(conv(low),y,conv(high),y,col,7)+circle(conv(low),y,5,col,col,1)+circle(conv(high),y,5,col,col,1)+text(conv(low),y+25,f'{low:.3f}',15,MUT,600,'middle')+text(conv(high),y+25,f'{high:.3f}',15,MUT,600,'middle')
    b+=text(865,508,'Projected consistency score · observed range',16,MUT,600,'middle')+text(596,548,'0 observed errors on this panel; not a general error-rate estimate.',17,INK,700)
    b+=banner(585,'BOUNDARY OF EVIDENCE','23/24 trait × model cases detected; benign deviations can flag and poison can be missed.',AMBER,'#fff4e7')
    b+=footer('Kim & Choo · Knowledge-Based Systems (author-confirmed acceptance) · SSRN 7662075','Original workflow from Fig. 1; aggregate margin (Sec. 5.3) and validation ranges (Table 5).')
    save('ga-kbs.svg','Pre-training recipe-consistency screen','Four-step pre-training corpus-level method. Confirmatory panel 18 conformant corpora with observed score range -0.027 to 0.292 and 15 violating corpora 0.743 to 0.971, no observed errors at threshold .5. Results are from SSRN preprint; no universal safety guarantee.',b)

if __name__=='__main__':
    ijhci();trf();jrcs();kbs()
