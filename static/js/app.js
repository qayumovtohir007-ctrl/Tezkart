const root = document.body;
const savedTheme = localStorage.getItem('tez_theme');
if(savedTheme === 'dark') root.classList.add('dark');
document.querySelectorAll('[data-theme-toggle]').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    root.classList.toggle('dark');
    localStorage.setItem('tez_theme', root.classList.contains('dark') ? 'dark' : 'light');
  });
});
document.querySelectorAll('[data-mobile]').forEach(btn=>{
  btn.addEventListener('click', ()=> document.querySelector('.nav-links')?.classList.toggle('show'));
});
const search = document.querySelector('[data-search]');
if(search){
  search.addEventListener('input', e=>{
    const q = e.target.value.toLowerCase().trim();
    document.querySelectorAll('[data-product]').forEach(card=>{
      card.style.display = card.innerText.toLowerCase().includes(q) ? '' : 'none';
    });
  });
}
document.querySelectorAll('[data-add-cart]').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    const badge = document.querySelector('[data-cart-count]');
    if(badge){ badge.textContent = Number(badge.textContent || 0) + 1; }
    btn.textContent = 'Qo\'shildi';
    btn.disabled = true;
    setTimeout(()=>{ btn.textContent = 'Savatga'; btn.disabled = false; }, 1200);
  });
});
