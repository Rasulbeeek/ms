---
name: mushaf-sahifa-shriftlari
description: "Suralar (56–81-darslar) va oyat misollari Madina mus’hafining sahifa shriftlarida (har so‘z — bitta belgi, har sahifaga alohida shrift) chiqadi; shrift kelguncha yoki kelmasa o‘rnida Unicode usmoniy matn turadi."
index: "suralar va oyat misollari Madina mus’hafining sahifa shriftlarida, Unicode matn esa zaxira"
metadata:
  type: pattern
paths:
  - 'tools/build.py'
  - 'tools/fetch_qcf.py'
  - 'tools/tests/quran_test.py'
---

## QAROR

> Yangilandi 2026-12-28: shriftlar mus’hafning eski nashridan (`hafs/v1`) hozirgi nashriga (`hafs/v2`) o‘tkazildi —
> foydalanuvchining qo‘lidagi bosma mus’haf shu nashr. `qcf.json` da har so‘z uchun ikkala kod bor: `v2` ekranga
> chiqadi, `v1` faqat islom.uz bilan solishtirish uchun qoladi.

Har oyat ikki ko‘rinishda saqlanadi: mus’haf so‘z belgilari (`data-g`, sahifa raqami `data-p`) va Unicode usmoniy
matn. Sahifa avval Unicode matnni chizadi, keyin `…/fonts/quran/hafs/v1/woff2/p<sahifa>.woff2` shriftini yuklab,
belgilarga almashtiradi (`applyMushaf`). Belgilarga ingichka kontur (`-webkit-text-stroke`) beriladi: shrift chiziqlari
bosma siyohdan ingichka, kontur shaklni o‘zgartirmasdan qalinlikni bosmaga yaqinlashtiradi. Oyat misollarida ajratib ko‘rsatish so‘z bo‘yicha saqlanadi.

## O‘RNIGA EMAS

- **Faqat Unicode matn + umumiy shrift** (birinchi versiya) — matn to‘g‘ri, lekin ko‘rinishi bosma mus’hafdagidek
  emas; foydalanuvchi «Madina Qur’oni bilan bir xil bo‘lsin» deb rad etdi.
- **Bitta umumiy «Uthmanic Hafs» shrifti** — mus’haf uslubida, lekin so‘zlar bosma sahifadagi aniq shaklida emas.

## SABAB + DALIL

- islom.uz suralarda eski nashr (`v1`) sahifa shriftlarini ishlatadi; 26 ta surada uning belgilari quran.com bergan
  `v1` belgilar bilan birma-bir bir xil (yig‘ish paytida `assert`; yagona farq — bitta so‘z ichidagi bo‘sh joy).
- 153 ta oyat misolida bizning so‘zlarimiz mus’haf so‘zlari bilan soni va harflari bo‘yicha juftlanadi (`qcf_words`
  ichidagi `assert`); to‘xtash belgilari o‘zidan oldingi so‘z bilan birga yuradi.
- Unicode matn ikkinchi mustaqil manba bilan solishtiriladi (`quran_test.py`).

## KUCHDA EKAN

Yangi nashrda sahifa raqamlari eskisidan farq qilishi mumkin (30-juzda bir sahifaga suriladi) — shrift raqami
har doim `v2_page` dan olinadi. Yangi nashr shriftlari og‘irroq (bir sahifa o‘rtacha 160 KB, eskisi 3–4 baravar
yengil edi).

`build.py` dagi ikki `assert` va `quran_test.py`. Oyat tanlovi o‘zgarsa: `build.py --refs` → `fetch_qcf.py` →
qayta yig‘ish. Shrift serveri ishlamasa, sahifa buzilmaydi — Unicode matn qoladi (`quiz_test.py` da tekshiriladi).
Belgilar Unicode'ning «maxsus shakllar» bloklarida turadi: tegishli shriftsiz ular ma’nosiz belgilar bo‘lib
ko‘rinadi, shuning uchun `data-g` hech qachon shrift yuklanmasdan matnga qo‘yilmaydi.
