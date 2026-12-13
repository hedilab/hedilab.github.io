const sample = document.querySelector('.sample');
if (sample) {
  const bars = sample.querySelectorAll('.strips button');
  function activate(bar) {
    if (bar.getAttribute('aria-pressed') === 'true') return;
    bars.forEach(b => b.setAttribute('aria-pressed', String(b === bar)));
    sample.querySelector('.readout b').textContent = bar.dataset.label;
    sample.querySelector('.readout span').textContent = bar.dataset.a + ' → ' + bar.dataset.b;
  }
  bars.forEach(bar => {
    for (const action of ['focus', 'click', 'pointerenter']) bar.addEventListener(action, () => activate(bar));
  });
}
const sheet = document.createElement('dialog');
sheet.className = 'sheet';
sheet.innerHTML = '<form method="dialog"><button autofocus>Close ×</button></form>';
document.body.append(sheet);
sheet.addEventListener('close', () => sheet.querySelector('.plate')?.remove());
sheet.addEventListener('click', event => { if (event.target === sheet) sheet.close(); });
document.querySelectorAll('.enlarge').forEach(btn => {
  const plate = btn.closest('figure').querySelector('.plate');
  btn.addEventListener('click', () => {
    sheet.setAttribute('aria-label', plate.querySelector('.headline').textContent);
    sheet.append(plate.cloneNode(true));
    sheet.showModal();
    sheet.scrollTop = 0;
  });
});
