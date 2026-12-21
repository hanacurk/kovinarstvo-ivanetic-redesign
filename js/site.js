{
  // footer wordmark spans the full container width
  const word = document.querySelector('footer .word');
  const fit = () => { if (!word) return; word.style.fontSize = '100px'; const cs = getComputedStyle(word.parentElement), w = word.parentElement.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight); word.style.fontSize = (100 * w / word.scrollWidth * .995) + 'px'; };
  fit(); addEventListener('resize', fit); document.fonts && document.fonts.ready.then(fit);

  // mobile menu
  const top = document.querySelector('.top');
  const burger = document.querySelector('.burger');
  if (burger) burger.addEventListener('click', () => {
    const open = top.classList.toggle('open');
    burger.setAttribute('aria-expanded', open);
    document.body.style.overflow = open ? 'hidden' : '';
  });

  // lightbox with previous / next within one gallery
  const lb = document.createElement('dialog');
  lb.className = 'lb';
  lb.innerHTML = '<button type="button" class="x" aria-label="Zapri">×</button><button type="button" class="nav prev" aria-label="Prejšnja">←</button><img alt=""><p></p><button type="button" class="nav next" aria-label="Naslednja">→</button>';
  document.body.append(lb);
  const lbImg = lb.querySelector('img'), lbCap = lb.querySelector('p');
  let group = [], at = 0, token = 0;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ease = 'cubic-bezier(.2,.7,.1,1)';
  const anim = (el, frames, ms) => still ? Promise.resolve() : el.animate(frames, { duration: ms, easing: ease, fill: 'forwards' }).finished.catch(() => {});
  const preload = i => { const b = group[(i + group.length) % group.length]; if (b) new Image().src = b.dataset.zoom; };
  const caption = () => {
    const img = group[at].querySelector('img');
    lbCap.textContent = img.alt;
    const n = document.createElement('span'); n.textContent = `${at + 1} / ${group.length}`; lbCap.append(n);
  };
  // dir: -1 previous, 1 next, 0 first open
  const show = async (i, dir = 0) => {
    const mine = ++token;
    at = (i + group.length) % group.length;
    const b = group[at], next = new Image();
    next.src = b.dataset.zoom;
    if (dir) await Promise.all([
      anim(lbImg, [{ opacity: 1, transform: 'none' }, { opacity: 0, transform: `translateX(${-dir * 60}px) scale(.98)` }], 240),
      anim(lbCap, [{ opacity: 1 }, { opacity: 0 }], 200)]);
    await next.decode().catch(() => {});
    if (mine !== token) return;               // a newer click took over
    lbImg.src = next.src; lbImg.alt = b.querySelector('img').alt;
    caption();
    lb.querySelectorAll('.nav').forEach(x => x.hidden = group.length < 2);
    anim(lbImg, dir
      ? [{ opacity: 0, transform: `translateX(${dir * 60}px) scale(.98)` }, { opacity: 1, transform: 'none' }]
      : [{ opacity: 0, transform: 'scale(.94)' }, { opacity: 1, transform: 'none' }], dir ? 420 : 480);
    anim(lbCap, [{ opacity: 0, transform: 'translateY(6px)' }, { opacity: 1, transform: 'none' }], 420);
    preload(at + 1); preload(at - 1);
  };
  const close = async () => { await anim(lb, [{ opacity: 1 }, { opacity: 0 }], 220); lb.close(); lb.getAnimations().forEach(a => a.cancel()); };
  lb.querySelector('.x').addEventListener('click', close);
  lb.querySelector('.prev').addEventListener('click', () => show(at - 1, -1));
  lb.querySelector('.next').addEventListener('click', () => show(at + 1, 1));
  lb.addEventListener('click', e => { if (e.target === lb) close(); });
  lb.addEventListener('cancel', e => { e.preventDefault(); close(); });
  lb.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') show(at - 1, -1); if (e.key === 'ArrowRight') show(at + 1, 1); });
  // swipe on touch screens
  let sx = null;
  lb.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') sx = e.clientX; });
  lb.addEventListener('pointerup', e => {
    if (sx === null) return;
    const dx = e.clientX - sx; sx = null;
    if (Math.abs(dx) > 50) show(at + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
  });
  document.querySelectorAll('[data-zoom]').forEach(b => b.addEventListener('click', () => {
    group = [...b.parentElement.querySelectorAll('[data-zoom]')];
    lbImg.style.opacity = 0;
    lb.showModal();
    anim(lb, [{ opacity: 0 }, { opacity: 1 }], 260);
    show(group.indexOf(b));
  }));

  // capability index: image follows the cursor
  const rows = document.querySelectorAll('.idx a[data-img]');
  if (rows.length && matchMedia('(hover:hover)').matches) {
    const peek = document.createElement('div');
    peek.className = 'peek';
    peek.innerHTML = '<img alt="">';
    document.body.append(peek);
    const pImg = peek.querySelector('img');
    let x = 0, y = 0, tx = 0, ty = 0, raf = 0;
    const loop = () => {
      x += (tx - x) * .18; y += (ty - y) * .18;
      peek.style.left = x + 'px'; peek.style.top = y + 'px';
      raf = Math.abs(tx - x) + Math.abs(ty - y) > .5 ? requestAnimationFrame(loop) : 0;
    };
    rows.forEach(r => {
      r.addEventListener('mouseenter', e => { pImg.src = r.dataset.img; x = tx = e.clientX + 170; y = ty = e.clientY; peek.classList.add('on'); });
      r.addEventListener('mouseleave', () => peek.classList.remove('on'));
      r.addEventListener('mousemove', e => { tx = e.clientX + 170; ty = e.clientY; if (!raf) raf = requestAnimationFrame(loop); });
    });
  }

  // services page: highlight the section in view
  const navLinks = document.querySelectorAll('.svc-nav a');
  if (navLinks.length && 'IntersectionObserver' in window) {
    const byId = Object.fromEntries([...navLinks].map(a => [a.hash.slice(1), a]));
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { navLinks.forEach(a => a.classList.remove('on')); byId[e.target.id]?.classList.add('on'); }
    }), { rootMargin: '-40% 0px -55% 0px' });
    document.querySelectorAll('.sd[id]').forEach(s => io.observe(s));
  }

  // file field: show the chosen file name
  const file = document.getElementById('f-file');
  if (file) file.addEventListener('change', () => {
    const t = document.getElementById('f-file-name');
    t.textContent = file.files.length ? file.files[0].name : 'Povlecite datoteko sem ali kliknite za izbiro';
  });

  // inquiry form: composes an e-mail until the production form endpoint is connected
  const form = document.getElementById('rfq');
  if (form) form.addEventListener('submit', e => {
    e.preventDefault();
    if (!form.reportValidity()) return;
    const d = new FormData(form);
    const lines = [
      ['Ime in priimek', d.get('name')], ['Podjetje', d.get('company')],
      ['E-pošta', d.get('email')], ['Telefon', d.get('phone')],
      ['Postopek', d.get('process')], ['Material', d.get('material')],
      ['Količina', d.get('qty')], ['Želeni rok', d.get('due')],
      ['Merilni protokol', d.get('protocol') ? 'Da' : 'Ne']
    ].map(([k, v]) => `${k}: ${v || '–'}`).join('\n');
    const subject = `Povpraševanje – ${d.get('company') || d.get('name')}`;
    location.href = `mailto:info@kovinarstvoivanetic.si?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines + '\n\n' + d.get('msg') + '\n\n(Risbo priložite tej e-pošti.)')}`;
    document.getElementById('formmsg').classList.add('show');
  });
}
