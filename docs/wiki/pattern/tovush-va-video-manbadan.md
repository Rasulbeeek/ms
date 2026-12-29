---
name: tovush-va-video-manbadan
description: "Tovush (islom.uz, everyayah.com) va video (YouTube) sahifaga nusxalanmaydi, manba serveridan ijro etiladi; shu sabab sahifa Claude artifact sifatida emas, `http(s)` manzilda (GitHub Pages) turadi va fayl sifatida ochilganda video YouTube'da ochiladi."
index: "tovush va video nusxalanmaydi, manba serveridan ijro etiladi; shuning uchun sahifa `http(s)` da turadi"
metadata:
  type: pattern
paths:
  - 'tools/template.html'
  - 'tools/tests/video_test.py'
---

## QAROR

Har bir harf/so‘z tovushi `new.islom.uz/mp3/soniy/<id>.aac`, dars yozuvi `…/mp3/pages/<n>.aac`, oyat qiroati
`everyayah.com`, video `youtube-nocookie.com/embed/<id>` dan to‘g‘ridan-to‘g‘ri olinadi. Repoda va sahifada
ularning nusxasi yo‘q. Sahifa GitHub Pages'da turadi.

> Yangilandi 2026-12-29: oyat misollariga qori tanlovi qo‘shildi. Oyatma-oyat fayli yo‘q qori (Badr at-Turkiy) uchun
> butun sura fayli manbadan olinadi va oyatning boshlanish/tugash vaqti orasidagi bo‘lagi chalinadi; vaqtlar
> (`tools/ayah_timings.json`) yig‘ishda sahifaga joylanadi. Tugashni `timeupdate` emas, 25 ms taymer kuzatadi —
> `timeupdate` sekundiga bir necha marta keladi va keyingi oyat boshi eshitilib qolardi.

## O‘RNIGA EMAS

- **Tovushlarni sahifaga ko‘mib qo‘yish** — 1 700 ga yaqin yozuv birovning ishi; ularni ko‘chirib tarqatish
  o‘rniga manbadan ijro etish tanlandi.
- **Claude artifact sifatida chiqarish** — u yerda tashqi saytdan audio/video yuklash bloklangan; tovush chiqmaydi.
- **Videoni yuklab olib joylash** — xuddi shu sabab bilan rad etildi.

## SABAB + DALIL

- Fayl (`file://`) orqali ochilgan sahifa ichida YouTube pleyeri «Error 153» beradi; `localhost` va tarmoq manzili
  orqali xatosiz ochiladi (Chrome'da uch holat ham sinab ko‘rilgan). Shuning uchun `CAN_EMBED` faqat `http(s)` da
  rost: boshqa holda video havola bo‘lib, YouTube'da ochiladi va sababi sahifada yozib qo‘yiladi.
- islom.uz tovush serveri boshqa sahifadan so‘rovni bloklamaydi (`Referer` bilan va usiz 200).
- Kitob API'si (`new.islom.uz/api/v1/books/1`) boshqa manzildan o‘qishga ruxsat bermaydi — shuning uchun matn
  yig‘ish paytida sahifaga joylanadi, brauzerda so‘ralmaydi.

## KUCHDA EKAN

`tools/tests/video_test.py` (fayl va hosting rejimlari), `live_all.py` (har bir tovush haqiqatan chalinishi).
Manba serveri manzilni o‘zgartirsa yoki boshqa saytlarni bloklasa, sahifa jim qoladi — `live_all.py` buni
ko‘rsatadi; sahifada esa «Tovush yuklanmadi» xabari chiqadi.
