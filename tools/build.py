"""Build a single mobile-friendly HTML of "Muallimi soniy" from the islom.uz book API dump.

Usage: python3 -I build.py <book.json> <quran.json> <template.html> <out.html> <yt_lists.json> <qcf.json> <ayah_timings.json>
       python3 -I build.py --refs <quran.json> <refs.txt>     (first step: which ayahs are needed)
"""
import json
import re
import sys
import unicodedata
from bs4 import BeautifulSoup, NavigableString

REFS_ONLY = sys.argv[1] == "--refs"   # python3 build.py --refs <quran.json> <refs.txt>: only list the ayahs the page will use
if REFS_ONLY:
    quran_path, refs_out = sys.argv[2:4]
    book = {"pages": []}
else:
    book_path, quran_path, tpl_path, out_path, yt_path, qcf_path, timings_path = sys.argv[1:8]
    book = json.load(open(book_path, encoding="utf-8"))["data"]
surahs = json.load(open(quran_path, encoding="utf-8"))["data"]["surahs"]
assert len(surahs) == 114, "expected 114 surahs"

SURAH_UZ = """Fotiha|Baqara|Oli Imron|Niso|Moida|An’om|A’rof|Anfol|Tavba|Yunus|Hud|Yusuf|Ra’d|Ibrohim|Hijr|Nahl|Isro|Kahf|Maryam|Toha|Anbiyo|Haj|Mu’minun|Nur|Furqon|Shuaro|Naml|Qasos|Ankabut|Rum|Luqmon|Sajda|Ahzob|Saba’|Fotir|Yosin|Soffot|Sod|Zumar|G‘ofir|Fussilat|Shuro|Zuxruf|Duxon|Josiya|Ahqof|Muhammad|Fath|Hujurot|Qof|Zoriyot|Tur|Najm|Qamar|Rohman|Voqea|Hadid|Mujodala|Hashr|Mumtahana|Soff|Juma|Munofiqun|Tag‘obun|Taloq|Tahrim|Mulk|Qalam|Hoqqa|Maorij|Nuh|Jin|Muzzammil|Muddassir|Qiyomat|Inson|Mursalot|Naba’|Nozi’ot|Abasa|Takvir|Infitor|Mutaffifun|Inshiqoq|Buruj|Toriq|A’lo|G‘oshiya|Fajr|Balad|Shams|Layl|Zuho|Sharh|Tiyn|Alaq|Qadr|Bayyina|Zalzala|Odiyot|Qori’a|Takosur|Asr|Humaza|Fil|Quraysh|Mo’un|Kavsar|Kofirun|Nasr|Masad|Ixlos|Falaq|Nos""".split("|")
assert len(SURAH_UZ) == 114, len(SURAH_UZ)

AR_LETTER = re.compile(r"[\u0621-\u064A\u0671]")
DIAC = re.compile(r"[^\u0621-\u064A\u0671]")
NORM = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ؤ": "و", "ئ": "ي", "ى": "ي"})


def base(word):
    """Bare letters of a word, with alif/waw/ya carriers folded together."""
    return DIAC.sub("", word).translate(NORM)


# ---------- Quran ayahs ----------
AYAHS = []  # (surah, ayah, [tokens])
for s in surahs:
    for a in s["ayahs"]:
        toks = a["text"].replace("\ufeff", "").split()
        if a["numberInSurah"] == 1 and s["number"] not in (1, 9):
            assert base(toks[0]) == "بسم", (s["number"], toks[:4])
            toks = toks[4:]
        AYAHS.append((s["number"], a["numberInSurah"], toks))
AY = {(s, a): t for s, a, t in AYAHS}


def is_word(tok):
    return bool(AR_LETTER.search(tok))


# lesson id -> letter(s) taught
LETTERS = {2: "ا", 3: "ر", 4: "ز", 5: "م", 6: "ت", 7: "ن", 8: "ي", 9: "ب", 10: "ك", 11: "ل",
           12: "و", 13: "ه", 14: "ف", 15: "ق", 16: "ش", 17: "س", 18: "ث", 19: "ص", 20: "ط",
           21: "ج", 22: "خ", 23: "ح", 24: "غ", 25: "ع", 26: "د", 27: "ض", 28: "ذ", 29: "ظ"}

TANWIN = "\u064B\u064C\u064D"
FEATURES = {  # lesson id -> (regex on a word, label)
    30: (r"َا|ٰ|ِي|ُو", "Madli (cho‘ziladigan) harflar qatnashgan oyatlar"),
    31: (r"َا|ٰ|ِي|ُو", "Madli (cho‘ziladigan) harflar qatnashgan oyatlar"),
    32: (r"َا|ٰ|ِي|ُو", "Madli (cho‘ziladigan) harflar qatnashgan oyatlar"),
    33: (r"َا|ٰ|ِي|ُو", "Madli (cho‘ziladigan) harflar qatnashgan oyatlar"),
    34: (r"ِي", "«ي» bilan cho‘ziladigan so‘zlar qatnashgan oyatlar"),
    35: ("\u0651", "Tashdidli harflar qatnashgan oyatlar"),
    36: ("\u0651", "Tashdidli harflar qatnashgan oyatlar"),
    37: ("\u0651", "Tashdidli harflar qatnashgan oyatlar"),
    38: ("\u0651", "Tashdidli harflar qatnashgan oyatlar"),
    39: ("\u064B", "Fatha tanvini qatnashgan oyatlar"),
    40: ("\u064D", "Kasra tanvini qatnashgan oyatlar"),
    41: ("\u064C", "Zamma tanvini qatnashgan oyatlar"),
    42: (f"[{TANWIN}]", "Tanvinli so‘zlar qatnashgan oyatlar"),
    43: (f"\u0651[{TANWIN}]|[{TANWIN}]\u0651", "Tanvinli tashdid qatnashgan oyatlar"),
    44: (r"[ءأإؤئ]", "Hamza qatnashgan oyatlar"),
    45: ("ة", "T-marbuta (ة) qatnashgan oyatlar"),
    46: (r"[ٰۥۦ]", "Yozilmasa-da o‘qiladigan harflar qatnashgan oyatlar"),
    47: ("\u06DF", "Yozilsa-da o‘qilmaydigan harflar qatnashgan oyatlar"),
    50: ("\u0653", "Mad belgisi ( ٓ ) qatnashgan oyatlar"),
}
WIDE = {43, 47, 50}  # rare marks: search the whole Quran, not only short surahs
FIXED = {54: ([(2, 1), (19, 1), (36, 1)], "Qur’ondagi muqatta’a harflar")}

used = set()


def hl(tokens, flags):
    out = []
    for t, f in zip(tokens, flags):
        out.append(f'<b>{t}</b>' if f else t)
    return " ".join(out)


def pick(cands, n=3):
    """cands: list of (score, surah, ayah, flags). Best first, distinct surahs, not reused."""
    res, seen = [], set()
    for score, s, a, flags in sorted(cands, key=lambda c: (-c[0], c[1], c[2])):
        if (s, a) in used or s in seen:
            continue
        res.append((s, a, flags))
        seen.add(s)
        used.add((s, a))
        if len(res) == n:
            break
    return res


def examples_for(lesson_id):
    if lesson_id in FIXED:
        refs, label = FIXED[lesson_id]
        return label, [(s, a, [True] * len(AY[(s, a)])) for s, a in refs]
    cands = []
    if lesson_id in LETTERS:
        target = LETTERS[lesson_id]
        known = {LETTERS[i] for i in LETTERS if i <= lesson_id}
        for s, a, toks in AYAHS:
            words = [t for t in toks if is_word(t)]
            if not 2 <= len(words) <= 6:
                continue
            letters = "".join(base(w) for w in words)
            n_t = letters.count(target)
            if not n_t:
                continue
            frac = sum(ch in known for ch in letters) / len(letters)
            flags = [is_word(t) and target in base(t) for t in toks]
            cands.append((frac + 0.05 * min(n_t, 3), s, a, flags))
        return f"«{target}» harfi qatnashgan oyatlar", pick(cands)
    if lesson_id in (48, 51, 52):
        ID_START = set("يرملون")
        for s, a, toks in AYAHS:
            if not (s == 1 or s >= 78):
                continue
            words = [t for t in toks if is_word(t)]
            if not 2 <= len(words) <= 7:
                continue
            flags = [False] * len(toks)
            for i in range(len(toks) - 1):
                t, nx = toks[i], toks[i + 1]
                if not (is_word(t) and is_word(nx)):
                    continue
                if lesson_id == 48 and nx.startswith("ٱ"):
                    flags[i] = flags[i + 1] = True
                # this Quran text marks "open" tanwin with a small meem after it, and iqlab with the other one
                if lesson_id == 51 and base(nx)[0] in ID_START and (
                        re.search("([\u064B\u064C]\u06ED|\u064D\u06E2)[اى]?$", t) or t.endswith("ن")):
                    flags[i] = flags[i + 1] = True
                if lesson_id == 52 and base(nx)[0] == "ب" and re.search("[\u064B\u064Cن]\u06E2|\u064D\u06ED", t):
                    flags[i] = flags[i + 1] = True
            if any(flags):
                cands.append((sum(flags) / len(words), s, a, flags))
        label = {48: "Vasl (qo‘shib o‘qish) qatnashgan oyatlar", 51: "Idg‘om qatnashgan oyatlar",
                 52: "Iqlob qatnashgan oyatlar"}[lesson_id]
        return label, pick(cands)
    if lesson_id in FEATURES:
        rx, label = FEATURES[lesson_id]
        rx = re.compile(rx)
        for s, a, toks in AYAHS:
            if lesson_id not in WIDE and not (s == 1 or s >= 78):
                continue
            words = [t for t in toks if is_word(t)]
            if not 2 <= len(words) <= 7:
                continue
            flags = [bool(is_word(t) and rx.search(t)) for t in toks]
            if any(flags):
                cands.append((sum(len(rx.findall(t)) for t in toks) / len(words), s, a, flags))
        return label, pick(cands)
    return None, []


if REFS_ONLY:
    with open(refs_out, "w") as f:
        for lesson_id in range(1, 82):
            for s_, a_, _ in examples_for(lesson_id)[1]:
                f.write(f"{lesson_id}\t{s_:03d}{a_:03d}\n")
    print("ayah list written:", refs_out)
    sys.exit(0)

# ---------- Madinah mushaf glyphs ----------
# Each word of the printed Madinah mushaf is one glyph in a per-page font. A word record is
# [kind, v1 glyph, v1 page, Unicode text, v2 glyph, v2 page]: the page shows the v2 glyphs (the current print);
# the v1 glyphs are the ones islom.uz uses for its surah pages and are kept only to cross-check the wording against it.
QCF = json.load(open(qcf_path, encoding="utf-8"))
TIMINGS = json.load(open(timings_path, encoding="utf-8"))
G, P = 4, 5
assert all(len(w) == 6 and w[G].strip() and w[P] for v in QCF.values() for w in v), "qcf.json lacks v2 glyphs: run fetch_qcf.py again"


def esc_attr(t):
    return t.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def qcf_runs(key):
    """[(page, 'glyph glyph ...')] for one ayah, in reading order, end-of-ayah sign included."""
    runs = []
    for w in QCF[key]:
        code, page = w[G], w[P]
        if runs and runs[-1][0] == page:
            runs[-1][1].append(code)
        else:
            runs.append((page, [code]))
    return [(pg, " ".join(codes)) for pg, codes in runs]


def qcf_words(key, tokens, flags):
    """Pair our word tokens (and highlight flags) with the mushaf word glyphs. Pause marks ride with the word before them."""
    words = [w for w in QCF[key] if w[0] == "word"]
    end = [w for w in QCF[key] if w[0] == "end"]
    groups = []
    for t, f in zip(tokens, flags):
        if is_word(t) or not groups:
            groups.append([t, f])
        else:
            groups[-1][0] += " " + t
    assert len(groups) == len(words) and len(end) == 1, (key, len(groups), len(words))
    for (t, f), w in zip(groups, words):   # same word in both texts (alif spellings aside)
        a, b = (re.sub("[ءاـ]", "", base(x)) for x in (t, w[3]))
        assert a == b, (key, t, w[3])
    return [[w[G], t, int(bool(f)), w[P]] for (t, f), w in zip(groups, words)], [end[0][G], end[0][P]]


# ---------- lesson HTML clean-up ----------
ALLOWED = {"div", "span", "p", "br", "hr", "strong", "b"}
SIZE = {"r_m_soniy": "", "r_m_soniy_z": "", "r_m_soniy_s": "s", "r_m_soniy_sx": "sx", "r_m_soniy_sxm": "sxm"}
AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
SURAH_OF = {56: 1, 57: 2, **{58 + i: 91 + i for i in range(24)}}
BASMALA = "بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ"


def surah_html(page):
    """Sections 56-81 use per-page glyph fonts; rebuild them from Unicode text, keeping the audio ids."""
    sn = SURAH_OF[page["id"]]
    soup = BeautifulSoup(page["description"], "html.parser")
    spans = soup.find_all("span", class_="qplay")
    parts, ayah = [], 1
    used_glyphs = []
    total = len(surahs[sn - 1]["ayahs"])
    for sp in spans:
        glyphs = len(re.sub(r"\s", "", sp.get_text()))
        got, texts = 0, []
        while ayah <= total and got < glyphs - 1:
            toks = AY[(sn, ayah)] if not (sn == 1 and ayah == 1) else BASMALA.split()
            got += len(toks) + 1  # the page fonts draw pause marks and the ayah end as glyphs of their own
            fallback = " ".join(toks) + "\u00A0\u06DD" + str(ayah).translate(AR_DIGITS)
            runs = [f'<span class="qg" data-p="{pg}" data-g="{esc_attr(run)}">{fallback if n_run == 0 else ""}</span>'
                    for n_run, (pg, run) in enumerate(qcf_runs(f"{sn}:{ayah}"))]
            texts.append(f'<span class="av" data-a="{ayah}">{" ".join(runs)}</span>')   # one ayah: marked while a reciter reads it
            used_glyphs.extend(c for w in QCF[f"{sn}:{ayah}"] for c in w[1] if not c.isspace())
            ayah += 1
        if abs(got - glyphs) > 1:
            print(f"  ! surah {sn}: span {sp['id']} glyphs={glyphs} matched={got}", file=sys.stderr)
        parts.append(f'<span class="q ay" data-s="{int(sp["id"])}">{" ".join(texts)}</span>')
    # the source page shows exactly these glyphs (it only orders the ayah-end signs differently): same words, word for word (v1 coding)
    src_glyphs = sorted(re.sub(r"\s", "", "".join(sp.get_text() for sp in spans)))
    assert src_glyphs == sorted(used_glyphs), (sn, len(src_glyphs), len(used_glyphs))
    bsm = " ".join(w[G] for w in QCF["1:1"] if w[0] == "word")
    head = "" if sn == 1 else f'<div class="bsm"><span class="qg" data-p="1" data-g="{esc_attr(bsm)}">{BASMALA}</span></div>'
    return f'{head}<div class="ayat">{" ".join(parts)}</div>', ayah - 1


ZWJ = "\u200d"


def plain_forms(text):
    """The source types letter shapes (start / middle / end of a word) as fixed 'presentation form' characters, which most
    fonts lack. Write the ordinary letter with joiners instead, so the lesson font itself draws the same shape."""
    out, pending = [], False
    for ch in text:
        dec = unicodedata.decomposition(ch) if "\uFE70" <= ch <= "\uFEFC" else ""
        if not dec:
            if pending and not unicodedata.combining(ch):
                out.append(ZWJ)
                pending = False
            out.append(ch)
            continue
        kind, *codes = dec.split()
        if pending:
            out.append(ZWJ)
            pending = False
        if kind in ("<medial>", "<final>"):
            out.append(ZWJ)
        out.append("".join(chr(int(c, 16)) for c in codes))
        pending = kind in ("<initial>", "<medial>")
    if pending:
        out.append(ZWJ)
    return "".join(out)


def reverse_clusters(text):
    """Reverse a string letter by letter, keeping each letter's harakat attached to it."""
    clusters = []
    for ch in text:
        if unicodedata.combining(ch) and clusters:
            clusters[-1] += ch
        else:
            clusters.append(ch)
    # brackets are mirrored by the browser in right-to-left text, so a reversed pair has to be swapped back
    return "".join(reversed(clusters)).translate(str.maketrans("()[]«»", ")(][»«"))


def clean_html(page):
    soup = BeautifulSoup(page["description"], "html.parser")
    for e in soup.find_all(True):
        if e.name not in ALLOWED:
            e.decompose()
    for e in soup.find_all(class_="m_soniy_b"):
        e.decompose()
    for e in soup.find_all("p"):
        if not e.get_text(strip=True):
            e.decompose()
    # the source has a few items typed straight into a row without their <span>; give them one back
    for row in soup.find_all("div"):
        if not any(c in SIZE for c in row.get("class", [])):
            continue
        for k in list(row.children):
            if not (isinstance(k, NavigableString) and k.strip()):
                continue
            prev, nxt = k.find_previous_sibling("span"), k.find_next_sibling("span")
            sp = soup.new_tag("span")
            sp.string = k.strip()
            ids = [int(x["id"]) for x in (prev, nxt) if x is not None and x.get("id", "").isdigit()]
            if len(ids) == 2 and abs(ids[0] - ids[1]) == 2 and re.search("[\u0621-\u064A\uFB50-\uFEFC]", k):
                sp["class"] = prev.get("class")  # the sound between its two neighbours belongs to it
                sp["id"] = str(sum(ids) // 2)
                print(f"  restored item {sp['id']} in lesson {page['id']}: {k.strip()}", file=sys.stderr)
            else:
                sp["class"] = ["m_soniy_in"]
            k.replace_with(sp)
    # Outside "right_to_arabic" rows the site draws every item with unicode-bidi:bidi-override in an LTR row,
    # so the source stores those words back to front (last letter first). Put them into real reading order.
    for e in soup.find_all("span"):
        cls = e.get("class") or []
        if not any(c in cls for c in ("m_soniy_in", "m_soniy_in_x", "m_soniy_i")):
            continue
        if e.find_parent(class_="right_to_arabic") is not None:
            continue
        if any(not isinstance(k, NavigableString) for k in e.children):
            continue  # a sign with its own caption (lesson 39), not a word
        t = e.get_text()
        if re.search(r"[\u0400-\u04FFA-Za-z]", t):  # a sentence in Uzbek: only its Arabic words were stored reversed
            AR = r"[\u0600-\u06FF\uFB50-\uFEFC]+"
            e.string = re.sub(f"{AR}(?: +{AR})*", lambda m: reverse_clusters(m.group(0)), t)
        else:
            e.string = reverse_clusters(t)
    # "اَ كَلَتْ": the source puts a space after a leading alif only to keep the two glyphs apart; it is one word
    for e in soup.find_all("span"):
        if len(e.contents) == 1 and isinstance(e.contents[0], NavigableString):
            t = str(e.contents[0])
            m = re.fullmatch(r"(\s*ا[\u064B-\u0652]*) ([^\s\-–]+\s*)", t)
            if m:
                e.string = m.group(1) + m.group(2)
    # small "silent letter" marks: the source places them by hand in pixels against its own row font size;
    # keep the same placement in em so it follows our font size instead of guessing which letter they belong to
    ROW_PX = {"r_m_soniy": 55, "r_m_soniy_z": 50, "r_m_soniy_s": 48, "r_m_soniy_sx": 45, "r_m_soniy_sxm": 35}
    mark_style = {}
    for e in soup.find_all("span"):
        st = re.sub(r"\s+", "", e.get("style", ""))
        if "position:absolute" not in st:
            continue
        ch, holder = e.get_text().strip(), e.find_parent("span")
        # two of these marks are ordinary combining signs whose letter is not in doubt: write them where they belong
        if ch == "\u06E4":      # madda sign: on the long alif before the hamza, as the source itself writes "لاٰۤ" elsewhere
            e.extract()
            text = holder.get_text()
            assert text.count("\u0670") == 1, (page["id"], text)
            holder.string = text.strip().replace("\u0670", "\u0670\u06E4")
            continue
        if ch == "\u0656":      # small alif below: it stands before the word, under its first letter
            nxt = e.next_sibling
            e.extract()
            word = str(nxt).strip()
            assert AR_LETTER.match(word), (page["id"], word)
            holder.string = word[0] + "\u0656" + word[1:]
            continue
        row = e.find_parent("div", class_=lambda c: c and c in ROW_PX)
        base = ROW_PX[next(c for c in row["class"] if c in ROW_PX)] if row else 55
        px = lambda prop: float((re.search(prop + r":(-?[\d.]+)px", st) or [0, 0])[1])
        own = px("font-size") or base
        mark_style[id(e)] = (f"font-size:{own / base:.3f}em;margin-top:{px('margin-top') / own:.3f}em;"
                             f"margin-right:{px('margin-right') / own:.3f}em")
        if holder is not None and "tx" not in (holder.get("data-wrap") or ""):
            holder["data-wrap"] = "tx"
    for e in soup.find_all(True):
        if e.attrs is None:
            continue
        style = re.sub(r"\s+", "", e.get("style", ""))
        old = e.get("class", [])
        new = []
        sid = e.get("id")
        if e.name == "div" and any(c in SIZE for c in old):
            size = next(SIZE[c] for c in old if c in SIZE)
            new = ["row"] + ([size] if size else [])
            if "right_to_arabic" not in old:  # source lists these left-to-right; put them in reading order
                kids = [k for k in e.children if not isinstance(k, NavigableString)]
                e.clear()
                for k in reversed(kids):
                    e.append(k)
        elif "qplay" in old and sid and sid.isdigit():
            new = ["q"] + (["x"] if "m_soniy_in_x" in old else []) + (["kal"] if "kalima" in old else [])
        elif any(c in old for c in ("m_soniy_in", "m_soniy_in_x", "m_soniy_i", "qplay")):
            new = ["it"] + (["x"] if "m_soniy_in_x" in old else [])
        elif "mad_w" in old:
            new = ["grp"]
        elif "m_soniy" in old:
            new = ["blk"]
        elif "position:absolute" in style:
            new = ["mk"]
        elif "text-align:center" in style:
            m = re.search(r"font-size:(\d+)px", style)
            px = int(m.group(1)) if m else 0
            new = ["arh"] if px >= 40 else ["h3"] if px >= 20 else ["tc"]
        wrap = e.get("data-wrap")
        e.attrs = {}
        if id(e) in mark_style:
            e["style"] = mark_style[id(e)]
        if wrap:   # chips are flex boxes; the marks need ordinary inline text flow around them to sit where the source put them
            inner = soup.new_tag("span")
            inner["class"] = ["tx"]
            for k in list(e.contents):
                inner.append(k.extract())
            e.append(inner)
        if new:
            e["class"] = new
        if new[:1] == ["q"]:
            e["data-s"] = sid
    for node in soup.find_all(string=True):
        if re.search("[\uFE70-\uFEFC]", node):
            node.replace_with(plain_forms(str(node)))
    html = str(soup)
    html = re.sub(r"\s+", " ", html).replace("&nbsp;", " ").strip()
    assert not re.search("[\uFB50-\uFDFF\uFE70-\uFEFC]", html), page["id"]
    assert "<script" not in html and "onclick" not in html
    return html


lessons = []
intro = BeautifulSoup(book["description"], "html.parser")
for e in intro.find_all(True):
    e.attrs = {}
lessons.append({"id": 0, "t": "Кириш", "h": str(intro), "ar": ""})

for page in book["pages"]:
    pid = page["id"]
    if pid in SURAH_OF:
        html, n = surah_html(page)
        ar = ""
    else:
        html = clean_html(page)
        ar = LETTERS.get(pid, "")
    label, ex = examples_for(pid)
    item = {"id": pid, "t": page["title"].strip(), "h": html, "ar": ar}
    if pid in SURAH_OF:
        # whole-surah listening: surah, number of ayahs shown, and each ayah's [start, end] ms in the one-file reciter's recording
        # (index 0 is the basmala read before the surah; Fatiha has none apart from its first ayah)
        sn = SURAH_OF[pid]
        item["sa"] = {"s": sn, "n": n, "t": [TIMINGS.get(f"{sn:03d}{a:03d}") for a in range(n + 1)]}
        assert all(item["sa"]["t"][1:]) and (sn == 1) == (item["sa"]["t"][0] is None), ("timings", sn)
        assert all(x[1] <= y[0] for x, y in zip([t for t in item["sa"]["t"] if t], [t for t in item["sa"]["t"] if t][1:])), ("timings out of order", sn)
    if page.get("audio"):
        item["au"] = page["audio"]
    if ex:
        item["xl"] = label
        item["x"] = []
        for s, a, flags in ex:
            words, end = qcf_words(f"{s}:{a}", AY[(s, a)], flags)
            # "t": where this ayah starts and ends (ms) inside a whole-surah recording, for the reciter who has no per-ayah files
            item["x"].append({"s": s, "a": a, "n": SURAH_UZ[s - 1], "w": words, "e": end, "t": TIMINGS[f"{s:03d}{a:03d}"]})
    lessons.append(item)

assert [l["id"] for l in lessons] == list(range(82)), "lesson ids are not contiguous"
n_ex = sum(len(l.get("x", [])) for l in lessons)
print(f"lessons={len(lessons)} with_examples={sum('x' in l for l in lessons)} examples={n_ex}")
with open(out_path + ".refs.txt", "w") as f:
    for l in lessons:
        for x in l.get("x", []):
            f.write(f"{l['id']}\t{x['s']:03d}{x['a']:03d}\n")

# ---------- similar-letter drills ----------
GROUPS = [
    ("س ص ث", [("س", "sin"), ("ص", "sod"), ("ث", "sa")],
     ["«Sin» — til uchi pastki old tishlar orqasida, ingichka «s».",
      "«Sod» — xuddi shu joydan, lekin til orqasi ko‘tarilib, qalin chiqadi.",
      "«Sa» — til uchi yuqori old tishlar uchiga tegadi (inglizcha «think» so‘zidagi tovush kabi)."]),
    ("ه ح خ", [("ه", "ha (yumshoq)"), ("ح", "ha (bo‘g‘iz)"), ("خ", "xo")],
     ["«Ha» (ه) — bo‘g‘izning eng quyi qismidan, yengil nafas bilan.",
      "«Ha» (ح) — bo‘g‘izning o‘rtasidan, siqilib chiqadigan jarangsiz tovush.",
      "«Xo» — bo‘g‘izning yuqori qismidan, qalin va xirillab chiqadi."]),
    ("ت ط", [("ت", "ta"), ("ط", "to")],
     ["«Ta» — til uchi yuqori old tishlar tubida, ingichka.",
      "«To» — o‘sha joydan, lekin til orqasi ko‘tarilib, qalin chiqadi."]),
    ("د ض", [("د", "dal"), ("ض", "zod")],
     ["«Dal» — til uchi yuqori old tishlar tubida, ingichka va jarangli.",
      "«Zod» — tilning yon qirrasi yuqori oziq tishlarga tegib, qalin chiqadi."]),
    ("ز ذ ظ", [("ز", "za"), ("ذ", "zal"), ("ظ", "zo")],
     ["«Za» — til uchi pastki old tishlar orqasida, jarangli «z».",
      "«Zal» — til uchi yuqori old tishlar uchiga tegadi, ingichka (inglizcha «this» so‘zidagi tovush kabi).",
      "«Zo» — «zal» chiqadigan joydan, lekin qalin."]),
    ("ك ق", [("ك", "kof"), ("ق", "qof")],
     ["«Kof» — til orqasi tanglayga tegadi, ingichka «k».",
      "«Qof» — undan chuqurroqda, til tubi yumshoq tanglayga tegib, qalin chiqadi."]),
    ("ا ع", [("ا", "alif"), ("ع", "ayn")],
     ["«Alif» (hamza) — bo‘g‘izning eng quyi qismidan, oddiy unli boshlanishi kabi.",
      "«Ayn» — bo‘g‘izning o‘rtasidan, siqilib chiqadigan jarangli tovush."]),
]
LESSON_OF = {v: k for k, v in LETTERS.items()}
MARK = {"\u064E": "a", "\u0650": "i", "\u064F": "u"}


def items_of(lesson_id):
    soup = BeautifulSoup(lessons[lesson_id]["h"], "html.parser")
    return [(int(e["data-s"]), e.get_text().strip(), "x" in e.get("class", [])) for e in soup.find_all(class_="q")]


madd = {}  # (letter, form) -> (id, text), from the first table of lesson 30
for iid, text, _ in items_of(30):
    if not 621 <= iid <= 704:
        continue
    first = base(unicodedata.normalize("NFKC", text))[0]
    form = "A" if "\u0670" in text else "I" if "\u0650" in text else "U" if "\u064F" in text else None
    assert form, (iid, text)
    madd.setdefault((first, form), (iid, text))

pair_items = []
for lid in range(2, 30):
    for iid, text, _ in items_of(lid):
        m = re.fullmatch(r"(\S+)\s*[-–]\s*(\S+?)\.?", text)
        if m:
            pair_items.append((iid, text, base(m.group(1)), base(m.group(2))))

drills = []
for title, letters, tips in GROUPS:
    chars = {c for c, _ in letters}
    L = []
    for ch, nm in letters:
        forms = {}
        for iid, text, big in items_of(LESSON_OF[ch]):
            marks = [MARK[c] for c in text if c in MARK]
            if big and len(marks) == 1:
                forms[marks[0]] = {"id": iid, "t": ch + next(c for c in text if c in MARK)}
        assert set(forms) == {"a", "i", "u"}, (ch, forms)
        for f in "AIU":
            if (ch, f) in madd:
                forms[f] = {"id": madd[(ch, f)][0], "t": madd[(ch, f)][1]}
        L.append({"ch": ch, "nm": nm, "f": forms})
    common = [f for f in "aiuAIU" if all(f in l["f"] for l in L)]
    P = []
    for iid, text, w1, w2 in pair_items:
        if len(w1) == len(w2):
            diff = [(x, y) for x, y in zip(w1, w2) if x != y]
            if diff and all(x in chars and y in chars for x, y in diff):
                P.append({"id": iid, "t": text.rstrip(".")})
    drills.append({"n": title, "tip": tips, "L": L, "fs": common, "P": P})
    print(f"drill {title}: forms={''.join(common)} book pairs={len(P)}")

# ---------- video lessons (YouTube, Jahongir qori Ne'matov) ----------
YT = json.load(open(yt_path, encoding="utf-8"))


def vclean(t):
    t = re.sub(r"\s*\|\s*(Жаҳонгир қори Неъматов|Jahongir qori Ne.matov)\s*$", "", t)
    return re.sub(r"\s*\|\s*Qur'on o'qishni o'rganamiz\s*$", "", t).replace("Qur'on o'qishni o'rganamiz | ", "").strip()


videos = {i: [] for i in range(82)}   # lesson id -> [{id, t, k, s}]


def add(lesson_id, vid, title, kind, short=False):
    if not any(v["id"] == vid for v in videos[lesson_id]):
        videos[lesson_id].append({"id": vid, "t": vclean(title), "k": kind, "s": int(short)})


# "Алиф-Йо" course: the same primer, lesson by lesson. Its numbering drifts from the book's, so map by number AND check the title.
alif = {}
for vid, title in YT["alif"]:
    m = re.match(r"(\d+)-(?:дарс|dars)", title)
    if m:
        alif[int(m.group(1))] = (vid, title)
assert sorted(alif) == list(range(1, 69)), sorted(alif)
LETTER_KEY = {3: "Ро ", 4: "За ", 5: "Мим", 7: "Нун", 6: "Та ", 8: "Йо", 9: "Ба ", 10: "Каф", 11: "Лам", 12: "Вав", 13: "Ҳа ",
              14: "Фа ", 15: "Қоф", 16: "Шин", 17: "Син", 18: "Са ", 19: "Сод", 20: "То ", 21: "Жим", 22: "Хо ", 23: "Ҳа ",
              24: "Ғойн", 25: "Аъйн", 26: "Дал", 27: "Дод", 28: "Зал", 29: "Зо "}
COURSE = {1: [1, 53], 2: [2], 6: [7], 7: [6]}                      # course lesson -> book lessons
COURSE.update({n: [n] for n in range(3, 30) if n not in (6, 7)})
COURSE.update({n: [30, 31, 32, 33, 34] for n in range(30, 37)})    # 7 parts on madd vs 5 book lessons: offer all parts
COURSE.update({37: [35], 38: [36], 39: [37], 40: [38]})            # tashdid: 4 parts, 4 book lessons
COURSE.update({41: [39, 40, 41, 42], 42: [39, 40, 41, 42], 43: [43], 44: [44], 45: [44], 46: [45], 47: [46], 48: [46],
               49: [47], 50: [47], 51: [47], 52: [48], 53: [49], 54: [50], 55: [51], 56: [52], 57: [54], 58: [54]})
COURSE.update({n: [55] for n in range(59, 69)})
TITLE_KEY = {1: "исмлари", 2: "талаффуз", 30: "Мадли", 36: "Мадли", 37: "Ташдидли", 40: "Ташдидли", 41: "Танвинли", 42: "Танвинли",
             43: "Танвинли ташдид", 44: "ҳамза", 45: "ҳамза", 46: "марбута", 47: "Ёзилмасада", 48: "Ёзилмасада", 49: "Ёзилсада",
             50: "Yozilsada", 51: "Yozilsada", 52: "Vasl", 53: "Vaqf", 54: "Mad", 55: "Idg'om", 56: "Iqlob", 57: "Alloh lafzi",
             58: "Sura boshidagi", 59: "Iymon kalimalari"}
for n, books in sorted(COURSE.items()):
    vid, title = alif[n]
    for bk in books:
        if bk in LETTER_KEY and n < 30:
            assert f"{LETTER_KEY[bk]}" in title.split(":")[1] + " ", (n, bk, title)
        add(bk, vid, title, "dars")
    if n in TITLE_KEY:
        assert TITLE_KEY[n] in title, (n, title)

# ten-times-repeated shorts, one letter each
SHORT_OF = {"Alif": 2, "Ba": 9, "Ta": 6, "Sa": 18, "Jiym": 21, "Ha": 23, "Xo": 22, "Dal": 26, "Zal": 28, "Ro": 3}
for vid, title in YT["shorts"]:
    add(SHORT_OF[title.split()[0]], vid, title if "harfi" in title else title + " harfi — 10X takror", "10x", True)

# surah lessons: "Qur'on o'qishni o'rganamiz" (explained reading) and "10X takror" (repetition)
def sname(title):
    m = re.search(r"([A-Za-z'’ʼ‘-]+) surasi", title)
    if not m:
        return None
    n = re.sub(r"['’ʼ‘-]", "", m.group(1).lower())
    return n.replace("aa", "a").replace("uu", "u").replace("iy", "i")


SURAH_KEY = {56: ["fotiha"], 57: ["baqara"], 58: ["shams"], 59: ["layl"], 60: ["zuho"], 61: ["sharh"], 62: ["tin"], 63: ["alaq"],
             64: ["qadr"], 65: ["bayyina"], 66: ["zalzala"], 67: ["adiat"], 68: ["qoria"], 69: ["takasur"], 70: ["asr"],
             71: ["humaza"], 72: ["fil"], 73: ["quraysh"], 74: ["maun", "moun"], 75: ["kavsar"], 76: ["kafirun"], 77: ["nasr"],
             78: ["masad"], 79: ["ixlos"], 80: ["falaq"], 81: ["nas"]}
KEY_TO_LESSON = {k: l for l, ks in SURAH_KEY.items() for k in ks}
for vid, title in YT["quron"]:
    n = sname(title)
    if n in KEY_TO_LESSON and (n != "baqara" or "(1-5" in title):
        add(KEY_TO_LESSON[n], vid, title, "sura")
for vid, title in YT["x10"] + [v for v in YT["alif"] if "10X" in v[1]]:
    n = sname(title)
    if n in KEY_TO_LESSON:
        add(KEY_TO_LESSON[n], vid, title, "10x")
missing = [l for l in SURAH_KEY if not any(v["k"] == "sura" for v in videos[l])]
assert not missing, missing

# deeper tajwid lectures for the four rule lessons they match by name
taj = {int(m.group(1)): (vid, title) for vid, title in YT["tajvid"] for m in [re.match(r"Tajvid darsi \| (\d+) \|", title)] if m}
for bk, n, key in ((49, 26, "Vaqf"), (50, 15, "Mad"), (51, 8, "Idg'om"), (52, 9, "Iqlob")):
    assert key in taj[n][1], taj[n]
    add(bk, taj[n][0], taj[n][1], "tajvid")

for l in lessons:
    if videos[l["id"]]:
        l["v"] = videos[l["id"]]
for d in drills:
    for letter in d["L"]:
        letter["v"] = [v for v in videos[LESSON_OF[letter["ch"]]] if v["k"] in ("dars", "10x")]
print("videos:", sum(len(v) for v in videos.values()), "links on", sum(bool(v) for v in videos.values()), "lessons; none on:",
      [i for i, v in videos.items() if not v])
with open(out_path + ".videos.txt", "w", encoding="utf-8") as f:
    seen = {}
    for vs in videos.values():
        for v in vs:
            seen[v["id"]] = v
    for v in seen.values():
        f.write(f"{v['id']}\t{v['s']}\t{v['t']}\n")

data = json.dumps(lessons, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
tpl = open(tpl_path, encoding="utf-8").read()
assert "/*__DATA__*/" in tpl
assert "/*__DRILLS__*/" in tpl
ddata = json.dumps(drills, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
open(out_path, "w", encoding="utf-8").write(tpl.replace("/*__DATA__*/", data).replace("/*__DRILLS__*/", ddata))
print("written", out_path, len(data) // 1024, "KB data")
