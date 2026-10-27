"""Round-6 visual language (output: results/figures/redesign_v6), modelled on the author-supplied reference figures:
sans-serif type, boxed axes with dashed grids, bold panel letters with centred bold titles, saturated categorical colours,
filled markers with white edges, shaded interval bands, density-coloured scatter (turbo), annotated heatmaps with colour bars,
violin + box summaries and boxed statistics. Data handling is unchanged from the round-5 scripts; only the drawing differs.
"""
from __future__ import annotations

import json

import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyBboxPatch
from scipy.ndimage import gaussian_filter

from .. import style
from ..style import plt

OUT6 = style.OUT / "redesign_v6"
(OUT6 / "data").mkdir(parents=True, exist_ok=True)

BLUE, RED, GREEN, ORANGE, PURPLE = "#1F77B4", "#D62728", "#2CA02C", "#FF7F0E", "#9467BD"
TEAL, BROWN, PINK, OLIVE, GREY = "#17BECF", "#8C564B", "#E377C2", "#BCBD22", "#7F7F7F"
SAME, DIFF = RED, BLUE                      # same-root / different-root pairs
PRE, EXPL, POST = "#2B6CB0", "#F08A24", "#8E44AD"   # pre-specified / exploratory / post hoc
CAT = [BLUE, RED, GREEN, PURPLE, ORANGE, TEAL, BROWN, PINK, OLIVE]
PANEL_BG = "#EEF5FB"
INK = "#1A1A1A"

# Font scale. Combined figures use 1.0 (unchanged); standalone panels enlarge every literal size by FS with a floor (pt).
FS, FLOOR = 1.0, 0.0


def solo():
    """True while drawing standalone panels."""
    return FS != 1.0


def f(x):
    """Font size for a literal x (pt) under the current mode."""
    return max(x * FS, FLOOR)


def standalone(scale=1.25, floor=6.5):
    global FS, FLOOR
    FS, FLOOR = scale, floor
    apply()


def combined():
    global FS, FLOOR
    FS, FLOOR = 1.0, 0.0
    apply()


def apply():
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"], "mathtext.fontset": "custom",
        "mathtext.rm": "Arial", "mathtext.it": "Arial:italic", "mathtext.bf": "Arial:bold",
        "font.size": f(7), "axes.labelsize": f(7), "axes.titlesize": f(7.4), "axes.titleweight": "bold", "xtick.labelsize": f(6.2),
        "ytick.labelsize": f(6.2), "legend.fontsize": f(5.9), "legend.frameon": True, "legend.framealpha": 0.92, "legend.edgecolor": "#BBBBBB",
        "legend.fancybox": False, "legend.borderpad": 0.35, "legend.handletextpad": 0.4, "legend.columnspacing": 0.9,
        "axes.linewidth": 0.8, "axes.spines.top": True, "axes.spines.right": True, "axes.edgecolor": INK, "axes.labelcolor": INK,
        "axes.grid": True, "grid.color": "#CFCFCF", "grid.linestyle": "--", "grid.linewidth": 0.45, "axes.axisbelow": True,
        "xtick.direction": "out", "ytick.direction": "out", "xtick.major.size": 3, "ytick.major.size": 3,
        "xtick.major.width": 0.8, "ytick.major.width": 0.8, "xtick.color": INK, "ytick.color": INK, "text.color": INK,
        "lines.linewidth": 1.4, "lines.markersize": 4.5, "patch.linewidth": 0.6, "hatch.linewidth": 0.5,
        "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 300, "figure.dpi": 150,
    })


def head(ax, letter, title=None, *, x=-0.02, y=1.02, fs=7.2, letter_fs=10.5, pad=4):
    """Bold panel letter at the top-left corner and a centred bold title (reference style)."""
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=f(letter_fs), fontweight="bold", va="bottom", ha="right")
    if title:
        ax.set_title(title, fontsize=f(fs), fontweight="bold", pad=pad)


def statbox(ax, text, loc="upper left", fs=5.8, **kw):
    pos = {"upper left": (0.03, 0.97, "left", "top"), "upper right": (0.97, 0.97, "right", "top"),
           "lower right": (0.97, 0.03, "right", "bottom"), "lower left": (0.03, 0.03, "left", "bottom"),
           "center right": (0.97, 0.5, "right", "center"), "center left": (0.03, 0.5, "left", "center")}[loc] if isinstance(loc, str) else loc
    ax.text(pos[0], pos[1], text, transform=ax.transAxes, ha=pos[2], va=pos[3], fontsize=f(fs), zorder=10,
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#9A9A9A", lw=0.6, alpha=0.93), **kw)


def density_colour(x, y, bins=(180, 180), sigma=2.0, extent=None):
    """Per-point density from a smoothed 2-D histogram (scaled to 0-1); returns density and the drawing order (dense on top)."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    if extent is None:
        extent = (x.min(), x.max(), y.min(), y.max())
    H, xe, ye = np.histogram2d(x, y, bins=bins, range=[extent[:2], extent[2:]])
    H = gaussian_filter(H, sigma)
    ix = np.clip(np.searchsorted(xe, x) - 1, 0, H.shape[0] - 1); iy = np.clip(np.searchsorted(ye, y) - 1, 0, H.shape[1] - 1)
    z = H[ix, iy]; z = z / z.max()
    return z, np.argsort(z)


def density_scatter(ax, x, y, *, cmap="turbo", s=2.0, extent=None, bins=(180, 180), sigma=2.0, alpha=1.0, rasterized=True, **kw):
    z, o = density_colour(x, y, bins=bins, sigma=sigma, extent=extent)
    return ax.scatter(np.asarray(x)[o], np.asarray(y)[o], c=z[o], s=s, cmap=cmap, lw=0, vmin=0, vmax=1, alpha=alpha, rasterized=rasterized, **kw)


def luminance(rgb):
    r, g, b = rgb[:3]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def heat(ax, M, *, cmap="YlGnBu", vmin=None, vmax=None, norm=None, fmt="{:.0f}", fs=5.2, labels=None, mask_colour="#EDEDED",
         gridc="white", lw=0.8, text=True):
    """Annotated heatmap with white cell borders; text colour follows the cell's luminance."""
    cm = plt.get_cmap(cmap).copy(); cm.set_bad(mask_colour)
    Mm = np.ma.masked_invalid(np.asarray(M, float))
    im = ax.imshow(Mm, cmap=cm, vmin=vmin, vmax=vmax, norm=norm, aspect="auto", interpolation="nearest")
    ax.set_xticks(np.arange(M.shape[1] + 1) - 0.5, minor=True); ax.set_yticks(np.arange(M.shape[0] + 1) - 0.5, minor=True)
    ax.grid(False); ax.grid(which="minor", color=gridc, lw=lw, ls="-"); ax.tick_params(which="minor", length=0)
    if text:
        for r in range(M.shape[0]):
            for c in range(M.shape[1]):
                lab = labels[r][c] if labels is not None else (fmt.format(M[r, c]) if np.isfinite(M[r, c]) else "")
                if not lab:
                    continue
                rgba = im.cmap(im.norm(M[r, c])) if np.isfinite(M[r, c]) else to_rgb(mask_colour)
                ax.text(c, r, lab, ha="center", va="center", fontsize=f(fs), color="white" if luminance(rgba) < 0.5 else INK)
    return im


def cbar(fig, im, ax=None, cax=None, label="", fs=5.8, **kw):
    cb = fig.colorbar(im, ax=ax, cax=cax, **kw)
    cb.set_label(label, fontsize=f(fs)); cb.ax.tick_params(labelsize=f(fs - 0.6), width=0.6, length=2); cb.outline.set_linewidth(0.6)
    return cb


def violin(ax, data, pos, colour, *, width=0.7, side=0, alpha=0.55, box=True, vert=True, pts=None, rng=None, pt_size=2.0, bw=None):
    """Violin (full or half: side -1/+1) with an inner box plot and optional jittered points."""
    v = ax.violinplot([data], positions=[pos], widths=width, showextrema=False, vert=vert, bw_method=bw)
    for b in v["bodies"]:
        b.set_facecolor(colour); b.set_edgecolor(colour); b.set_alpha(alpha); b.set_linewidth(0.6)
        if side:
            p = b.get_paths()[0]; k = 0 if vert else 1
            p.vertices[:, k] = np.clip(p.vertices[:, k], pos, np.inf) if side > 0 else np.clip(p.vertices[:, k], -np.inf, pos)
    if box:
        off = side * width * 0.12
        q1, med, q3 = np.percentile(data, [25, 50, 75])
        bwid = width * 0.09
        if vert:
            ax.add_patch(plt.Rectangle((pos + off - bwid / 2, q1), bwid, q3 - q1, fc="white", ec=INK, lw=0.6, zorder=4))
            ax.plot([pos + off - bwid / 2, pos + off + bwid / 2], [med, med], color=INK, lw=1.0, zorder=5)
        else:
            ax.add_patch(plt.Rectangle((q1, pos + off - bwid / 2), q3 - q1, bwid, fc="white", ec=INK, lw=0.6, zorder=4))
            ax.plot([med, med], [pos + off - bwid / 2, pos + off + bwid / 2], color=INK, lw=1.0, zorder=5)
    if pts is not None:
        rng = rng or np.random.default_rng(0)
        j = rng.uniform(-width * 0.18, width * 0.18, len(pts)) + (side * width * 0.25)
        if vert:
            ax.scatter(pos + j, pts, s=pt_size, color=colour, ec="white", lw=0.15, alpha=0.85, zorder=3, rasterized=True)
        else:
            ax.scatter(pts, pos + j, s=pt_size, color=colour, ec="white", lw=0.15, alpha=0.85, zorder=3, rasterized=True)
    return v


def node(ax, x, y, w, h, title, sub, colour, *, dashed=False, fs=5.6, sfs=5.0, light=False):
    """Rounded, filled schematic box (title in bold white, subtitle below)."""
    fc = colour if not light else tuple(0.25 + 0.75 * c for c in to_rgb(colour))
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.06", fc=fc, ec=colour, lw=1.4 if not dashed else 1.2,
                                ls="--" if dashed else "-", zorder=3, mutation_aspect=1))
    tc = "white" if not light else INK
    ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center", fontsize=f(fs), fontweight="bold", color=tc, zorder=4)
    ax.text(x + w / 2, y + h * 0.27, sub, ha="center", va="center", fontsize=f(sfs), color=tc, zorder=4)


def save6(fig, fig_id, script, inputs, **extra):
    fig.savefig(OUT6 / f"{fig_id}.pdf", bbox_inches="tight", pad_inches=0.03, metadata={"CreationDate": None})
    fig.savefig(OUT6 / f"{fig_id}.png", dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    man = {"figure_id": fig_id, "script": script, "status": "round 6 (reference style); review pending",
           "inputs": [{"path": str(p.relative_to(style.ROOT)), "sha256": style.sha256(p)} for p in inputs],
           "git_commit": style.git_commit(), **extra}
    (OUT6 / f"{fig_id}.manifest.json").write_text(json.dumps(man, indent=2, default=str) + "\n")
    return man


# ---------------------------------------------------------------- standalone panels
PANEL_DIR = style.ROOT / "paper" / "figures"
PANEL_MAN = OUT6 / "panels"
# Exact \textwidth (505.12 pt) and \columnwidth (242.67 pt) of ieeeaccess.cls, so panels are placed at 100% and fonts keep their size.
DOUBLE, SINGLE = 505.12177 / 72, 242.67355 / 72


def text_report(fig):
    """Smallest font (pt) among visible, non-empty texts, and pairs of texts whose boxes overlap."""
    from matplotlib.text import Text
    fig.canvas.draw(); r = fig.canvas.get_renderer()
    ts = [t for t in fig.findobj(Text) if t.get_visible() and t.get_text().strip() and (t.axes is None or t.axes.get_visible())]
    boxes = [(t, t.get_window_extent(r)) for t in ts]
    over = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            w = min(a.x1, b.x1) - max(a.x0, b.x0); h = min(a.y1, b.y1) - max(a.y0, b.y0)
            if w > 1 and h > 1 and w * h > 0.15 * min(a.width * a.height, b.width * b.height):
                over.append((boxes[i][0].get_text()[:30], boxes[j][0].get_text()[:30]))
    return min(t.get_fontsize() for t in ts), over


def export_panel(name, width, height, paint, *, script, inputs, pad=0.05, iters=5, note=""):
    """Draw one panel on its own figure of exactly width x height inches, fitting the margins so that every artist
    lies inside the canvas, and write PDF, 600-dpi PNG and 600-dpi TIFF to paper/figures plus a manifest."""
    m = [0.12, 0.14, 0.96, 0.88]
    for _ in range(iters):
        fig = plt.figure(figsize=(width, height))
        region = fig.add_gridspec(1, 1, left=m[0], bottom=m[1], right=m[2], top=m[3])[0]
        paint(fig, region)
        fig.canvas.draw(); bb = fig.get_tightbbox(fig.canvas.get_renderer())
        d = [(pad - bb.x0) / width, (pad - bb.y0) / height, (width - pad - bb.x1) / width, (height - pad - bb.y1) / height]
        if max(abs(v) for v in d) < 0.003:
            break
        m = [m[k] + d[k] for k in range(4)]
        plt.close(fig)
    fig.canvas.draw(); bb = fig.get_tightbbox(fig.canvas.get_renderer())
    inside = bb.x0 >= -0.01 and bb.y0 >= -0.01 and bb.x1 <= width + 0.01 and bb.y1 <= height + 0.01
    fmin, over = text_report(fig)
    PANEL_DIR.mkdir(parents=True, exist_ok=True); PANEL_MAN.mkdir(parents=True, exist_ok=True)
    fig.savefig(PANEL_DIR / f"{name}.pdf", metadata={"CreationDate": None})
    fig.savefig(PANEL_DIR / f"{name}.png", dpi=600)
    fig.savefig(PANEL_DIR / f"{name}.tiff", dpi=600, pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)
    man = {"panel": name, "script": script, "width_in": width, "height_in": height, "column": "double" if width > 4 else "single",
           "all_artists_inside_canvas": bool(inside), "min_font_pt": round(float(fmin), 2), "text_overlaps": over,
           "font_scale": FS, "font_floor_pt": FLOOR, "note": note,
           "inputs": [{"path": str(p.relative_to(style.ROOT)), "sha256": style.sha256(p)} for p in inputs],
           "outputs": [f"paper/figures/{name}.{e}" for e in ("pdf", "png", "tiff")], "git_commit": style.git_commit()}
    (PANEL_MAN / f"{name}.manifest.json").write_text(json.dumps(man, indent=2, default=str) + "\n")
    return man
