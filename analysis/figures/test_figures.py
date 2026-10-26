"""Invariant tests for the figure pipeline. Run from the repository root:
    python3 -m pytest analysis/figures -q
They check each figure's data against independent computations or committed result files, the manifests'
input hashes, and the PDF output properties (embedded non-Type-3 fonts, IEEE Access width)."""
import json
import subprocess

import numpy as np
import pandas as pd
import pytest

from analysis.figures import data, stats, style

FIGS = ["FE1_overview", "FE2_inference", "FE3_distributions", "FE4_accuracy", "FE5_timing", "FE6_heterogeneity", "FE7_spec_curve", "FE8_influence"]
D = style.DATA_OUT


@pytest.fixture(scope="module")
def inf():
    return data.csv("exp04_final/inference_audit.csv")


def test_manifests_exist_and_inputs_unchanged():
    for f in FIGS:
        man = json.loads((style.OUT / f"{f}.manifest.json").read_text())
        assert (style.ROOT / man["outputs"][0]).exists()
        for inp in man["inputs"]:
            assert style.sha256(style.ROOT / inp["path"]) == inp["sha256"], (f, inp["path"])


@pytest.mark.parametrize("f", FIGS)
def test_pdf_fonts_and_size(f):
    out = subprocess.run(["pdffonts", str(style.OUT / f"{f}.pdf")], capture_output=True, text=True).stdout
    assert "Type 3" not in out, f"{f} embeds Type 3 fonts"
    assert " no " not in out.replace("emb sub", ""), out  # all fonts embedded
    info = subprocess.run(["pdfinfo", str(style.OUT / f"{f}.pdf")], capture_output=True, text=True).stdout
    w = float(next(l for l in info.splitlines() if l.startswith("Page size")).split()[2]) / 72
    assert w <= 7.3, f"{f} is {w:.2f} in wide"


def test_fe1_counts_match_flow():
    flow = data.csv("exp04_final/model_flow.csv")
    d = data.pairs("primary")
    assert int(flow.loc[4, "primary"]) == len(d["pop"]) == 590
    assert int((np.asarray(d["acc"]) < 0.30).sum()) == 247


def test_fe2_estimates_match_inference_audit(inf):
    row = inf[(inf.population == "primary") & (inf.term == "same_root")]
    s = json.loads((style.OUT / "FE2_inference.manifest.json").read_text())["summary"]["primary"]
    assert abs(s["b"] - row.estimate.iloc[0]) < 1e-12
    assert abs(s["se_model"] - row[row.inference.str.startswith("model")].se.iloc[0]) < 1e-9
    assert abs(s["se_root"] - row[row.inference == "root-dyadic"].se.iloc[0]) < 1e-9
    assert abs(s["se_jk"] - row[row.inference.str.contains("jackknife")].se.iloc[0]) < 1e-9
    k0 = s["leave"][0]
    assert abs(k0["estimate"] - s["b"]) < 1e-12 and abs(k0["se"] - s["se_jk"]) < 1e-9
    assert abs(s["leave"][2]["estimate"] - 0.1595047) < 1e-6      # leave-two-largest-out, Stage D
    reps = pd.read_csv(D / "fe2_bootstrap_primary.csv")["same_root"]
    assert len(reps) == 999 and 0.10 < reps.mean() < 0.17


def test_fe2_p_value_functions():
    xs = np.array([0.13, 0.20])
    assert stats.normal_pvalue(0.13, 0.13, 0.01) == pytest.approx(1.0)
    assert stats.normal_pvalue(0.13 + 1.96 * 0.01, 0.13, 0.01) == pytest.approx(0.05, abs=1e-3)
    reps = np.linspace(0, 1, 1001)
    assert stats.empirical_pvalue(0.5, reps) == pytest.approx(1.0, abs=2e-3)
    assert stats.empirical_pvalue(0.025, reps) == pytest.approx(0.05, abs=3e-3)


def test_fe3_counts_and_means():
    t = pd.read_csv(D / "fe3_gap_agreement.csv")
    assert t["same_n"].tolist() == [711, 1004, 259, 45, 1]
    assert t["same_n"].sum() == 2020 and (t["same_n"] + t["diff_n"]).sum() == 173755
    d = data.pairs("primary")
    X, y = d["X"], d["y"]
    same = X[:, d["names"].index("same_root")] == 1
    g0 = X[:, d["names"].index("gap0")] == 1
    # y is float32 on disk; compare against a float64 mean
    y64 = y.astype(np.float64)
    assert t["same_mean"][0] == pytest.approx(y64[same & g0].mean(), abs=1e-9)
    assert t["diff_mean"][0] == pytest.approx(y64[~same & g0].mean(), abs=1e-9)
    assert 0.29 < t["diff"][0] < 0.30 and 0.31 < t["diff"][3] < 0.32      # 29.7 and 31.7 points


def test_group_mean_jackknife_against_brute_force():
    rng = np.random.default_rng(0)
    G = 8
    ri, rj = rng.integers(0, G, 200), rng.integers(0, G, 200)
    y = rng.random(200)
    mean, se, n = stats.group_mean_jackknife(y, ri, rj, G)
    loo = np.array([y[(ri != g) & (rj != g)].mean() for g in range(G)])
    ref = np.sqrt((G - 1) / G * ((loo - loo.mean()) ** 2).sum())
    assert mean == pytest.approx(y.mean()) and se == pytest.approx(ref)


def test_fe4_bins_partition_pairs():
    for name, n in (("primary", 173755), ("primary_S2", 58653)):
        t = pd.read_csv(D / f"fe4_bins_{name}.csv")
        assert (t["same_n"] + t["diff_n"]).sum() == n
    t = pd.read_csv(D / "fe4_bins_primary.csv")
    assert t["same_n"].sum() == 2020


def test_fe5_matches_inference_audit(inf):
    rows = pd.read_csv(D / "fe5_gap0_specs.csv")
    r = rows[(rows["sample"] == "primary") & rows["spec"].str.startswith("pre-specified (linear")].iloc[0]
    ref = inf[(inf.population == "primary") & (inf.term == "gap0") & inf.inference.str.contains("jackknife")].iloc[0]
    assert r.estimate_pts == pytest.approx(ref.estimate * 100, abs=1e-6)
    assert r.ci95_low_pts == pytest.approx(ref.ci_low * 100, abs=1e-4)
    sup = pd.read_csv(D / "fe5_gap_support.csv")
    p = sup[sup["sample"] == "primary"]
    assert p["same_root_pairs"].tolist() == [711, 1004, 259, 45, 1]
    from analysis.figures.fe5_timing import SPECS
    assert set(k for k, _ in SPECS) <= set(rows[rows["sample"] == "primary"]["spec"])


def test_fe6_reproduces_committed_pooling():
    r8 = data.csv("exp04_revision3/R8.csv")
    pooled = r8[r8.analysis.str.startswith("per-root coefficients, random-effects")].iloc[0]
    s = json.loads((style.OUT / "FE6_heterogeneity.manifest.json").read_text())["pooled"]
    assert s["pooled"] == pytest.approx(pooled.estimate, abs=1e-9)
    assert s["pooled_se"] == pytest.approx(pooled.se, abs=1e-9)
    assert s["tau"] == pytest.approx(pooled.tau, abs=1e-9)
    assert s["n_pooled"] == int(pooled.roots) == 16 and s["n_ge10"] == 17 and s["n_roots"] == 63


def test_fe7_covers_every_recorded_specification():
    df = pd.read_csv(D / "fe7_specs.csv")
    p12 = data.csv("exp04_final/prereg_12.csv")
    r7, r12 = data.csv("exp04_revision3/R7.csv"), data.csv("exp04_revision3/R12.csv")
    expect = p12.analysis.nunique() + r7[["analysis", "sample"]].drop_duplicates().shape[0] + r12[["analysis", "sample"]].drop_duplicates().shape[0]
    assert len(df) == expect == 52
    assert df[["sr", "sr_lo", "sr_hi", "g0", "g0_lo", "g0_hi"]].notna().all().all()
    assert ((df.sr_lo <= df.sr) & (df.sr <= df.sr_hi)).all() and ((df.g0_lo <= df.g0) & (df.g0 <= df.g0_hi)).all()
    prim = df[(df.src == "prereg_12") & (df.name == "primary")].iloc[0]
    assert prim.sr == pytest.approx(0.1329289550, abs=1e-9)


def test_fe8_rows_come_from_files(inf):
    ck = pd.read_csv(D / "fe8_checks.csv")
    assert len(ck) == 7 and ((ck.lo <= ck.estimate) & (ck.estimate <= ck.hi)).all()
    assert ck.estimate[0] == pytest.approx(0.1329289550, abs=1e-9)
    assert ck.estimate[1] == pytest.approx(0.1595047, abs=1e-6)
