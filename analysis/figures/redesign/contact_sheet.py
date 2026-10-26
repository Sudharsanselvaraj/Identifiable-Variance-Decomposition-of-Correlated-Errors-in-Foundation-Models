"""Review gallery: the round-3 redesigns (large) and the round-2 figures (thumbnails) on one sheet.
Run: python -m analysis.figures.redesign.contact_sheet  ->  results/figures/redesign_v3/contact_sheet.png"""
import matplotlib.image as mpimg
import matplotlib.pyplot as plt

from .. import style

R3 = style.OUT / "redesign_v3"
NEW = [("RD_A_heterogeneity_matrix", "RD-A  lineage heterogeneity matrix  (proposed replacement for Fig. 11)"),
       ("RD_B_timing_identification", "RD-B  release-timing identification and robustness  (proposed replacement for Fig. 7)"),
       ("RD_C_agreement_landscape", "RD-C  agreement landscape and root block structure  (proposed replacement for Fig. 3)"),
       ("RD_D_gap_by_accuracy", "RD-D  raw agreement by release gap, stratified by accuracy  (proposed replacement for Fig. 5)"),
       ("RD_E_lineage_distance", "RD-E  lineage-distance dose-response across and within roots  (proposed replacement for Fig. 9)")]
OLD = [("FE1_overview", "FE1 overview"), ("FE2_inference", "FE2 inference (Fig. 8)"), ("FE3_distributions", "FE3 distributions (Fig. 5)"),
       ("FE4_accuracy", "FE4 accuracy (suppl.)"), ("FE5_timing", "FE5 timing (Fig. 7, current)"), ("FE6_heterogeneity", "FE6 heterogeneity (Fig. 11, current)"),
       ("FE7_spec_curve", "FE7 specification curve (Fig. 6)"), ("FE8_influence", "FE8 influence (Fig. 10)")]

fig = plt.figure(figsize=(16, 40))
gs = fig.add_gridspec(7, 4, height_ratios=[1.45, 1.45, 1.45, 1.1, 1.2, 0.75, 0.75], hspace=0.12, wspace=0.05, left=0.01, right=0.99, top=0.985, bottom=0.005)
for r, (f, t) in enumerate(NEW):
    ax = fig.add_subplot(gs[r, :])
    ax.imshow(mpimg.imread(R3 / f"{f}.png")); ax.axis("off"); ax.set_title(t, fontsize=11, fontweight="bold", loc="left")
for n, (f, t) in enumerate(OLD):
    ax = fig.add_subplot(gs[5 + n // 4, n % 4])
    ax.imshow(mpimg.imread(style.OUT / f"{f}.png")); ax.axis("off"); ax.set_title(t, fontsize=8.5, loc="left")
fig.savefig(R3 / "contact_sheet.png", dpi=110)
print("wrote", R3 / "contact_sheet.png")
