# EPISTEME-P77 W69 — Draft: Request for A08 Source Materials (NOT SENT)

2026-12-25 KST. Status: DRAFT ONLY — sending is the human owner's decision and act; an agent does not send it. P77 identity REVIEW ACTIVE; P78/PAPER HOLD.

## Send checklist (owner decides)

- [ ] Recipient: corresponding author of Sundaram, Gonçalves & Musen (2026), *GigaScience*, DOI 10.1093/gigascience/giag019 (contact address is taken from the published article; it is not stored in this repository)
- [ ] Sender identity, from-address and signature
- [ ] Send date; start of the proposed two-week response window
- [ ] Whether the prospective reproducibility note is mentioned as a planned public document
- [ ] Attach nothing public-unverified: only the public links and hashes below

## Draft message

**Subject:** Request for original analysis inputs — Sundaram, Gonçalves & Musen (2026), GigaScience, giag019

Dear Dr. Sundaram and co-authors,

We are conducting an independent reproducibility audit of the published statistics in your GigaScience article (Sundaram, Gonçalves & Musen, 2026, "Toward Total Recall — Enhancing Data FAIRness through AI-Driven Metadata Standardization", DOI 10.1093/gigascience/giag019).

Using only the publicly available Zenodo archive (v2/v3 `Data.zip`, SHA-256 `bebd5b8771bd8e572f5efe7fe9c9f0177dcca98e874021b5fefbdd240f81595c`) and the published workbook (SHA-256 `3c95456d42326dba210c0943489988895ffeba2ac09eb3d0e84124e54fcfb935`), we could not reproduce the GEO repeated-measures ANOVA reported in Appendix C (Table 9): F(2,10) ≈ 1.08, p = .439.

Our conditional replay of the workbook's `geo-gpt4` sheet (recall columns C/G, six cancer × query rows) gives F(2,10) = 2.740, p = .112 (and F(2,8) = 2.954, p = .109 if the zero-support ovarian blood row is omitted); the tie-corrected Friedman statistic is 4.588 (p = .101). The same six-row construction applied to the `BioSample - GPT-4` recall sheet recovers the published BioSample F(2,10) = 27.68, p = .0001. We also found that the GEO ovarian blood query has zero positive labels in the released label file and zero exact retrievals in all three layers (the workbook stores a literal 0 in `geo-gpt4!G5:G7`), and that the `geo-gpt4` sheet title (GPT-4) and its row labels (Llama3 variants) disagree.

We would be grateful for the original inputs so that we can check our reading against your actual analysis:

(a) **Label generation** — the exact code/rules that produced the released 800-row label files (tissue-keyword precedence for liver/ovarian, acronym handling, the lung branch), and the location or definition of the GEO liver label member named by pattern but absent from `Data.zip` (`Data/annotated_800_geo_simple_liver.txt`).
(b) **Per-query TP/FP/FN** counts for each model and layer, and the convention used when a query has zero positive labels (for example GEO ovarian blood: is recall treated as undefined, as 0, or another way?).
(c) **The original 6×3 statistical input** — the 800-member lists (or stable identifiers) of the six subcohorts per repository, the recall/precision/F1 matrix per query, and the model/run/cell identifiers, including which model and run the `geo-gpt4` sheet rows correspond to.

We propose a two-week response window from the date of this message. Anything you share will be used only to verify our reproducibility statement, and we will not redistribute files you send us. If the original inputs cannot be shared, a short description of the computation actually performed (software, test statistic, denominator, degrees of freedom) would settle the question. We will report your response, or the absence of one, in our statement, and we will correct our statement if any of our numbers is shown to be wrong.

Thank you for your time.

Sincerely,
[owner name / signature]

## Outgoing safety check (RESTART_GIGASCIENCE_AUDIT §5.3)

- Strength: no "fraud / manipulation / fabricated / false results" wording; every numerical claim is conditional on positional pairing and states that the authors' original run scripts were not obtained.
- Exact citation: Appendix C Table 9 (R2 manuscript rendered p.16; final published article DOI above) — re-check against the final article immediately before sending.
- Hashes cited: Zenodo v2/v3 `Data.zip` SHA-256 `bebd5b87…f81595c`; workbook SHA-256 `3c95456d…cfb935`.
- Self-correction kept: the BioSample F/p initial false positive is reported here as a match (positive control).
- No private links or personal data in the message; no attachment.
- Author names/order/contact, AI-use disclosure, and the submission itself are owner decisions.
- Red-team (10 questions) has not yet been applied to this draft.
