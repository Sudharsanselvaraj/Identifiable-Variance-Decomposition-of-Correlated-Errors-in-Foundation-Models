import re
p = 'paper/src/ieee_access_manuscript.tex'
s = open(p).read()
log = []


def rep(a, b, why, count=1):
    global s
    n = s.count(a)
    if n != count:
        log.append("SKIP (%d found): %s" % (n, a[:70]))
        return
    s = s.replace(a, b)
    log.append("ok: " + why)


# ---- Abstract (shorter, qualitative on secondary results)
i = s.index("\\begin{abstract}") + len("\\begin{abstract}")
j = s.index("\\end{abstract}")
lead = re.match(r"\s*", s[i:j]).group(0)
abstract = ("When two open-weight language models are both wrong on a question, how often do they choose the same wrong option, and is that tied more to shared ancestry or to release timing? "
            "We rebuilt item-level predictions on the Massive Multitask Language Understanding benchmark for 977 Open LLM Leaderboard models and analyzed the 173{,}755 pairs among the 590 models of the primary sample. "
            "Models descended from the same declared base model choose the same wrong option 13.3 percentage points more often than unrelated models of equal accuracy and release gap (jackknife 95\\% confidence interval 10.8--15.8). "
            "Release timing shows no stable association under our pre-specified model (same-month coefficient $+0.4$ points, jackknife interval $-0.5$ to $+1.3$), and secondary analyses disagree on its sign. "
            "The study is observational, and the lineage interval rests on few independent lineage roots.")
s = s[:i] + lead + abstract + "\n" + s[j:]
log.append("ok: abstract rewritten")

# ---- Introduction: AI sentence becomes a footnote like the other sections
rep("\\section{Introduction}\n\\label{sec:introduction}", "\\section{Introduction\\protect\\footnotemark}\n\\label{sec:introduction}\\footnotetext{Drafted with artificial intelligence (AI) assistance~\\cite{claude2026}.}", "intro footnote")
rep(" \\emph{This text was drafted with artificial intelligence (AI) assistance~\\cite{claude2026}.}", "", "intro italic sentence removed")
rep("Shared lineage goes with about 13 points more agreement on wrong answers.", "Shared lineage is associated with about 13 points more agreement on wrong answers.", "contribution wording")

# ---- "X, not Y" contrasts
rep("it describes association in this population, not causation.", "it describes an association in this population and makes no causal claim.", "contrast 1")
rep("Check (ii) validates correctness status, not which wrong option a model chose, which is read from the leaderboard's own per-option log-likelihoods.", "Check (ii) validates correctness status only; the wrong option a model chose is read from the leaderboard's own per-option log-likelihoods.", "contrast 2")
rep("We ask for a \\emph{contrast} between related and unrelated pairs, not the level of excess agreement, so a null that shifts all pairs equally leaves it unchanged. We test this with item-difficulty-aware nulls.", "Our target is the \\emph{contrast} between related and unrelated pairs. A null that shifts all pairs equally leaves it unchanged, and we test this with item-difficulty-aware nulls.", "contrast 3")
rep("They are not neutral: if lineage or release timing affects", "They can absorb part of the effect: if lineage or release timing affects", "contrast 4")
rep("though by per-model accuracies, not pair outcomes.", "though it rests on per-model accuracies and no pair outcome.", "contrast 5")
rep("on 0.133, not a measured bias.", "on 0.133, an extrapolation from simulated data.", "contrast 6")
rep("this is collinearity splitting one signal into opposite signs, not two opposing effects.", "this is collinearity splitting one signal into opposite signs.", "contrast 7")
rep("so their influence is on the width of the interval, not on the existence of the association.", "so their influence falls on the width of the interval and the association remains.", "contrast 8")
rep("(a correlation and a kappa-type index, not percentage points)", "(a correlation and a kappa-type index)", "contrast 9")
rep("The 13.3 points describe the population as sampled, not a typical root.", "The 13.3 points describe the population as sampled; a typical root may differ.", "contrast 10")
rep("These are post hoc analyses of the same observations, not replications, and the 29-month period also limits the timing result.", "These post hoc analyses reuse the same observations and do not replicate the result, and the 29-month period also limits the timing result.", "contrast 11")
rep("it is descriptive and not a validated lineage detector.", "it is descriptive and has not been validated as a lineage detector.", "contrast 12")
rep("so we treat it as supporting rather than confirmatory evidence.", "so we treat it as supporting evidence only.", "contrast 13")

# ---- post hoc: once per paragraph in V-E, V-F, V-G
rep("collect the main robustness checks for the primary sample (all samples:", "collect the main robustness checks for the primary sample; all are post hoc (all samples:", "post hoc statement once for V-E")
rep("(CI 12.8--19.1; post hoc; Fig.~\\ref{fig:inference}a)", "(CI 12.8--19.1; Fig.~\\ref{fig:inference}a)", "post hoc 1")
rep("with item fixed effects (post hoc; Supplementary Section~S6) gives", "with item fixed effects (Supplementary Section~S6) gives", "post hoc 2")
rep("could bias both coefficients (post hoc; Supplementary Section~S6).", "could bias both coefficients (Supplementary Section~S6).", "post hoc 3")
rep("(jackknife CI 4.0--9.5; post hoc)", "(jackknife CI 4.0--9.5)", "post hoc 4")
rep("annotated as correct give 13.4 (post hoc), so", "annotated as correct give 13.4, so", "post hoc 5")
rep("Within roots (post hoc; root fixed effects)", "Within roots (root fixed effects)", "post hoc 6")
rep("so we examined how it is spread", "so we examined post hoc how it is spread", "post hoc 7a")
rep("but a post hoc count supports it only in part", "but a count supports it only in part", "post hoc 7b")
rep("Counting each root once gives larger estimates (post hoc; Supplementary Section~S6):", "Counting each root once gives larger estimates (Supplementary Section~S6):", "post hoc 7c")
rep("\\emph{By root}, each", "By root, each", "drop italic run-in 1")
rep("\\emph{By capability}, the", "By capability, the", "drop italic run-in 2")
rep("\\emph{By subject} (each", "By subject (each", "drop italic run-in 3")

# ---- repeated caveats
rep("These analyses reuse one dataset, and the interval rests on few independent roots: one root carries 69\\% of the jackknife variance.", "These analyses reuse one dataset, and the interval rests on few independent roots.", "conclusion: drop 69%")
rep("(9 October 2026; versioned in the repository, not externally registered)", "(9 October 2026)", "fig 1 caption: registration caveat once")

# ---- terminology: release timing (concept), release gap (pair predictor)
n1 = s.count("release proximity") + s.count("Release proximity")
s = s.replace("release proximity", "release timing").replace("Release proximity", "Release timing")
n2 = s.count("release-time ") + s.count("Release-time ")
s = s.replace("release-time ", "release-timing ").replace("Release-time ", "Release-timing ")
log.append("ok: terminology (%d 'release proximity', %d 'release-time')" % (n1, n2))

# ---- American spelling in the body (the bibliography is untouched)
head, bib = s[:s.index("\\begin{thebibliography}")], s[s.index("\\begin{thebibliography}"):]
for a, b in [("analysed", "analyzed"), ("Analysed", "Analyzed"), ("Colours", "Colors"), ("colours", "colors"), ("colour", "color"), ("coloured", "colored"),
             ("Standardised", "Standardized"), ("standardised", "standardized"), ("artefact", "artifact"), ("towards", "toward"), ("licence", "license"),
             ("labelled", "labeled"), ("behaviour", "behavior"), ("grey", "gray")]:
    k = len(re.findall(r"\b" + a + r"\b", head))
    head = re.sub(r"\b" + a + r"\b", b, head)
    if k:
        log.append("ok: spelling %s -> %s (%d)" % (a, b, k))
s = head + bib

# ---- Fig. 6d caption points at the dose-response section
rep("\\subsection{Lineage Dose-Response}\n", "\\subsection{Lineage Dose-Response}\n\\label{sec:dose}\n", "label for dose-response subsection")
rep("against different-root pairs (Section~\\ref{sec:robust}). Within roots:", "against different-root pairs (Section~\\ref{sec:dose}). Within roots:", "Fig. 6d caption section reference")
open(p, 'w').write(s)

# supplement spelling
q = 'paper/src/supplement.tex'
t = open(q).read()
for a, b in [("analysed", "analyzed"), ("coloured", "colored"), ("colour", "color"), ("artefact", "artifact"), ("licence", "license"), ("labelled", "labeled"), ("behaviour", "behavior"), ("grey", "gray")]:
    k = len(re.findall(r"\b" + a + r"\b", t))
    t = re.sub(r"\b" + a + r"\b", b, t)
    if k:
        log.append("ok: supplement spelling %s -> %s (%d)" % (a, b, k))
open(q, 'w').write(t)
print("\n".join(log))
