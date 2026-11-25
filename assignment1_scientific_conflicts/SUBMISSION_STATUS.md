# Submission status and remaining actions

## Current selection status

- The project has been restored to the original candidate papers sent to the teaching assistant: anti-cheat (AntiCheatPT vs. HAWK), AI-generated phishing (Opara et al. vs. Gutierrez et al.), and AI coding productivity (Becker et al. vs. Cui et al.).
- TA feedback is pending. Pair 1 and Pair 2 are explicitly marked as provisional because their papers do not show clean, direct contradictions. The evidence and limitations are documented rather than hidden.
- The project data, provisional gold labels, prompts, source list, README, and report draft now refer to the same three pairs.

## Previous Groq run - superseded

The six Groq calls completed earlier were generated with an older `data/pairs.json` containing ego depletion and minimum-wage papers instead of the submitted anti-cheat and phishing pairs. Those outputs must not be reported or scored for this version. The refreshed project package omits those stale outputs, and the updated runner writes new results to `outputs/groq_run_submitted_pairs/`.

## Required before final submission

1. Receive the TA's feedback on all three candidate pairs. If the TA rejects a pair, replace only the rejected pair and update its input, gold label, source notes, and report before running the experiment.
2. Run `python run_experiments.py --validate-cached` to confirm that each pair input and gold-label file match.
3. Use the private Groq key already created, ensure the exposed old key has been revoked, run `python check_groq.py`, and then run all six calls with `python run_experiments.py`.
4. Confirm that `outputs/groq_run_submitted_pairs/` contains six JSON files and `run_metadata.json`.
5. Run `python evaluate.py --outputs-dir outputs/groq_run_submitted_pairs --csv evaluation/groq_run_submitted_pairs_results.csv`.
6. Manually review each output against the provisional gold label. Pair 1 and Pair 2 require particular care: neither should be described as a direct contradiction unless the TA approves the interpretation and the source evidence supports it.
7. Update the report with actual Groq outputs, six manual ratings, and at least one genuine model failure case. Do not use any old scores or outputs from the superseded pair set.
8. Finish the Git repository only after checking that no API key, `.env`, or private credential is included.

## Current project state

The Groq SDK and model access were successfully checked on the user's computer, and the previous runner completed six API calls. This refreshed package has not yet been run with the restored candidate pairs. The final model-results table and manual ratings are therefore intentionally blank/pending.


## Git status

- The delivered ZIP is a source package, not an initialized Git repository (`.git` is not included).
- The Git repository must be initialized in the extracted project folder, committed, pushed to a remote (e.g., GitHub/GitLab), and its URL supplied through the course's specified channel. The assignment brief does not identify the hosting platform or link-submission channel.
- `GIT_SETUP.md` and the README contain the commands. Reuse the same repository for Assignments 2 and 3.

## Report status

- The report draft has been condensed to two pages and now includes the two prompt strategies, a six-row pending results table, abstract-only reflection, and one non-duplicated AI-use disclosure.
- Finalization still requires actual Groq outputs, manual ratings, and a real explained failure case.
