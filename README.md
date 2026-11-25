# Assignment 1 - Detecting Scientific Conflicts with Prompting

**Course:** Engineering with Generative AI, WS 2026/27  
**Student:** Erfan Asadi Gholami

## Paper pairs

| Pair | Paper A | Paper B | Conflict category |
|---|---|---|---|
| 1 - Video-game anti-cheat | Loo et al. (2025), *AntiCheatPT* | Zhang et al. (2026), *HAWK* | `methodological_disagreement` |
| 2 - AI-generated phishing | Opara et al. (2025) | Gutierrez et al. (2026) | `definition_scope_mismatch` |
| 3 - AI coding productivity | Becker et al. (2025) | Cui et al. (2025) | `methodological_disagreement` |

Full bibliographic details and openly accessible PDF links are in [`PAPER_SOURCES.md`](PAPER_SOURCES.md). The PDFs are linked rather than copied into this repository.

### Scope of the comparisons

- **Pair 1:** The studies evaluate anti-cheat systems in different games (Counter-Strike 2 and CS:GO), using different datasets and metrics. The comparison focuses on the effects of research design and evaluation conditions; the reported scores are not a head-to-head benchmark.
- **Pair 2:** Opara et al. evaluate GPT-4o-generated phishing emails, while Gutierrez et al. add cross-generator evaluation and threshold calibration. The comparison examines whether within-generator performance generalizes to other LLM generators.
- **Pair 3:** The studies report productivity effects in different directions but measure different outcomes: time per predefined task versus completed-task output. Their percentages are not directly interchangeable.

## Gold labels and model inputs

There is one reference-answer JSON file per pair in `gold_labels/`. Each file contains bibliographic details, the main claim being compared, a conflict category, evidence from both papers, and an explanation.

`data/pairs.json` contains the paper abstracts used as model input. The same Paper A and Paper B text is supplied unchanged to both prompting strategies. The runner validates that each gold label matches its input pair and that every category is one of the six categories defined in the assignment.

## Prompting strategies

- `prompts/zero_shot.txt`: direct instruction to identify the conflict and return JSON.
- `prompts/structured_comparison.txt`: compare the research question, settings, datasets, methods, outcomes, and scope before answering.

Both prompts request exactly three JSON fields: `conflicting_claim`, `conflict_type`, and `explanation`. The explanation must contain 2-4 sentences.

## Run the experiment (Windows CMD)

Install the dependency:

```cmd
python -m pip install -r requirements.txt
```

Your Python 3.13 executable can be called directly (this also works if Windows does not recognize the `python` command):

```cmd
"C:\Users\erfan\AppData\Local\Programs\Python\Python313\python.exe" -m pip install -r requirements.txt
```

Set your Groq credentials in the current CMD window. Never put the real key in a project file or Git:

```cmd
set "GROQ_API_KEY=YOUR_PRIVATE_GROQ_KEY"
set "GROQ_MODEL=openai/gpt-oss-120b"
```

Validate the paper inputs and gold labels without using the API:

```cmd
"C:\Users\erfan\AppData\Local\Programs\Python\Python313\python.exe" run_experiments.py --validate-cached
```

Check that the key and model are available, without generating responses:

```cmd
"C:\Users\erfan\AppData\Local\Programs\Python\Python313\python.exe" run_experiments.py --check-only
```

Run both prompting strategies on all three pairs (six API calls):

```cmd
"C:\Users\erfan\AppData\Local\Programs\Python\Python313\python.exe" run_experiments.py
```

Six JSON responses and `run_metadata.json` are saved under `outputs/groq_run_submitted_pairs/`. Metadata records the model, paper titles, input hash, and prompt hashes so outputs from different input or prompt versions cannot be mixed accidentally.

## Recorded Groq run and evaluation

A complete six-call run was generated on 25 November 2026 with Groq model `openai/gpt-oss-120b`. The JSON responses and `run_metadata.json` are in `outputs/groq_run_submitted_pairs/`.

The evaluator compared all six conflict types with the reference labels: **2/6 matched (33.3%)**. Both prompting strategies matched the label for Pair 2 and missed it for Pairs 1 and 3. An AI-assisted qualitative review judged the main claim identified in 6/6 responses and assigned a mean explanation score of **3.83/5** (zero-shot 4.00; structured comparison 3.67). The proposed qualitative ratings and their reasons are recorded in `evaluation/groq_run_submitted_pairs_manual_review.json`; the completed six-row table is `evaluation/groq_run_submitted_pairs_results.csv`. The author should verify the qualitative ratings before submission.

To reproduce the evaluation from the saved outputs:

```cmd
"C:\Users\erfan\AppData\Local\Programs\Python\Python313\python.exe" evaluate.py --outputs-dir outputs/groq_run_submitted_pairs --csv evaluation/groq_run_submitted_pairs_results.csv --manual-review evaluation/groq_run_submitted_pairs_manual_review.json
```

The evaluator verifies that the metadata input and prompt hashes match the current project before accepting the outputs. Do not mix outputs from a different paper-input or prompt version.

## Report

The two-page report is `reports/assignment1_report.pdf`. It includes the pair rationale, the prompting strategies, the six-row results table, one explained model failure, the abstract-only limitation discussion, and the AI/tool-use disclosure.

## Failure analysis

The assignment requires at least one actual model mistake with an explanation of its likely cause. There is no separate failure-test script or file. The report discusses the Pair 3 category error using the saved Groq responses; do not invent or substitute a different failure case unless the analysis is updated.

## Git repository

Use the same Git repository for Assignments 1, 2, and 3. Commit the source code, input pairs, gold labels, prompt templates, README, source bibliography, generated six JSON files, completed evaluation CSV, and final report when available. Do not commit API keys, `.env` files, virtual environments, or local copies of the papers.

## AI/tool-use disclosure

The report must state which AI tools were used and what they were used for. Disclose ChatGPT assistance with paper inspection, preparation of the abstract inputs and reference-label drafts, prompt and code development, and report drafting. Record the actual Groq-hosted model ID used for the six experiment calls.
