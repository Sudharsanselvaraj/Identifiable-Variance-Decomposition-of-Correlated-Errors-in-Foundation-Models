p = 'paper/src/ieee_access_manuscript.tex'
s = open(p).read()
log = []


def rep(a, b, why):
    global s
    if s.count(a) != 1:
        log.append("SKIP (not unique/found): " + a[:60])
        return
    s = s.replace(a, b)
    log.append("ok: " + why)


# Study Design: Inference paragraph (remove the duplicated "reported as the main interval because it is the widest")
rep("Of these three estimators the jackknife gives the widest 95\\% confidence intervals (CIs) in every sample, so we report it as the main interval. ",
    "Of these three estimators the jackknife gives the widest 95\\% confidence intervals (CIs) in every sample. ", "inference: drop first 'main interval' clause")
rep("11.4--18.8 with 20{,}000; Section~\\ref{sec:robust}); the jackknife was added after the twelve pre-specified analyses had been computed (its first code and output are in commit a008920, five minutes after the pre-specified results), so it is exploratory and is reported as the main interval because it is the widest. It deletes all 351 roots in turn",
    "11.4--18.8 with 20{,}000; Section~\\ref{sec:robust}). We added the jackknife after the twelve pre-specified analyses had been computed (its first code and output are in commit a008920, five minutes after the pre-specified results), so it is exploratory; we report it as the main interval because it is the widest. The jackknife deletes all 351 roots in turn",
    "inference: split long sentence, first person")
# spelling
rep("same-root-organisation predictor", "same-root-organization predictor", "American spelling in Table III")
# Results: remove bold run-in headers, add topic sentences
rep("\\textbf{Inference.} Root-level procedures widen", "Root-level procedures widen", "Results: drop header 'Inference.'")
rep("\\textbf{Item difficulty.} Conditioning on items", "Conditioning on items", "Results: drop header 'Item difficulty.'")
rep("\\textbf{Outcome definition.} Weighting pairs by", "Other outcome definitions also show a lineage association. Weighting pairs by", "Results: header to topic sentence (outcome definition)")
rep("\\textbf{Item-difficulty-aware nulls.} With the nulls of Section~\\ref{sec:defs}, the \\emph{average} outcome falls from 0.423 to 0.002 (N1a) and 0.019 (N1b). For N1a this is close to zero largely by construction; the informative check is the lineage \\emph{contrast}, which is unchanged at 13.3 points and moves by less than 0.2 points in every sample",
    "The item-difficulty-aware nulls remove most of the average outcome but not the lineage contrast. With the nulls of Section~\\ref{sec:defs}, the \\emph{average} outcome falls from 0.423 to 0.002 (N1a) and 0.019 (N1b). For N1a this is close to zero largely by construction; the informative check is the lineage \\emph{contrast}, which stays at 13.3 points and moves by less than 0.2 points in every sample",
    "Results: header to topic sentence (nulls)")
rep("\\textbf{Accuracy specification.} Agreement need not", "Agreement need not", "Results: drop header 'Accuracy specification.'")
rep("\\textbf{Controls, timing measure and data quality.} Adding model size", "Other controls, the timing measure and data-quality exclusions leave the estimate in a narrow range. Adding model size", "Results: header to topic sentence (controls)")
rep("\\textbf{Independent check of lineage.} For 191 primary models", "Declared lineage mostly agrees with the configuration files. For 191 primary models", "Results: header to topic sentence (independent check)")
# Limitations: drop bold item labels
for lab in ["Population and design", "Lineage measurement", "Release-timing measurement", "Benchmark and pipeline", "Outcome scope", "Identification", "Design check and plan"]:
    rep("\\item \\textbf{" + lab + ".} ", "\\item ", "Limitations: drop label '" + lab + "'")
open(p, 'w').write(s)
print("\n".join(log))
