# Muallimi soniy

Mobil o‘quv sahifa: **https://rasulbeeek.github.io/ms/**

Harf va so‘zlarning tovushi, darslar bo‘yicha video, sinovlar, o‘xshash harflar mashqi, xatolarni takrorlash,
Madina mus’hafi yozuvidagi oyat misollari. Lotin va kirill yozuvida.

## Tuzilishi

| Yo‘l | Nima |
| --- | --- |
| `index.html` | Tayyor sahifa (bitta fayl). **Qo‘lda tahrirlanmaydi** — `tools/build.py` yozadi. |
| `tools/build.py` | Manba ma’lumotlaridan `index.html` ni yig‘adi; ichida manbaga moslik tekshiruvlari bor. |
| `tools/template.html` | Sahifa qolipi: ko‘rinish (CSS) va xulq (JS). |
| `tools/fetch_qcf.py` | Oyatlar uchun Madina mus’hafi so‘z belgilarini quran.com dan oladi. |
| `tools/fetch_timings.py`, `tools/ayah_timings.json` | Oyat misollarining sura yozuvi ichidagi boshlanish/tugash vaqtlari (Badr at-Turkiy qiroati, mp3quran.net). |
| `tools/yt_lists.json` | Jahongir qori Ne’matov kanalidagi pleylistlar ro‘yxati (video id va nomlari). |
| `tools/tests/` | Tekshiruvlar: ma’lumot, o‘qish tartibi, oyatlar, brauzer, sinovlar, video, yozuv, jonli yurish. |
| `docs/wiki/` | Qarorlar va jurnal — **har o‘zgarish shu yerga yoziladi** (`docs/wiki/index.md`). |

## Qayta yig‘ish

Tashqi ma’lumotlar repoda saqlanmaydi, har safar manbasidan olinadi:

```bash
mkdir -p data
curl -s https://new.islom.uz/api/v1/books/1 -o data/book.json                          # kitob (islom.uz nashri)
curl -s https://api.alquran.cloud/v1/quran/quran-uthmani -o data/quran.json            # usmoniy matn (zaxira)
curl -s https://api.quran.com/api/v4/quran/verses/uthmani -o data/qcom.json            # solishtirish uchun ikkinchi manba
python3 tools/build.py --refs data/quran.json data/refs.txt                            # sahifaga qaysi oyatlar kerak
python3 tools/fetch_qcf.py data/refs.txt data/quran.json data/qcf.json                 # ularning mus’haf belgilari
python3 tools/fetch_timings.py data/refs.txt tools/ayah_timings.json                    # oyat vaqtlari (oyat tanlovi o‘zgarganda)
python3 tools/build.py data/book.json data/quran.json tools/template.html index.html tools/yt_lists.json data/qcf.json tools/ayah_timings.json
```

Tekshiruv (Chrome va `pip install playwright beautifulsoup4` kerak; Chrome yo‘li — `CHROME` o‘zgaruvchisi):

```bash
python3 tools/tests/data_test.py   data/book.json index.html
python3 tools/tests/order_test.py  data/book.json index.html
python3 tools/tests/quran_test.py  index.html data/qcom.json data/qcf.json
python3 tools/tests/ui_test.py     file://$PWD/index.html
python3 tools/tests/quiz_test.py   $PWD/index.html
python3 tools/tests/video_test.py  $PWD/index.html
python3 tools/tests/script_test.py file://$PWD/index.html
python3 tools/tests/live_all.py    $PWD/index.html     # har bir tovushni bosib chiqadi (bir necha daqiqa)
python3 tools/tests/qari_test.py   file://$PWD/index.html   # qori tanlovi (oxiriga `all` — har bir oyat, jonli)
python3 tools/tests/wiki_lint.py   .                   # jurnal va qaror sahifalari shakli
```

## Joylashtirish

GitHub Pages `gh-pages` tarmog‘idan chiqadi: `git push origin main && git push origin main:gh-pages`.

## Manbalar

Matn va harf tovushlari — [islom.uz](https://islom.uz/kitob/1) (qori Jahongir Ne’matov); video darslar —
[Jahongir qori Ne’matov YouTube kanali](https://www.youtube.com/@jahongirmuqriy); oyatlar yozuvi — Madina mus’hafi
sahifa shriftlari ([quran.com](https://quran.com/)); oyatlar qiroati — Mahmud Xalil al-Husariy
([everyayah.com](https://everyayah.com/)). To‘liq ro‘yxat sahifaning «Manbalar» bo‘limida.
Tovush va videolar o‘z manbasining serveridan ijro etiladi, bu repoda ularning nusxasi yo‘q.
