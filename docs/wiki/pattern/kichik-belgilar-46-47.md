---
name: kichik-belgilar-46-47
description: "46–47-darslardagi kichik «vov», «yo» va boshqa belgilar manbada so‘z yoniga piksel bilan qo‘lda qo‘yilgan; sahifa o‘sha o‘lchamlarni qator shriftiga nisbatan `em` ga o‘tkazib saqlaydi. Harfi shubhasiz bo‘lgan ikki belgi (madda, ostki kichik alif) matnga o‘z harfidan keyin yoziladi."
index: "46–47-darslardagi kichik belgilar manbadagi piksel joylashuvi bo‘yicha `em` da qo‘yiladi; madda va kichik alif o‘z harfiga yoziladi"
metadata:
  type: pattern
paths:
  - 'tools/build.py'
  - 'tools/template.html'
---

## QAROR

`position:absolute` li belgi uchun manbadagi `margin-top`/`margin-right`/`font-size` (px) o‘sha qatorning manbadagi
shrift o‘lchamiga bo‘linib `em` ga aylantiriladi va belgiga `style` bo‘lib yoziladi; so‘z `.tx` ichiga o‘raladi
(tugma `inline-flex`, belgi esa oddiy matn oqimiga nisbatan joylashishi kerak). `ۤ` (madda) — yagona `ٰ` dan
keyin; `ٖ` (ostki kichik alif) — so‘zning birinchi harfidan keyin matnga yoziladi.

## O‘RNIGA EMAS

- **Belgini so‘z oxiriga oddiy matn qilib qo‘yish** (birinchi versiya) — belgi harf yonida, noto‘g‘ri balandlikda
  chiqardi.
- **Piksel siljishidan «qaysi harf» ekanini taxmin qilish** — yarim harf xato butunlay boshqa harfni belgilab
  qo‘yadi; taxmin qilingan mazmun xatosi noaniq joylashuvdan yomonroq.

## SABAB + DALIL

Jonli islom.uz bilan yonma-yon solishtirilgan: «لَهۥ», «دٰاود», «اٰمَنوا» da belgi manbadagidek harf ostida/yonida.
Kitobning o‘zi ham «ostiga kichik «vov» belgisi qo‘yilgan harflar» deydi — pastda turishi ataylab.

## KUCHDA EKAN

`quiz_test.py`: 46-darsda 15 ta, 47-darsda 6 ta belgi `em` uslubi bilan va o‘z so‘zi chegarasida. Manba shrifti
boshqa bo‘lgani uchun gorizontal o‘rin yarim harfga farq qilishi mumkin — shrift almashganda ko‘z bilan qarang.
