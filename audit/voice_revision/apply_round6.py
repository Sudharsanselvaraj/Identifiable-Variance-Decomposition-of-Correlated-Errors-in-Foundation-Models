import re
p = 'paper/src/ieee_access_manuscript.tex'
s = open(p).read()
log = []


def rep(a, b, why):
    global s
    n = s.count(a)
    if n != 1:
        log.append("SKIP (%d found): %s" % (n, a[:70]))
        return
    s = s.replace(a, b)
    log.append("ok: " + why)


# Conclusion: headline, timing, one limitation sentence, next step
i = s.index("Among open-weight models on the first Open LLM Leaderboard, two models that share")
j = s.index("\\section*{Data Availability}")
concl = (r"""Among open-weight models on the first Open LLM Leaderboard, two models that share a declared lineage root choose the same wrong MMLU option, when both are wrong, about 13 percentage points more often than unrelated models of equal accuracy and release gap. An analysis run after review suggests that closer relatives agree more. The estimate stays positive in every same-estimand analysis we ran, but all of them reuse one dataset and the interval rests on few independent roots. Release timing, of the models or of their base models, shows no stable association under the pre-specified model (same-month $+0.4$ points, jackknife $-0.5$ to $+1.3$), and secondary analyses disagree on its sign. The next step is to test whether lineage diversity improves ensemble, voting or review performance on other benchmarks, evaluation pipelines and independently pretrained models.

""")
s = s[:i] + concl + s[j:]
log.append("ok: conclusion shortened")

# the evidence that the Conclusion no longer lists moves into the Robustness opening
rep("collect the main robustness checks for the primary sample; all are post hoc (all samples:",
    "collect the main robustness checks for the primary sample; all are post hoc (all samples:", "noop anchor")
rep("(all samples: Supplementary Sections~S4 and S6).",
    "(all samples: Supplementary Sections~S4 and S6). Across all 28 same-estimand analyses the shared-root coefficient ranges from 11.7 to 16.0 points and every interval lies above zero (Fig.~\\ref{fig:inference}a).",
    "Robustness opening carries the 28-analysis range")

# Discussion: relation to earlier evidence
a = s.index("Kim~\\textit{et al.}~\\cite{kim2025} found that a shared provider")
b = s.index("\n\n", a)
new = (r"""Kim~\textit{et al.}~\cite{kim2025} found that a shared provider and base architecture predict agreement. We resolve lineage per model and find that descent from the same declared checkpoint is associated with more agreement at equal accuracy, and more so the closer the descent. Architecture is nested in lineage in our data, so we cannot separate the two. The closeness result and the Hub-account control (12.9 points with it) are post hoc. Goel~\textit{et al.}~\cite{goel2025} report that mistakes grow more similar as capability rises, and our accuracy-sum coefficient agrees with them; the unadjusted release-timing gradient is what such a trend would produce. Jo~\textit{et al.}~\cite{jo2026} warn that levels of excess agreement depend on the null. Our item-difficulty-aware nulls confirm that for levels and leave the lineage contrast essentially unchanged.""")
s = s[:a] + new + s[b:]
log.append("ok: Discussion 'relation to earlier evidence' rewritten")

# Limitations 4 and 7
rep("One benchmark with four options is used, and all predictions come from the leaderboard's evaluation pipeline. Configuration errors cannot be ruled out; 339 of the 977 validated models (247 of 590 primary) score below 0.30, which S1 and S2 address only in part. Contamination could make agreement partly reflect shared memorization; removing the items that MMLU-Redux annotates as erroneous does not change the estimate, but that check covers only 5{,}698 of the 14{,}042 items.",
    "We use one four-option benchmark, and every prediction comes from the leaderboard's evaluation pipeline, so configuration errors are possible. Of the 977 validated models, 339 (247 of 590 primary) score below 0.30, which S1 and S2 address only in part. Contamination could make agreement partly reflect shared memorization. Dropping the items that MMLU-Redux annotates as erroneous leaves the estimate unchanged, but that check covers only 5{,}698 of the 14{,}042 items.",
    "Limitations item 4")
rep("The simulation check narrowly missed its leakage criterion at the strongest simulated release-timing effect, model-level SEs were 3--5\\% too small in simulation (hence root-level intervals), and non-linear dependence of agreement on ability inflated false rejection under the linear accuracy control (hence flexible controls).",
    "The simulation check narrowly missed its leakage criterion at the strongest release-timing effect; it also found model-level SEs 3--5\\% too small (hence root-level intervals) and false rejection inflated under the linear accuracy control (hence flexible controls).",
    "Limitations item 7")

# 29 calendar months vs 27 populated
rep("and the 29-month period also limits the timing result.", "and the span of 29 calendar months (27 populated) also limits the timing result.", "calendar vs populated months")
open(p, 'w').write(s)
print("\n".join(log))
