#!/usr/bin/env python3
"""Editable vector identity; regenerate SVGs with standard library. Optional PNGs: --png (CairoSVG)."""
from pathlib import Path
import argparse,json,html
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'docs/assets/brand';OUT.mkdir(parents=True,exist_ok=True)
BRAND=json.loads((ROOT/'content/brand.json').read_text())
P=BRAND['palette'];N=P['navy'];T=P['teal'];M=P['mint'];W=P['white']
ids=[x['id'] for x in BRAND['candidates']];assert BRAND['active'] in ids

def mark(name, primary=N,accent=T):
 if name=='experience-bridge':
  return f'''<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M27 48V81M27 48Q27 40 35 40H46" stroke="{primary}" stroke-width="10"/><path d="M27 58H58Q73 58 73 44V20M73 44V81" stroke="{accent}" stroke-width="8"/></g><circle cx="27" cy="22" r="10" fill="{primary}"/><g fill="{accent}"><circle cx="73" cy="20" r="9"/><circle cx="73" cy="81" r="9"/><circle cx="49" cy="58" r="6"/></g>'''
 if name=='converging-signals':
  return f'''<g fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="8"><path d="M37 16H24Q15 16 15 25V75Q15 84 24 84H37M23 28L50 50L23 72" stroke="{primary}"/><path d="M63 16H76Q85 16 85 25V75Q85 84 76 84H63M77 28L50 50L77 72" stroke="{accent}"/></g><circle cx="50" cy="50" r="10" fill="{primary}"/><circle cx="50" cy="50" r="4" fill="{accent}"/>'''
 if name=='hedi-monogram':
  return f'''<g fill="none" stroke-linecap="square" stroke-width="11"><path d="M15 23V77M46 23V77M15 50H46" stroke="{primary}"/><path d="M72 23H85M78.5 23V77M72 77H85" stroke="{accent}"/></g><path d="M46 50H78.5" stroke="{accent}" stroke-width="6" stroke-linecap="round"/><circle cx="61" cy="50" r="5.5" fill="{primary}"/>'''
 raise ValueError(name)

def svg(w,h,inner,title):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{html.escape(title)}</title>{inner}</svg>\n'
def write(name,w,h,inner,title): (OUT/name).write_text(svg(w,h,inner,title),encoding='utf-8')
for name in ids:
 write(name+'-mark.svg',100,100,mark(name),name+' symbol')
 write(name+'-dark.svg',100,100,mark(name,W,M),name+' reversed symbol')
 write(name+'-mono.svg',100,100,mark(name,N,N),name+' monochrome symbol')
 write(name+'-lockup.svg',620,116,f'<g transform="translate(8,8)">{mark(name)}</g><g font-family="Arial,Helvetica,sans-serif"><text x="126" y="55" fill="{N}" font-weight="700" font-size="39" letter-spacing="-1.7">HEDI<tspan fill="{T}"> Lab</tspan></text><text x="128" y="83" font-size="15" fill="#48606B">Human Experience &amp; Data Intelligence Laboratory</text></g>',name+' horizontal lockup')
 active=BRAND['active']
# Favicon has a white backing for light/dark browser chrome.
(ROOT/'docs/assets/favicon.svg').write_text(svg(100,100,f'<rect width="100" height="100" rx="21" fill="#fff"/><g transform="translate(5,5) scale(.9)">{mark(active)}</g>','HEDI Lab favicon'),encoding='utf-8')
# Hero SVG: conceptual, not a plot or experimental data.
icons={
 'robot':'<rect x="-15" y="-12" width="30" height="23" rx="5"/><path d="M-8 -12v-5h16v5M-21 -4h6M15 -4h6M-7 3h14"/><circle cx="-6" cy="-4" r="1.7" fill="currentColor"/><circle cx="6" cy="-4" r="1.7" fill="currentColor"/>',
 'car':'<path d="M-17 5v-6l5-11h24l5 11v6zM-17 5v7h6v-7M17 5v7h-6v-7M-12 -3h24"/><circle cx="-10" cy="1" r="1.5" fill="currentColor"/><circle cx="10" cy="1" r="1.5" fill="currentColor"/>',
 'text':'<rect x="-16" y="-13" width="32" height="23" rx="3"/><path d="M-5 10l-7 6v-6M-10 -5h20M-10 1h13"/>',
 'shield':'<path d="M0-17c6 4 12 5 16 6v10c0 10-7 16-16 20-9-4-16-10-16-20v-10c4-1 10-2 16-6zM-7 0l5 5 10-11"/>'
}
hero=['<defs><pattern id="g" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#80BAAD" opacity=".19"/></pattern></defs><rect width="520" height="368" rx="12" fill="url(#g)"/>']
hero+=['<g fill="none" stroke="#65AFA3" stroke-width="1.3" opacity=".55"><circle cx="260" cy="184" r="93"/><circle cx="260" cy="184" r="119" stroke-dasharray="3 9"/><path d="M260 184L119 83M260 184L401 83M260 184L119 285M260 184L401 285"/></g>']
for x,y,name,heading,sub in [(119,83,'robot','Human–robot','Interaction'),(401,83,'car','Autonomous','Driving'),(119,285,'text','Data-driven','UX'),(401,285,'shield','AI safety','Trustworthy ML')]:
 hero.append(f'<g transform="translate({x},{y})"><circle r="35" fill="#173E4B" stroke="#79C8B5" stroke-width="1.5"/><g color="#BCEADC" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round">{icons[name]}</g><text y="48" text-anchor="middle" fill="#FFFFFF" font-family="Arial,sans-serif" font-size="15" font-weight="700">{heading}</text><text y="66" text-anchor="middle" fill="#B7D5D4" font-family="Arial,sans-serif" font-size="13">{sub}</text></g>')
hero.append(f'<circle cx="260" cy="184" r="66" fill="#112D3C" stroke="#A7E0CD" stroke-width="1.5"/><g transform="translate(216,140) scale(.88)">{mark(active,W,M)}</g>')
write('hero-network.svg',520,368,''.join(hero),'Four research areas connected by human experience and data intelligence; conceptual artwork')
# Social card PNG uses deterministic rendered source. A site URL is not embedded.
write('social-card.svg',1200,630,f'''<rect width="1200" height="630" fill="{N}"/><rect x="0" y="0" width="16" height="630" fill="{M}"/><g transform="translate(65,52) scale(.88)">{mark(active,W,M)}</g><g font-family="Arial,Helvetica,sans-serif"><text x="170" y="102" font-weight="bold" font-size="35" fill="#fff">HEDI<tspan fill="{M}"> Lab</tspan></text><text x="170" y="131" fill="#C6DEDB" font-size="16">DONGDUK WOMEN’S UNIVERSITY</text><text x="66" y="255" fill="#fff" font-size="68" font-weight="bold" letter-spacing="-2">Human Experience</text><text x="66" y="333" fill="#fff" font-size="53" font-weight="bold" letter-spacing="-1.5">&amp; Data Intelligence Laboratory</text><text x="68" y="408" fill="{M}" font-size="29">Understanding humans. Advancing intelligence.</text><path d="M68 463H1130" stroke="#527A80"/><text x="68" y="518" fill="#E1F0EF" font-size="24">Human factors · Data science · Trustworthy AI</text><text x="68" y="565" fill="#B7D5D4" font-size="20">HCI Science Major · Seoul, Republic of Korea</text></g><g opacity=".23" transform="translate(925,34) scale(2.1)">{mark(active,W,M)}</g>''','HEDI Lab social sharing card')
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--png',action='store_true');args=parser.parse_args()
 if args.png:
  import cairosvg
  cairosvg.svg2png(url=str(OUT/'social-card.svg'),write_to=str(OUT/'social-card.png'))
  cairosvg.svg2png(url=str(ROOT/'docs/assets/favicon.svg'),write_to=str(ROOT/'docs/assets/favicon.png'),output_width=32,output_height=32)
  for name in ids:
   cairosvg.svg2png(url=str(OUT/(name+'-lockup.svg')),write_to=str(OUT/(name+'-lockup.png')),output_width=1240,output_height=232)
 print('Brand vectors generated:',BRAND['active'])
