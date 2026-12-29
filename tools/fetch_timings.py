"""Fetch ayah start/end times (ms) inside whole-surah recordings for the example ayahs and the surah lessons.
Usage: python3 -I fetch_timings.py refs.txt out.json   (reciter: Badr at-Turki, mp3quran.net read 254)"""
import sys, json, subprocess, concurrent.futures as cf
refs_path, out = sys.argv[1:3]
READ = 254
refs = sorted({l.split()[1] for l in open(refs_path)})
# the surah lessons (56-81) play whole surahs: Fatiha, the first five ayahs of Baqara, surahs 91-114 (same mapping as SURAH_OF in build.py)
WHOLE = {1: None, 2: 5, **{s: None for s in range(91, 115)}}
def get(s):
    for _ in range(4):
        r = subprocess.run(["curl", "-s", "-m", "30", f"https://www.mp3quran.net/api/v3/ayat_timing?surah={s}&read={READ}"], capture_output=True, text=True).stdout
        try:
            return s, {x["ayah"]: (x["start_time"], x["end_time"]) for x in json.loads(r)}
        except Exception:
            continue
    raise SystemExit(f"timings failed for surah {s}")
T = dict(cf.ThreadPoolExecutor(6).map(get, sorted({int(r[:3]) for r in refs} | set(WHOLE))))
# ayah 0 in the timings is the basmala read before the surah
for s, last in WHOLE.items():
    refs += [f"{s:03d}{a:03d}" for a in sorted(T[s]) if last is None or a <= last]
    assert s == 1 or 0 in T[s], ("no basmala timing", s)
refs = sorted(set(refs))
res = {}
for r in refs:
    s, a = int(r[:3]), int(r[3:])
    st, en = T[s][a]
    assert 0 <= st < en, (r, st, en)
    assert a + 1 not in T[s] or T[s][a + 1][0] >= en, ("overlaps the next ayah", r)
    res[r] = [st, en]
json.dump(res, open(out, "w"), sort_keys=True)
print("ayahs timed:", len(res))
