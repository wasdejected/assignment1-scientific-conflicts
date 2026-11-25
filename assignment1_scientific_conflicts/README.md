# Assignment 1 - Detecting Scientific Conflicts with Prompting

**Course:** Engineering with Generative AI, WS 2026/27  
**Student:** Erfan Asadi Gholami  
**Status:** Original candidate pairs sent to the TA; feedback pending.

This project contains the original three candidate paper pairs, full-text PDFs, provisional gold labels, two prompting strategies, a Groq experiment runner, a connection checker, and an evaluation workflow.

## 1. Current paper pairs

| Pair | Papers | Provisional conflict label | Important qualification |
|---|---|---|---|
| 1 - Video-game anti-cheat | AntiCheatPT (2025) vs. HAWK (2026) | `methodological_disagreement` | Different games (CS2 vs. CS:GO), datasets, model designs, and metrics; not a direct head-to-head benchmark. |
| 2 - AI-generated phishing | Opara et al. (2025) vs. Gutierrez et al. (2026) | `definition_scope_mismatch` | Gutierrez et al. explicitly confirm and extend Opara et al.; they add cross-generator evaluation rather than refuting the single-generator result. |
| 3 - AI coding productivity | Becker et al. (2025) vs. Cui et al. (2025) | `methodological_disagreement` | Opposing productivity directions, but different participants, work settings, and outcome measures. |

These are the papers originally selected and sent to the TA for the checkpoint. Pair 1 and Pair 2 have real comparability/scope concerns, documented in `SELECTION_NOTES.md` and `sources/paper_sources.md`. Keep them while TA feedback is pending. If the TA requests a change, update all corresponding project files together before running the experiment.

Full citations and links are in `sources/paper_sources.md`. The six full-text PDFs are included under `sources/pdfs/`.

## 2. Groq configuration

The course Exercise 1 notebook uses the Groq Python SDK and a personal Groq API key. Exercise 4 uses Groq for generation with `openai/gpt-oss-120b`; the `openai/` prefix is part of the model ID and does not mean the code calls OpenAI's API. This project uses `groq`, `GROQ_API_KEY`, and the Groq Chat Completions API. A separate Gemini judge is not needed for this assignment.

The model is configurable with `GROQ_MODEL`. Keep one model fixed across all six calls and record its exact ID. Groq account quotas apply. Never place an API key in source files, this README, a screenshot, or Git.

## 3. Input and prompting design

`data/pairs.json` contains one research question and two concise summaries for each pair. The summaries are paraphrases based on the paper abstracts and relevant methods/results details, not verbatim abstracts. The same Paper A and Paper B summaries are used unchanged by both strategies.

- **Zero-shot:** directly asks the model to identify the tension/scope difference, select one of the six permitted labels, and return the required JSON.
- **Structured comparison:** explicitly asks the model to compare the research question, populations/games/generators, datasets, methods, outcome measures, and whether the later paper extends or refutes the earlier one.

Both prompts request JSON with exactly `conflicting_claim`, `conflict_type`, and `explanation`; the explanation must have 2-4 sentences. The runner validates the JSON structure, category, and explanation length.

## 4. Windows CMD quick start

Use the same Python 3.13 installation/virtual environment in which the Groq SDK was successfully installed. Open CMD in this project folder.

**A. Install or verify requirements**

```cmd
python -m pip install -r requirements.txt
```

If `python` is not recognized on your Windows machine, use the full Python executable path you previously used, for example:

```cmd
"C:\Users\erfan\AppData\Local\Programs\Python\Python313\python.exe" -m pip install -r requirements.txt
```

**B. Validate the project files without using the API**

```cmd
python run_experiments.py --validate-cached
```

This checks that all three pair inputs match their gold-label files. It makes no Groq request.

**C. Set your private Groq key and model in the current CMD window**

```cmd
set "GROQ_API_KEY=YOUR_PRIVATE_GROQ_KEY"
set "GROQ_MODEL=openai/gpt-oss-120b"
```

Do not paste your real key into this project or into ChatGPT. The key previously exposed in chat should be revoked and replaced if you have not already done so.

**D. Test model access**

```cmd
python check_groq.py
```

This lists the model under your Groq account; it does not generate an answer. If the 120B model is unavailable but `openai/gpt-oss-20b` is listed, you may use that instead, but keep it fixed for all six calls.

**E. Run the six experiments**

```cmd
python run_experiments.py
```

This performs 3 pairs x 2 prompt strategies. Fresh outputs are saved to `outputs/groq_run_submitted_pairs/` with a `run_metadata.json` that records the model, time, input hash, and pair titles. This output directory name is intentionally separate from the earlier `outputs/groq_run/` folder, which contains results for the superseded pair set and must not be used for this version.

To run one pair first:

```cmd
python run_experiments.py --pair pair1
```

**F. Evaluate the new outputs**

```cmd
python evaluate.py --outputs-dir outputs/groq_run_submitted_pairs --csv evaluation/groq_run_submitted_pairs_results.csv
```

The evaluator compares the model's `conflict_type` against the provisional gold label. You must manually judge `main_claim_identified`, score `explanation_score_1_to_5` (1-5), and add `manual_note`. Use `evaluation/groq_run_manual_review_template.json` as a starting template if preferred.

## 5. Important: do not mix previous results with this pair set

The six Groq calls you previously ran were made while `data/pairs.json` contained ego-depletion, minimum-wage, and AI-productivity pairs. The first two are not the candidate pairs currently submitted to the TA. Those six outputs are therefore **superseded and invalid for this version**. They are deliberately not included in this refreshed package. The new runner uses a different default output folder and records an input hash to help prevent accidental reuse.

## 6. Files

```text
.
├── data/pairs.json
├── gold_labels/pair1.json, pair2.json, pair3.json
├── prompts/zero_shot.txt
├── prompts/structured_comparison.txt
├── sources/paper_sources.md
├── sources/pdfs/                       # all six selected papers
├── outputs/                            # no stale model outputs included
├── evaluation/                         # blank review templates
├── run_experiments.py                  # Groq runner
├── check_groq.py                       # credential/model-access check
├── evaluate.py
├── GIT_SETUP.md                      # Git init/commit/remote/push instructions
├── PROJECT_AUDIT.md                     # restoration and verification checks
├── reports/assignment1_report.docx    # draft; TA + Groq results pending
├── reports/assignment1_report.pdf
└── README.md
```

## 7. Git repository (required by the assignment)

The assignment requires the code to be kept in a Git repository. The brief does not name a hosting service or a final link-submission portal. Use the Git repository you create for this course again in Assignments 2 and 3; do not create a new repository for each assignment.

After extracting this project into its final folder, open CMD in the `assignment1_scientific_conflicts` folder. Install Git for Windows first if `git` is not recognized. Initialize and commit the project:

```cmd
git init
git status
git add .
git status
git commit -m "Prepare Assignment 1 scientific conflict prompting"
```

Then create an empty repository on GitHub or GitLab (do not initialize it with a README or license). Connect and push it, replacing the example URL with your own repository URL:

```cmd
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

After the TA approves the paper pairs and the six restored-pair Groq outputs have been generated and reviewed, commit those outputs, the final two-page report, and the completed evaluation CSV in a second commit:

```cmd
git add data gold_labels prompts sources run_experiments.py evaluate.py check_groq.py README.md reports evaluation outputs
git status
git commit -m "Complete Assignment 1 experiments and evaluation"
git push
```

Before every commit, check `git status` and confirm that no API key, `.env`, virtual environment, or private credential is staged. `.gitignore` excludes `.env*` (except `.env.example`), virtual environments, bytecode, and OS files. Do not upload your API key. Include the six generated JSON outputs and their `run_metadata.json` after the valid restored-pair run so the experiment can be inspected and reproduced.

The assignment PDF itself only says “a Git repository”; it does not say whether the repository URL must be submitted through OLAT, email, or another portal. Check the course's submission channel or ask the TA where to provide the repository link.

## 8. Final submission checklist

- [ ] TA feedback received; all three paper pairs accepted or revised accordingly.
- [ ] Three complete gold-label JSON files checked against the selected full-text PDFs.
- [ ] Both prompt strategies run on all three approved pairs; six JSON files and run metadata saved.
- [ ] All six outputs evaluated against the gold labels; claim-match and explanation scores manually completed.
- [ ] At least one real model failure explained in the report.
- [ ] Report is no more than two pages and includes the paper-pair rationale, prompts, six-row results table, abstract-only reflection, and AI-tool disclosure.
- [ ] Git repository committed and pushed; repository URL provided through the course's required channel.
- [ ] No API keys or private credentials committed.

## 9. AI/tool-use disclosure

Suggested wording to adapt: “ChatGPT was used as a coding and writing assistant to help inspect the paper pairs, prepare the abstract-derived input summaries and provisional gold labels, design prompts, implement and test the Python scripts, and prepare the report draft. The planned model under test is Groq-hosted `openai/gpt-oss-120b` accessed through Groq.” After running the restored project, update the disclosure with the actual model ID and describe the six generated responses and manual review accurately.
