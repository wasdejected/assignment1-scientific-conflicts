# Assignment 1 - Detecting Scientific Conflicts with Prompting

**Course:** Engineering with Generative AI, WS 2026/27  
**Student:** Erfan Asadi Gholami  
**Candidate-pair status:** Sent to the TA for review; approval is pending.

## Paper pairs

| Pair | Paper A | Paper B | Provisional conflict type |
|---|---|---|---|
| 1 - Video-game anti-cheat | Loo et al. (2025), *AntiCheatPT* | Zhang et al. (2026), *HAWK* | `methodological_disagreement` |
| 2 - AI-generated phishing | Opara et al. (2025) | Gutierrez et al. (2026) | `definition_scope_mismatch` |
| 3 - AI coding productivity | Becker et al. (2025) | Cui et al. (2025) | `methodological_disagreement` |

Full citations and open full-text PDF links are in [`PAPER_SOURCES.md`](PAPER_SOURCES.md). The PDFs are not copied into this repository; the assignment asks that both full texts be openly available as PDFs. The public links are recorded for each paper.

**Pair limitations to retain honestly:** Pair 1 uses different games (CS2 and CS:GO), datasets and evaluation metrics, so it is not a direct benchmark. Pair 2's later paper describes its results as confirming and extending the earlier work, rather than refuting it. Both pairs are provisional pending TA feedback. Do not describe either as a direct contradiction. If the TA requests changes, revise the affected pair input, gold label, sources and report before running the experiment.

## Gold labels and model input

There is one reference-answer JSON file per pair in `gold_labels/`. Each contains the paper metadata, conflicting claim, conflict type, evidence from each paper, and explanation. The gold labels are **provisional** and must be checked and, where needed, corrected by the student after reading the full papers.

`data/pairs.json` contains the exact abstracts transcribed from the linked papers. The same two abstracts are supplied unchanged to both prompting strategies. The assignment's six conflict categories and required response fields are enforced by the runner.

## Prompting strategies

- `prompts/zero_shot.txt`: direct instruction to identify the conflict and return JSON.
- `prompts/structured_comparison.txt`: compare question, setting, population, dataset, method, outcome and scope before answering.

Both prompts request exactly these keys: `conflicting_claim`, `conflict_type`, and `explanation`. The explanation must contain 2-4 sentences.

## Run the experiment (Windows CMD)

Install the dependency:

```cmd
python -m pip install -r requirements.txt
```

If Windows does not recognize `python`, use the full path to your Python executable, for example:

```cmd
"C:\Users\YOUR_USERNAME\AppData\Local\Programs\Python\Python313\python.exe" -m pip install -r requirements.txt
```

Set your Groq credentials in the current CMD window (never put the real key in a project file or Git):

```cmd
set "GROQ_API_KEY=YOUR_PRIVATE_GROQ_KEY"
set "GROQ_MODEL=openai/gpt-oss-120b"
```

Validate the three inputs and gold labels without using the API:

```cmd
python run_experiments.py --validate-cached
```

Check that the key and model are available, without generating responses:

```cmd
python run_experiments.py --check-only
```

After TA approval, run all three pairs with both prompts (six API calls):

```cmd
python run_experiments.py
```

Six JSON responses and `run_metadata.json` are saved under `outputs/groq_run_submitted_pairs/`. Metadata records the model, pair titles, input hash and prompt hashes so mismatched results cannot be evaluated accidentally.

## Evaluate the six responses

After the run:

```cmd
python evaluate.py --outputs-dir outputs/groq_run_submitted_pairs --csv evaluation/results.csv
```

The evaluator checks conflict-type correctness against the gold labels and creates a six-row CSV. Manually fill in `main_claim_identified`, `explanation_score_1_to_5` (1-5), and `manual_note` for all six responses. Keep the completed CSV; do not rerun the evaluator over it after manual scoring unless you intend to regenerate it.

## Report and failure case

The assignment requires a report of **no more than two pages** with the pair-selection rationale, the prompts, a six-row results table, at least one model mistake with an explanation of what likely went wrong, and a short discussion of what the abstracts alone could not show. The current report PDF under `reports/` is a draft with pending results; update it after the experiment and do not submit it unchanged.

There is no separate required “failure-test” script or file in the assignment brief. The requirement is to identify at least one actual mistake in the six model responses and explain it in the report. Do not invent a failure; select and document a genuine error from the outputs.

## Git repository

Keep this same Git repository for Assignments 1, 2 and 3. Commit the source code, input pairs, gold labels, prompts, README, source list, generated six JSON files, completed evaluation CSV and final report. Do not commit API keys, `.env` files, virtual environments, or local copies of the papers.

## AI/tool-use disclosure

The report must state which AI tools were used and what they were used for. Disclose ChatGPT's assistance with paper inspection, preparation of the provisional input/gold-label drafts, prompt and code development, and report drafting. Record the actual Groq-hosted model used for the six experiment calls after the run.
