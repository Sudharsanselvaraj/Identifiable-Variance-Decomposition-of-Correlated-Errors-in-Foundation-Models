"""Invariant tests for the round-3 redesigns (results/figures/redesign_v3). Run: python3 -m pytest analysis/figures -q"""
import json
import subprocess

import numpy as np
import pandas as pd
import pytest

from analysis.figures import data, style

R3 = style.OUT / "redesign_v3"
D3 = R3 / "data"
IDS = ["RD_A_heterogeneity_matrix", "RD_B_timing_identification", "RD_C_agreement_landscape", "RD_D_gap_by_accuracy", "RD_E_lineage_distance"]


def test_rd_outputs_manifests_and_fonts():
    for f in IDS:
        man = json.loads((R3 / f"{f}.manifest.json").read_text())
        for inp in man["inputs"]:
            assert style.sha256(style.ROOT / inp["path"]) == inp["sha256"], (f, inp["path"])
        out = subprocess.run(["pdffonts", str(R3 / f"{f}.pdf")], capture_output=True, text=True).stdout
        assert "Type 3" not in out
        info = subprocess.run(["pdfinfo", str(R3 / f"{f}.pdf")], capture_output=True, text=True).stdout
        w = float(next(l for l in info.splitlines() if l.startswith("Page size")).split()[2]) / 72
        assert w <= 7.3, (f, w)


def test_rd_a_reproduces_committed_subject_and_group_estimates():
    a = pd.read_csv(D3 / "rd_a_cells.csv")
    b = data.csv("exp04_heterogeneity/per_subject.csv")
    m = a.merge(b, on="subject")
    assert len(m) == 57
    assert (m.pooled - m.same_root).abs().max() < 1e-9 and (m.pooled_se - m.same_root_se).abs().max() < 1e-9
    assert (m.pairs_x == m.pairs_y).all()
    g = pd.read_csv(D3 / "rd_a_groups.csv")
    h = data.csv("exp04_heterogeneity/heterogeneity.csv")
    h = h[h.analysis == "per root"].reset_index(drop=True)
    assert len(g) == 8 and g.same_root_pairs.sum() == 2020
    assert np.allclose(g.estimate.to_numpy(), h.estimate.to_numpy()[:8], atol=1e-9)
    assert np.allclose(g.se.to_numpy(), h.se.to_numpy()[:8], atol=1e-9)


def test_rd_a_cell_counts_are_consistent():
    a = pd.read_csv(D3 / "rd_a_cells.csv")
    n_cols = [f"n_{k}" for k in range(8)]
    assert (a[n_cols] >= 0).all().all()
    g = pd.read_csv(D3 / "rd_a_groups.csv")
    assert (a[n_cols].max().to_numpy() <= g.same_root_pairs.to_numpy()).all()    # a subject uses a subset of the pairs
    masked = (a[n_cols] < 20)
    assert a[[f"est_{k}" for k in range(8)]].where(~masked.to_numpy()).notna().sum().sum() == 444


def test_rd_b_support_and_estimates_match_sources():
    s = json.loads((D3 / "rd_b_summary.json").read_text())
    assert s["primary"]["bin_pairs"] == [15620, 46048, 44313, 40151, 27623] and s["primary"]["pairs"] == 173755
    assert s["primary_S2"]["bin_pairs"][-1] == 1470 and sum(s["primary_S2"]["bin_pairs"]) == 58653 == s["primary_S2"]["pairs"]
    inf = data.csv("exp04_final/inference_audit.csv")
    for tag, pop in (("primary", "primary"), ("primary_S2", "primary_S2")):
        r = inf[(inf.population == pop) & (inf.term == "gap0") & inf.inference.str.contains("jackknife")].iloc[0]
        assert s[tag]["estimate_pts"] == pytest.approx(r.estimate * 100, abs=1e-6)
        assert s[tag]["se_jackknife_pts"] == pytest.approx(r.se * 100, abs=1e-6)
    for tag in ("primary", "primary_S2"):
        reps = pd.read_csv(D3 / f"rd_b_bootstrap_{tag}.csv")["gap0"]
        assert len(reps) == 999
        assert abs(reps.median() * 100 - s[tag]["estimate_pts"]) < 0.5
        assert s[tag]["loo_min_pts"] < s[tag]["estimate_pts"] < s[tag]["loo_max_pts"]


def test_rd_c_blocks_match_independent_computation():
    t = pd.read_csv(D3 / "rd_c_within_vs_outside.csv")
    assert t.within_pairs.tolist() == [741, 666, 136, 105, 91, 45, 28]
    d = data.pairs("primary")
    y = d["y"].astype(np.float64); i, j, rid = d["i"], d["j"], d["rid"]
    same = rid[i] == rid[j]
    top = pd.Series(rid[i][same]).value_counts().index[:7]
    for g, row in zip(top, t.itertuples()):
        m = same & (rid[i] == g)
        assert row.within_mean == pytest.approx(y[m].mean(), abs=1e-6)
        out = ((rid[i] == g) ^ (rid[j] == g))                    # exactly one endpoint in the root
        assert row.outside_mean == pytest.approx(y[out].mean(), abs=1e-6)
    desc = data.csv("exp04_heterogeneity/descriptives.csv").set_index("sample").loc["primary"]
    assert y[~same].mean() == pytest.approx(desc.agreement_other, abs=1e-6)
    bm = pd.read_csv(D3 / "rd_c_block_pairs.csv", index_col=0)
    assert bm.to_numpy().diagonal()[:7].tolist() == t.within_pairs.tolist()


def test_rd_d_cells_partition_pairs_and_match_means():
    t = pd.read_csv(D3 / "rd_d_cells.csv")
    assert t.same_n.sum() == 2020 and (t.same_n + t.diff_n).sum() == 173755
    assert t.groupby("bin").same_n.sum().tolist() == [711, 1004, 259, 45, 1]       # equals the FE3/Fig. 5 counts
    d = data.pairs("primary")
    y = d["y"].astype(np.float64)
    a = d["X"][:, d["names"].index("acc_sum")]
    cuts = json.loads((D3 / "rd_d_cuts.json").read_text())["cuts"]
    assert cuts == pytest.approx(list(np.quantile(a, [1 / 3, 2 / 3])), abs=1e-12)
    tb = np.digitize(a, cuts)
    same = d["X"][:, d["names"].index("same_root")] == 1
    gb = np.full(len(y), 4)
    for k, n in enumerate(["gap0", "gap1_2", "gap3_5", "gap6_11"]):
        gb[d["X"][:, d["names"].index(n)] == 1] = k
    for r in t.itertuples():
        m = (gb == r.bin) & (tb == r.tertile)
        assert r.diff_mean == pytest.approx(y[m & ~same].mean(), abs=1e-6)
        if r.same_n:
            assert r.same_mean == pytest.approx(y[m & same].mean(), abs=1e-6)
    assert t[(t.same_n >= 20)]["diff"].notna().all() and t[t.same_n < 20]["diff"].isna().all()


def test_rd_e_counts_and_means_match_sources():
    t = pd.read_csv(D3 / "rd_e_per_root.csv")
    r2 = data.csv("exp04_revision2/revision2.csv")
    dd = r2[(r2.population == "primary") & (r2.analysis == "lineage dose-response: tree distance")].set_index("term")
    # pairs per distance class equal the committed counts (distance 0, same repository, is excluded from these classes)
    assert t.n1.sum() == int(dd.loc["distance 1", "pairs"]) == 177
    assert t.n2.sum() == int(dd.loc["distance 2", "pairs"]) == 699
    assert t.n3.sum() == int(dd.loc["distance 3+", "pairs"]) == 1112
    ok = t.dropna(subset=["b1"])
    assert len(ok) == 5 and (ok[["n1", "n2", "n3"]] >= 10).all().all()
    # per-root differences are raw-mean differences (no controls), so they must equal the mean gaps
    assert np.allclose(ok.b1, ok.mean1 - ok.mean3, atol=1e-9) and np.allclose(ok.b2, ok.mean2 - ok.mean3, atol=1e-9)


def test_rd_b_joint_model_values_come_from_the_source_table():
    rv = data.csv("exp04_revision2/revision2.csv")
    j = rv[(rv.analysis == "upload month and root release month together") & (rv.population == "primary")].set_index("term")
    assert round(j.loc["gap0", "estimate"] * 100, 2) == 1.80 and round(j.loc["gap0", "ci95_low"] * 100, 2) == 0.32 and round(j.loc["gap0", "ci95_high"] * 100, 2) == 3.27
    assert round(j.loc["root_gap0", "estimate"] * 100, 2) == -1.54 and round(j.loc["root_gap0", "ci95_low"] * 100, 2) == -3.00 and round(j.loc["root_gap0", "ci95_high"] * 100, 2) == -0.08
    src = (style.ROOT / "analysis/figures/redesign/rd_b_timing.py").read_text()
    assert "1.80" not in src and "-1.54" not in src            # not typed into the plotting script


R4 = style.OUT / "redesign_v4"
IDS4 = ["RD_F_study_design", "RD_G_dataset_composition", "RD_H_outcome_definition", "RD_I_dependence_uncertainty"]


def test_round4_outputs_manifests_fonts_width():
    for f in IDS4:
        man = json.loads((R4 / f"{f}.manifest.json").read_text())
        for inp in man["inputs"]:
            assert style.sha256(style.ROOT / inp["path"]) == inp["sha256"], (f, inp["path"])
        assert "Type 3" not in subprocess.run(["pdffonts", str(R4 / f"{f}.pdf")], capture_output=True, text=True).stdout
        info = subprocess.run(["pdfinfo", str(R4 / f"{f}.pdf")], capture_output=True, text=True).stdout
        assert float(next(l for l in info.splitlines() if l.startswith("Page size")).split()[2]) / 72 <= 7.3


def test_rd_f_counts_equal_flow_table_and_text():
    flow = data.csv("exp04_final/model_flow.csv")
    txt = subprocess.run(["pdftotext", str(R4 / "RD_F_study_design.pdf"), "-"], capture_output=True, text=True).stdout.replace(",", "")
    for v in (6896, 721, 1295, 613, 967, 590, 928, 173755, 430128, 2020, 351, 422):
        assert str(v) in txt, v
    assert int(flow.loc[4, "primary"]) == 590
    inf = data.csv("exp04_final/inference_audit.csv")
    assert "13.3 points" in txt.replace("\n", " ") and abs(inf[(inf.population == "primary") & (inf.term == "same_root")].estimate.iloc[0] - 0.1329) < 1e-4


def test_rd_g_summary_matches_data():
    man = json.loads((R4 / "RD_G_dataset_composition.manifest.json").read_text())
    d = data.pairs("primary")
    assert man["summary"]["n"] == 590 == len(d["pop"]) and man["summary"]["same_pairs"] == 2020
    from scipy.stats import spearmanr
    pop = d["pop"]; mon = pd.PeriodIndex(pop.created_month, freq="M").asi8
    assert man["summary"]["rho"] == pytest.approx(spearmanr(mon, np.asarray(d["acc"]))[0], abs=1e-9)


def test_rd_h_toy_example_is_arithmetically_consistent():
    from analysis.figures.redesign import rd_h_definition as H
    st = H.pair_stats("A1", "A2")
    assert (len(st["joint"]), len(st["same"]), st["a"], st["gap"], st["bin"], st["s"]) == (5, 4, 0.8, 2, "1-2", 1)
    st = H.pair_stats("A3", "B2")
    assert (st["s"], st["gap"], st["bin"]) == (0, 0, "0") and abs(st["a"] - 0.4) < 1e-12


def test_rd_i_estimands_match_sources():
    r8 = data.csv("exp04_revision3/R8.csv")
    re_ = r8[r8.analysis.str.startswith("per-root coefficients, random-effects")].iloc[0]
    assert round(re_.estimate * 100, 1) == 16.6 and int(re_.roots) == 16
    fe2 = json.loads((style.OUT / "FE2_inference.manifest.json").read_text())["summary"]["primary"]
    assert fe2["b"] == pytest.approx(0.132929, abs=1e-6)


R5 = style.OUT / "redesign_v5"


def test_round5_pilots_manifests_fonts_width():
    for f in ("RD_J_agreement_landscape", "RD_K_heterogeneity", "RD_L_gap_patterns", "RD_M_timing_identification"):
        man = json.loads((R5 / f"{f}.manifest.json").read_text())
        for inp in man["inputs"]:
            assert style.sha256(style.ROOT / inp["path"]) == inp["sha256"], (f, inp["path"])
        assert "Type 3" not in subprocess.run(["pdffonts", str(R5 / f"{f}.pdf")], capture_output=True, text=True).stdout
        info = subprocess.run(["pdfinfo", str(R5 / f"{f}.pdf")], capture_output=True, text=True).stdout
        assert float(next(l for l in info.splitlines() if l.startswith("Page size")).split()[2]) / 72 <= 7.3


def test_rd_j_matrix_is_complete_and_scale_unclipped():
    man = json.loads((R5 / "RD_J_agreement_landscape.manifest.json").read_text())["summary"]
    d = data.pairs("primary")
    y = d["y"].astype(np.float64)
    assert man["n_models"] == 590 and len(y) == 590 * 589 // 2          # every pair defined, no cell hidden
    assert man["vmin"] == pytest.approx(y.min(), abs=1e-6) and man["vmax"] == pytest.approx(y.max(), abs=1e-6)   # full data range
    assert 0.5 < man["cophenetic"] <= 1


def test_rd_k_cells_masked_consistently():
    man = json.loads((R5 / "RD_K_heterogeneity.manifest.json").read_text())["summary"]
    a = pd.read_csv(D3 / "rd_a_cells.csv")
    masked = sum(int(((a[f"n_{g}"] < 20) | a[f"est_{g}"].isna()).sum()) for g in range(8))
    assert man["n_masked"] == masked == 12 and man["n_cells"] == 456


def test_rd_m_values_come_from_sources_and_support_counts_reconcile():
    import subprocess as sp
    txt = sp.run(["pdftotext", str(R5 / "RD_M_timing_identification.pdf"), "-"], capture_output=True, text=True).stdout.replace(",", "")
    for v in ("+1.80", "-1.54", "+0.32", "+3.27", "-3.00", "-0.08", "27623", "173755"[:0] or "15620"):
        assert v in txt, v
    specs = pd.read_csv(style.DATA_OUT / "fe5_gap0_specs.csv")
    inf = data.csv("exp04_final/inference_audit.csv")
    r = specs[(specs["sample"] == "primary") & specs.spec.str.startswith("pre-specified (linear")].iloc[0]
    ref = inf[(inf.population == "primary") & (inf.term == "gap0") & inf.inference.str.contains("jackknife")].iloc[0]
    assert abs(r.estimate_pts - ref.estimate * 100) < 1e-6
    assert "1.80" not in (style.ROOT / "analysis/figures/redesign/rd_m_timing_identification.py").read_text()


def test_rd_l_matches_pair_data():
    import subprocess as sp
    txt = sp.run(["pdftotext", str(R5 / "RD_L_gap_patterns.pdf"), "-"], capture_output=True, text=True).stdout.replace(",", "")
    for v in ("171735", "2020", "14909", "45044", "27622", "711", "1004", "259"):
        assert v in txt, v
    d = data.pairs("primary"); y = d["y"].astype(np.float64); X = d["X"]; nm = d["names"]
    same = X[:, nm.index("same_root")] == 1
    assert (~same).sum() == 171735 and same.sum() == 2020


def test_round5_batch2_manifests_fonts_width():
    for f in ("RD_N_study_design", "RD_O_composition", "RD_P_definition"):
        man = json.loads((R5 / f"{f}.manifest.json").read_text())
        for inp in man["inputs"]:
            assert style.sha256(style.ROOT / inp["path"]) == inp["sha256"], (f, inp["path"])
        assert "Type 3" not in subprocess.run(["pdffonts", str(R5 / f"{f}.pdf")], capture_output=True, text=True).stdout
        info = subprocess.run(["pdfinfo", str(R5 / f"{f}.pdf")], capture_output=True, text=True).stdout
        assert float(next(l for l in info.splitlines() if l.startswith("Page size")).split()[2]) / 72 <= 7.3


def test_rd_n_counts_and_labels_match_sources():
    txt = subprocess.run(["pdftotext", str(R5 / "RD_N_study_design.pdf"), "-"], capture_output=True, text=True).stdout.replace(",", "")
    flow = data.csv("exp04_final/model_flow.csv")
    for v in ("6896", "721", "1295", "613", "967", "590", "928", "173755", "2020", "13.3 points"):
        assert v in txt, v
    assert int(flow.loc[4, "primary"]) == 590 and int(flow.loc[4, "expanded"]) == 928
    assert "reconstruct" in json.loads((R5 / "RD_N_study_design.manifest.json").read_text())["note"]


def test_rd_o_statistics_match_data():
    txt = subprocess.run(["pdftotext", str(R5 / "RD_O_composition.pdf"), "-"], capture_output=True, text=True).stdout
    assert "0.41" in txt and "0.34-0.48" in txt and "351 roots" in txt and "28 roots with >= 3 models (232 of 590" in txt
    pop = data.pairs("primary")["pop"]; c = pop.groupby("root").size()
    assert (c >= 3).sum() == 28 and c[c >= 3].sum() == 232 and int((c == 1).sum()) == 288


def test_rd_p_toy_arithmetic_and_hypothetical_label():
    from analysis.figures.redesign import rd_p_definition as p
    st = p.pair_stats("A1", "A2")
    assert (len(st["same"]), len(st["joint"])) == (5, 6) and st["s"] == 1
    assert p.pair_stats("A1", "C1")["bin"] == 4 and p.pair_stats("A1", "C1")["gap"] == 14   # reference bin occurs in the toy
    txt = subprocess.run(["pdftotext", str(R5 / "RD_P_definition.pdf"), "-"], capture_output=True, text=True).stdout
    assert "Hypothetical example" in txt


def _txt(name):
    return subprocess.run(["pdftotext", str(R5 / f"{name}.pdf"), "-"], capture_output=True, text=True).stdout.replace(",", "")


def test_round5_batch3_manifests_fonts_width():
    for f in ("RD_Q_spec_landscape", "RD_R_inference", "RD_S_dose", "RD_T_influence"):
        man = json.loads((R5 / f"{f}.manifest.json").read_text())
        for inp in man["inputs"]:
            assert style.sha256(style.ROOT / inp["path"]) == inp["sha256"], (f, inp["path"])
        assert "Type 3" not in subprocess.run(["pdffonts", str(R5 / f"{f}.pdf")], capture_output=True, text=True).stdout
        info = subprocess.run(["pdfinfo", str(R5 / f"{f}.pdf")], capture_output=True, text=True).stdout
        assert float(next(l for l in info.splitlines() if l.startswith("Page size")).split()[2]) / 72 <= 7.3


def test_rd_q_spec_landscape_values():
    d = pd.read_csv(style.DATA_OUT / "fe7_specs.csv")
    assert len(d) == 52 and (d.sr_lo > 0).all()
    pre = data.csv("exp04_final/prereg_12.csv").query("analysis=='primary' and term=='same_root'").iloc[0]
    assert ((d.sr - pre.estimate).abs() < 1e-9).any()
    assert "52 intervals exclude 0" in _txt("RD_Q_spec_landscape") or "all 52" in _txt("RD_Q_spec_landscape")


def test_rd_r_effective_clusters_and_estimands():
    from analysis.figures.redesign import rd_r_inference as r
    d, eff, full = r.jackknife_shares()
    assert abs(eff - 2.1) < 0.1 and d.share.iloc[0] > 0.68 and len(d) == 351
    txt = _txt("RD_R_inference")
    for v in ("16.6 [12.5 20.8]", "25.3 [21.1 29.5]", "13.3 [10.8 15.8]"):
        assert v in txt, v
    r8 = data.csv("exp04_revision3/R8.csv")
    assert "63 roots" in txt and int(r8[r8.analysis.str.contains("unweighted")].shape[0]) == 1


def test_rd_s_dose_values_from_sources():
    txt = _txt("RD_S_dose"); r2 = data.csv("exp04_revision2/revision2.csv")
    d1 = r2[(r2.term == "distance 1") & (r2.population == "primary")].iloc[0]
    assert f"{100 * d1.estimate:.1f} [{100 * d1.ci95_low:.1f} {100 * d1.ci95_high:.1f}]" in txt
    man = json.loads((R5 / "RD_S_dose.manifest.json").read_text())
    assert man["n_roots_gradient"] == 5 and man["min_pairs_per_class"] == 10


def test_rd_t_check_rows_match_sources():
    txt = _txt("RD_T_influence"); fu = data.csv("exp04_audit_followup/followup.csv")
    r = fu[(fu["sample"] == "primary") & (fu.check == "without the two largest roots") & (fu.term == "same_root")].iloc[0]
    assert f"{100 * r.estimate:.1f} [{100 * r.ci_lo:.1f} {100 * r.ci_hi:.1f}]" in txt
    d = data.csv("exp04_heterogeneity/delete_one_root.csv")
    assert len(d) == 351 and f"{100 * d.same_root.min():.2f} to {100 * d.same_root.max():.2f}" in txt.replace("\n", " ")


R6 = style.OUT / "redesign_v6"
R6_FIGS = ("R6_study_design", "R6_composition", "R6_agreement_landscape", "R6_gap_patterns", "R6_timing_identification", "R6_inference")


def _txt6(name):
    return subprocess.run(["pdftotext", str(R6 / f"{name}.pdf"), "-"], capture_output=True, text=True).stdout.replace(",", "")


def test_round6_manifests_fonts_width_and_paper_copies():
    for f in R6_FIGS:
        man = json.loads((R6 / f"{f}.manifest.json").read_text())
        for inp in man["inputs"]:
            assert style.sha256(style.ROOT / inp["path"]) == inp["sha256"], (f, inp["path"])
        assert "Type 3" not in subprocess.run(["pdffonts", str(R6 / f"{f}.pdf")], capture_output=True, text=True).stdout
        info = subprocess.run(["pdfinfo", str(R6 / f"{f}.pdf")], capture_output=True, text=True).stdout
        assert float(next(l for l in info.splitlines() if l.startswith("Page size")).split()[2]) / 72 <= 7.3
        assert style.sha256(style.ROOT / "paper" / "figures" / f"{f}.pdf") == style.sha256(R6 / f"{f}.pdf"), f   # paper uses this exact file


def test_round6_values_match_round5_and_sources():
    txt = _txt6("R6_study_design")
    for v in ("6896", "721", "1295", "613", "967", "590", "928", "173755", "171735", "2020", "13.3 points"):
        assert v in txt, v
    txt = _txt6("R6_composition")
    assert "0.41" in txt and "0.34 to 0.48" in txt and "351 roots; 288 with one model" in txt and "28 roots with >= 3 models (232 of 590" in txt
    man = json.loads((R6 / "R6_agreement_landscape.manifest.json").read_text())["summary"]
    man5 = json.loads((R5 / "RD_J_agreement_landscape.manifest.json").read_text())["summary"]
    for k in ("cophenetic", "n_models", "n_models_scatter", "n_above_identity", "vmin", "vmax"):
        assert man[k] == pytest.approx(man5[k]), k
    txt = _txt6("R6_gap_patterns")
    for v in ("171735", "2020", "14909", "45044", "27622", "711", "1004", "259"):
        assert v in txt, v
    txt = _txt6("R6_timing_identification")
    for v in ("+1.80", "-1.54", "+0.32", "+3.27", "-3.00", "-0.08", "27623", "15620"):
        assert v in txt, v
    assert "1.80" not in (style.ROOT / "analysis/figures/redesign/rd6_timing.py").read_text()
    txt = _txt6("R6_inference")
    for v in ("16.6 [12.5 20.8]", "25.3 [21.1 29.5]", "13.3 [10.8 15.8]", "2.1 of 351 roots", "63 roots"):
        assert v in txt, v


def test_fig1_pipeline_regenerates_byte_identical_and_counts_match(tmp_path):
    """Fig. 1 is scripts/make_exp04_figures.py::fig_dataflow; its counts come from results/."""
    import importlib.util
    import sys
    np.seterr(all="ignore")
    code = ("import sys, importlib.util, numpy as np; from pathlib import Path; np.seterr(all='ignore'); "
            "spec = importlib.util.spec_from_file_location('mf', 'scripts/make_exp04_figures.py'); mf = importlib.util.module_from_spec(spec); "
            "spec.loader.exec_module(mf); mf.FIG = Path(sys.argv[1]); mf.fig_dataflow()")
    subprocess.run([sys.executable, "-c", code, str(tmp_path)], cwd=style.ROOT, check=True)   # fresh process: no rcParams from other tests
    spec = importlib.util.spec_from_file_location("mf", style.ROOT / "scripts" / "make_exp04_figures.py")
    mf = importlib.util.module_from_spec(spec); spec.loader.exec_module(mf)
    assert style.sha256(tmp_path / "fig_pipeline.pdf") == style.sha256(style.ROOT / "paper" / "figures" / "fig_pipeline.pdf")
    assert "{fig_pipeline.pdf}" in (style.ROOT / "paper" / "src" / "ieee_access_manuscript.tex").read_text()
    txt = subprocess.run(["pdftotext", str(tmp_path / "fig_pipeline.pdf"), "-"], capture_output=True, text=True).stdout.replace(",", "")
    d = mf.flow()
    for k in ("total", "elig_p", "elig_x", "frozen_p", "frozen_x", "val_p", "val_x", "union", "pairs_p", "pairs_x"):
        assert str(int(d[k])) in txt, k
    v = pd.read_csv(style.ROOT / "results" / "exp04_validation" / "per_model.csv"); acc = v[v.category == "validated"]
    assert len(acc) == 977 and int((acc.in_primary_sample & acc.in_expanded_sample).sum()) == 541 and len(v) - len(acc) == 41
    assert "977 models" in txt and "541 in both" in txt and "41 excluded" in txt


PANELS = ["2a", "2b", "2c", "3a", "3b", "3c", "3d", "3e", "4a", "4b", "4c", "4d", "4e", "5a", "5b", "5c", "5d", "5e", "5f", "6a", "6b", "6c", "6d"]


def test_split_panels_size_fonts_and_placement():
    """Standalone panels: exact class widths (placed at 100%), every artist on the canvas, smallest text >= 6.5 pt,
    PDF/PNG/TIFF present, one float per panel in the manuscript, whole-figure labels kept."""
    tex = (style.ROOT / "paper" / "src" / "ieee_access_manuscript.tex").read_text()
    for p in PANELS:
        man = json.loads((R6 / "panels" / f"fig{p}.manifest.json").read_text())
        for inp in man["inputs"]:
            assert style.sha256(style.ROOT / inp["path"]) == inp["sha256"], (p, inp["path"])
        assert man["all_artists_inside_canvas"] and man["min_font_pt"] >= 6.5, p
        info = subprocess.run(["pdfinfo", str(style.ROOT / "paper" / "figures" / f"fig{p}.pdf")], capture_output=True, text=True).stdout
        w_pt = float(next(l for l in info.splitlines() if l.startswith("Page size")).split()[2])
        assert abs(w_pt - (505.12177 if man["column"] == "double" else 242.67355)) < 0.05, (p, w_pt)
        assert "Type 3" not in subprocess.run(["pdffonts", str(style.ROOT / "paper" / "figures" / f"fig{p}.pdf")], capture_output=True, text=True).stdout
        for ext in ("png", "tiff"):
            assert (style.ROOT / "paper" / "figures" / f"fig{p}.{ext}").stat().st_size > 0
    tex = (style.ROOT / "paper" / "src" / "ieee_access_manuscript.tex").read_text()
    in_tex = [p for p in PANELS if f"{{fig{p}.pdf}}" in tex]          # round 7 replaced 4c-4e, 5b, 5d, 5f and 6a-6d (test_round7.py)
    assert set(in_tex) == {"2a", "2b", "2c", "3a", "3b", "3c", "3d", "3e", "4a", "4b", "5a", "5c"}
    for p in in_tex:
        env = "figure*" if json.loads((R6 / "panels" / f"fig{p}.manifest.json").read_text())["column"] == "double" else "figure"
        assert tex.count(f"{{fig{p}.pdf}}") == 1 and f"\\label{{fig:{p}}}" in tex, p
        assert f"\\begin{{{env}}}" in tex[tex.index(f"{{fig{p}.pdf}}") - 80: tex.index(f"{{fig{p}.pdf}}")], (p, env)
    for n, lab in (("2", "composition"), ("3", "agreement"), ("4", "gap"), ("5", "inference"), ("6", "timing")):
        assert tex.count(f"\\numberlabel{{fig:{lab}}}{{{n}}}") == 1
    assert "R6_composition.pdf" not in tex and "[H]" not in tex
