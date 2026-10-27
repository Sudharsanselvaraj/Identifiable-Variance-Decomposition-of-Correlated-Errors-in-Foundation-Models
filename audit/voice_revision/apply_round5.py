import re
p = 'paper/src/ieee_access_manuscript.tex'
s = open(p).read()
log = []


def rep(a, b, why):
    global s
    if s.count(a) != 1:
        log.append("SKIP (%d found): %s" % (s.count(a), a[:70]))
        return
    s = s.replace(a, b)
    log.append("ok: " + why)


# ---------- citation edits that make first mentions follow panel order
rep("five roots for 86\\% (Fig.~\\ref{fig:inference}g), and leaving", "five roots for 86\\%, and leaving", "V-B: drop forward cite of panel g")
rep("the shared-root coefficient ranges from 11.7 to 13.4 points. The estimate weights", "the shared-root coefficient ranges from 11.7 to 13.4 points (Fig.~\\ref{fig:inference}a). The estimate weights", "V-B: cite panel a where its float sits")
rep("excluding zero in three of four samples (Fig.~\\ref{fig:timing}d).", "excluding zero in three of four samples (Section~\\ref{sec:timing}).", "robustness: point to the timing section instead of a later panel")

# Robustness 'Inference' paragraph: panels in the order e, f, g
a = s.index("Root-level procedures widen the shared-root interval")
b = s.index("\n\n", a)
para = s[a:b]
m = re.match(r"(Root-level procedures widen[^.]*?\(Fig\.~\\ref\{fig:inference\}f\)\.) (The jackknife relies on 63 roots with two or more models, and its variance is concentrated in a few \(Fig\.~\\ref\{fig:inference\}e,g\)\.) (Removing both largest roots[^.]*?\(CI 12\.8--19\.1; Fig\.~\\ref\{fig:inference\}a\)[^.]*?\.) (.*)$", para, re.S)
if m:
    s1, s2, s3, rest = m.groups()
    s3 = s3.replace("Fig.~\\ref{fig:inference}a)", "Fig.~\\ref{fig:inference}a,e)")
    s2 = s2.replace("(Fig.~\\ref{fig:inference}e,g)", "(Fig.~\\ref{fig:inference}g)")
    s = s[:a] + s3 + " " + s1 + " " + s2 + " " + rest + s[b:]
    log.append("ok: Inference paragraph reordered (e, f, g)")
else:
    log.append("SKIP: inference paragraph pattern not matched")

# ---------- reorder the robustness floats: 6e, 6f, 6g
fa = s.index("\\begin{figure*}[!t]\n\\centering\n\\includegraphics[width=0.73\\textwidth]{v9_fig6f.pdf}")
fb = s.index("\\textbf{x}", fa) if False else None
blocks = re.findall(r"\\begin\{figure\*?\}.*?\\end\{figure\*?\}\n?", s[fa:], re.S)[:3]
names = [re.search(r"\\panelfig\{6\}\{(\w)\}", x).group(1) for x in blocks]
if names == ['f', 'g', 'e']:
    old = "".join(blocks)
    seg = s[fa:fa + len(old) + 4]
    if s[fa:fa + len(old)] == old:
        s = s[:fa] + blocks[2] + blocks[0] + blocks[1] + s[fa + len(old):]
        log.append("ok: floats reordered e, f, g")
    else:
        log.append("SKIP: floats are not contiguous")
else:
    log.append("SKIP: float names %s" % names)

# ---------- reorder Results subsections: raw, primary, adjust, hetero, dose, robust, timing
r0 = s.index("\\subsection{The Raw Pattern}")
r1 = s.index("\\section{Discussion")
region = s[r0:r1]
heads = ["The Raw Pattern", "Primary Result and Pre-Specified Analyses", "Adjusting for Accuracy", "Release Timing in Detail", "Robustness", "Lineage Dose-Response", "Where the Lineage Association Comes From"]
pos = [region.index("\\subsection{" + h + "}") for h in heads]
assert pos == sorted(pos), pos
chunks = {h: region[pos[i]:(pos[i + 1] if i + 1 < len(pos) else len(region))] for i, h in enumerate(heads)}
order = ["The Raw Pattern", "Primary Result and Pre-Specified Analyses", "Adjusting for Accuracy", "Where the Lineage Association Comes From", "Lineage Dose-Response", "Robustness", "Release Timing in Detail"]
new_region = "".join(chunks[h].rstrip("\n") + "\n\n" for h in order)
s = s[:r0] + new_region + s[r1:]
log.append("ok: Results subsections reordered")

# ---------- renumber figures 5 <-> 6 (inference becomes Fig. 5, timing Fig. 6)
s = s.replace("\\panelfig{6}{", "\\panelfig{@}{").replace("\\panelfig{5}{", "\\panelfig{6}{").replace("\\panelfig{@}{", "\\panelfig{5}{")
rep("\\numberlabel{fig:inference}{6}", "\\numberlabel{fig:inference}{5}", "label fig:inference = 5")
rep("\\numberlabel{fig:timing}{5}", "\\numberlabel{fig:timing}{6}", "label fig:timing = 6")
rep("as in Fig.~6f", "as in Fig.~5f", "caption hard-coded Fig. 6f to 5f")
open(p, 'w').write(s)
print("\n".join(log))
