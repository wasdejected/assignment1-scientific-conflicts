# Project restoration and verification audit

**Restored set:** the three original candidate pairs sent to the TA for review. TA feedback remains pending.

## Pair set checked into this package

1. **Video-game anti-cheat:** AntiCheatPT (Loo et al., 2025) vs. HAWK (Zhang et al., 2026).
2. **Cybersecurity / AI-generated phishing:** Opara et al. (2025) vs. Gutierrez et al. (2026).
3. **AI coding productivity:** Becker et al. (2025) vs. Cui et al. (2025).

The corresponding summaries are in `data/pairs.json`; their provisional human reference labels and evidence are in `gold_labels/pair1.json` through `pair3.json`. Both prompt templates use the fixed summaries for these same pairs.

## Important source-fit caveats retained

- Pair 1 compares different games (CS2 and CS:GO), datasets, detection architectures, and evaluation measures. It is not a common-benchmark comparison.
- Pair 2 is not a refutation: Gutierrez et al. state that their within-generator results confirm and extend Opara et al.; the later study adds cross-generator transfer and calibration tests.
- Pair 3 reports productivity effects in different directions but measures time per predefined task versus completed-task output. The values are not directly comparable.

These caveats are preserved in the data, gold labels, prompts, source notes, README, and report. They are not evidence that the TA has approved the pairs; the TA decision remains pending.

## File-level restoration

- Replaced the wrong pair input data with the original candidate pairs.
- Replaced all three gold-label files and aligned every paper title, author, year, DOI, and domain with `data/pairs.json`.
- Updated both prompt templates to request careful scope/method comparison and to avoid inventing direct contradictions.
- Updated the Groq runner to validate local PDF presence, pair/gold consistency, allowed labels, and 2-4 sentence model outputs.
- Updated run provenance to record SHA-256 hashes for the input data and both prompt templates, plus the exact paper titles.
- Updated the evaluator to reject results generated from different input/prompt versions, check the exact six outputs, validate JSON structure, and merge validated manual ratings.
- Reset the review templates and results CSV to blank/pending for the restored pairs.
- Rebuilt README, start-here instructions, status notes, source bibliography, report text, Word report, and PDF report.
- Included all six full-text PDFs under `sources/pdfs/`. The local HAWK file is the authors' arXiv v2 manuscript dated 17 November 2025; the DOI in the source list is the published journal record.
- Removed stale sample/model output JSON files from the package. No Groq outputs are bundled for the restored set.

## Checks performed

- `python run_experiments.py --validate-cached`: passed for three pairs and three matching gold labels; no API call made.
- `python -m py_compile run_experiments.py evaluate.py check_groq.py`: passed.
- All JSON files parsed successfully.
- All six configured local PDF paths exist and are non-empty.
- Mocked end-to-end runner/evaluator test: passed for six outputs and CSV generation; the mock generated no real API traffic.
- Evaluator logic checks the current input hash, both prompt hashes, exact paper titles, all six result files, allowed conflict labels, and output schema.
- Credential-pattern scan found no Groq or OpenAI API key in the project text/config files.
- No model-output JSON is included in `outputs/`; the next real run must be generated with the restored pair set after the TA checkpoint.

## What remains

Wait for TA feedback. If a pair is rejected, revise only the pair(s) named by the TA and update the matching input, gold label, source citation, and report before running Groq. Once the set is approved, validate again, run all six calls, evaluate them, manually rate the six outputs, and finish the report with the actual results and at least one real failure case.


## Assignment-brief compliance review (2026-11-25)

- The original four-page brief was rechecked. It requires three pairs with bibliographic details and completed gold-label JSONs; two prompting strategies across all pairs; evaluation of conflict type, claim, and explanation quality; a Git repository with a short reproducibility README; and a report of no more than two pages. The report must include pair-selection rationale, prompts, a comparison table, one explained model failure, an abstract-only evidence discussion, and AI-tool disclosure.
- The brief does not specify GitHub/GitLab or the mechanism for submitting the repository URL. The project now documents a Git init/commit/remote/push workflow in `GIT_SETUP.md` and README. No `.git` repository has been created in this build environment; the student must initialize and push from the extracted project folder.
- The previous 3-page draft was replaced with a 2-page working draft. It includes the actual prompt instructions and pending six-row results table. It is not final until the TA checkpoint and new Groq run/manual review are complete.


## Assignment-brief compliance review (2026-11-25)

- The original four-page brief was rechecked. It requires three pairs with bibliographic details and completed gold-label JSONs; two prompting strategies across all pairs; evaluation of conflict type, claim, and explanation quality; a Git repository with a short reproducibility README; and a report of no more than two pages. The report must include pair-selection rationale, prompts, a comparison table, one explained model failure, an abstract-only evidence discussion, and AI-tool disclosure.
- The brief does not specify GitHub/GitLab or the mechanism for submitting the repository URL. The project now documents a Git init/commit/remote/push workflow in `GIT_SETUP.md` and README. No `.git` repository has been created in this build environment; the student must initialize and push from the extracted project folder.
- The previous 3-page draft was replaced with a 2-page working draft. It includes the actual prompt instructions and pending six-row results table. It is not final until the TA checkpoint and new Groq run/manual review are complete.


## Assignment-brief compliance review (2026-11-25)

- The original four-page brief was rechecked. It requires three pairs with bibliographic details and completed gold-label JSONs; two prompting strategies across all pairs; evaluation of conflict type, claim, and explanation quality; a Git repository with a short reproducibility README; and a report of no more than two pages. The report must include pair-selection rationale, prompts, a comparison table, one explained model failure, an abstract-only evidence discussion, and AI-tool disclosure.
- The brief does not specify GitHub/GitLab or the mechanism for submitting the repository URL. The project now documents a Git init/commit/remote/push workflow in `GIT_SETUP.md` and README. No `.git` repository has been created in this build environment; the student must initialize and push from the extracted project folder.
- The previous 3-page draft was replaced with a 2-page working draft. It includes the actual prompt instructions and pending six-row results table. It is not final until the TA checkpoint and new Groq run/manual review are complete.


## Assignment-brief compliance review (2026-11-25)

- The original four-page brief was rechecked. It requires three pairs with bibliographic details and completed gold-label JSONs; two prompting strategies across all pairs; evaluation of conflict type, claim, and explanation quality; a Git repository with a short reproducibility README; and a report of no more than two pages. The report must include pair-selection rationale, prompts, a comparison table, one explained model failure, an abstract-only evidence discussion, and AI-tool disclosure.
- The brief does not specify GitHub/GitLab or the mechanism for submitting the repository URL. The project now documents a Git init/commit/remote/push workflow in `GIT_SETUP.md` and README. No `.git` repository has been created in this build environment; the student must initialize and push from the extracted project folder.
- The previous 3-page draft was replaced with a 2-page working draft. It includes the actual prompt instructions and pending six-row results table. It is not final until the TA checkpoint and new Groq run/manual review are complete.
