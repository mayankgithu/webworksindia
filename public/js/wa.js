/* WhatsApp API page: product tour tabs and the Meta cost calculator. */
(() => {
  const tour = document.querySelector('[data-tour]');
  if (tour) {
    const tabs = [...tour.querySelectorAll('.tr-tab')];
    const show = (t, focus) => {
      tabs.forEach(b => { const on = b === t; b.classList.toggle('on', on); b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; document.getElementById('tr-' + b.dataset.tab).classList.toggle('on', on); });
      if (focus) t.focus();
      t.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });
    };
    tabs.forEach((b, i) => {
      b.tabIndex = i ? -1 : 0;
      b.addEventListener('click', () => show(b));
      b.addEventListener('keydown', e => {
        const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (d) { e.preventDefault(); show(tabs[(i + d + tabs.length) % tabs.length], true); }
      });
    });
  }

  const calc = document.querySelector('[data-calc]');
  if (calc) {
    const inr = n => '₹' + Math.round(n).toLocaleString('en-IN');
    const num = n => Number(n).toLocaleString('en-IN');
    const inputs = [...calc.querySelectorAll('input[type=range]')];
    const run = () => {
      let meta = 0;
      inputs.forEach(r => {
        meta += r.value * r.dataset.rate;
        calc.querySelector(`[data-o="${r.dataset.r}"]`).textContent = num(r.value);
        r.style.setProperty('--fill', (r.value - r.min) / (r.max - r.min) * 100 + '%');
      });
      const gst = meta * 0.18;
      calc.querySelector('[data-t="meta"]').textContent = inr(meta);
      calc.querySelector('[data-t="gst"]').textContent = inr(gst);
      calc.querySelector('[data-t="total"]').textContent = inr(meta + gst);
    };
    inputs.forEach(r => r.addEventListener('input', run));
    run();
  }
})();
