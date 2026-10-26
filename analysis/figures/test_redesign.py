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
