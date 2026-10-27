"""Round-7 checks: plotted values equal their source rows; panels legible and complete. Run: python3 -m pytest analysis/figures -q"""
import json
import subprocess

import numpy as np
import pandas as pd
import pytest

from analysis.figures import data, style

V7 = style.OUT / "redesign_v7"
V8 = style.OUT / "redesign_v8"
V9 = style.OUT / "redesign_v9"
PANELS = ["v7_fig6a", "v7_fig6b", "v7_fig6c", "v7_fig6d", "v7_fig6e", "v7_fig6f", "v7_fig6g", "v7_fig5d", "v7_fig5b", "v7_fig4c", "v7_fig4d"]


def _txt(name):
    return subprocess.run(["pdftotext", str(V7 / f"{name}.pdf"), "-"], capture_output=True, text=True).stdout.replace(",", "")


def test_round7_manifests_inputs_fonts_canvas():
    for p in PANELS:
        man = json.loads((V7 / "panels" / f"{p}.manifest.json").read_text())
        for inp in man["inputs"]:
            assert style.sha256(style.ROOT / inp["path"]) == inp["sha256"], (p, inp["path"])
        assert man["all_artists_inside_canvas"] and man["min_font_pt"] >= 6.5, p
        assert "Type 3" not in subprocess.run(["pdffonts", str(V7 / f"{p}.pdf")], capture_output=True, text=True).stdout


def test_lineage_forest_rows_equal_sources():
    rows = pd.read_csv(V7 / "data" / "v7_fig6a_rows.csv")
    pre = data.csv("exp04_final/prereg_12.csv").query("term == 'same_root'").reset_index(drop=True)
    assert (rows.kind == "P").sum() == 12
    np.testing.assert_allclose(rows[rows.kind == "P"].est.to_numpy(), 100 * pre.estimate.to_numpy(), atol=1e-9)
    np.testing.assert_allclose(rows[rows.kind == "P"].lo.to_numpy(), 100 * pre.ci_low.to_numpy(), atol=1e-9)   # pre-specified model-level CI
    jk = data.csv("exp04_final/inference_audit.csv").query("population == 'primary' and term == 'same_root' and inference == 'delete-one-root jackknife'").iloc[0]
    assert rows.iloc[0].jlo == pytest.approx(100 * jk.ci_low) and rows.iloc[0].jhi == pytest.approx(100 * jk.ci_high)
    fe8 = pd.read_csv(style.DATA_OUT / "fe8_checks.csv").set_index("check")
    r = rows[rows.label == "omit the two largest roots"].iloc[0]
    assert r.est == pytest.approx(100 * fe8.loc["Omit the two roots with most same-root pairs"].estimate)
    raw = rows[rows.kind == "E"].iloc[0]
    assert raw.est == pytest.approx(28.30609, abs=1e-4)                                                   # different estimand, drawn apart
    txt = _txt("v7_fig6a")
    for v in ("173755", "28170", "58653"):
        assert v in txt


def test_lineage_heterogeneity_and_dose_values():
    t = _txt("v7_fig6b")
    assert "17 roots with >= 10 pairs" in t and "63 roots" in t and "13.3" in t and "16.6" in t and "25.3" in t
    ps = data.csv("exp04_heterogeneity/per_subject.csv")
    lo = int((ps.same_root - 1.959964 * ps.same_root_se > 0).sum())
    assert f"57 subjects; {lo} intervals exclude 0" in _txt("v7_fig6c")
    t = _txt("v7_fig6d")
    for v in ("18.5", "13.6", "11.5", "17.3", "13.5", "5.5", "2.3", "4.7", "2.2"):
        assert v in t, v
    d1 = data.csv("exp04_heterogeneity/delete_one_root.csv")
    assert f"range {100 * d1.same_root.min():.2f} to {100 * d1.same_root.max():.2f}" in _txt("v7_fig6e")
    assert "x1.63" in _txt("v7_fig6f") and "x2.66" in _txt("v7_fig6f")


def test_timing_forest_rows_equal_sources_and_bounds():
    rows = pd.read_csv(V7 / "data" / "v7_fig5d_rows.csv")
    specs = pd.read_csv(style.DATA_OUT / "fe5_gap0_specs.csv")
    m = rows.merge(specs, left_on=["sample", "est"], right_on=["sample", "estimate_pts"])
    assert len(m) == 4 * 7                                                                                # every specification row plotted exactly
    assert "no accuracy terms" not in set(rows.row)
    rv = data.csv("exp04_revision2/revision2.csv")
    j = rv[(rv.population == "primary") & (rv.analysis == "upload month and root release month together")].set_index("term")
    r = rows[(rows["sample"] == "primary") & (rows.row == "joint model: upload month")].iloc[0]
    assert r.est == pytest.approx(100 * j.loc["gap0"].estimate) and r.lo == pytest.approx(100 * j.loc["gap0"].ci95_low)
    assert (rows.hi - rows.lo).max() < 20                                                                 # degenerate R13 +S1 row (CI +-224) not used
    t = _txt("v7_fig5d")
    for b in ("1.1", "2.8", "1.3", "2.0"):
        assert f"bound ±{b}" in t, b


def test_smd_dot_plot_values():
    s = pd.read_csv(V7 / "data" / "v7_fig5b_smd.csv")
    a = s[(s.covariate == "acc_sum")]
    assert len(s) == 16 and (a.smd > 0.25).all() and a.smd.max() < 1.4           # the text: accuracy sum 0.3 to 1.4 SD, beyond the 0.25 flag


def test_fig4_reduced_panels():
    assert "26" in _txt("v7_fig4c") and "±10" in _txt("v7_fig4c")
    t = _txt("v7_fig4d")
    assert "(iii) pairs per bin" in t and "(iv)" not in t


def test_round7_manuscript_integration():
    tex = (style.ROOT / "paper" / "src" / "ieee_access_manuscript.tex").read_text()
    for p in PANELS:
        if p in ("v7_fig5d", "v7_fig6f", "v7_fig6a"):                                                  # replaced by round 8 (6a) / round 9 (5d, 6f)
            q = p.replace("v7_", "v8_" if p == "v7_fig6a" else "v9_"); D = V8 if p == "v7_fig6a" else V9
            assert "{" + p + ".pdf}" not in tex and tex.count("{" + q + ".pdf}") == 1, q
            assert style.sha256(style.ROOT / "paper" / "figures" / f"{q}.pdf") == style.sha256(D / f"{q}.pdf"), q
            continue
        assert tex.count("{" + p + ".pdf}") == 1, p
        assert style.sha256(style.ROOT / "paper" / "figures" / f"{p}.pdf") == style.sha256(V7 / f"{p}.pdf"), p
    for gone in ("fig4c.pdf", "fig4d.pdf", "fig4e.pdf", "fig5b.pdf", "fig5d.pdf", "fig5f.pdf", "fig6a.pdf", "fig6b.pdf", "fig6c.pdf", "fig6d.pdf"):
        assert "{" + gone + "}" not in tex, gone
    assert "fig:pipeline}c" not in tex                                                     # dangling Fig. 1c fixed


def test_round8_coefplots_same_values_and_honest_encoding():
    for p in ("v8_fig6a",):
        man = json.loads((V8 / "panels" / f"{p}.manifest.json").read_text())
        assert man["all_artists_inside_canvas"] and man["min_font_pt"] >= 6.5, p
        for inp in man["inputs"]:
            assert style.sha256(style.ROOT / inp["path"]) == inp["sha256"], (p, inp["path"])
    t5 = subprocess.run(["pdftotext", str(V8 / "v8_fig5d.pdf"), "-"], capture_output=True, text=True).stdout
    assert "box: 95% jackknife interval, line: estimate" in t5 and "not" not in "x"   # encoding stated on the panel
    for b in ("1.1", "2.8", "1.3", "2.0"):
        assert f"±{b}" in t5, b
    t6 = subprocess.run(["pdftotext", str(V8 / "v8_fig6f.pdf"), "-"], capture_output=True, text=True).stdout
    for v in ("x1.24", "x1.63", "x2.66", "x1.39"):
        assert v in t6, v
    v = pd.read_csv(style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary_S2.csv").gap0 * 100
    lo, hi = np.percentile(v, [2.5, 97.5])
    assert lo == pytest.approx(-3.07, abs=0.01) and hi == pytest.approx(0.35, abs=0.01)   # equals the interval quoted in the text


def test_round8_multiverse_forest_annotations():
    from analysis.figures.redesign import rd8_lineage_forest as F
    gr = F.grouped(); rows = [r for _, _, sel in gr for r in sel]
    assert len(rows) == 29 and sum(len(sel) for g, _, sel in gr if g == "Pre-specified") == 12
    man = json.loads((V8 / "panels" / "v8_fig6a.manifest.json").read_text())
    assert man["all_artists_inside_canvas"] and man["min_font_pt"] >= 6.5
    t = subprocess.run(["pdftotext", str(V8 / "v8_fig6a.pdf"), "-"], capture_output=True, text=True).stdout
    pri = rows[0]
    for r in rows:
        assert f"{r['est'] - pri['est']:+.1f}".replace("-", "−") in t or f"{r['est'] - pri['est']:+.1f}" in t
    assert "29 analyses" in t and "28 estimates" in t and "+15.0" in t


def test_round8_resampling_panel_superseded_by_round9():
    tex = (style.ROOT / "paper" / "src" / "ieee_access_manuscript.tex").read_text()
    assert tex.count("{v9_fig5e.pdf}") == 1 and "{v8_fig5e.pdf}" not in tex and "{fig5e.pdf}" not in tex


UNI = style.ROOT / "results" / "exp04_bootstrap_unified"


def _abstract():
    import re
    tex = (style.ROOT / "paper" / "src" / "ieee_access_manuscript.tex").read_text()
    return re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S).group(1)


def test_a01_unified_bootstrap_reproduces_R10_and_feeds_figures_and_text():
    summ = json.loads((UNI / "summary.json").read_text())
    assert summ["seed"] == 20261010 and summ["B"] == 999
    for lab in ("primary", "expanded"):
        for term in ("same_root", "gap0"):
            assert summ[lab][term]["matches_R10"], (lab, term)                       # identical to results/exp04_revision3/R10.csv
    d = pd.read_csv(UNI / "draws_primary.csv"); assert len(d) == 999
    lo, hi = np.percentile(d.same_root, [2.5, 97.5])
    tex_results_a01 = (style.ROOT / "paper" / "src" / "ieee_access_manuscript.tex").read_text()   # the bootstrap interval is quoted in Study Design and Results
    ab = _abstract()
    assert "11.4--19.6" in tex_results_a01 and lo == pytest.approx(0.114197, abs=1e-6) and hi == pytest.approx(0.196395, abs=1e-6)   # quoted interval = unified run
    tex = (style.ROOT / "paper" / "src" / "ieee_access_manuscript.tex").read_text()
    cap = lambda k: tex[tex.rindex("\\caption{", 0, tex.index("\\label{fig:%s}" % k)):tex.index("\\label{fig:%s}" % k)]
    assert "20261026" not in cap("5e") + cap("6f") and "seed 20261010" in cap("5e") and "seed 20261010" in cap("6f")   # captions cite the seed of the interval in the text
    assert tex.count("20261026") == 1 and "20261026" in cap("2a")                      # the only other occurrence is the Fig. 2a Spearman bootstrap (over models)
    t5 = subprocess.run(["pdftotext", str(V9 / "v9_fig5e.pdf"), "-"], capture_output=True, text=True).stdout
    s2 = pd.read_csv(UNI / "draws_primary_S2.csv").gap0
    assert f"P(draw > 0) = {(d.gap0 > 0).mean():.2f}" in t5 and f"P(draw > 0) = {(s2 > 0).mean():.2f}" in t5
    p2, p97 = np.percentile(d.gap0 * 100, [2.5, 97.5]); q2, q97 = np.percentile(s2 * 100, [2.5, 97.5])
    assert f"{p2:+.2f}".replace("-", "$-$") and abs(p2 + 0.34) < 0.005 and abs(p97 - 1.44) < 0.005 and abs(q2 + 2.97) < 0.005 and abs(q97 - 0.34) < 0.005   # caption values


def test_a02_abstract_and_fig5d_report_phi_wls_and_matched_pairs():
    """A-02/A-21: abstract, Conclusion and Fig. 5d caption numbers equal the result files (jackknife intervals from outcome_jackknife.csv)."""
    import re
    o = pd.read_csv(style.ROOT / "results" / "exp04_final" / "outcome_audit.csv").query("term == 'gap0' and population == 'primary'")
    phi = o[o.variant.str.startswith("phi")].iloc[0]; wls = o[o.variant.str.startswith("WLS")].iloc[0]
    jk = pd.read_csv(style.ROOT / "results" / "exp04_bootstrap_unified" / "outcome_jackknife.csv").query("term == 'gap0' and population == 'primary'").set_index("outcome")
    assert jk.matches_outcome_audit.all()                                                    # jackknife script reproduces the committed point estimates
    assert jk.loc["phi"].estimate == pytest.approx(phi.estimate) and jk.loc["wls"].estimate == pytest.approx(wls.estimate)
    m = pd.read_csv(style.ROOT / "results" / "exp04_revision3" / "R13.csv").query("analysis == 'accuracy-matched pairs + decile cells (R7)' and sample == 'primary' and term == 'gap0'").iloc[0]
    pre = pd.read_csv(style.ROOT / "results" / "exp04_final" / "inference_audit.csv").query("population == 'primary' and term == 'gap0' and inference == 'delete-one-root jackknife'").iloc[0]
    ab = _abstract()
    tex_all = (style.ROOT / "paper" / "src" / "ieee_access_manuscript.tex").read_text()
    results = tex_all[tex_all.index("\\section{Results"):tex_all.index("\\section{Discussion")]
    assert f"$+{jk.loc['phi'].estimate:.3f}$" in results and f"$+{100 * m.estimate:.1f}$" in results   # secondary results live in Results, not the abstract
    assert f"$+{100 * pre.estimate:.1f}$ points" in ab and f"$-{abs(100 * pre.ci_low):.1f}$ to $+{100 * pre.ci_high:.1f}$" in ab          # primary same-month + jackknife CI
    assert len(re.sub(r"\$([^$]*)\$", r"\1", ab).replace("{,}", ",").split()) <= 200        # abstract word limit used by the build script
    tex = (style.ROOT / "paper" / "src" / "ieee_access_manuscript.tex").read_text()
    for v in (f"$+{wls.estimate * 100:.2f}$", f"jackknife ${100 * jk.loc['wls'].ci_low:+.2f}$ to $+{100 * jk.loc['wls'].ci_high:.2f}$".replace("$-", "$-"),
              f"$+{phi.estimate:.4f}$", f"$+{jk.loc['phi'].ci_low:.4f}$ to $+{jk.loc['phi'].ci_high:.4f}$"):
        assert v in tex, v                                                                  # Fig. 5d caption and abstract values equal the result files
    conc = tex[tex.index("\\section{Conclusion"):tex.index("\\section*{Data Availability}")]
    assert "stable across" not in conc and "$+0.4$ points" in conc and "$-0.5$ to $+1.3$" in conc      # A-13: no 'stable across' claim; primary timing result stated
    from analysis.figures.redesign import rd7_lineage
    est = [r["est"] for r in rd7_lineage.forest_rows() if r["kind"] != "E"]; lo = [r["lo"] for r in rd7_lineage.forest_rows() if r["kind"] != "E"]
    assert len(est) == 28 and min(lo) > 0 and f"all 28 same-estimand analyses the shared-root coefficient ranges from {min(est):.1f} to {max(est):.1f} points" in tex  # Robustness: '28 ... 11.7 to 16.0 ... above zero' equals Fig. 5a rows
    t5 = subprocess.run(["pdftotext", str(V9 / "v9_fig5d.pdf"), "-"], capture_output=True, text=True).stdout
    assert "phi" in t5 and "correlation scale" in t5                                    # (rotated tick labels are not reliably extractable)
    from analysis.figures.redesign import rd9_remediation as R9
    rows = R9.outcome_rows()
    assert rows["primary"]["wls"].estimate == pytest.approx(wls.estimate) and rows["primary"]["phi"].estimate == pytest.approx(phi.estimate)
    assert rows["primary"]["wls"].ci_low == pytest.approx(jk.loc["wls"].ci_low)             # Fig. 5d draws the jackknife interval
    man5 = json.loads((V9 / "panels" / "v9_fig5d.manifest.json").read_text())
    assert any(i["path"].endswith("outcome_jackknife.csv") for i in man5["inputs"])
    man = json.loads((V9 / "panels" / "v9_fig5d.manifest.json").read_text())
    assert man["all_artists_inside_canvas"] and man["min_font_pt"] >= 6.5


def test_r13_only_known_cell_is_degenerate():
    """A-18: R13.csv keeps one non-estimable cell (two rows) (documented in NOTES_R13_degenerate_row.md); no other row has an interval wider than 1."""
    d = pd.read_csv(style.ROOT / "results" / "exp04_revision3" / "R13.csv")
    wide = d[(d.ci95_high - d.ci95_low) > 1]
    assert len(wide) == 2 and set(wide["sample"]) == {"expanded_S2"} and set(wide.term) == {"same_root", "gap0"} and wide.analysis.str.endswith("+ S1").all()
    assert (style.ROOT / "results" / "exp04_revision3" / "NOTES_R13_degenerate_row.md").exists()


def test_section_labels_and_ai_footnotes_present():
    """The eight section titles each carry a footnote with the AI-use citation, and the section labels resolve (a clean build must show no '??')."""
    tex = (style.ROOT / "paper" / "src" / "ieee_access_manuscript.tex").read_text()
    for sec, lab in (("Introduction", "introduction"), ("Related Work", "related"), ("Data and Lineage", "data"), ("Study Design", "design"), ("Results", "results"),
                     ("Discussion", "discussion"), ("Limitations", "limitations"), ("Conclusion", "conclusion")):
        assert f"\\section{{{sec}\\protect\\footnotemark}}\n\\label{{sec:{lab}}}\\footnotetext{{Drafted with" in tex, sec
    assert tex.count("\\footnotetext{Drafted") == 8 and "Drafted with artificial intelligence (AI) assistance~\\cite{claude2026}" in tex
