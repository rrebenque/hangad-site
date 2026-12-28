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
    var jpg = /\.jpg$/.test(fig.dataset.png);
    if (cache[key]) return cache[key];
    var img = new Image();
    img.src = fig.dataset.png;
    await img.decode();
    var c = document.createElement('canvas');
    c.width = img.naturalWidth; c.height = img.naturalHeight;
    var x = c.getContext('2d');
    x.drawImage(img, 0, 0);
    var s = c.width / 1080;
    try { await document.fonts.load('600 24px Inter'); } catch (e) {}
    var label = /^para\s/i.test(name) ? name : ((/,|\sat\s/i.test(name) ? 'Para kina ' : 'Para kay ') + name);
    if (fig.dataset.pill) {
      // painted cards: repaint the recipient pill at the top, never narrower than the printed one
      var pill = fig.dataset.pill.split(',');
      x.font = '400 ' + Math.round(22 * s) + 'px Inter, sans-serif';
      var t = label.toUpperCase();
      var w = Math.max(+pill[0] * s, x.measureText(t).width + 48 * s);
      var top = +(pill[2] || 52);
      x.fillStyle = pill[1];
      x.beginPath();
      x.arc(c.width / 2 - w / 2 + 23 * s, (top + 23) * s, 23 * s, Math.PI / 2, Math.PI * 1.5);
      x.arc(c.width / 2 + w / 2 - 23 * s, (top + 23) * s, 23 * s, Math.PI * 1.5, Math.PI / 2);
      x.closePath();
      x.fill();
      var rgb = parseInt(pill[1].slice(1), 16);
      x.fillStyle = (0.3 * (rgb >> 16) + 0.59 * (rgb >> 8 & 255) + 0.11 * (rgb & 255)) > 150 ? '#221E2E' : '#FFFAF2';
      x.textAlign = 'center';
      x.textBaseline = 'middle';
      x.fillText(t, c.width / 2, (top + 24) * s);
    } else {
      x.fillStyle = '#F6F4F0';
      x.fillRect(80 * s, 772 * s, 920 * s, 46 * s);
      x.font = '600 ' + Math.round(24 * s) + 'px Inter, sans-serif';
      x.fillStyle = '#6B655C';
      x.textBaseline = 'alphabetic';
      x.fillText(label.toUpperCase(), 96 * s, 805 * s);
    }
    var blob = await new Promise(function (r) { c.toBlob(r, jpg ? 'image/jpeg' : 'image/png', 0.92); });
    var out = { blob: blob, url: URL.createObjectURL(blob), name: fig.dataset.file + '-' + slug(name) + (jpg ? '.jpg' : '.png') };
    cache[key] = out;
    return out;
  }

  $$('figure.card[data-png]').forEach(function (fig) {
    var input = $('input', fig);
    var imgEl = $('img', fig);
    var srcEl = $('source', fig);
    var original = imgEl.src;
    var t;
    $$('.sty', fig).forEach(function (btn) {
      btn.addEventListener('click', async function () {
        $$('.sty', fig).forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
        ['png', 'file', 'pill'].forEach(function (k) { fig.dataset[k] = btn.dataset[k]; });
        original = new URL(btn.dataset.prev + '.jpg', location.href).href;
        $('[data-dl]', fig).setAttribute('href', btn.dataset.png);
        $('[data-share]', fig).setAttribute('data-share', btn.dataset.png);
        var p = await personalized(fig).catch(function () { return null; });
        if (btn.getAttribute('aria-pressed') !== 'true') return;
        if (p) { if (srcEl) srcEl.srcset = p.url; imgEl.src = p.url; }
        else { if (srcEl) srcEl.srcset = btn.dataset.prev + '.webp'; imgEl.src = original; }
      });
    });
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

  // ---------- download: "Save as" window on computers that support it, a short notice everywhere else
  var toastEl, toastT;
  function toast(msg) {
    if (!toastEl) { toastEl = document.createElement('div'); toastEl.className = 'toast'; toastEl.setAttribute('role', 'status'); document.body.appendChild(toastEl); }
    toastEl.textContent = msg; toastEl.classList.add('on');
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove('on'); }, 7000);
  }
  var ua = navigator.userAgent;
  var inApp = /FBAN|FBAV|FB_IAB|Instagram|Messenger/i.test(ua);
  var iOS = /iPhone|iPad|iPod/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var phone = iOS || /Android/i.test(ua);
  document.addEventListener('click', async function (ev) {
    var link = ev.target.closest && ev.target.closest('a[download]');
    // links built by our own scripts have no text; let those download normally
    if (!link || !link.textContent.trim()) return;
    var fig = link.closest('figure.card[data-png]');
    var typed = fig && $('input', fig) ? $('input', fig).value.trim() : '';
    var name = link.getAttribute('download') || decodeURIComponent(link.pathname.split('/').pop());
    if (typed) name = fig.dataset.file + '-' + slug(typed) + (/\.jpg$/.test(fig.dataset.png) ? '.jpg' : '.png');
    if (window.showSaveFilePicker && !phone && !inApp) {
      ev.preventDefault(); ev.stopPropagation();
      var handle;
      try { handle = await window.showSaveFilePicker({ suggestedName: name }); }
      catch (e) { if (e.name !== 'AbortError') { toast('Hindi mabuksan ang "Save as". Subukan ulit.'); } return; }
      try {
        toast('Sine-save...');
        var p = fig ? await personalized(fig).catch(function () { return null; }) : null;
        var blob = p ? p.blob : await (await fetch(link.href)).blob();
        var w = await handle.createWritable(); await w.write(blob); await w.close();
        toast('Na-save na: ' + handle.name);
      } catch (e) { toast('Hindi na-save. Subukan ulit.'); }
      return;
    }
    if (inApp) toast('Kung walang na-download, i-tap ang ⋯ sa itaas at piliin ang "Open in browser".');
    else if (iOS) toast('Na-download na: nasa Files > Downloads. Para mapunta sa Photos, i-tap ang Share, tapos Save Image.');
    else if (phone) toast('Na-download na. Tingnan sa Downloads o Gallery mo.');
    else toast('Na-download na: ' + name + '. Nasa Downloads folder mo.');
  }, true);

  // ---------- share a file (personalized when a name is set)
  $$('[data-share]').forEach(function (btn) {
    btn.addEventListener('click', async function () {
      var url = btn.getAttribute('data-share');
      var name = url.split('/').pop();
      var type = name.endsWith('.pdf') ? 'application/pdf' : (name.endsWith('.jpg') ? 'image/jpeg' : 'image/png');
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
    var old = b.textContent; b.textContent = 'Copied!'; setTimeout(function () { b.textContent = old; }, 1600);
  });

  // ---------- page share / copy link
  $$('[data-copylink]').forEach(function (b) {
    b.addEventListener('click', async function () {
      await copyText(location.href.split('#')[0]);
      var old = b.textContent; b.textContent = 'Link copied!'; setTimeout(function () { b.textContent = old; }, 1600);
    });
  });
  $$('[data-pageshare]').forEach(function (b) {
    b.addEventListener('click', async function () {
      var url = location.href.split('#')[0];
      if (navigator.share) { try { await navigator.share({ title: document.title, url: url }); return; } catch (e) { if (e.name === 'AbortError') return; } }
      await copyText(url);
      var old = b.textContent; b.textContent = 'Link copied!'; setTimeout(function () { b.textContent = old; }, 1600);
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
    btn.textContent = 'Copy'; btn.setAttribute('data-copy', $('p', li).textContent); box.appendChild(btn);
    box.setAttribute('data-g', li.getAttribute('data-g') || ''); var ib = document.createElement('button'); ib.className = 'btn light'; ib.type = 'button'; ib.style.margin = '12px 0 0 8px'; ib.textContent = 'Gawing picture'; ib.setAttribute('data-img', ''); box.appendChild(ib);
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

  // hugot line -> image (made in the browser, nothing is uploaded)
  var IMG = { fmt: 'post', dark: true, text: '', credit: '', g: '', bg: 0, bgImg: null };
  function wrapLines(ctx, text, maxW) {
    var words = text.split(/\s+/), lines = [], cur = '';
    words.forEach(function (w) { var t = cur ? cur + ' ' + w : w; if (ctx.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; });
    if (cur) lines.push(cur); return lines;
  }
  function drawHugot() {
    var W = 1080, H = IMG.fmt === 'story' ? 1920 : 1350;
    var c = document.createElement('canvas'); c.width = W; c.height = H; var x = c.getContext('2d');
    var bg = IMG.dark ? '#161616' : '#F6F4F0', ink = IMG.dark ? '#F6F4F0' : '#161616', mut = IMG.dark ? '#A39C91' : '#6B655C';
    x.fillStyle = bg; x.fillRect(0, 0, W, H);
    if (IMG.bg && IMG.bgImg) {
      var im = IMG.bgImg, sc = Math.max(W / im.naturalWidth, H / im.naturalHeight), dw = im.naturalWidth * sc, dh = im.naturalHeight * sc;
      x.drawImage(im, (W - dw) / 2, (H - dh) / 2, dw, dh);
      x.fillStyle = 'rgba(0,0,0,0.48)'; x.fillRect(0, 0, W, H);
      ink = '#FFFFFF'; mut = 'rgba(255,255,255,0.82)';
    }
    x.textAlign = 'center'; x.textBaseline = 'alphabetic';
    var size = 72, lines;
    do { x.font = size + 'px Lora'; lines = wrapLines(x, IMG.text, W - 220); size -= 4; } while (lines.length * size * 1.45 > H * 0.5 && size > 40);
    size += 4; x.font = size + 'px Lora'; var lh = Math.round(size * 1.45);
    var y = Math.round(H / 2 - (lines.length * lh) / 2 + size * 0.8 - 40);
    x.fillStyle = ink; lines.forEach(function (l) { x.fillText(l, W / 2, y); y += lh; });
    if (IMG.credit) { x.font = 'italic 34px Lora'; x.fillStyle = mut; x.fillText(IMG.credit, W / 2, y + 30); }
    var cy = H - 215; x.strokeStyle = mut; x.lineWidth = 3; x.beginPath(); x.arc(W / 2, cy, 58, 0, Math.PI * 2); x.stroke();
    x.font = 'italic 26px Lora'; x.fillStyle = mut; x.fillText('hangad', W / 2, cy + 8);
    x.font = '500 30px Inter'; x.fillText('facebook.com/HangadPoetry', W / 2, H - 110);
    return c;
  }
  var modal;
  function openImg() {
    if (!modal) {
      modal = document.createElement('div'); modal.className = 'imgmodal'; modal.hidden = true;
      modal.innerHTML = '<div class="imgbox" role="dialog" aria-label="Gawing picture"><div class="imgopts"><button type="button" class="chip" data-f="post">Post (4:5)</button><button type="button" class="chip" data-f="story">My Day / Story</button></div><div class="imgopts" data-bgs style="margin-top:6px"></div><img alt="Preview"><div class="imgrow"><a class="btn" download="hangad-hugot.png">I-download</a><button type="button" class="btn ghost" data-ishare hidden>Share</button><button type="button" class="btn ghost" data-iclose>Close</button></div></div>';
      document.body.appendChild(modal);
      modal.addEventListener('click', function (e) {
        var t = e.target;
        if (t === modal || t.hasAttribute('data-iclose')) { modal.hidden = true; return; }
        if (t.hasAttribute('data-f')) { IMG.fmt = t.getAttribute('data-f'); render(); }
        if (t.hasAttribute('data-d')) { IMG.dark = t.getAttribute('data-d') === '1'; IMG.bg = 0; render(); }
        if (t.hasAttribute('data-bg')) { IMG.bg = +t.getAttribute('data-bg'); render(); }
        if (t.hasAttribute('data-ishare') && IMG.blob) {
          var f = new File([IMG.blob], 'hangad-hugot.png', { type: 'image/png' });
          navigator.share({ files: [f], text: IMG.text + '\n— Hangad (facebook.com/HangadPoetry)' }).catch(function () {});
        }
      });
    }
    var ns = (window.HBG && window.HBG[IMG.g]) || [], n = ns.length, box = $('[data-bgs]', modal), h = '';
    ns.forEach(function (k, i) { h += '<button type="button" class="chip" data-bg="' + k + '">Photo ' + (i + 1) + '</button>'; });
    box.innerHTML = h + '<button type="button" class="chip" data-d="1">Dark</button><button type="button" class="chip" data-d="0">Light</button>';
    IMG.bg = n ? ns[Math.floor(Math.random() * n)] : 0;
    render(); modal.hidden = false;
  }
  function render() {
    var fonts = [document.fonts.load('72px Lora'), document.fonts.load('italic 34px Lora'), document.fonts.load('500 30px Inter')];
    IMG.bgImg = null;
    if (IMG.bg) fonts.push(new Promise(function (res) { var im = new Image(); im.onload = function () { IMG.bgImg = im; res(); }; im.onerror = res; im.src = '/img/hugot-bg/' + IMG.g + '-' + IMG.bg + '.jpg'; }));
    Promise.all(fonts).catch(function () {}).then(function () {
      var c = drawHugot();
      $$('[data-f]', modal).forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-f') === IMG.fmt); });
      $$('[data-d]', modal).forEach(function (b) { b.classList.toggle('on', !IMG.bg && (b.getAttribute('data-d') === '1') === IMG.dark); });
      $$('[data-bg]', modal).forEach(function (b) { b.classList.toggle('on', +b.getAttribute('data-bg') === IMG.bg); });
      c.toBlob(function (blob) {
        IMG.blob = blob; var u = URL.createObjectURL(blob);
        $('img', modal).src = u; var a = $('a[download]', modal); a.href = u;
        a.download = 'hangad-hugot-' + IMG.fmt + '.png';
        var sh = $('[data-ishare]', modal);
        sh.hidden = !(navigator.canShare && navigator.canShare({ files: [new File([blob], 'x.png', { type: 'image/png' })] }));
      }, 'image/png');
    });
  }
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-img]'); if (!b) return;
    var li = b.closest('.hugot, [data-hout]'); if (!li) return;
    IMG.text = $('p', li).textContent.trim();
    var ct = $('cite', li); IMG.credit = ct ? ct.textContent.trim() : '';
    IMG.g = li.getAttribute('data-g') || '';
    openImg();
  });

  // ---------- calendars: tap a month to see it large
  document.querySelectorAll('.calstrip button').forEach(function (b) {
    b.addEventListener('click', function () {
      var row = b.closest('.calrow'), p = row.querySelector('.calbig picture') || row.querySelector('.calbig');
      p.querySelectorAll('source').forEach(function (s) { s.srcset = b.dataset.big + '.webp'; });
      var i = p.querySelector('img'); i.src = b.dataset.big + '.jpg'; i.alt = b.getAttribute('aria-label');
      row.querySelectorAll('.calstrip button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      if (innerWidth < 760) row.querySelector('.calbig').scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });
})();

// Wall Art: color swatches switch the preview and the download links of one poster
document.addEventListener('click', function (e) {
  var b = e.target.closest && e.target.closest('.swatch');
  if (!b) return;
  var fig = b.closest('.wart'); var pal = b.getAttribute('data-sw');
  fig.querySelectorAll('[data-wpal]').forEach(function (p) { p.hidden = p.getAttribute('data-wpal') !== pal; });
  fig.querySelectorAll('.swatch').forEach(function (s) { s.setAttribute('aria-pressed', s === b ? 'true' : 'false'); });
});
