import re
p='paper/src/ieee_access_manuscript.tex'; s=open(p).read()
def sub_between(start,end,new):
    global s
    i=s.index(start); j=s.index(end,i)
    s=s[:i]+new+s[j:]
# Abstract
i=s.index("\\begin{abstract}")+len("\\begin{abstract}"); j=s.index("\\end{abstract}")
lead=re.match(r"\s*",s[i:j]).group(0)
abstract=("When two open-weight language models are both wrong on a question, how often do they choose the same wrong option, and is that tied more to shared ancestry or to release timing? "
"We rebuilt item-level predictions on the Massive Multitask Language Understanding benchmark for 977 Open LLM Leaderboard models and analyzed the 173{,}755 pairs among the 590 models of the primary sample. "
"Models descended from the same declared base model choose the same wrong option 13.3 percentage points more often than unrelated models of equal accuracy and release gap (jackknife 95\\% confidence interval 10.8--15.8). "
"A few roots dominate that interval: one carries 69\\% of the jackknife variance, and a root bootstrap widens the interval to 11.4--19.6. "
"Release proximity shows no stable association under our pre-specified model (same-month coefficient $+0.4$ points, jackknife interval $-0.5$ to $+1.3$). "
"The pre-specified secondary outcome, which items fail together, is small and positive (phi $+0.018$, a correlation; jackknife $+0.007$ to $+0.030$), as is the estimate for accuracy-matched pairs ($+3.3$ points), but estimates turn negative among models above 0.30 accuracy. "
"The analysis plan was committed to a repository before the first outcome and was not externally registered. The study is observational.")
s=s[:i]+lead+abstract+"\n"+s[j:]
# Introduction
intro_new=r"""\PARstart{W}{hen} several public large language models (LLMs) are asked the same hard question, they often fail together, and often in the same way. Kim~\textit{et al.}~\cite{kim2025} document this across hundreds of open and hosted models: when two models are both wrong, they choose the same wrong option far more often than chance. That matters to anyone who combines models. A majority vote, a routing scheme, or a review step that escalates only when models disagree is informative only if the members' errors are not shared~\cite{dietterich2000,kuncheva2003}. \emph{This text was drafted with artificial intelligence (AI) assistance~\cite{claude2026}.}

Two explanations for shared errors compete. The first is \emph{lineage}: a model fine-tuned from another inherits its parameters and probably its blind spots. The second is \emph{era}: models built in the same period draw on the same data, recipes and base models, and may acquire the same mistakes without shared ancestry. The two are entangled, because a fine-tune is always released after its base. We measure era by \emph{release timing}: the month a model was uploaded to Hugging Face and, post hoc, the month its root base model was released.

This paper is a diagnostic study. We measure how shared wrong answers on the Massive Multitask Language Understanding (MMLU) benchmark relate to lineage and release timing across a large population of open-weight models. We do not build or test ensembles. Shared errors belong to pairs of models, so we model agreement on wrong answers between pairs, with lineage and release-month gap as pair-level predictors. A dated plan fixed the analysis and the sample rules before any outcome was computed; later analyses are labeled post hoc (Section~\ref{sec:plan}). An earlier version of this work decomposed per-model accuracy into family and era variance components, but real populations offer too few families and quarters to estimate them precisely. We withdrew that version and use none of its measurements (Supplementary Sections~S1, S2 and S7).

"""
sub_between("\\PARstart{W}{hen}","\\subsection{Research Questions}",intro_new)
contrib=r"""\subsection{Contributions}
\begin{enumerate}
\item We model agreement on wrong answers for pairs of models with dyadic inference, and we simulate whether lineage and release timing can be separated in this population (Section~\ref{sec:design}).
\item For 977 leaderboard models, we check each reconstructed prediction item by item against the leaderboard's stored correctness flag. Two data-quality problems, models listed under several names and models that give one answer letter to almost every item, are documented and do not drive the results (Section~\ref{sec:data}).
\item Shared lineage goes with about 13 points more agreement on wrong answers. For release proximity we found no stable evidence of an association under the pre-specified model, and its estimates depend on the accuracy control and on comparison-group support (Section~\ref{sec:results}). Analyses run after review suggest that closer relatives agree more.
\end{enumerate}

Fig.~\ref{fig:pipeline} shows the workflow from source benchmark to estimates; counts at each stage are in Section~\ref{sec:data}.

"""
sub_between("\\subsection{Contributions}","\\begin{figure*}[!t]\n\\centering\n\\includegraphics[width=\\textwidth]{fig_pipeline.pdf}",contrib)
disc=r"""Which base model a fine-tune descends from predicts which wrong answers it gives. Related models choose the same wrong option about 13 points more often, a 31\% increase over the mean, and an analysis run after review suggests the gap widens as the relation gets closer. Release month shows no stable association once accuracies are known. Same-month associations are a few points or less, and their sign changes with the specification and with how well the long-gap comparison group overlaps the others. Timing is estimated mostly among different-root pairs and lineage among same-root pairs, so the sizes of the two estimates do not rank the explanations. The lineage association stays positive in every same-estimand check we ran, although all of them use one dataset.

The association is observational. Fine-tunes of one base share its parameters, tokenizer and pretraining data, and often similar fine-tuning data. The design cannot separate these routes or show that fine-tuning causes inherited errors. It also does not show that release timing is irrelevant. Pretraining era is nested in lineage here, contemporaneous models agree partly because they are similarly accurate, and the pre-specified phi outcome shows a small positive same-month association.

A fine-tune starts from its base model's weights and usually sees far less data than its base, so much of the base model's knowledge and many of its gaps probably survive. Three post-review findings fit this reading: the association grows with closeness of descent, it appears in every MMLU subject, and it survives item-difficulty-aware nulls. Models uploaded in the same month share only what was common at the time, which lineage and accuracy largely capture here. These remain hypotheses. Separating inherited weights from shared fine-tuning data would take models fine-tuned from one base on controlled data.

The population is the first Open LLM Leaderboard (Section~\ref{sec:limitations}). Within it, the lineage result holds in every large root, in every subject, among models above 0.50 accuracy, and for outcomes on which items fail. These are post hoc analyses of the same observations, not replications, and the 29-month period also limits the timing result.

Kim~\textit{et al.}~\cite{kim2025} found that a shared provider and base architecture predict agreement. Resolving lineage per model, we find that descent from the same declared checkpoint predicts agreement at equal accuracy, and more so the closer the descent. That result and the Hub-account control (12.9 points with it) are post hoc; architecture is nested in lineage here. Goel~\textit{et al.}~\cite{goel2025} report that mistakes become more similar as capability rises. Our accuracy-sum coefficient is positive, as is the unadjusted release-time gradient such a trend would produce. Jo~\textit{et al.}~\cite{jo2026} warn that levels of excess agreement depend on the null. Our item-level nulls confirm that for levels and leave the lineage contrast essentially unchanged.

Three findings would weaken our conclusions: a lineage contrast that vanishes on other benchmarks or pipelines, lineage inferred from weights that often disagrees with declarations, and a release-time association among independently pretrained contemporaneous models, which this population cannot show.

Leaderboards could record a canonical repository identifier (renamed repositories left 50 primary entries pointing to 23 models) and flag degenerate outputs (21 primary models answer one letter on almost every item). Hubs could encourage machine-readable parent declarations; 70\% of leaderboard models declare none.

For anyone building ensembles, agreement between related models is more likely to be over-counted as independent confirmation than agreement between unrelated models. The rate at which both fail, which this study does not estimate, is also needed to judge the effect on a vote. Drawing ensemble members from different base models may reduce shared wrong answers more than drawing them from one base at different times. We did not test that, and this observational design cannot.

"""
sub_between("\\textbf{What the results say.}","\\section{Limitations\\protect\\footnotemark}",disc)
i=s.index("Among open-weight models on the first Open LLM Leaderboard, two models that share"); j=s.index("\\section*{Data Availability}")
concl=r"""Among open-weight models on the first Open LLM Leaderboard, two models that share a declared lineage root choose the same wrong MMLU option, when both are wrong, about 13 percentage points more often than unrelated models of equal accuracy and release gap. An analysis run after review suggests that closer relatives agree more. The estimate is positive in all 28 same-estimand analyses we ran (11.7 to 16.0 points, every interval above zero). These analyses reuse one dataset, and the interval rests on few independent roots: one root carries 69\% of the jackknife variance. Release proximity, of the models or of their base models, shows no stable association under the pre-specified model (same-month $+0.4$ points, jackknife $-0.5$ to $+1.3$). The pre-specified secondary outcome, which items fail together (phi), and accuracy-matched pairs both come out small and positive. Estimates turn negative among models above 0.30 accuracy and move with the accuracy control and with the support of the long-gap comparison group. The next step is to test whether lineage diversity improves ensemble, voting or review performance on other benchmarks, evaluation pipelines and independently pretrained models.

"""
s=s[:i]+concl+s[j:]
open(p,'w').write(s)
