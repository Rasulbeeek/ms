---
name: yozuv-ogirish-qatlami
description: "Kirill/lotin: har matn asl yozuvida yoziladi (kitob va ayrim video nomlari — kirill, interfeys — lotin), `localize()` sahifadagi hamma matn tugunlarini tanlangan yozuvga o‘giradi va asl nusxani saqlab qoladi; `MutationObserver` keyin qo‘shilgan matnni ham ushlaydi."
index: "kirill/lotin: matn asl yozuvida yoziladi, bitta qatlam sahifadagi hamma matnni o‘giradi"
metadata:
  type: pattern
paths:
  - 'tools/template.html'
  - 'tools/tests/script_test.py'
---

## QAROR

Kodda hech qayerda «agar kirill bo‘lsa…» shartli matn yo‘q. Matn qanday yozuvda bo‘lsa, shundayligicha DOM'ga
qo‘yiladi; `localize()` har matn tugunining aslini `WeakMap` da saqlab, `conv()` natijasini yozadi. Tugma bosilganda
sahifa qayta chizilmaydi — faqat shu qatlam qayta yuradi, shuning uchun sinov o‘rtasida ham holat saqlanadi.
`lang="ar"` ichidagi matnga va `data-keep` ga tegilmaydi.

## O‘RNIGA EMAS

- **Ikki tilli lug‘at (har satr ikki nusxada)** — 200 dan ortiq satr va 128 ta video nomi; yangi satr
  qo‘shilganda biri unutiladi. Rad etildi.
- **Tugma bosilganda sahifani qayta chizish** (birinchi versiya) — sinov va takrorlash holatini yo‘qotardi,
  yordamchi ekranlar esa umuman o‘girilmasdi.

## SABAB + DALIL

- Lotin → kirill qoidalari bir tomonlama emas: `o‘`/`g‘` (har qanday tutuq belgisi bilan), `sh`, `ch`, `yo/yu/ya/ye`,
  so‘z boshidagi `e` → `э`, `s’h` → `сҳ` (mus’haf → мусҳаф), tutuq → `ъ`. Namunalar `script_test.py` da.
- Manba matnlarida uch xil tutuq belgisi uchraydi (`'`, `ʻ`, `ʼ`) va turkcha `ş`; `latNorm` ularni bitta uslubga
  keltiradi, aks holda lotinda «oʻqiladi» va «o‘qilishi» yonma-yon turardi.

## KUCHDA EKAN

`script_test.py`: har ikki yozuvda hamma ekran aylanib chiqiladi — begona yozuvdagi harf qolmasligi, hech narsa
toshmasligi va qirqilmasligi; yozuvni almashtirib qaytarish matnni aynan tiklashi. O‘girilmasligi kerak bo‘lgan
nom (`YouTube`, sayt manzillari, shrift nomlari, `10X`) — `KEEP_RE` da; test ro‘yxati (`ALLOW`) u bilan birga
yangilanadi.
