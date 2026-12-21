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

  // lightbox: full-screen sliding carousel (prev | current | next on one rail)
  const lb = document.createElement('dialog');
  lb.className = 'lb';
  lb.innerHTML = '<div class="lb-rail"><figure></figure><figure></figure><figure></figure></div>'
    + '<button type="button" class="x" aria-label="Zapri">×</button>'
    + '<button type="button" class="nav prev" aria-label="Prejšnja">←</button>'
    + '<button type="button" class="nav next" aria-label="Naslednja">→</button><p></p>';
  document.body.append(lb);
  const rail = lb.querySelector('.lb-rail'), slots = [...rail.children], lbCap = lb.querySelector('p');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let group = [], at = 0, busy = false;
  const wrap = i => (i + group.length) % group.length;
  const fill = (fig, i) => {
    const b = group[wrap(i)], src = b.dataset.zoom;
    let img = fig.firstElementChild;
    if (!img) { img = document.createElement('img'); img.draggable = false; fig.append(img); }
    if (img.getAttribute('src') !== src) img.src = src;
    img.alt = b.querySelector('img').alt;
  };
  const render = () => {
    fill(slots[0], at - 1); fill(slots[1], at); fill(slots[2], at + 1);
    lbCap.textContent = group[at].querySelector('img').alt;
    const n = document.createElement('span'); n.textContent = `${at + 1} / ${group.length}`; lbCap.append(n);
    lb.querySelectorAll('.nav').forEach(x => x.hidden = group.length < 2);
  };
  const place = px => rail.style.transform = `translate3d(calc(-100vw + ${px}px),0,0)`;
  // slide the rail one screen left (dir 1) or right (dir -1), then recentre it on the new photo
  const go = async dir => {
    if (busy || group.length < 2) return;
    busy = true;
    const from = new DOMMatrix(getComputedStyle(rail).transform).m41 + innerWidth;
    if (!still) await rail.animate(
      [{ transform: `translate3d(calc(-100vw + ${from}px),0,0)` }, { transform: `translate3d(${-100 - dir * 100}vw,0,0)` }],
      { duration: 560, easing: 'cubic-bezier(.22,.8,.16,1)' }).finished.catch(() => {});
    at = wrap(at + dir);
    if (dir > 0) { const f = slots.shift(); rail.append(f); slots.push(f); }
    else { const f = slots.pop(); rail.prepend(f); slots.unshift(f); }
    place(0); render(); busy = false;
  };
  const open = i => {
    at = i; place(0); render(); lb.showModal();
    if (!still) lb.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 280, easing: 'ease-out' });
  };
  const close = async () => {
    if (!still) await lb.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 220, easing: 'ease-in' }).finished.catch(() => {});
    lb.close();
  };
  lb.querySelector('.x').addEventListener('click', close);
  lb.querySelector('.prev').addEventListener('click', () => go(-1));
  lb.querySelector('.next').addEventListener('click', () => go(1));
  lb.addEventListener('cancel', e => { e.preventDefault(); close(); });
  lb.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') go(-1); if (e.key === 'ArrowRight') go(1); });
  // drag / swipe: the photo follows the finger or mouse, release past a threshold to change
  let sx = null, dx = 0, moved = false;
  rail.addEventListener('pointerdown', e => { if (busy) return; sx = e.clientX; dx = 0; moved = false; rail.setPointerCapture(e.pointerId); rail.classList.add('drag'); });
  rail.addEventListener('pointermove', e => { if (sx === null) return; dx = e.clientX - sx; if (Math.abs(dx) > 4) moved = true; place(group.length < 2 ? dx / 4 : dx); });
  const release = () => {
    if (sx === null) return;
    sx = null; rail.classList.remove('drag');
    if (Math.abs(dx) > Math.min(120, innerWidth * .18) && group.length > 1) return go(dx < 0 ? 1 : -1);
    if (!moved) return close();             // a plain click on the dark area closes
    if (still) return place(0);
    const from = dx;
    rail.animate([{ transform: `translate3d(calc(-100vw + ${from}px),0,0)` }, { transform: 'translate3d(-100vw,0,0)' }], { duration: 380, easing: 'cubic-bezier(.22,.8,.16,1)' });
    place(0);
  };
  rail.addEventListener('pointerup', release);
  rail.addEventListener('pointercancel', release);
  document.querySelectorAll('[data-zoom]').forEach(b => b.addEventListener('click', () => {
    group = [...b.parentElement.querySelectorAll('[data-zoom]')];
    open(group.indexOf(b));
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
