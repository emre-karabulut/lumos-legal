// TR/EN geçişi: tarayıcı dili Türkçe değilse İngilizce açılır; seçim hatırlanır.
(function () {
  var root = document.documentElement;
  var saved = null;
  try { saved = localStorage.getItem('lang'); } catch (e) {}
  var nav = (navigator.language || 'tr').toLowerCase();
  var lang = saved || (nav.indexOf('tr') === 0 ? 'tr' : 'en');

  function apply(l) {
    root.lang = l;
    root.setAttribute('data-lang', l);
    document.querySelectorAll('.lang').forEach(function (b) { b.textContent = l === 'tr' ? 'EN' : 'TR'; });
    document.querySelectorAll('img[data-shot]').forEach(function (img) {
      img.src = 'assets/shots/' + l + '_' + img.getAttribute('data-shot') + '.jpg';
    });
  }

  apply(lang);
  document.querySelectorAll('.lang').forEach(function (b) {
    b.addEventListener('click', function () {
      lang = lang === 'tr' ? 'en' : 'tr';
      try { localStorage.setItem('lang', lang); } catch (e) {}
      apply(lang);
    });
  });
})();
