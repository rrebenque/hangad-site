(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  function slug(s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }

  // ---------- personalized cards: redraw the label line with the name
  var cache = {};
  async function personalized(fig) {
    var input = $('input', fig);
    var name = input ? input.value.trim() : '';
    if (!name) return null;
    var key = fig.dataset.png + '|' + name;
    if (cache[key]) return cache[key];
    var img = new Image();
    img.src = fig.dataset.png;
    await img.decode();
    var c = document.createElement('canvas');
    c.width = img.naturalWidth; c.height = img.naturalHeight;
    var x = c.getContext('2d');
    x.drawImage(img, 0, 0);
    var s = c.width / 1080;
    x.fillStyle = '#F6F4F0';
    x.fillRect(80 * s, 772 * s, 920 * s, 46 * s);
    try { await document.fonts.load('600 24px Inter'); } catch (e) {}
    var label = /^para\s/i.test(name) ? name : ((/,|\sat\s/i.test(name) ? 'Para kina ' : 'Para kay ') + name);
    x.font = '600 ' + Math.round(24 * s) + 'px Inter, sans-serif';
    x.fillStyle = '#6B655C';
    x.textBaseline = 'alphabetic';
    x.fillText(label.toUpperCase(), 96 * s, 805 * s);
    var blob = await new Promise(function (r) { c.toBlob(r, 'image/png'); });
    var out = { blob: blob, url: URL.createObjectURL(blob), name: fig.dataset.file + '-' + slug(name) + '.png' };
    cache[key] = out;
    return out;
  }

  $$('figure.card[data-png]').forEach(function (fig) {
    var input = $('input', fig);
    var imgEl = $('img', fig);
    var srcEl = $('source', fig);
    var original = imgEl.src;
    var t;
    if (input) input.addEventListener('input', function () {
      clearTimeout(t);
      t = setTimeout(async function () {
        var p = await personalized(fig);
        if (p) { if (srcEl) srcEl.srcset = p.url; imgEl.src = p.url; }
        else { if (srcEl) srcEl.srcset = original.replace(/\.jpg$/, '.webp'); imgEl.src = original; }
      }, 350);
    });
    var dl = $('[data-dl]', fig);
    if (dl) dl.addEventListener('click', async function (ev) {
      var p = await personalized(fig).catch(function () { return null; });
      if (!p) return;
      ev.preventDefault();
      var a = document.createElement('a'); a.href = p.url; a.download = p.name; document.body.appendChild(a); a.click(); a.remove();
    });
  });

  // ---------- share a file (personalized when a name is set)
  $$('[data-share]').forEach(function (btn) {
    btn.addEventListener('click', async function () {
      var url = btn.getAttribute('data-share');
      var name = url.split('/').pop();
      var type = name.endsWith('.pdf') ? 'application/pdf' : 'image/png';
      var fig = btn.closest('figure.card[data-png]');
      try {
        var blob;
        var p = fig ? await personalized(fig) : null;
        if (p) { blob = p.blob; name = p.name; } else { blob = await (await fetch(url)).blob(); }
        var file = new File([blob], name, { type: type });
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          await navigator.share({ files: [file], text: 'Mula sa Hangad: facebook.com/HangadPoetry' });
          return;
        }
        var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); a.remove();
      } catch (e) {
        if (e && e.name === 'AbortError') return;
        var b = document.createElement('a'); b.href = url; b.download = name; document.body.appendChild(b); b.click(); b.remove();
      }
    });
  });

  // ---------- copy text (hugot, poems) with credit
  async function copyText(t) {
    try { await navigator.clipboard.writeText(t); return true; } catch (e) {
      var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); document.execCommand('copy'); a.remove(); return true;
    }
  }
  document.addEventListener('click', async function (ev) {
    var b = ev.target.closest('[data-copy]');
    if (!b) return;
    await copyText(b.getAttribute('data-copy') + '\n— Hangad (facebook.com/HangadPoetry)');
    var old = b.textContent; b.textContent = 'Nakopya na'; setTimeout(function () { b.textContent = old; }, 1600);
  });

  // ---------- page share / copy link
  $$('[data-copylink]').forEach(function (b) {
    b.addEventListener('click', async function () {
      await copyText(location.href.split('#')[0]);
      var old = b.textContent; b.textContent = 'Nakopya na ang link'; setTimeout(function () { b.textContent = old; }, 1600);
    });
  });
  $$('[data-pageshare]').forEach(function (b) {
    b.addEventListener('click', async function () {
      var url = location.href.split('#')[0];
      if (navigator.share) { try { await navigator.share({ title: document.title, url: url }); return; } catch (e) { if (e.name === 'AbortError') return; } }
      await copyText(url);
      var old = b.textContent; b.textContent = 'Nakopya na ang link'; setTimeout(function () { b.textContent = old; }, 1600);
    });
  });

  // ---------- dark / light tabs
  $$('.tabs').forEach(function (tabs) {
    $$('.tab', tabs).forEach(function (t) {
      t.addEventListener('click', function () {
        $$('.tab', tabs).forEach(function (o) { o.setAttribute('aria-selected', o === t ? 'true' : 'false'); });
        $$('[data-panel]').forEach(function (p) { p.hidden = p.getAttribute('data-panel') !== t.getAttribute('data-tab'); });
      });
    });
  });

  // ---------- hugot search + random
  var q = $('[data-hsearch]');
  if (q) q.addEventListener('input', function () {
    var v = q.value.trim().toLowerCase();
    $$('.hgroup').forEach(function (g) {
      var any = false;
      $$('.hugot', g).forEach(function (li) { var hit = !v || li.textContent.toLowerCase().indexOf(v) > -1; li.hidden = v ? !hit : li.classList.contains('extra'); if (hit) any = true; });
      g.hidden = !any;
    });
  });
  var rnd = $('[data-hrandom]');
  if (rnd) rnd.addEventListener('click', function () {
    var all = $$('.hugot');
    var li = all[Math.floor(Math.random() * all.length)];
    var box = $('[data-hout]');
    var cite = $('cite', li);
    box.innerHTML = '';
    var p = document.createElement('p'); p.style.margin = '0 0 10px'; p.textContent = $('p', li).textContent; box.appendChild(p);
    if (cite) { var c = document.createElement('cite'); c.textContent = cite.textContent; box.appendChild(c); }
    var btn = document.createElement('button'); btn.className = 'btn light'; btn.type = 'button'; btn.style.marginTop = '12px';
    btn.textContent = 'Kopyahin'; btn.setAttribute('data-copy', $('p', li).textContent); box.appendChild(btn);
    box.hidden = false;
  });

  // monthly prayers: jump to today's prayer
  var td = $('[data-today]');
  if (td) td.addEventListener('click', function (e) {
    e.preventDefault();
    var d = new Date(); var iso = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    var li = document.querySelector('[data-date="' + iso + '"]') || $('.prayer');
    $$('.prayer.today').forEach(function (x) { x.classList.remove('today'); });
    li.classList.add('today'); li.scrollIntoView({ behavior: 'smooth', block: 'center' });
  });
})();
