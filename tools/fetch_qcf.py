"""Fetch Madinah-mushaf word glyph codes (v1 codes to cross-check the islom.uz source, v2 codes and pages for display) for the ayahs the page uses. Usage: python3 -I fetch_qcf.py refs.txt quran.json out.json"""
import sys, json, subprocess, concurrent.futures as cf
refs, quran, out = sys.argv[1:4]
keys = {f"{int(l.split()[1][:3])}:{int(l.split()[1][3:])}" for l in open(refs)}
S = json.load(open(quran, encoding="utf-8"))["data"]["surahs"]
for sn in [1] + list(range(91, 115)):
    keys |= {f"{sn}:{a['numberInSurah']}" for a in S[sn - 1]["ayahs"]}
keys |= {f"2:{i}" for i in range(1, 6)}
def get(k):
    u = f"https://api.quran.com/api/v4/verses/by_key/{k}?words=true&word_fields=code_v1,v1_page,code_v2,v2_page,text_uthmani,char_type_name"
    for _ in range(4):
        r = subprocess.run(["curl", "-s", "-m", "30", u], capture_output=True, text=True).stdout
        try:
            v = json.loads(r)["verse"]
            return k, [[w["char_type_name"], w["code_v1"], w["v1_page"], w.get("text_uthmani", ""), w["code_v2"], w["v2_page"]] for w in sorted(v["words"], key=lambda w: w["position"])]
        except Exception:
            continue
    raise SystemExit("failed " + k)
res = dict(cf.ThreadPoolExecutor(6).map(get, sorted(keys)))
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False)
print("ayahs fetched:", len(res), "| pages:", len({w[5] for v in res.values() for w in v}), "| word kinds:", sorted({w[0] for v in res.values() for w in v}))
