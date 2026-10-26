# Reference verification (Stage F), 2026-10-26

Ledger: `refs/reference_ledger.csv` (40 rows). Source texts and API responses kept in `refs/` (downloaded PDFs were converted to text with `pdftotext`; nothing was executed from them). Sources: arXiv abstract pages, arXiv PDFs, Crossref and DataCite DOI records, PMLR/ICLR/NeurIPS/ICML pages found by search, and the official IEEE Access submission-guidelines page.

## Status counts

| Status | Count | Meaning |
|---|---:|---|
| verified | 8 | existence, metadata and the manuscript's claim checked against the full text |
| verified_abstract | 12 | existence and metadata checked; claim checked against abstract only |
| verified_metadata | 14 | bibliographic record confirmed (mostly classics); claim not read against the work |
| verified_partial / verified_title | 4 | something unconfirmed (page range, publisher, or claim only at title level) |
| not_independently_verifiable | 1 | ref 4 (the authors' own AI-tool record) |
| metadata_mismatch | 1 | ref 39 (lm-evaluation-harness Zenodo record) |

No reference was found to be non-existent, and no title or author list of an arXiv reference was wrong.

## Findings

1. **Kim et al. paragraph (F2).** The sentence on "generation" covariates followed the Bradley sentence and read as if it described Li, Sarna and Lin or Bradley. It now follows the Kim et al. sentence. From the arXiv v1 text: mean agreement when both are wrong is 0.423 (Hugging Face) and 0.6 (HELM); same company +0.066 and same architecture +0.076 (Hugging Face regression, 60,726 pairs); generation coefficients 0.0031 and 0.0032; the authors say newer models "may be converging". The paper reports standard errors but I found no description of clustered or dyadic corrections, so the negative claim is kept only in the narrowed form "the arXiv version we read (v1) reports standard errors without describing any correction". I did not read the PMLR camera-ready version separately.
2. **Overstatement (ref 10).** The abstract says the only stable remainder after capability control is "a modest residual pairwise co-failure association". The manuscript said shared errors are "the only stable predictor". Reworded.
3. **Ref 39.** The DOI resolves to the lm-evaluation-harness release record (title "EleutherAI/lm-evaluation-harness: v0.4.13", 2026), not the cited title or author list. The leaderboard used an earlier harness; the version actually used is not verified. Needs an author decision.
4. **Ref 26.** The JSTOR DOI 10.2307/2286798 is the Rejoinder (p. 339); the cited article (pp. 320–338) has DOI 10.1080/01621459.1977.10480998. Cited pages are correct.
5. **Ref 13.** The paper is at v3; the manuscript does not cite a version. Optional.
6. **Not yet read against the manuscript's wording:** refs 14 (Tieman and Markou), 24 (Li et al. 2026), and the classics 2, 3, 34 as support for the sentences citing them.
7. **Ref 21.** Proceedings title differs from the arXiv title; the manuscript uses the proceedings title. Page range 20021–20044 not confirmed.
8. **Bibliography has no .bib file**, so `citation-verification`'s BibTeX tooling could not be used; verification was done by hand from the embedded list.

## Candidate additional citations (F4)

Not added. The earlier review's suggestions (few-cluster inference, dyadic permutation tests, agreement metrics, option-order sensitivity, multiverse analysis, equivalence testing, preregistration) are research leads from memory of that review, unverified here. Add one only where a sentence needs it, after checking the source.

## Gate (F5)

Not complete. 22 of 40 references are checked against content (verified or verified_abstract); 14 are metadata-only; the items above remain open. The reference audit should not be marked finished until items 3, 6 and 7 are resolved.
