// Dil tercihi.
// Ana sayfa, destek ve oyun sayfaları iki ayrı statik sayfadır (EN adreste, TR /tr/ altında): dil düğmesi bir bağlantıdır,
// tıklanınca seçim hatırlanır ve İngilizce sayfa, kayıtlı tercih TR ise Türkçeye geçirir (head'deki küçük betik).
// Gizlilik sayfaları çift dillidir (mağazalara girilmiş adresler), dil düğmesi sayfa içinde metni değiştirir.
(function () {
  var root = document.documentElement;
  function save(l) { try { localStorage.setItem('lang', l); } catch (e) {} }

  document.querySelectorAll('a.lang[data-set-lang]').forEach(function (a) {
    a.addEventListener('click', function () { save(a.getAttribute('data-set-lang')); });
  });

  var buttons = document.querySelectorAll('button.lang');
  if (!buttons.length) return;

  var saved = null;
  try { saved = localStorage.getItem('lang'); } catch (e) {}
  var lang = saved === 'tr' ? 'tr' : 'en';

  function apply(l) {
    root.lang = l;
    root.setAttribute('data-lang', l);
    buttons.forEach(function (b) { b.textContent = l === 'tr' ? 'EN' : 'TR'; });
    // çift dilli sayfadan çevrilmiş sayfalara giden bağlantılar seçili dile göre
    document.querySelectorAll('a[data-tr-href]').forEach(function (a) {
      if (!a.hasAttribute('data-en-href')) a.setAttribute('data-en-href', a.getAttribute('href'));
      a.setAttribute('href', l === 'tr' ? a.getAttribute('data-tr-href') : a.getAttribute('data-en-href'));
    });
  }

  apply(lang);
  buttons.forEach(function (b) {
    b.addEventListener('click', function () {
      lang = lang === 'tr' ? 'en' : 'tr';
      save(lang);
      apply(lang);
    });
  });
})();
