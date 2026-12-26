# 02 Storyline, logical flow and argument audit

| Transition | Established? | Evidence and problem |
|---|---|---|
| Problem -> gap | Partly | The Introduction opens with LLMs failing together (Kim et al.) and why it matters for ensembles; the gap ("lineage versus era are entangled and untested jointly") is stated in paragraph 2, but Kim et al.'s own release/"generation" covariate and Bradley/Li-Hai results on families are discussed only in Related Work, so the Introduction overstates the empty space |
| Gap -> limitation of existing approaches | Partly | Related Work says no prior study measures release proximity jointly with lineage and that prior SEs ignore pair dependence (verified for Kim et al.: SEs undescribed); other works are not shown to share this limit |
| Limitation -> research question | Yes | RQ1 and RQ2 map to b_L and b_{E,0} |
| RQ -> contribution | Partly | Contribution 1 ("pre-specified design") and 2 ("validation protocol") are method/implementation claims; only contribution 3 is a finding |
| Data and design -> estimand | Yes, long | Eq. 1-3 and Table III; however, the estimand and its conditional (accuracy-adjusted) nature are spread over four subsections |
| Estimand -> results | Yes | Primary Result and Table IV follow the plan; Raw Pattern comes first as context |
| Results -> robustness | Yes | Robustness section plus Fig. 6a |
| Robustness -> interpretation | Partly | The Discussion repeats results rather than interpreting them in places; mechanisms are labelled hypotheses |
| Interpretation -> limitations | Yes | Seven limitations, specific and honest |
| Limitations -> conclusion | Mostly | The conclusion says "stable across the analyses" and omits the pre-specified phi result and the positive accuracy-matched timing estimates |

## Paragraph-level notes
- **Introduction.** Paragraph 1 (problem), 2 (two explanations), 3 (diagnostic study; also introduces the withdrawn earlier version and its tag), Research Questions, Contributions, workflow sentence. The long sentence on the earlier per-model study belongs in a short limitations/context note; it interrupts the argument. A line "This text was drafted with AI assistance" sits inside paragraph 1.
- **Related Work (about 860 words).** Organised by theme, not a list; competing explanations are represented (Li and Hai, Hossain). Weaknesses: much of the first paragraph is paper-by-paper summary; it does not state what the strongest alternative explanation of the 13-point effect would be (e.g., shared fine-tuning data or shared tokenizer), a topic reserved for the Discussion.
- **Methods.** Included methods have reasons (accuracy terms; dyadic SEs; simulation check). Secondary outcomes (phi, option-chance, CAPA, N1a/N1b, N2) are five alternative outcomes introduced in one subsection; their order of importance is unclear.
- **Results.** Follows RQ order, but primary and exploratory results interleave (Primary Result then Accuracy, Timing, Robustness, Dose-Response, Heterogeneity).
- **Discussion.** Eight bold-headed paragraphs; the "Relation to earlier evidence" and "What the numbers mean for selection" paragraphs repeat the Related Work and Results.
- **Conclusion.** Answers RQ1 and RQ2 directly; adds no new evidence; its "stable" wording should mirror the Limitations.

Overall flow: logical, but the paper reads as a record of everything done (about 25 analysis families) rather than a short argument; the two claims could be stated in two sentences, then supported by one figure each.
