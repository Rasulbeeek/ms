"""Shape check for docs/wiki. Usage: python3 tools/tests/wiki_lint.py [repo root]"""
import re, sys, pathlib
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".") / "docs" / "wiki"
bad = []
pages = {p.stem: p for p in (root / "pattern").glob("*.md")}
index = (root / "index.md").read_text(encoding="utf-8")
for f in sorted((root / "log").glob("*.md")):
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})-([A-Z][A-Z0-9]+-\d+|nojira)-([a-z0-9-]+)\.md", f.name)
    t = f.read_text(encoding="utf-8")
    fm = re.match(r"---\n(.*?)\n---\n", t, re.S)
    if not m or not fm:
        bad.append(f"{f.name}: file name or frontmatter"); continue
    meta = dict(l.split(":", 1) for l in fm.group(1).splitlines() if ":" in l)
    meta = {k.strip(): v.split("#")[0].strip() for k, v in meta.items()}
    if meta.get("date") != m.group(1) or meta.get("card") != m.group(2): bad.append(f"{f.name}: date/card differ from file name")
    if meta.get("type") not in ("ish", "ingest", "lint"): bad.append(f"{f.name}: type")
    if not meta.get("branch"): bad.append(f"{f.name}: branch")
    body = t[fm.end():]
    if len(re.findall(r"^# ", body, re.M)) != 1: bad.append(f"{f.name}: exactly one heading")
    for key in ("Nega", "Natija", "Tekshirilmagan", "Ochiq"):
        if not re.search(rf"^- {key}: \S", body, re.M): bad.append(f"{f.name}: '- {key}:' missing or empty")
    if re.search(r"\b\d+\s*/\s*\d+\s+(yashil|o‘tdi|passed)", body): bad.append(f"{f.name}: green numbers do not belong in the log")
    for link in re.findall(r"\[\[([^\]]+)\]\]", body):
        if link not in pages: bad.append(f"{f.name}: [[{link}]] has no page")
for name, p in pages.items():
    t = p.read_text(encoding="utf-8")
    if not re.search(rf"^name: {re.escape(name)}$", t, re.M): bad.append(f"{p.name}: name differs from file name")
    for sec in ("## QAROR", "## O‘RNIGA EMAS", "## SABAB + DALIL", "## KUCHDA EKAN"):
        if sec not in t: bad.append(f"{p.name}: section {sec} missing")
    if f"[[{name}]]" not in index: bad.append(f"{p.name}: not listed in index.md")
    for link in re.findall(r"\[\[([^\]]+)\]\]", t):
        if link not in pages: bad.append(f"{p.name}: [[{link}]] has no page")
print("wiki:", len(list((root / 'log').glob('*.md'))), "log entries,", len(pages), "pages;", "OK" if not bad else "PROBLEMS")
for b in bad: print("  ", b)
sys.exit(1 if bad else 0)
