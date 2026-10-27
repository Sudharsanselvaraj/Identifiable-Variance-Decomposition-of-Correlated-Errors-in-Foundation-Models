"""Extract the tracked edits (insertions underlined, deletions struck through, both crimson) from the Paperpal report PDF.
Output: edits.json = list of hunks {page, before_ctx, deleted, inserted, after_ctx}. Read-only on the report."""
import json, sys, pymupdf
SRC = sys.argv[1]; OUT = sys.argv[2]
d = pymupdf.open(SRC); CRIMSON = 11864110
hunks = []; pages_txt = []
for pno, pg in enumerate(d, 1):
    if pno < 3: continue                      # processing report and title page: no body text
    lines = [x for x in pg.get_drawings() if x["type"] == "s" and abs(x["rect"].y0 - x["rect"].y1) < 0.6 and x["rect"].width > 1]
    toks = []                                  # (line_y, x0, char, kind)
    for b in pg.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            for sp in l["spans"]:
                if sp["bbox"][0] > 405: continue
                for ch in sp["chars"]:
                    c = ch["c"]; x0, y0, x1, y1 = ch["bbox"]; kind = "plain"
                    if sp["color"] == CRIMSON and c.strip():
                        h = y1 - y0; kind = "ins"
                        for ln in lines:
                            r = ln["rect"]
                            if r.x0 - 0.6 <= (x0 + x1) / 2 <= r.x1 + 0.6 and y0 - 1 <= r.y0 <= y1 + 1:
                                rel = (r.y0 - y0) / h
                                if 0.35 < rel < 0.72: kind = "del"; break
                    elif sp["color"] == CRIMSON: kind = "ins"
                    toks.append((round(l["bbox"][1]), x0, c, kind))
    toks.sort(key=lambda t: (t[0] // 6, t[1]))
    seq = []; prev = None
    nt = []
    for t in toks:
        key = t[0] // 6
        if prev is not None and key != prev: nt.append((0, 0, ' ', 'plain'))
        nt.append(t); prev = key
    toks = nt
    for _, _, t, k in toks:
        if seq and seq[-1][1] == k: seq[-1][0] += t
        else: seq.append([t, k])
    for i, (t, k) in enumerate(seq):
        pass
    pages_txt.append((pno, ''.join(t if k in ('plain','del') else '' for t,k in seq), ''.join(t if k in ('plain','ins') else '' for t,k in seq)))
    # group into hunks: runs of ins/del separated by plain text of <= 2 chars
    i = 0
    while i < len(seq):
        if seq[i][1] == "plain": i += 1; continue
        j = i; dele = ins = ""
        while j < len(seq) and (seq[j][1] != "plain" or len(seq[j][0].strip()) <= 1):
            if seq[j][1] == "del": dele += seq[j][0]
            elif seq[j][1] == "ins": ins += seq[j][0]
            else: dele += seq[j][0]; ins += seq[j][0]
            j += 1
        before = seq[i - 1][0][-60:] if i else ""; after = seq[j][0][:60] if j < len(seq) else ""
        hunks.append(dict(page=pno, before=before, deleted=dele, inserted=ins, after=after)); i = j
json.dump(hunks, open(OUT, "w"), indent=1, ensure_ascii=False)
json.dump(pages_txt, open(OUT.replace("edits.json","pages.json"), "w"), ensure_ascii=False)
print(len(hunks))
