# Wiki — indeks (ms · Muallimi soniy)

Bu wiki keyingi ishni boshlaydigan odam yoki agent uchun: kodga tegishdan oldin «nega bunday, nega boshqacha
emas»ni bilish uchun. Shakl `mahalla-oila-api` wiki'sidan olingan, bitta sahifali loyihaga moslab soddalashtirilgan.

- **Manba:** `tools/build.py`, `tools/template.html`, `tools/tests/`, `git log`.
- **Qoida:** har qo‘shilgan yoki o‘zgartirilgan imkoniyat uchun — bitta jurnal fragmenti. Kodni o‘qib topib
  bo‘lmaydigan bilim paydo bo‘lsa — qaror sahifasi ham.

## Jurnal — `log/`

Har ish alohida faylda: `log/<YYYY-MM-DD>-<KALIT|nojira>-<nom>.md`. Umumiy bitta fayl yo‘q — ikki ish bir faylga
yozmaydi.

```markdown
---
date: 2026-12-28
card: nojira
type: ish            # ish · ingest (yangi wiki sahifa/bilim) · lint (wiki tozalash)
branch: main
---
# Bir gapda: bu ish nima uchun muhim
- Nega: <git'dan ko‘rinmaydigan sabab — kim so‘radi, qaysi xulq noto‘g‘ri edi>
- Natija: <xulq nima o‘zgardi>
- Tekshirilmagan: <nima yurgizilmadi va nega; hammasi tekshirilgan bo‘lsa «yo‘q»>
- Ochiq: <qolgan ish yoki «yo‘q»>
- Jim tuzoq: <bo‘lsa; bo‘lmasa qator tashlanadi>
```

**Yoziladi:** sabab, rad etilgan muqobil, xulq natijasi, tekshirilmay qolgan narsa, ochiq ish, jim tuzoq.
**Yozilmaydi:** «N/N test o‘tdi» kabi yashil raqamlar (dalil — testning o‘zi), qaysi qatorda nima o‘zgargani
(`git log` da bor), shaxsiy ma’lumot va sirlar.

## Qaror sahifalari — `pattern/`

Frontmatter: `name` (fayl nomi), `description` (bir gap), `metadata.type`. To‘rt bo‘lim majburiy:
**QAROR** · **O‘RNIGA EMAS** (rad etilgan muqobil) · **SABAB + DALIL** · **KUCHDA EKAN** (qoidani nima ushlab turibdi).
Eskirgan sahifa o‘chirilmaydi — joyida `> Yangilandi <sana>: …` bilan yangilanadi.

- [[kichik-belgilar-46-47]] — 46–47-darslardagi kichik belgilar manbadagi piksel joylashuvi bo‘yicha `em` da qo‘yiladi; madda va kichik alif o‘z harfiga yoziladi
- [[manba-sozlari-teskari]] — islom.uz 3–18-darslardagi so‘zlarni oxirgi harfidan boshlab saqlaydi; sahifa ularni o‘qish tartibiga o‘giradi
- [[mushaf-sahifa-shriftlari]] — suralar va oyat misollari Madina mus’hafining sahifa shriftlarida, Unicode matn esa zaxira
- [[oquv-shrifti]] — dars matni Scheherazade New da (Amiri «مر»ni ustma-ust bog‘laydi); harf shakllari birlashtiruvchi belgi bilan
- [[tovush-va-video-manbadan]] — tovush va video nusxalanmaydi, manba serveridan ijro etiladi; shuning uchun sahifa `http(s)` da turadi
- [[yozuv-ogirish-qatlami]] — kirill/lotin: matn asl yozuvida yoziladi, bitta qatlam sahifadagi hamma matnni o‘giradi

## Jurnal ro‘yxati

```bash
ls docs/wiki/log/
```
