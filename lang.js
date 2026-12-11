// TR/EN geçişi: site İngilizce açılır, ziyaretçi TR'ye geçerse seçim hatırlanır.
(function () {
  // Hikaye karelerinin alt metinleri (görsel arama + erişilebilirlik), seçili dile göre yazılır.
  var ALT = {
    '01_hero':      { en: 'Wash Guy: a busy car wash with muddy cars waiting at every bay', tr: 'Wash Guy: her peronda çamurlu arabanın beklediği işlek bir oto yıkama' },
    '02_sira':      { en: 'Wash Guy: a queue of muddy cars lined up at the car wash', tr: 'Wash Guy: oto yıkamada sıra bekleyen çamurlu arabalar' },
    '03_kopuk':     { en: 'Wash Guy: covering a car in foam at the wash bay', tr: 'Wash Guy: yıkama peronunda arabayı köpüğe boğmak' },
    '04_durula':    { en: 'Wash Guy: rinsing the foam off a car until it shines', tr: 'Wash Guy: arabayı parlayana kadar durulamak' },
    '05_para':      { en: 'Wash Guy: a shiny car and stacks of cash next to the bay', tr: 'Wash Guy: parlayan araba ve peronun yanında nakit desteleri' },
    '06_ekip':      { en: 'Wash Guy: your crew of washers and vacuum workers at the lounge', tr: 'Wash Guy: yıkayıcı ve vakumcu işçilerden oluşan ekibin' },
    'dg_01_teslimat': { en: 'Delivery Guy: Kurye: a courier delivering parcels in a pickup truck', tr: 'Delivery Guy: Kurye: kamyonetiyle koli teslim eden kurye' },
    'dg_02_gece':   { en: 'Delivery Guy: Kurye: night deliveries through the city', tr: 'Delivery Guy: Kurye: şehirde gece teslimatları' },
    'dg_03_yagmur': { en: 'Delivery Guy: Kurye: delivering parcels in the rain', tr: 'Delivery Guy: Kurye: yağmurda koli teslimatı' },
    'dg_04_market': { en: 'Delivery Guy: Kurye: grocery store deliveries', tr: 'Delivery Guy: Kurye: market teslimatları' },
    'dg_05_filo':   { en: 'Delivery Guy: Kurye: grow your own courier fleet', tr: 'Delivery Guy: Kurye: kendi kurye filonu büyüt' },
    'dg_06_sehirler': { en: 'Delivery Guy: Kurye: five Turkish cities from Antalya to İstanbul', tr: 'Delivery Guy: Kurye: Antalya\'dan İstanbul\'a beş Türk şehri' }
  };

  var root = document.documentElement;
  var saved = null;
  try { saved = localStorage.getItem('lang'); } catch (e) {}
  var lang = saved === 'tr' ? 'tr' : 'en';

  function apply(l) {
    root.lang = l;
    root.setAttribute('data-lang', l);
    document.querySelectorAll('.lang').forEach(function (b) { b.textContent = l === 'tr' ? 'EN' : 'TR'; });
    document.querySelectorAll('img[data-shot]').forEach(function (img) {
      var key = img.getAttribute('data-shot');
      var src = 'assets/shots/' + l + '_' + key + '.webp';
      if (img.getAttribute('src') !== src) img.setAttribute('src', src);
      if (ALT[key]) img.alt = ALT[key][l];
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
