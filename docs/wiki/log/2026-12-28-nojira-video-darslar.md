---
date: 2026-12-28
card: nojira
type: ingest
branch: main
---
# Talaffuzni ustozning o‘zidan ko‘rish: darslarga qorining videolari bog‘landi
- Nega: foydalanuvchi «talaffuzni real misollar bilan qilsak» deb Jahongir qori Ne’matovning «Harflar» pleylistini
  berdi (9 ta qisqa video), keyin «video shu sahifaning o‘zida ochilsin, o‘quvchi fokusi buzilmasin» dedi.
- Natija: kanalda kitob tartibida ketadigan «Алиф-Йо» kursi topildi; har darsga uning videosi, harf darslariga
  «10X takror», suralarga «Qur’on o‘qishni o‘rganamiz», to‘rt qoida darsiga «Tajvid darsi» bog‘landi. Dars to‘rt
  qadamga bo‘lindi: tomosha → tinglab takrorlash → sinov → Qur’onda ko‘rish. `http(s)` da pleyer sahifa ichida;
  so‘z bosilsa video to‘xtaydi. Yangi sahifa: [[tovush-va-video-manbadan]].
- Tekshirilmagan: videolarning ichi (bog‘lash sarlavha bo‘yicha). «Ha harfi — 10X» pleylistdagi alifbo tartibiga
  qarab ح ga bog‘langan.
- Ochiq: «10X» harf videolari davom etyapti (hozir 10 ta harf) — yangilari `tools/yt_lists.json` ga qo‘lda qo‘shiladi.
- Jim tuzoq: kursda 6-dars «nun», 7-dars «ta» — kitobda aksincha. Bog‘lash raqam bo‘yicha emas, sarlavhadagi harf
  nomi bo‘yicha; `build.py` buni `assert` bilan ushlab turadi. Madli (7 qism ↔ 5 dars) va tanvinli (2 ↔ 4)
  darslarda qismlar soni mos kelmaydi — hamma qismlar har darsda ko‘rsatiladi.
