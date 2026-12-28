// YouTube-film die pas laadt na een klik: <a class="film" data-yt="<id>" href="https://www.youtube.com/watch?v=<id>">.
// Tot die klik gaat er niets naar YouTube. Zonder JavaScript opent de link gewoon de film op YouTube.
document.addEventListener('click', function (ev) {
  var a = ev.target.closest && ev.target.closest('a[data-yt]');
  if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.button) return;
  ev.preventDefault();
  var f = document.createElement('iframe');
  f.className = 'film';
  f.src = 'https://www.youtube-nocookie.com/embed/' + a.dataset.yt + '?autoplay=1&rel=0';
  f.title = a.getAttribute('aria-label') || 'YouTube';
  f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
  f.referrerPolicy = 'strict-origin-when-cross-origin';
  f.allowFullscreen = true;
  a.replaceWith(f);
  f.focus();
});
