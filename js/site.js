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
  const mark = () => slots.forEach((f, i) => f.classList.toggle('on', i === 1));
  // slide one screen left (dir 1) or right (dir -1): the rail glides, the outgoing photo
  // settles back and dims while the incoming one grows into place, the caption crossfades
  const go = async (dir, dragged = false) => {
    if (busy || group.length < 2) return;
    busy = true;
    const cur = slots[1].firstElementChild, nxt = slots[1 + dir].firstElementChild;
    await nxt.decode().catch(() => {});      // never slide in a half-decoded photo
    const from = new DOMMatrix(getComputedStyle(rail).transform).m41 + innerWidth;
    const left = 1 - Math.min(Math.abs(from) / innerWidth, .9);
    const t = { duration: Math.round((dragged ? 520 : 760) * left + 160), easing: dragged ? 'cubic-bezier(.16,.84,.3,1)' : 'cubic-bezier(.7,0,.2,1)' };
    if (!still) {
      lbCap.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 180, fill: 'forwards' });
      await Promise.all([
        rail.animate([{ transform: `translate3d(calc(-100vw + ${from}px),0,0)` }, { transform: `translate3d(${-100 - dir * 100}vw,0,0)` }], t).finished,
        cur.animate([{ transform: 'none', opacity: 1 }, { transform: 'scale(.88)', opacity: .3 }], t).finished,
        nxt.animate([{ transform: 'scale(.88)', opacity: .3 }, { transform: 'none', opacity: 1 }], t).finished,
      ]).catch(() => {});
    }
    at = wrap(at + dir);
    if (dir > 0) { const f = slots.shift(); rail.append(f); slots.push(f); }
    else { const f = slots.pop(); rail.prepend(f); slots.unshift(f); }
    place(0); mark(); render();
    if (!still) { lbCap.getAnimations().forEach(x => x.cancel()); lbCap.animate([{ opacity: 0, transform: 'translateY(6px)' }, { opacity: 1, transform: 'none' }], { duration: 360, easing: 'ease-out' }); }
    busy = false;
  };
  const open = i => {
    at = i; place(0); mark(); render(); lb.showModal();
    if (!still) { lb.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 320, easing: 'ease-out' }); slots[1].firstElementChild.animate([{ opacity: 0, transform: 'scale(.94)' }, { opacity: 1, transform: 'none' }], { duration: 520, easing: 'cubic-bezier(.16,.84,.3,1)' }); }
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
  rail.addEventListener('pointerdown', e => { if (busy || e.button > 0) return; sx = e.clientX; dx = 0; moved = false; rail.setPointerCapture(e.pointerId); rail.classList.add('drag'); });
  rail.addEventListener('pointermove', e => { if (sx === null) return; dx = e.clientX - sx; if (Math.abs(dx) > 4) moved = true; place(group.length < 2 ? dx / 4 : dx); });
  const release = () => {
    if (sx === null) return;
    sx = null; rail.classList.remove('drag');
    if (Math.abs(dx) > Math.min(120, innerWidth * .18) && group.length > 1) return go(dx < 0 ? 1 : -1, true);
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

  // machine park: each line draws when its row scrolls into view
  if (!still && 'IntersectionObserver' in window) {
    const bars = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.remove('wait'); bars.unobserve(e.target); }
    }), { rootMargin: '0px 0px -18% 0px' });
    document.querySelectorAll('.bar').forEach(b => { b.classList.add('wait'); bars.observe(b); });
  }

  // drawing lens: follows the cursor over a frame; a click or tap opens the whole frame
  const lenses = [...document.querySelectorAll('.case .frame')].map(frame => {
    const btn = frame.querySelector('.flip'), tag = btn.querySelector('span');
    const names = tag.textContent === 'Risba' ? ['Risba', 'Fotografija'] : ['Izdelek', 'Risba'];
    const now = { x: 0, y: 0, r: 0 }, to = { x: 0, y: 0, r: 0 };
    let raf = 0, full = false, inside = false, timer = 0;
    const size = () => frame.clientWidth * .36;
    const paint = () => {
      for (const k of ['x', 'y', 'r']) frame.style.setProperty('--' + k, now[k].toFixed(1) + 'px');
      frame.classList.toggle('live', now.r > 1);
    };
    const step = () => {
      let rest = 0;
      for (const k of ['x', 'y', 'r']) {
        const d = to[k] - now[k];
        now[k] += d * (still ? 1 : k === 'r' ? .11 : .2);
        rest += Math.abs(d);
      }
      if (rest < .5) Object.assign(now, to);
      paint();
      raf = rest < .5 ? 0 : requestAnimationFrame(step);
    };
    const run = () => { if (!raf) raf = requestAnimationFrame(step); };
    const aim = e => {
      const b = frame.getBoundingClientRect();
      to.x = e.clientX - b.left; to.y = e.clientY - b.top;
      if (now.r < 1) { now.x = to.x; now.y = to.y; }
    };
    const rest = () => { to.r = full ? Math.hypot(frame.clientWidth, frame.clientHeight) : inside ? size() : 0; run(); };
    frame.addEventListener('pointerenter', e => { if (e.pointerType !== 'mouse') return; clearInterval(timer); inside = true; aim(e); rest(); });
    frame.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; aim(e); run(); });
    frame.addEventListener('pointerleave', () => { inside = false; rest(); });
    btn.addEventListener('click', e => {
      clearInterval(timer);
      if (e.detail) aim(e); else { to.x = frame.clientWidth / 2; to.y = frame.clientHeight / 2; if (now.r < 1) Object.assign(now, { x: to.x, y: to.y }); }
      full = !full;
      btn.setAttribute('aria-pressed', full);
      tag.textContent = names[+full];
      rest();
    });
    // one pass across the frame, so visitors see that there is something underneath
    const sweep = () => {
      if (inside || full) return;
      const w = frame.clientWidth, h = frame.clientHeight, t0 = performance.now(), ms = 1900;
      now.x = to.x = w * .15; now.y = to.y = h * .62;
      timer = setInterval(() => {
        const p = Math.min((performance.now() - t0) / ms, 1);
        to.x = w * (.15 + .7 * p); to.y = h * (.62 - .28 * p);
        to.r = p < .72 ? size() * .8 : 0;
        run();
        if (p === 1) clearInterval(timer);
      }, 16);
    };
    return { frame, sweep };
  });
  if (lenses.length && !still && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      io.unobserve(e.target);
      const i = lenses.findIndex(l => l.frame === e.target);
      setTimeout(lenses[i].sweep, 250 + i * 260);
    }), { threshold: .55 });
    lenses.forEach(l => io.observe(l.frame));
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
  if (file) {
    const name = document.getElementById('f-file-name'), zone = file.closest('.drop');
    const idle = name.textContent, types = file.accept.split(',');
    file.addEventListener('change', () => { name.textContent = file.files.length ? file.files[0].name : idle; });
    for (const t of ['dragenter', 'dragover']) zone.addEventListener(t, e => { e.preventDefault(); zone.classList.add('over'); });
    zone.addEventListener('dragleave', e => { if (!zone.contains(e.relatedTarget)) zone.classList.remove('over'); });
    zone.addEventListener('drop', e => {
      e.preventDefault();
      zone.classList.remove('over');
      const f = e.dataTransfer.files[0];
      if (!f) return;
      if (!types.some(x => f.name.toLowerCase().endsWith(x))) {
        file.value = '';
        name.textContent = 'Ta vrsta datoteke ni podprta. Priložite PDF, DXF, DWG, STEP ali IGES.';
        return;
      }
      const one = new DataTransfer();
      one.items.add(f);
      file.files = one.files;
      name.textContent = f.name;
    });
  }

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
