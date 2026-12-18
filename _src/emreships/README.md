# Emre Ships sayfası (/emreships, /tr/emreships)

Her şey `config.json`'dan üretilir. Değişiklikten sonra: `python3 -I tools/build.py` (repo kökünden), çıktıyı commit et.

## Yeni oyun eklemek
`config.json` → `games` listesine nesne ekle. İlk (en küçük `featured_order`) oyun büyük kart olur, diğerleri "More games" listesine düşer.

```json
{
  "id": "wash-guy",
  "enabled": true,
  "featured_order": 2,
  "analytics_name": "Wash Guy",
  "name": { "en": "Wash Guy", "tr": "Wash Guy" },
  "status": "coming_soon",
  "tagline": { "en": "One-finger car wash game.", "tr": "Tek parmakla oto yıkama oyunu." },
  "icon": "/assets/washguy-icon-192.webp",
  "page": "/washguy/",
  "platforms": {
    "ios": { "status": "coming_soon" },
    "android": { "status": "coming_soon" }
  }
}
```

- `enabled: false` → sayfada görünmez (taslak tutmak için).
- `status`: `live` | `coming_soon` (yalnız "More games" satırında rozeti belirler).
- Platform durumu: iOS `live` | `coming_soon`; Android `live` (Play düğmesi, `play_url`) | `beta` (kapalı test: `beta_group_url` + `beta_optin_url`) | `coming_soon`.
- Büyük kart için: `media` (`video` mp4, `poster` webp, `width`, `height`, `alt`), `chips`, `status_label`.
- Video: sessiz, 8-10 sn, 5:4 kırpılmış, H.264, ~500 KB altı. Örnek ffmpeg: `ffmpeg -ss 2 -t 8.5 -i kaynak.mp4 -an -vf "crop=1080:864:0:500,scale=720:576,fps=24,format=yuv420p" -c:v libx264 -crf 27 -movflags +faststart cikti.mp4`.
- İkon/görseller `assets/` altına, yollar `/assets/...` ile yazılır.

## Android kapalı testten yayına geçince
`platforms.android` → `{ "status": "live", "play_url": "https://play.google.com/store/apps/details?id=com.lumosstudios.deliveryguy" }` (beta alanlarını sil), `status_label`'i güncelle, build et.

## App Store kampanya bağlantıları (gerçek indirme ölçümü)
App Store Connect → Uygulama → Analytics → Campaign links → bağlantı üret. `pt=` değerini `provider_token`'a yaz;
`campaign_tokens` içindeki `ct` adlarını (tiktok/instagram/x/default) Connect'te aynı adlarla oluştur. `provider_token` boşken bağlantıya parametre eklenmez.
Sayfa bağlantıyı ziyaretçinin `utm_source` değerine göre kendisi seçer (`...?pt=XXX&ct=emreships-tiktok&mt=8`).
Play canlıya alınınca Play bağlantısına `referrer=utm_source=...` otomatik eklenir (Play Console → Acquisition raporları).

## Ölçüm
`emreships.js`, PostHog'a (oyunla aynı proje) çerezsiz, kişi profilsiz, doğrudan HTTP ile olay yollar; DNT/GPC açıksa göndermez.
Yalnızca `playlumos.com` üzerinde gönderir; `localhost`'ta konsola yazar. Hata ayıklama: adrese `?ph_debug=1` ekle, konsolda `window.__emreshipsEvents`.
