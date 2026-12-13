const $=s=>document.querySelector(s)
function menu(open){$('#links').classList.toggle('open',open);$('#menu').setAttribute('aria-expanded',open)}
$('#menu').onclick=()=>menu(!$('#links').classList.contains('open'))
$('nav').onclick=()=>menu(false)
document.onkeydown=e=>{if(e.key==='Escape')menu(false)}
