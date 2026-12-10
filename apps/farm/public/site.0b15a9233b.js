{
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const hdr = $('.hdr'), mnav = $('#mnav'), menuBtn = $('.menu-btn'), curtain = $('.curtain');
const current = $('.page');

/* reveal on scroll */
const io = new IntersectionObserver(es => {
  for (const e of es) if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
}, { rootMargin: '0px 0px -8% 0px', threshold: 0.06 });
function arm(root) {
  $$('.stg', root).forEach(g => [...g.children].forEach((c, i) => { c.style.setProperty('--i', i % 6); c.classList.add('rv'); }));
  $$('.rv, .mask', root).forEach(el => { if (!el.classList.contains('in')) io.observe(el); });
}

/* page transition: the curtain covers, the next page loads, the curtain lifts */
function lift() {
  const h = document.documentElement;
  if (!h.classList.contains('arrive') || !curtain) return;
  curtain.classList.add('cover');
  h.classList.remove('arrive');
  requestAnimationFrame(() => requestAnimationFrame(() => {
    curtain.classList.replace('cover', 'lift');
    setTimeout(() => curtain.classList.remove('lift'), 600);
  }));
}
lift();
addEventListener('pageshow', e => { if (e.persisted && curtain) curtain.classList.remove('cover', 'lift'); });
document.addEventListener('click', e => {
  const a = e.target.closest('a');
  if (!a) return;
  if (a.dataset.jump) {
    e.preventDefault();
    const t = document.getElementById(a.dataset.jump);
    if (t) { t.scrollIntoView({ behavior: RM ? 'auto' : 'smooth' }); if (a.dataset.jump === 'main') t.focus({ preventScroll: true }); }
    return;
  }
  if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  if (a.target || a.hasAttribute('download') || !a.href) return;
  const u = new URL(a.href, location.href);
  if (u.origin !== location.origin || !/^https?:$/.test(u.protocol)) return;
  if (u.pathname === location.pathname && u.search === location.search) return;
  if (RM || !curtain) return;
  e.preventDefault();
  closeMenu();
  try { sessionStorage.setItem('vf-curtain', '1'); } catch { /* private mode */ }
  curtain.classList.remove('lift'); curtain.classList.add('cover');
  setTimeout(() => { location.href = u.href; }, 420);
});

/* header, menus */
let lastY = 0;
function closeMenu() { mnav.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false'); $$('.dd').forEach(d => d.classList.remove('open')); }
menuBtn.addEventListener('click', () => {
  const open = !mnav.classList.contains('open');
  mnav.classList.toggle('open', open); menuBtn.setAttribute('aria-expanded', String(open));
  if (open) $('a', mnav).focus();
});
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });
$$('.dd > button').forEach(b => b.addEventListener('click', () => {
  const dd = b.parentElement, o = !dd.classList.contains('open');
  $$('.dd').forEach(d => d.classList.remove('open')); dd.classList.toggle('open', o); b.setAttribute('aria-expanded', String(o));
}));
document.addEventListener('click', e => { if (!e.target.closest('.dd')) $$('.dd').forEach(d => d.classList.remove('open')); });

/* one scroll loop: header, parallax, process lines, story, giant text */
let ticking = false;
function tick() {
  ticking = false;
  const y = window.scrollY, vh = innerHeight;
  hdr.classList.toggle('scrolled', y > 10);
  hdr.classList.toggle('hide', !RM && y > lastY && y > 300 && !mnav.classList.contains('open'));
  lastY = y;
  const cur = current;
  if (!cur) return;
  $$('.story', cur).forEach(st => {
    const r = st.getBoundingClientRect();
    const p = Math.min(1, Math.max(0, -r.top / (r.height - vh)));
    const n = +st.dataset.n, k = Math.min(n - 1, Math.floor(p * n));
    if (st._k !== k) { st._k = k; $$('[data-k]', st).forEach(el => el.classList.toggle('on', +el.dataset.k === k)); }
    st.style.setProperty('--sp', p.toFixed(3));
  });
  if (RM) return;
  $$('[data-px]', cur).forEach(el => {
    const r = el.parentElement.getBoundingClientRect();
    if (r.bottom < 0 || r.top > vh) return;
    const t = (r.top + r.height / 2 - vh / 2) / vh;
    el.style.transform = `translate3d(0, ${(-t * parseFloat(el.dataset.px || 8)).toFixed(2)}%, 0)`;
  });
  $$('.flow, .tl', cur).forEach(el => {
    const r = el.getBoundingClientRect();
    el.style.setProperty('--p', Math.min(1, Math.max(0, (vh * 0.8 - r.top) / (r.height + vh * 0.2))).toFixed(3));
  });
  $$('.big > div', cur).forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.bottom < -200 || r.top > vh + 200) return;
    el.style.transform = `translate3d(${((r.top - vh) * 0.45).toFixed(1)}px, 0, 0)`;
  });
}
window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(tick); } }, { passive: true });
window.addEventListener('resize', () => requestAnimationFrame(tick), { passive: true });

/* section slideshows: crossfade while on screen */
if (!RM) {
  const vis = new Set();
  const io2 = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? vis.add(e.target) : vis.delete(e.target)), { threshold: 0.2 });
  $$('[data-slides]').forEach(el => io2.observe(el));
  setInterval(() => vis.forEach(el => {
    if (!el.offsetParent) return;
    const f = $$(':scope > img', el), i = f.findIndex(x => x.classList.contains('on'));
    f[i].classList.remove('on'); f[(i + 1) % f.length].classList.add('on');
  }), 4800);
}

/* course filters */
const cf = $('#course-filters');
if (cf) cf.addEventListener('change', () => {
  const v = Object.fromEntries($$('select', cf).map(s => [s.name, s.value]));
  let shown = 0;
  $$('#course-list .course').forEach(c => {
    const ok = Object.entries(v).every(([k, x]) => !x || k === 'sort' || c.dataset[k] === x);
    c.hidden = !ok; if (ok) shown++;
  });
  const list = $('#course-list');
  if (v.sort) [...list.children].sort((a, b) => (+a.dataset[v.sort] || 0) - (+b.dataset[v.sort] || 0)).forEach(c => list.append(c));
  $('#course-none').hidden = shown > 0;
});

/* forms: checked here, then sent as an email to farm@viverst.com (WhatsApp as the fallback) */
const TO = 'farm@viverst.com', WA_NO = '2349060342734';
const ref = (p = 'VF') => { const d = new Date(), z = n => String(n).padStart(2, '0'); return `${p}-${String(d.getFullYear()).slice(2)}${z(d.getMonth() + 1)}${z(d.getDate())}-${Math.random().toString(36).slice(2, 6).toUpperCase()}`; };
function validate(form) {
  let first = null;
  $$('.f', form).forEach(f => {
    if (f.closest('.cond') && !f.closest('.cond.on')) { f.classList.remove('bad'); return; }
    let bad = false;
    for (const el of $$('input, select, textarea', f)) {
      if (!el.required) continue;
      if (el.type === 'checkbox') { if (!el.checked) bad = true; }
      else if (el.type === 'radio') { if (!$$(`input[name="${el.name}"]`, form).some(r => r.checked)) bad = true; }
      else if (!el.value.trim()) bad = true;
      else if (el.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(el.value.trim())) bad = true;
      else if (el.type === 'tel' && el.value.replace(/\D/g, '').length < 7) bad = true;
    }
    f.classList.toggle('bad', bad);
    if (bad && !first) first = f;
  });
  if (first) { first.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' }); const el = $('input, select, textarea', first); if (el) el.focus({ preventScroll: true }); }
  return !first;
}
const clean = t => t.replace(/\(optional\)/i, '').replace(/\s+/g, ' ').trim();
function collect(form) {
  const lines = [];
  $$('.f', form).forEach(f => {
    if (f.closest('.cond') && !f.closest('.cond.on')) return;
    if (f.closest('[hidden]')) return;
    const lab = $('legend, label', f), els = $$('input, select, textarea', f);
    if (!lab || !els.length) return;
    if (els[0].type === 'checkbox' && f.classList.contains('chk')) { if (els[0].checked) lines.push(`Consent: yes, given ${new Date().toLocaleString('en-GB')}`); return; }
    let v;
    if (els[0].type === 'radio' || els[0].type === 'checkbox') v = els.filter(x => x.checked).map(x => clean(x.parentElement.textContent)).join(', ');
    else if (els[0].tagName === 'SELECT') v = els[0].value ? clean(els[0].options[els[0].selectedIndex].text) : '';
    else v = els.map(x => x.value.trim()).filter(Boolean).join(' ');
    if (v) lines.push(`${clean(lab.textContent)}: ${v}`);
  });
  return lines;
}
function links(subject, code, lines) {
  const text = `${subject} (${code})\n\n${lines.join('\n')}\n\nSent from farm.viverst.com${location.pathname}`;
  return {
    mail: `mailto:${TO}?subject=${encodeURIComponent(`${subject} ${code}`)}&body=${encodeURIComponent(text)}`,
    wa: `https://wa.me/${WA_NO}?text=${encodeURIComponent(text)}`,
  };
}
function fill(root, l) { $$('[data-mail]', root).forEach(a => { a.href = l.mail; }); $$('[data-wa]', root).forEach(a => { a.href = l.wa; }); }
$$('form[data-form]').forEach(form => {
  form.noValidate = true;
  form.addEventListener('input', e => { const f = e.target.closest('.f'); if (f) f.classList.remove('bad'); });
  form.addEventListener('change', e => { const f = e.target.closest('.f'); if (f) f.classList.remove('bad'); });
  form.addEventListener('submit', e => {
    e.preventDefault();
    if (!validate(form)) return;
    const code = ref(form.id === 'tr' ? 'VFT' : 'VF');
    const l = links(form.dataset.subject || 'Website enquiry', code, collect(form));
    if (form.dataset.form === 'go:training-thank-you') {
      const c = $('#tr-course');
      try { sessionStorage.setItem('vf-ty', JSON.stringify({ code, course: c.options[c.selectedIndex].text, mail: l.mail, wa: l.wa })); } catch { /* private mode */ }
      location.href = l.mail;
      setTimeout(() => { location.href = '/training/thank-you/'; }, 900);
      return;
    }
    const done = $('#' + form.dataset.form);
    $('.ref', done).textContent = code;
    fill(done, l);
    form.hidden = true; done.classList.add('on');
    done.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' });
    location.href = l.mail;
  });
});
$$('[data-again]').forEach(b => b.addEventListener('click', () => {
  const done = b.closest('.done'), form = $(`form[data-form="${done.id}"]`);
  form.reset(); $$('.cond', form).forEach(c => c.classList.remove('on')); form.hidden = false; done.classList.remove('on');
}));
/* training thank-you page */
const ty = $('#ty-ref');
if (ty) {
  let d = null; try { d = JSON.parse(sessionStorage.getItem('vf-ty') || 'null'); } catch { /* private mode */ }
  if (d) { ty.textContent = d.code; $('#ty-course').textContent = d.course; fill(document, d); }
  else {
    ty.parentElement.hidden = true; $$('.sendvia').forEach(x => { x.hidden = true; });
    $('#p-training-thank-you h1 .ldm > span').textContent = 'Register for training';
    $('#ty-course').closest('p').innerHTML = 'Choose a course from the <a href="/training/courses/">course list</a> and register from its page.';
  }
}
const svc = $('#rq-service');
if (svc) svc.addEventListener('change', () => $$('#rq .cond').forEach(c => {
  const on = c.dataset.when === svc.value; c.classList.toggle('on', on); $$('[data-req]', c).forEach(x => { x.required = on; });
}));
const pt = $('#rq-type');
if (pt) pt.addEventListener('change', () => { $('#rq-crops-wrap').hidden = !['crop', 'livestock', 'aquaculture', 'mixed'].includes(pt.value); });

const pre = new URLSearchParams(location.search).get('service');
if (pre && svc && [...svc.options].some(o => o.value === pre)) { svc.value = pre; svc.dispatchEvent(new Event('change')); }
$$('.yr').forEach(y => { y.textContent = new Date().getFullYear(); });
arm(document);
tick();
}
