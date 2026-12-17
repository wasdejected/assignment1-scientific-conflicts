# Assignment 2 experiment history

This file records the experiments completed during the project. Original responses and retrieved passages are preserved in `outputs/`; see `outputs/experiment_index.json`.

| Run | Pair(s) | Chunking | Query profile | Top-k per paper | Prediction(s) | Main observation |
|---|---|---|---|---:|---|---|
| Fixed baseline | 1, 2, 3 | Fixed | Generic | 4 | P1 definition/scope; P2 methodological; P3 definition/scope | 0/3 correct. Pair 1 missed HAWK quantitative data; Pair 2 omitted full calibration nuance; Pair 3 retrieved headline effects. |
| Top-k ablation | 1 | Fixed | Generic | 8 | Definition/scope mismatch | No classification improvement; added passages included related works/references and still missed parts of HAWK's own quantitative evidence. |
| Focused query | 1 | Fixed | `pair1_focused` | 4 | Methodological disagreement | Correct gold label; retrieved HAWK's Aimbot test-set results (accuracy 0.716, recall 0.726, AUC-ROC 0.721, FPR 0.285). |
| Focused query | 2 | Fixed | `pair2_focused` | 4 | Methodological disagreement | Retrieved dataset and cross-model calibration evidence more effectively, but the model chose the wrong gold category and overgeneralized the claim. |
| Focused query | 3 | Fixed | `pair3_focused` | 4 | Definition/scope mismatch | Retrieved the difference between task-completion time and weekly completed-task counts; the model still chose the wrong category. |
| Section-aware | 1, 2, 3 | Section-aware | Generic | 4 | P1 definition/scope; P2 definition/scope; P3 definition/scope | 1/3 correct. Pair 1 retrieval found HAWK's dataset/metric evidence; Pair 2 classification matched the gold label; Pair 3 classification remained wrong. |

## Controlled chunking comparison

The primary controlled comparison is fixed Top-4 generic versus section-aware Top-4 generic. The embedding model, vector database, top-k, retrieval query profile, model, and generation prompt were held constant; only chunking changed. Classification accuracy increased from 0/3 to 1/3. Section-aware retrieval was not uniformly better: it improved Pair 1 evidence coverage, yielded the correct Pair 2 category, but did not solve Pair 3.

## Additional retrieval-query experiment

The focused-query runs are reported separately because they change the retrieval query rather than chunking. They each returned 1/3 correct categories, but helped different pairs: Pair 1 improved, while Pairs 2 and 3 did not. The query text is implemented in `rag_pipeline.py` under the `pair1_focused`, `pair2_focused`, and `pair3_focused` profiles; tests check that each profile is restricted to its own pair and does not read gold evidence fields.
