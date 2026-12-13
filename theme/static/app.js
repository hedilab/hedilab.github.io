const hero=$('#home'),slides=[...hero.querySelectorAll('.slide')],dots=[...hero.querySelectorAll('.pager button')]
let current=0, paused=matchMedia('(prefers-reduced-motion: reduce)').matches, visible=true
function playback(){
 const stopped=paused||!visible||document.hidden||$('#links').classList.contains('open')
 document.body.classList.toggle('paused',stopped)
 $('#motion').setAttribute('aria-label',paused?'Play slideshow':'Pause slideshow')
}
function showSlide(n){
 current=(n+slides.length)%slides.length
 slides.forEach((slide,i)=>{
  slide.classList.toggle('active',i===current)
  slide.inert=i!==current
  dots[i].setAttribute('aria-current',i===current?'true':'false')
 })
 hero.style.setProperty('--mint',slides[current].style.getPropertyValue('--mint')||'#62f5e2')
 hero.style.setProperty('--duration',current?'9s':'6s')
}
dots.forEach((dot,i)=>{
 dot.onclick=()=>showSlide(i)
 dot.addEventListener('animationend',e=>{if(e.animationName==='elapsed'&&i===current)showSlide(i+1)})
})
$('#motion').onclick=()=>{paused=!paused;playback()}
hero.addEventListener('keydown',e=>{
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
  e.preventDefault()
  showSlide(current+(e.key==='ArrowRight'?1:-1))
  dots[current].focus({preventScroll:true})
 }
})
hero.addEventListener('focusin',e=>{if(e.target.matches('.cta:focus-visible')){paused=true;playback()}})
let start
hero.addEventListener('touchstart',e=>{start=e.touches[0]},{passive:true})
hero.addEventListener('touchend',e=>{
 if(!start)return
 const dx=e.changedTouches[0].clientX-start.clientX,dy=e.changedTouches[0].clientY-start.clientY
 if(Math.abs(dx)>48&&Math.abs(dx)>Math.abs(dy)*1.5)showSlide(current+(dx<0?1:-1))
 start=null
},{passive:true})
new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;playback()}).observe(hero)
document.addEventListener('visibilitychange',playback)
new MutationObserver(playback).observe($('#links'),{attributes:true,attributeFilter:['class']})
showSlide(0)
playback()
for(let i=0;i<35;i++){
 const y=2+Math.sin(i*.26)**2*(6+8*Math.cos(i*.73)**2)
 $('#wave').innerHTML+='<path d="M'+(i*3+1)+' '+(18-y)+'v'+(2*y)+'" stroke="currentColor" stroke-width="1.4" style="animation-delay:-'+i*.13+'s"/>'
}
const input=$('input'),type=$('select'),more=$('#more')
fetch('papers.json').then(r=>r.json()).then(data=>{
 data.sort((a,b)=>b.year-a.year)
 for(let cat of new Set(data.map(p=>p.category)))type.add(new Option(cat,cat))
 let limit=5
 function show(){
 const terms=input.value.toLowerCase().trim().split(/\s+/)
 const rows=data.filter(p=>(!type.value||type.value===p.category)&&terms.every(t=>Object.values(p).join(' ').toLowerCase().includes(t)))
 $('#results').replaceChildren()
 $('#count').textContent=rows.length?'Showing '+Math.min(limit,rows.length)+' of '+rows.length+' publications · * Corresponding author':'No matches. Try a different term or category.'
 for(const p of rows.slice(0,limit)){
 const art=document.createElement('article')
 function add(tag,s){const el=document.createElement(tag);el.textContent=s;art.append(el);return el}
 add('small',p.year+' · '+p.category)
 add('h3',p.title)
 add('p',p.authors)
 add('p',p.venue)
 if(p.source_url?.startsWith('https://'))add('a','View publication').href=p.source_url
 $('#results').append(art)
 }
 more.hidden=limit>=rows.length
 }
 input.oninput=type.onchange=()=>{limit=5;show()}
 more.onclick=()=>{limit+=10;show()}
 show()
}).catch(()=>{$('#count').textContent='Unable to load publications. Reload this page to try again.';more.hidden=true})
