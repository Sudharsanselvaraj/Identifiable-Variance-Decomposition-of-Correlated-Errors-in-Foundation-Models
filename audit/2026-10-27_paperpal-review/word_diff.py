"""Word-level reconstruction of Paperpal's edits from pages.json (original vs edited text per page)."""
import json, difflib, re, sys
pg = json.load(open("audit/2026-10-27_paperpal-review/pages.json")); ops = []
tok = lambda t: re.findall(r"\w+(?:[-'’]\w+)*|[^\w\s]", t)
for pno, o, n in pg:
    a, b = tok(re.sub(r"\s+", " ", o)), tok(re.sub(r"\s+", " ", n))
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal": continue
        ops.append(dict(page=pno, tag=tag, orig=" ".join(a[i1:i2]), new=" ".join(b[j1:j2]), ctx_before=" ".join(a[max(0, i1 - 6):i1]), ctx_after=" ".join(a[i2:i2 + 6])))
json.dump(ops, open("audit/2026-10-27_paperpal-review/word_ops.json", "w"), indent=1, ensure_ascii=False); print(len(ops))
