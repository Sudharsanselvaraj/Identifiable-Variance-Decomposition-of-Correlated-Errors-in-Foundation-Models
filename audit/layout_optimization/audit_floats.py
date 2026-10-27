"""Layout audit: one row per float with LaTeX environment, includegraphics width, rendered size, caption length, page. Usage: audit_floats.py tex pdf out.csv"""
import re, subprocess, sys, csv
TW, CW = 503.2, 241.8
tex, pdf, out = sys.argv[1:4]
s = open(tex).read(); body = s[s.index("\\begin{document}"):s.index("\\begin{thebibliography}")]
npages = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
pages = [subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), pdf, "-"], capture_output=True, text=True).stdout for i in range(1, npages + 1)]
def page_of(label):
    for i, t in enumerate(pages, 1):
        if re.search(re.escape(label) + r"[:.]", t): return i
rows = []
for m in re.finditer(r"\\begin\{(figure\*?|table\*?)\}(\[[^\]]*\])?(.*?)\\end\{\1\}", body, re.S):
    env, plc, blk = m.group(1), m.group(2) or "", m.group(3)
    cap = re.search(r"\\caption\{(.*)\}\s*(?:\\label|$)", blk, re.S); caplen = len(re.sub(r"\\[a-zA-Z]+|[{}]", "", cap.group(1)).split()) if cap else 0
    gi = re.findall(r"\\includegraphics\[width=([\d.]+)\\(textwidth|columnwidth)\]\{([^}]+)\}", blk)
    pn = re.search(r"\\panelfig\{(\d)\}\{(\w)\}", blk); lab = re.search(r"\\label\{([^}]+)\}", blk)
    name = (f"FIGURE {pn.group(1)}{pn.group(2)}" if pn else ("FIGURE 1" if gi and "pipeline" in gi[0][2] else (lab.group(1) if lab else "?")))
    if env.startswith("table"): name = {"tab:prior": "TABLE I", "tab:desc": "TABLE II", "tab:status": "TABLE III", "tab:prereg": "TABLE IV", "tab:robust": "TABLE V"}.get(lab.group(1) if lab else "", "TABLE ?")
    wpt = hpt = None; fn = ""
    if gi:
        fr, unit, fn = gi[0]; wpt = float(fr) * (TW if unit == "textwidth" else CW)
        info = subprocess.run(["pdfinfo", "paper/figures/" + fn], capture_output=True, text=True).stdout
        sz = re.search(r"Page size:\s+([\d.]+) x ([\d.]+)", info)
        if sz: hpt = wpt * float(sz.group(2)) / float(sz.group(1))
    rows.append(dict(float=name, env=env, placement=plc, file=fn, width_spec=(f"{gi[0][0]}\\{gi[0][1]}" if gi else ""), width_pt=round(wpt, 1) if wpt else "", width_in=round(wpt / 72.27, 2) if wpt else "",
                     height_in=round(hpt / 72.27, 2) if hpt else "", caption_words=caplen, page=page_of(name)))
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r["float"], r["env"], r["width_spec"], r["width_in"], "x", r["height_in"], "in; cap", r["caption_words"], "w; p", r["page"])
