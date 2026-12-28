---
name: oquv-shrifti
description: "Dars matni (harf va so‘zlar) Scheherazade New shriftida: Amiri va islom.uz dagi me_quran «مر», «مز» kabi juftlarni ustma-ust bitta shaklga aylantiradi, yangi o‘rganuvchi harflarni ajrata olmaydi. Harf shakllari (so‘z boshi/o‘rtasi/oxiri) manbadagi maxsus belgilar o‘rniga harf + birlashtiruvchi belgi (ZWJ) bilan yoziladi."
index: "dars matni Scheherazade New da (Amiri «مر»ni ustma-ust bog‘laydi); harf shakllari birlashtiruvchi belgi bilan"
metadata:
  type: pattern
paths:
  - 'tools/template.html'
  - 'tools/build.py'
---

## QAROR

`--ar` (dars matni) — Scheherazade New. Mus’haf belgilari o‘z sahifa shriftida, ularning zaxira Unicode matni —
Amiri Quran. Manbadagi `ﻣ ﻤ ﻢ` kabi belgilar yig‘ishda `م` + ZWJ ko‘rinishiga o‘tkaziladi (`plain_forms`).

## O‘RNIGA EMAS

- **Amiri** (birinchi tanlov) — chiroyli, lekin «م + ر/ز» ni majburiy ligatura bilan ustma-ust chizadi;
  `font-variant-ligatures: none` buni o‘chirmaydi (sinab ko‘rilgan).
- **Maxsus shakl belgilarini shundayligicha qoldirish** — Scheherazade New da ular yo‘q; brauzer boshqa shriftga
  o‘tib, yuqori qator qolgan matndan qalin va boshqacha ko‘rinardi.

## SABAB + DALIL

- Foydalanuvchi 5-darsda «رُمْ»dan keyingi so‘zlarda (`اَمَرَ`, `مَرْمَرْ`) harflar qo‘shilib ketganini so‘radi.
  To‘rt shriftda bir xil so‘zlar yonma-yon chizib ko‘rildi: Scheherazade New va Noto Naskh Arabic da «م» va «ر»
  chiziq bo‘ylab alohida ko‘rinadi, Amiri da ustma-ust.
- Darslardagi hamma arab harfi shu shriftda borligi tekshirilgan (hech biri boshqa shriftga o‘tmaydi); ZWJ bilan
  mim to‘rt xil shaklda chiziladi.

## KUCHDA EKAN

`build.py` yig‘ishda dars matnida maxsus shakl belgisi qolmaganini `assert` qiladi. `order_test.py` manba bilan
solishtirishda ikkala yozilishni tenglashtiradi (NFKC, ZWJ olib tashlanadi). Shrift almashtirilsa — avval
yangisida «مَرْمَرْ» ni chizib ko‘ring va 46–47-darslardagi kichik belgilarni qayta tekshiring
([[kichik-belgilar-46-47]]).
