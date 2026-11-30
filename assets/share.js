document.querySelectorAll('[data-share]').forEach(function (btn) {
  btn.addEventListener('click', async function () {
    var url = btn.getAttribute('data-share');
    var name = url.split('/').pop();
    var type = name.endsWith('.pdf') ? 'application/pdf' : 'image/png';
    try {
      var blob = await (await fetch(url)).blob();
      var file = new File([blob], name, { type: type });
      if (navigator.canShare && navigator.canShare({ files: [file] })) {
        await navigator.share({ files: [file], text: 'Mula sa Hangad: facebook.com/HangadPoetry' });
        return;
      }
    } catch (e) { if (e && e.name === 'AbortError') return; }
    var a = document.createElement('a'); a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove();
  });
});
