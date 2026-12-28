---
name: manba-sozlari-teskari
description: "islom.uz nashri `right_to_arabic` belgisi yo‘q qatorlarda (3–18-darslar) so‘zlarni oxirgi harfidan boshlab saqlaydi va `unicode-bidi: bidi-override` bilan chapdan o‘ngga chizadi; sahifa ularni harfma-harf o‘qish tartibiga o‘giradi."
index: "islom.uz 3–18-darslardagi so‘zlarni oxirgi harfidan boshlab saqlaydi; sahifa ularni o‘qish tartibiga o‘giradi"
metadata:
  type: pattern
paths:
  - 'tools/build.py'
  - 'tools/tests/order_test.py'
---

## QAROR

`right_to_arabic` ajdodi yo‘q har bir bo‘lak (`m_soniy_in`, `m_soniy_in_x`, `m_soniy_i`) matni klasterlar bo‘yicha
(harf + unga tegishli harakatlar) teskari aylantiriladi (`reverse_clusters`). Qator ichidagi bo‘laklar tartibi ham
o‘giriladi, sahifada esa hamma qator `direction: rtl`. Qavslar almashtiriladi (brauzer RTL matnda ularni ko‘zguda
chizadi). O‘zbekcha gap bo‘lsa, faqat ichidagi arabcha so‘zlar o‘giriladi.

## O‘RNIGA EMAS

Manbadagidek `unicode-bidi: bidi-override` bilan chizish. Rad etildi: bunda brauzer harflarni teskari mantiqiy
tartibda ulaydi (ulanish noto‘g‘ri tomonda chiqadi), qator tor ekranda sinsa, o‘qish tartibi buziladi, matnni
nusxalash va ekran o‘quvchilari teskari so‘z beradi.

## SABAB + DALIL

- Manba CSS: `.m_soniy_in { unicode-bidi: bidi-override }`, `.right_to_arabic { direction: rtl }` — jonli saytda
  o‘lchangan; `right_to_arabic` yo‘q qatorda bo‘laklar chapdan o‘ngga joylashgan (tovush raqami kamayib boradi).
- Manbadagi `مْاَ` (645 652 627 64E) — kitobdagi `اَمْ`. Sukunli harf bilan boshlanadigan so‘z arab tilida
  bo‘lmaydi: manba tartibida shunday 152 ta so‘z bor edi, o‘girilgandan keyin 0.

## KUCHDA EKAN

`tools/tests/order_test.py`: har bo‘lak kutilgan o‘qish tartibi bilan solishtiriladi va sukun bilan boshlanadigan
so‘zlar sanaladi. Manba biror kun mantiqiy tartibga o‘tsa, shu test qizaradi — o‘shanda o‘girishni olib tashlash
kerak, ustiga yana bir marta o‘girish emas.
